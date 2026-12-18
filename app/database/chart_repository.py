
import json
from uuid import uuid4

from sqlalchemy import select
from sqlalchemy.orm import Session

from app.database.connection import engine
from app.database.models import (
    BirthChart,
    PlanetaryPosition,
    HouseDetail,
)


def save_birth_chart(chart):
    """Save a completed Vedic birth chart to SQL Server."""

    if not isinstance(chart, dict):
        raise TypeError("chart must be a dictionary")

    birth = chart.get("birth_details")
    planets = chart.get("planets")
    houses = chart.get("houses")

    if not isinstance(birth, dict):
        raise ValueError("Birth details are missing")

    if not isinstance(planets, list):
        raise ValueError("Planetary records are missing")

    if not isinstance(houses, list):
        raise ValueError("House records are missing")

    required_birth_fields = [
        "birth_datetime_local",
        "birth_datetime_utc",
        "birth_place",
        "latitude",
        "longitude",
    ]

    for field in required_birth_fields:
        if field not in birth:
            raise ValueError(f"Missing birth detail: {field}")

    settings = chart.get("calculation_settings", {})
    astronomy = chart.get("astronomy", {})

    chart_id = str(uuid4())

    birth_chart = BirthChart(
        chart_id=chart_id,
        birth_datetime_local=birth["birth_datetime_local"],
        birth_datetime_utc=birth["birth_datetime_utc"],
        birth_place=birth["birth_place"],
        latitude=birth["latitude"],
        longitude=birth["longitude"],
        ayanamsha_mode=chart.get("ayanamsha_mode", "Unknown"),
        calculation_status=chart.get("calculation_status", "Unknown"),
        calculation_metadata_json=json.dumps(
            settings, ensure_ascii=False
        ),
        astronomy_metadata_json=json.dumps(
            astronomy, ensure_ascii=False
        ),
        dasha_json=json.dumps(
            chart.get("vimshottari_dasha", {}),
            ensure_ascii=False,
            default=str,
        ),
    )

    with Session(engine) as session:
        with session.begin():
            session.add(birth_chart)

            for planet in planets:
                if not isinstance(planet, dict):
                    raise ValueError("Invalid planetary record")

                optional_fields = {
                    key: value
                    for key, value in planet.items()
                    if key not in {
                        "planet",
                        "tropical_longitude",
                        "sidereal_longitude",
                        "rashi",
                        "degree_in_rashi",
                        "nakshatra",
                        "nakshatra_number",
                        "pada",
                        "house",
                        "house_lord",
                        "dignity",
                    }
                }

                session.add(
                    PlanetaryPosition(
                        chart_id=chart_id,
                        planet=planet["planet"],
                        tropical_longitude=planet.get(
                            "tropical_longitude"
                        ),
                        sidereal_longitude=planet.get(
                            "sidereal_longitude"
                        ),
                        rashi=planet.get("rashi"),
                        degree_in_rashi=planet.get(
                            "degree_in_rashi"
                        ),
                        nakshatra=planet.get("nakshatra"),
                        nakshatra_number=planet.get(
                            "nakshatra_number"
                        ),
                        pada=planet.get("pada"),
                        house=planet.get("house"),
                        house_lord=planet.get("house_lord"),
                        dignity=planet.get("dignity"),
                        optional_fields_json=json.dumps(
                            optional_fields,
                            ensure_ascii=False,
                            default=str,
                        ),
                    )
                )

            for house in houses:
                session.add(
                    HouseDetail(
                        chart_id=chart_id,
                        house_number=house["house_number"],
                        rashi=house.get("rashi"),
                        house_lord=house.get("lord"),
                        planets_json=json.dumps(
                            house.get("planets", []),
                            ensure_ascii=False,
                        ),
                    )
                )

    return chart_id


def get_birth_chart(chart_id):
    """Retrieve a birth chart and all related records."""

    with Session(engine) as session:
        birth_chart = session.get(BirthChart, chart_id)

        if birth_chart is None:
            return None

        planets = session.scalars(
            select(PlanetaryPosition).where(
                PlanetaryPosition.chart_id == chart_id
            )
        ).all()

        houses = session.scalars(
            select(HouseDetail).where(
                HouseDetail.chart_id == chart_id
            )
        ).all()

        return {
            "chart_id": birth_chart.chart_id,
            "birth_details": {
                "birth_datetime_local":
                    birth_chart.birth_datetime_local,
                "birth_datetime_utc":
                    birth_chart.birth_datetime_utc,
                "birth_place": birth_chart.birth_place,
                "latitude": birth_chart.latitude,
                "longitude": birth_chart.longitude,
            },
            "ayanamsha_mode": birth_chart.ayanamsha_mode,
            "calculation_status": birth_chart.calculation_status,
            "planets": [
                {
                    "planet": p.planet,
                    "tropical_longitude": p.tropical_longitude,
                    "sidereal_longitude": p.sidereal_longitude,
                    "rashi": p.rashi,
                    "degree_in_rashi": p.degree_in_rashi,
                    "nakshatra": p.nakshatra,
                    "nakshatra_number": p.nakshatra_number,
                    "pada": p.pada,
                    "house": p.house,
                    "house_lord": p.house_lord,
                    "dignity": p.dignity,
                    "optional_fields": json.loads(
                        p.optional_fields_json or "{}"
                    ),
                }
                for p in planets
            ],
            "houses": [
                {
                    "house_number": h.house_number,
                    "rashi": h.rashi,
                    "lord": h.house_lord,
                    "planets": json.loads(h.planets_json or "[]"),
                }
                for h in houses
            ],
            "calculation_settings": json.loads(
                birth_chart.calculation_metadata_json or "{}"
            ),
            "astronomy": json.loads(
                birth_chart.astronomy_metadata_json or "{}"
            ),
            "vimshottari_dasha": json.loads(
                birth_chart.dasha_json or "{}"
            ),
        }
