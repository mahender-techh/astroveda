
from datetime import datetime, timezone

import pytest

from app.calculations.vedic.vimshottari_dasha_engine import (
    DASHA_SEQUENCE,
    DASHA_YEARS,
    TOTAL_DASHA_YEARS,
    calculate_birth_dasha,
    calculate_antardashas,
    calculate_vimshottari_dasha,
    get_dasha_lord,
)


# ============================================================
# 1. NAKSHATRA LORD MAPPING
# ============================================================

@pytest.mark.parametrize(
    "nakshatra_number, expected_lord",
    [
        (1, "Ketu"),
        (2, "Venus"),
        (3, "Sun"),
        (4, "Moon"),
        (5, "Mars"),
        (6, "Rahu"),
        (7, "Jupiter"),
        (8, "Saturn"),
        (9, "Mercury"),
        (10, "Ketu"),
        (18, "Mercury"),
        (27, "Mercury"),
    ]
)
def test_nakshatra_lord_mapping(
    nakshatra_number,
    expected_lord
):
    assert get_dasha_lord(nakshatra_number) == expected_lord


@pytest.mark.parametrize(
    "invalid_number",
    [0, 28, -1, 1.5, "1"]
)
def test_invalid_nakshatra_number(invalid_number):

    with pytest.raises((ValueError, TypeError)):
        get_dasha_lord(invalid_number)


# ============================================================
# 2. VIMSHOTTARI DASHA CONSTANTS
# ============================================================

def test_total_vimshottari_cycle_is_120_years():

    assert sum(DASHA_YEARS.values()) == 120
    assert TOTAL_DASHA_YEARS == 120


def test_dasha_sequence_contains_nine_lords():

    assert len(DASHA_SEQUENCE) == 9
    assert len(set(DASHA_SEQUENCE)) == 9


# ============================================================
# 3. BIRTH DASHA CALCULATIONS
# ============================================================

def test_birth_dasha_at_nakshatra_start():

    result = calculate_birth_dasha(
        moon_longitude=0.0
    )

    assert result["nakshatra_number"] == 1
    assert result["nakshatra_lord"] == "Ketu"
    assert result["balance_years"] == pytest.approx(7.0)


def test_birth_dasha_at_nakshatra_end():

    result = calculate_birth_dasha(
        moon_longitude=(360.0 / 27.0) - 0.000001
    )

    assert result["nakshatra_number"] == 1
    assert result["nakshatra_lord"] == "Ketu"
    assert result["balance_years"] < 0.00001


def test_birth_dasha_at_half_nakshatra():

    result = calculate_birth_dasha(
        moon_longitude=(360.0 / 27.0) / 2
    )

    assert result["nakshatra_number"] == 1
    assert result["nakshatra_lord"] == "Ketu"
    assert result["balance_years"] == pytest.approx(3.5)


def test_birth_dasha_for_venus_nakshatra():

    result = calculate_birth_dasha(
        moon_longitude=360.0 / 27.0
    )

    assert result["nakshatra_number"] == 2
    assert result["nakshatra_lord"] == "Venus"
    assert result["balance_years"] == pytest.approx(20.0)


def test_birth_dasha_rejects_invalid_year_length():

    with pytest.raises(ValueError):
        calculate_birth_dasha(
            moon_longitude=100.0,
            year_days=0
        )


# ============================================================
# 4. ANTARDASHA CALCULATIONS
# ============================================================

def test_antardasha_contains_nine_periods():

    start = datetime(2000, 1, 1)

    result = calculate_antardashas(
        mahadasha_lord="Ketu",
        mahadasha_start=start
    )

    assert len(result) == 9


def test_antardasha_sequence_starts_with_mahadasha_lord():

    result = calculate_antardashas(
        mahadasha_lord="Venus",
        mahadasha_start=datetime(2000, 1, 1)
    )

    assert result[0]["lord"] == "Venus"
    assert result[1]["lord"] == "Sun"


def test_antardasha_durations_sum_to_mahadasha():

    result = calculate_antardashas(
        mahadasha_lord="Venus",
        mahadasha_start=datetime(2000, 1, 1)
    )

    total = sum(
        item["duration_years"]
        for item in result
    )

    assert total == pytest.approx(20.0)


def test_antardasha_dates_are_continuous():

    result = calculate_antardashas(
        mahadasha_lord="Jupiter",
        mahadasha_start=datetime(2000, 1, 1)
    )

    for index in range(len(result) - 1):

        assert (
            result[index]["end_date"]
            == result[index + 1]["start_date"]
        )


def test_invalid_mahadasha_lord():

    with pytest.raises(ValueError):
        calculate_antardashas(
            mahadasha_lord="Invalid",
            mahadasha_start=datetime(2000, 1, 1)
        )


# ============================================================
# 5. SAMPLE D1 CHART
# ============================================================

@pytest.fixture
def sample_d1_chart():

    return {
        "application": "Astroveda",
        "chart_type": "D1 Rashi Chart",
        "planets": [
            {
                "planet": "Sun",
                "sidereal_longitude": 147.0
            },
            {
                "planet": "Moon",
                "sidereal_longitude": 100.0
            },
            {
                "planet": "Mars",
                "sidereal_longitude": 180.0
            }
        ],
        "birth_details": {}
    }


