
import pytest

from app.calculations.vedic.dignity_engine import (
    calculate_dignity,
    calculate_all_dignities
)


# ============================================================
# 1. PLANETARY DIGNITY TEST CASES
# ============================================================

DIGNITY_TEST_CASES = [

    ("Sun", "Mesha", 10, "Exalted"),

    ("Moon", "Vrishchika", 15, "Debilitated"),

    ("Mars", "Makara", 28, "Exalted"),

    ("Mercury", "Kanya", 10, "Exalted"),

    ("Mercury", "Kanya", 18, "Moolatrikona"),

    ("Mercury", "Kanya", 25, "Own Sign"),

    ("Jupiter", "Karka", 5, "Exalted"),

    ("Venus", "Meena", 27, "Exalted"),

    ("Saturn", "Tula", 20, "Exalted")
]


@pytest.mark.parametrize(
    "planet,rashi,degree,expected",
    DIGNITY_TEST_CASES
)
def test_planetary_dignity(
    planet,
    rashi,
    degree,
    expected
):

    result = calculate_dignity(
        planet,
        rashi,
        degree
    )

    assert result["dignity"] == expected


# ============================================================
# 2. MERCURY DEGREE-BASED DIGNITY
# ============================================================

@pytest.mark.parametrize(
    "degree,expected",
    [
        (10, "Exalted"),
        (18, "Moolatrikona"),
        (25, "Own Sign")
    ]
)
def test_mercury_degree_based_dignity(
    degree,
    expected
):

    result = calculate_dignity(
        "Mercury",
        "Kanya",
        degree
    )

    assert result["dignity"] == expected


# ============================================================
# 3. BATCH DIGNITY CALCULATION
# ============================================================

def test_calculate_all_dignities():

    records = [

        {
            "planet": "Sun",
            "rashi": "Mesha",
            "degree_in_rashi": 10
        },

        {
            "planet": "Mercury",
            "rashi": "Kanya",
            "degree_in_rashi": 18
        }
    ]

    batch_results = calculate_all_dignities(
        records
    )

    assert len(batch_results) == 2

    assert batch_results[0]["dignity"] == "Exalted"

    assert batch_results[1]["dignity"] == "Moolatrikona"


# ============================================================
# 4. UNSUPPORTED PLANET VALIDATION
# ============================================================

@pytest.mark.parametrize(
    "planet",
    ["Rahu", "Ketu", "Pluto"]
)
def test_unsupported_planet_rejected(planet):

    with pytest.raises(ValueError):

        calculate_dignity(
            planet,
            "Kanya",
            10
        )


# ============================================================
# 5. INVALID DEGREE VALIDATION
# ============================================================

@pytest.mark.parametrize(
    "degree",
    [-1, 30.1]
)
def test_invalid_degree_rejected(degree):

    with pytest.raises(ValueError):

        calculate_dignity(
            "Sun",
            "Mesha",
            degree
        )


# ============================================================
# END OF PLANETARY DIGNITY TESTS
# ============================================================
