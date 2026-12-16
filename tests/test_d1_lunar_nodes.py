
from app.calculations.vedic.d1_chart_engine import (
    calculate_d1_chart
)

from app.calculations.astronomy.lunar_nodes import (
    calculate_mean_lunar_node_positions
)

from datetime import datetime, timezone


def test_d1_chart_with_rahu_ketu():

    birth_datetime = datetime(
        1978, 9, 14,
        2, 0,
        tzinfo=timezone.utc
    )

    # Seven classical planet test records.
    # These are illustrative test inputs, not ephemeris results.

    tropical_planets = [
        {"planet": "Sun", "tropical_longitude": 170.0},
        {"planet": "Moon", "tropical_longitude": 313.0},
        {"planet": "Mercury", "tropical_longitude": 156.0},
        {"planet": "Venus", "tropical_longitude": 215.0},
        {"planet": "Mars", "tropical_longitude": 206.0},
        {"planet": "Jupiter", "tropical_longitude": 121.0},
        {"planet": "Saturn", "tropical_longitude": 156.0}
    ]

    # Calculate mean lunar nodes

    nodes = calculate_mean_lunar_node_positions(
        birth_datetime
    )

    tropical_planets.extend(nodes)

    # Build D1 chart

    chart = calculate_d1_chart(
        tropical_planets=tropical_planets,
        tropical_ascendant=192.7,
        ayanamsha_degrees=23.55,
        ayanamsha_mode="Mean Lahiri"
    )

    # Validate total records

    assert chart["total_planets"] == 9

    planet_names = [
        planet["planet"]
        for planet in chart["planets"]
    ]

    assert "Rahu" in planet_names
    assert "Ketu" in planet_names

    # Validate node dignity

    for planet in chart["planets"]:

        if planet["planet"] in ("Rahu", "Ketu"):
            assert planet["dignity"] == "Not Configured"

    # Validate node chart details

    for node_name in ("Rahu", "Ketu"):

        node = next(
            p for p in chart["planets"]
            if p["planet"] == node_name
        )

        assert node["rashi"] in (
            "Mesha", "Vrishabha", "Mithuna",
            "Karka", "Simha", "Kanya",
            "Tula", "Vrischika", "Dhanu",
            "Makara", "Kumbha", "Meena"
        )

        assert 1 <= node["pada"] <= 4

        assert 1 <= node["house"] <= 12

    # Validate all houses

    assert len(chart["houses"]) == 12

    # Validate Rahu and Ketu are assigned to houses

    all_house_planets = [
        planet
        for house in chart["houses"]
        for planet in house["planets"]
    ]

    assert "Rahu" in all_house_planets
    assert "Ketu" in all_house_planets