# ============================================================
# 6. COMPLETE VIMSHOTTARI DASHA ENGINE
# ============================================================

def test_complete_dasha_engine_returns_result(
    sample_d1_chart
):

    birth_datetime = datetime(1978, 9, 14, 7, 15)

    result = calculate_vimshottari_dasha(
        sample_d1_chart,
        birth_datetime
    )

    assert result["calculation"] == "Vimshottari Dasha"
    assert result["birth_datetime"] == birth_datetime
    assert result["moon_sidereal_longitude"] == 100.0


def test_complete_dasha_engine_finds_correct_birth_lord(
    sample_d1_chart
):

    result = calculate_vimshottari_dasha(
        sample_d1_chart,
        datetime(1978, 9, 14, 7, 15)
    )

    # 100 degrees falls in the 8th Nakshatra.
    assert result["birth_nakshatra_number"] == 8
    assert result["birth_nakshatra_lord"] == "Saturn"


def test_complete_dasha_engine_returns_mahadashas(
    sample_d1_chart
):

    result = calculate_vimshottari_dasha(
        sample_d1_chart,
        datetime(1978, 9, 14, 7, 15)
    )

    assert len(result["mahadashas"]) == 9

    assert (
        result["mahadashas"][0]["lord"]
        == result["birth_mahadasha"]
    )


def test_birth_balance_is_less_than_full_dasha(
    sample_d1_chart
):

    result = calculate_vimshottari_dasha(
        sample_d1_chart,
        datetime(1978, 9, 14, 7, 15)
    )

    balance = result["birth_mahadasha_balance_years"]

    assert balance > 0

    assert balance <= DASHA_YEARS[
        result["birth_mahadasha"]
    ]


def test_mahadasha_dates_are_continuous(
    sample_d1_chart
):

    result = calculate_vimshottari_dasha(
        sample_d1_chart,
        datetime(1978, 9, 14, 7, 15)
    )

    periods = result["mahadashas"]

    for index in range(len(periods) - 1):

        assert (
            periods[index]["end_date"]
            == periods[index + 1]["start_date"]
        )


def test_first_mahadasha_starts_at_birth(
    sample_d1_chart
):

    birth_datetime = datetime(1978, 9, 14, 7, 15)

    result = calculate_vimshottari_dasha(
        sample_d1_chart,
        birth_datetime
    )

    assert (
        result["mahadashas"][0]["start_date"]
        == birth_datetime
    )


def test_first_antardasha_period_is_clipped_to_birth(
    sample_d1_chart
):

    birth_datetime = datetime(1978, 9, 14, 7, 15)

    result = calculate_vimshottari_dasha(
        sample_d1_chart,
        birth_datetime
    )

    first_antardasha = result[
        "mahadashas"
    ][0]["antardashas"][0]

    assert first_antardasha["start_date"] == birth_datetime


def test_all_mahadashas_have_antardashas(
    sample_d1_chart
):

    result = calculate_vimshottari_dasha(
        sample_d1_chart,
        datetime(1978, 9, 14, 7, 15)
    )

    periods = result["mahadashas"]

    # Birth Mahadasha may contain fewer than nine
    # remaining Antardashas.
    assert 1 <= len(periods[0]["antardashas"]) <= 9

    # Subsequent complete Mahadashas contain nine each.
    for mahadasha in periods[1:]:

        assert len(mahadasha["antardashas"]) == 9


# ============================================================
# 7. INPUT VALIDATION
# ============================================================

def test_missing_moon_record():

    chart = {
        "planets": [
            {
                "planet": "Sun",
                "sidereal_longitude": 147.0
            }
        ]
    }

    with pytest.raises(ValueError):

        calculate_vimshottari_dasha(
            chart,
            datetime(2000, 1, 1)
        )


def test_invalid_chart_input():

    with pytest.raises(TypeError):

        calculate_vimshottari_dasha(
            None,
            datetime(2000, 1, 1)
        )


def test_invalid_birth_datetime():

    chart = {
        "planets": [
            {
                "planet": "Moon",
                "sidereal_longitude": 100.0
            }
        ]
    }

    with pytest.raises(TypeError):

        calculate_vimshottari_dasha(
            chart,
            12345
        )


def test_invalid_year_length():

    chart = {
        "planets": [
            {
                "planet": "Moon",
                "sidereal_longitude": 100.0
            }
        ]
    }

    with pytest.raises(ValueError):

        calculate_vimshottari_dasha(
            chart,
            datetime(2000, 1, 1),
            year_days=0
        )


def test_timezone_aware_birth_datetime():

    birth_datetime = datetime(
        2000,
        1,
        1,
        tzinfo=timezone.utc
    )

    chart = {
        "planets": [
            {
                "planet": "Moon",
                "sidereal_longitude": 100.0
            }
        ]
    }

    result = calculate_vimshottari_dasha(
        chart,
        birth_datetime
    )

    assert result["birth_datetime"] == birth_datetime
