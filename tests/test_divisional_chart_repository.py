
import uuid

import pytest
from sqlalchemy import delete, select
from sqlalchemy.orm import Session

from app.database.connection import engine
from app.database.models import (
    BirthChart,
    PlanetaryPosition,
    DivisionalChart,
    DivisionalPlanetaryPosition,
    DivisionalHouse,
)
from app.database.divisional_chart_repository import (
    save_divisional_charts,
    get_divisional_charts,
)


DIVISIONAL_FACTORS = [
    1, 2, 3, 4, 7, 9, 10, 12,
    16, 20, 24, 27, 30, 40, 45, 60,
]


def create_test_divisional_charts():
    """Create synthetic data for all 16 divisional charts."""

    charts = {}

    for factor in DIVISIONAL_FACTORS:
        chart_key = f"D{factor}"

        charts[chart_key] = {
            "divisional_factor": factor,
            "chart_type": chart_key,
            "house_system": "whole_sign",
            "ayanamsha_mode": "mean",
            "ayanamsha_degrees": 23.5,
            "ascendant": {
                "rashi": "Kanya",
                "rashi_index": 5,
                "degree_in_rashi": 15.5,
            },
            "planets": [
                {
                    "planet": "Sun",
                    "natal_sidereal_longitude": 150.5,
                    "rashi": "Simha",
                    "rashi_index": 4,
                    "degree_in_rashi": 0.5,
                    "divisional_longitude": 120.5,
                    "house": 12,
                    "house_lord": "Sun",
                    "division_number": 1,
                    "division_size": 30.0,
                }
            ],
            "houses": [
                {
                    "house_number": 1,
                    "rashi": "Kanya",
                    "rashi_index": 5,
                    "lord": "Mercury",
                    "planets": [],
                }
            ],
        }

    return charts


@pytest.fixture
def test_chart_id():
    """Create and safely remove a dedicated test birth chart."""

    chart_id = str(uuid.uuid4())

    with Session(engine) as session:
        with session.begin():
            birth_chart = BirthChart(
                chart_id=chart_id,
                birth_datetime_local="2000-01-01T12:00:00",
                birth_datetime_utc="2000-01-01T06:30:00",
                birth_place="Astroveda Repository Test",
                latitude=17.5,
                longitude=78.5,
                ayanamsha_mode="mean",
                calculation_status="TEST",
            )

            session.add(birth_chart)

            # Add a D1 planetary record to verify parent data survives.
            session.add(
                PlanetaryPosition(
                    chart_id=chart_id,
                    planet="Sun",
                    sidereal_longitude=150.5,
                    rashi="Simha",
                    degree_in_rashi=0.5,
                )
            )

    yield chart_id

    # Remove only records belonging to this test chart.
    with Session(engine) as session:
        with session.begin():

            divisional_ids = session.scalars(
                select(DivisionalChart.id).where(
                    DivisionalChart.chart_id == chart_id
                )
            ).all()

            if divisional_ids:
                session.execute(
                    delete(DivisionalPlanetaryPosition).where(
                        DivisionalPlanetaryPosition.divisional_chart_id.in_(
                            divisional_ids
                        )
                    )
                )

                session.execute(
                    delete(DivisionalHouse).where(
                        DivisionalHouse.divisional_chart_id.in_(
                            divisional_ids
                        )
                    )
                )

                session.execute(
                    delete(DivisionalChart).where(
                        DivisionalChart.chart_id == chart_id
                    )
                )

            session.execute(
                delete(PlanetaryPosition).where(
                    PlanetaryPosition.chart_id == chart_id
                )
            )

            session.execute(
                delete(BirthChart).where(
                    BirthChart.chart_id == chart_id
                )
            )


def test_save_and_retrieve_all_16_divisional_charts(test_chart_id):

    charts = create_test_divisional_charts()

    saved_count = save_divisional_charts(test_chart_id, charts)

    assert saved_count == 16

    retrieved = get_divisional_charts(test_chart_id)

    assert len(retrieved) == 16

    retrieved_factors = {
        chart["divisional_factor"] for chart in retrieved
    }

    assert retrieved_factors == set(DIVISIONAL_FACTORS)


def test_retrieved_divisional_chart_contains_planets_houses_and_ascendant(
    test_chart_id,
):

    charts = create_test_divisional_charts()

    save_divisional_charts(test_chart_id, charts)

    retrieved = get_divisional_charts(test_chart_id)

    d9 = next(
        chart for chart in retrieved
        if chart["divisional_factor"] == 9
    )

    assert d9["chart_type"] == "D9"
    assert d9["ascendant"]["rashi"] == "Kanya"

    assert len(d9["planets"]) == 1
    assert d9["planets"][0]["planet"] == "Sun"

    assert len(d9["houses"]) == 1
    assert d9["houses"][0]["house_number"] == 1


def test_repeated_save_replaces_existing_divisional_records(
    test_chart_id,
):

    charts = create_test_divisional_charts()

    save_divisional_charts(test_chart_id, charts)

    # Change the Sun's rashi in every divisional chart.
    for chart in charts.values():
        chart["planets"][0]["rashi"] = "Mesha"

    saved_again = save_divisional_charts(test_chart_id, charts)

    assert saved_again == 16

    retrieved = get_divisional_charts(test_chart_id)

    assert len(retrieved) == 16

    for chart in retrieved:
        assert len(chart["planets"]) == 1
        assert chart["planets"][0]["rashi"] == "Mesha"


def test_parent_birth_chart_and_d1_planets_are_preserved(
    test_chart_id,
):

    charts = create_test_divisional_charts()

    save_divisional_charts(test_chart_id, charts)

    with Session(engine) as session:

        birth_chart = session.get(BirthChart, test_chart_id)

        assert birth_chart is not None
        assert birth_chart.birth_place == "Astroveda Repository Test"

        d1_planets = session.scalars(
            select(PlanetaryPosition).where(
                PlanetaryPosition.chart_id == test_chart_id
            )
        ).all()

        assert len(d1_planets) == 1
        assert d1_planets[0].planet == "Sun"


def test_save_rejects_nonexistent_birth_chart():

    missing_chart_id = str(uuid.uuid4())

    charts = create_test_divisional_charts()

    with pytest.raises(ValueError, match="Birth chart not found"):
        save_divisional_charts(missing_chart_id, charts)


def test_save_rejects_incomplete_divisional_chart_collection(
    test_chart_id,
):

    charts = create_test_divisional_charts()

    charts.pop("D60")

    with pytest.raises(ValueError, match="Expected 16 divisional charts"):
        save_divisional_charts(test_chart_id, charts)
