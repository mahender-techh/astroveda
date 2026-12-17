
from datetime import datetime
from zoneinfo import ZoneInfo

import pytest

from app.calculations.birth_chart_service import generate_birth_chart


def test_personal_birth_dasha_regression():

    birth_datetime = datetime(
        1978, 9, 14, 7, 15,
        tzinfo=ZoneInfo("Asia/Kolkata")
    )

    chart = generate_birth_chart(
        birth_datetime=birth_datetime,
        latitude=17.5511,
        longitude=80.6178,
        birth_place="Kothagudem, Telangana",
        ayanamsha_mode="mean"
    )

    dasha = chart["vimshottari_dasha"]

    # Birth details
    assert dasha["birth_datetime"] == birth_datetime

    # Moon position
    assert dasha["moon_sidereal_longitude"] == pytest.approx(
        290.26783172520425,
        abs=0.000001
    )

    # Birth Nakshatra and Mahadasha
    assert dasha["birth_nakshatra_number"] == 22
    assert dasha["birth_nakshatra_lord"] == "Moon"
    assert dasha["birth_mahadasha"] == "Moon"

    # Birth Mahadasha balance
    assert dasha["birth_mahadasha_balance_years"] == pytest.approx(
        2.2991262060968154,
        abs=0.000001
    )

    # First Mahadasha
    first = dasha["mahadashas"][0]

    assert first["lord"] == "Moon"
    assert first["start_date"] == birth_datetime
    assert first["end_date"].year == 1981
    assert first["end_date"].month == 1
    assert first["end_date"].day == 1

    # Complete Mahadasha sequence
    expected_sequence = [
        "Moon", "Mars", "Rahu", "Jupiter",
        "Saturn", "Mercury", "Ketu", "Venus", "Sun"
    ]

    actual_sequence = [
        period["lord"]
        for period in dasha["mahadashas"]
    ]

    assert actual_sequence == expected_sequence

    print("\nPERSONAL DASHA REGRESSION TEST PASSED")
