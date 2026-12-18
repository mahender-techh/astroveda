import json

from sqlalchemy import select
from sqlalchemy.orm import Session

from app.database.connection import engine
from app.database.models import (
    BirthChart,
    DivisionalChart,
    DivisionalPlanetaryPosition,
    DivisionalHouse,
)


def _records(value):
    """Normalize a list or dictionary of chart records."""
    if isinstance(value, dict):
        return list(value.values())
    if isinstance(value, list):
        return value
    raise ValueError("Chart records must be a list or dictionary.")


def save_divisional_charts(chart_id, divisional_charts):
    """Save all 16 divisional charts for an existing birth chart.

    Existing divisional records for this birth chart are replaced.
    The parent birth chart and its D1 planetary records are not deleted.
    """
    if not isinstance(divisional_charts, dict):
        raise ValueError("divisional_charts must be a dictionary.")

    if len(divisional_charts) != 16:
        raise ValueError(
            f"Expected 16 divisional charts, received {len(divisional_charts)}."
        )

    with Session(engine) as session:
        with session.begin():
            birth_chart = session.get(BirthChart, chart_id)
            if birth_chart is None:
                raise ValueError(f"Birth chart not found: {chart_id}")

            existing_charts = session.scalars(
                select(DivisionalChart).where(
                    DivisionalChart.chart_id == chart_id
                )
            ).all()
            existing_ids = [chart.id for chart in existing_charts]

            if existing_ids:
                session.query(DivisionalPlanetaryPosition).filter(
                    DivisionalPlanetaryPosition.divisional_chart_id.in_(existing_ids)
                ).delete(synchronize_session=False)
                session.query(DivisionalHouse).filter(
                    DivisionalHouse.divisional_chart_id.in_(existing_ids)
                ).delete(synchronize_session=False)
                session.query(DivisionalChart).filter(
                    DivisionalChart.chart_id == chart_id
                ).delete(synchronize_session=False)

            saved_count = 0
            for chart_key, chart_data in divisional_charts.items():
                ascendant = chart_data.get("ascendant", {})
                planets = _records(chart_data.get("planets", []))
                houses = _records(chart_data.get("houses", []))

                divisional_chart = DivisionalChart(
                    chart_id=chart_id,
                    divisional_factor=chart_data["divisional_factor"],
                    chart_type=chart_data.get("chart_type", chart_key),
                    house_system=chart_data.get("house_system") or "Whole Sign",
                    ayanamsha_mode=chart_data.get("ayanamsha_mode"),
                    ayanamsha_degrees=chart_data.get("ayanamsha_degrees"),
                    ascendant_json=json.dumps(ascendant),
                    total_planets=len(planets),
                    total_houses=len(houses),
                )
                session.add(divisional_chart)
                session.flush()

                for planet in planets:
                    session.add(
                        DivisionalPlanetaryPosition(
                            divisional_chart_id=divisional_chart.id,
                            planet=planet["planet"],
                            natal_sidereal_longitude=planet["natal_sidereal_longitude"],
                            rashi=planet["rashi"],
                            rashi_index=planet["rashi_index"],
                            degree_in_rashi=planet["degree_in_rashi"],
                            divisional_longitude=planet["divisional_longitude"],
                            house=planet["house"],
                            house_lord=planet["house_lord"],
                            division_number=planet["division_number"],
                            division_size=planet["division_size"],
                        )
                    )

                for house in houses:
                    session.add(
                        DivisionalHouse(
                            divisional_chart_id=divisional_chart.id,
                            house_number=house["house_number"],
                            rashi=house["rashi"],
                            rashi_index=house["rashi_index"],
                            house_lord=house.get("lord"),
                            planets_json=json.dumps(house.get("planets", [])),
                        )
                    )
                saved_count += 1

    return saved_count


def get_divisional_charts(chart_id):
    """Retrieve all divisional charts for a birth chart."""
    results = []

    with Session(engine) as session:
        divisional_charts = session.scalars(
            select(DivisionalChart)
            .where(DivisionalChart.chart_id == chart_id)
            .order_by(DivisionalChart.divisional_factor)
        ).all()

        for chart in divisional_charts:
            planets = session.scalars(
                select(DivisionalPlanetaryPosition).where(
                    DivisionalPlanetaryPosition.divisional_chart_id == chart.id
                )
            ).all()
            houses = session.scalars(
                select(DivisionalHouse).where(
                    DivisionalHouse.divisional_chart_id == chart.id
                )
            ).all()

            results.append({
                "divisional_factor": chart.divisional_factor,
                "chart_type": chart.chart_type,
                "house_system": chart.house_system,
                "ayanamsha_mode": chart.ayanamsha_mode,
                "ayanamsha_degrees": chart.ayanamsha_degrees,
                "ascendant": json.loads(chart.ascendant_json or "{}"),
                "planets": [
                    {
                        "planet": p.planet,
                        "natal_sidereal_longitude": p.natal_sidereal_longitude,
                        "rashi": p.rashi,
                        "rashi_index": p.rashi_index,
                        "degree_in_rashi": p.degree_in_rashi,
                        "divisional_longitude": p.divisional_longitude,
                        "house": p.house,
                        "house_lord": p.house_lord,
                        "division_number": p.division_number,
                        "division_size": p.division_size,
                    }
                    for p in planets
                ],
                "houses": [
                    {
                        "house_number": h.house_number,
                        "rashi": h.rashi,
                        "rashi_index": h.rashi_index,
                        "lord": h.house_lord,
                        "planets": json.loads(h.planets_json or "[]"),
                    }
                    for h in houses
                ],
                "total_planets": chart.total_planets,
                "total_houses": chart.total_houses,
            })

    return results
