
import pytest

from app.calculations.vedic.d1_chart_engine import (
    calculate_d1_chart,
    calculate_planet_record,
    calculate_rashi,
    calculate_nakshatra,
)


# ============================================================
# TEST FIXTURES
# ============================================================

@pytest.fixture
def tropical_planets():

    return [
        {"planet": "Sun", "tropical_longitude": 170.913379},
        {"planet": "Moon", "tropical_longitude": 313.980616},
        {"planet": "Mercury", "tropical_longitude": 156.896983},
        {"planet": "Venus", "tropical_longitude": 215.925484},
        {"planet": "Mars", "tropical_longitude": 206.133055},
        {"planet": "Jupiter", "tropical_longitude": 121.623323},
        {"planet": "Saturn", "tropical_longitude": 156.175971}
    ]


@pytest.fixture
def sample_chart(tropical_planets):

    return calculate_d1_chart(
        tropical_planets=tropical_planets,
        tropical_ascendant=192.741380,
        ayanamsha_degrees=23.5595671,
        ayanamsha_mode="Mean Lahiri",
        birth_details={
            "birth_date": "1978-09-14",
            "birth_time": "07:30",
            "birth_place": "Kothagudem"
        }
    )


# ============================================================
# 1. BASIC D1 CHART TESTS
# ============================================================

def test_d1_chart_generation(sample_chart):

    assert sample_chart["application"] == "Astroveda"

    assert sample_chart["chart_type"] == "D1 Rashi Chart"

    assert sample_chart["house_system"] == "Whole Sign"


def test_total_classical_planets(sample_chart):

    assert sample_chart["total_planets"] == 7

    assert len(sample_chart["planets"]) == 7


def test_total_houses(sample_chart):

    assert sample_chart["total_houses"] == 12

    assert len(sample_chart["houses"]) == 12


def test_ayanamsha_mode(sample_chart):

    assert sample_chart["ayanamsha_mode"] == "Mean Lahiri"


def test_ascendant_rashi(sample_chart):

    assert sample_chart["ascendant"]["rashi"] == "Kanya"


def test_first_house_is_kanya(sample_chart):

    assert sample_chart["houses"][0]["rashi"] == "Kanya"


# ============================================================
# 2. PLANETARY RECORD TESTS
# ============================================================

def test_all_planets_have_valid_house(sample_chart):

    for planet in sample_chart["planets"]:

        assert 1 <= planet["house"] <= 12


def test_all_planets_have_valid_rashi(sample_chart):

    valid_rashis = [
        "Mesha", "Vrishabha", "Mithuna",
        "Karka", "Simha", "Kanya",
        "Tula", "Vrischika", "Dhanu",
        "Makara", "Kumbha", "Meena"
    ]

    for planet in sample_chart["planets"]:

        assert planet["rashi"] in valid_rashis


def test_all_planets_have_valid_pada(sample_chart):

    for planet in sample_chart["planets"]:

        assert 1 <= planet["pada"] <= 4


def test_planetary_longitudes_are_valid(sample_chart):

    for planet in sample_chart["planets"]:

        assert 0 <= planet["tropical_longitude"] < 360

        assert 0 <= planet["sidereal_longitude"] < 360


def test_all_planets_have_nakshatra(sample_chart):

    for planet in sample_chart["planets"]:

        assert planet["nakshatra"] is not None

        assert 1 <= planet["nakshatra_number"] <= 27


# ============================================================
# 3. RASHI CALCULATION TESTS
# ============================================================

@pytest.mark.parametrize(
    "longitude, expected_rashi",
    [
        (0, "Mesha"),
        (30, "Vrishabha"),
        (60, "Mithuna"),
        (90, "Karka"),
        (120, "Simha"),
        (150, "Kanya"),
        (180, "Tula"),
        (210, "Vrischika"),
        (240, "Dhanu"),
        (270, "Makara"),
        (300, "Kumbha"),
        (330, "Meena"),
    ]
)
def test_rashi_boundaries(longitude, expected_rashi):

    result = calculate_rashi(longitude)

    assert result["rashi"] == expected_rashi


# ============================================================
# 4. NAKSHATRA CALCULATION TESTS
# ============================================================

def test_first_nakshatra():

    result = calculate_nakshatra(0)

    assert result["nakshatra"] == "Ashwini"

    assert result["pada"] == 1


def test_nakshatra_count():

    result = calculate_nakshatra(359.99)

    assert result["nakshatra_number"] == 27

    assert 1 <= result["pada"] <= 4


# ============================================================
# 5. INPUT VALIDATION TESTS
# ============================================================

def test_empty_planet_list_rejected():

    with pytest.raises(ValueError):

        calculate_d1_chart(
            tropical_planets=[],
            tropical_ascendant=192.7,
            ayanamsha_degrees=23.5
        )


def test_invalid_ayanamsha_rejected(tropical_planets):

    with pytest.raises(ValueError):

        calculate_d1_chart(
            tropical_planets=tropical_planets,
            tropical_ascendant=192.7,
            ayanamsha_degrees=400
        )


def test_duplicate_planet_rejected(tropical_planets):

    duplicate_planets = tropical_planets + [
        tropical_planets[0]
    ]

    with pytest.raises(ValueError):

        calculate_d1_chart(
            tropical_planets=duplicate_planets,
            tropical_ascendant=192.7,
            ayanamsha_degrees=23.5
        )


def test_unsupported_planet_rejected():

    with pytest.raises(ValueError):

        calculate_planet_record(
            planet="Pluto",
            tropical_longitude=100.0,
            ayanamsha_degrees=23.5,
            ascendant_rashi_index=5
        )


# ============================================================
# END OF D1 CHART TESTS
# ============================================================
