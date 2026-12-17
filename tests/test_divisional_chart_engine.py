
# ============================================================
# ASTROVEDA - DIVISIONAL CHART ENGINE TESTS
# Shodasha Vargas
# Version: 1.0
#
# Tests:
# - All 16 divisional charts
# - D2, D3, D4, D7, D9 and D10
# - Sign allocation
# - Degree boundaries
# - Divisional Lagna
# - Planetary placements
# - Whole Sign houses
# - Invalid input handling
# ============================================================

import pytest

from app.calculations.vedic.divisional_chart_engine import (
    SUPPORTED_VARGAS,
    VARGA_NAMES,
    VARGA_CALCULATORS,
    calculate_divisional_chart,
    calculate_all_divisional_charts,
    calculate_divisional_lagna,
    calculate_divisional_planet,
    calculate_divisional_houses,
    calculate_d2,
    calculate_d3,
    calculate_d4,
    calculate_d7,
    calculate_d9,
    calculate_d10,
    calculate_d30,
    calculate_d40,
    calculate_d45,
    calculate_d60,
)


# ============================================================
# 1. SAMPLE D1 CHART
# ============================================================

@pytest.fixture
def sample_d1_chart():

    return {
        "application": "Astroveda",
        "chart_type": "D1 Rashi Chart",
        "ayanamsha_mode": "Mean Lahiri",
        "ayanamsha_degrees": 24.0,

        "birth_details": {
            "name": "Test Chart",
        },

        "ascendant": {
            "sidereal_ascendant": 45.0,
            "rashi": "Vrishabha",
        },

        "planets": [
            {
                "planet": "Sun",
                "sidereal_longitude": 120.0,
            },
            {
                "planet": "Moon",
                "sidereal_longitude": 210.0,
            },
            {
                "planet": "Mars",
                "sidereal_longitude": 45.0,
            },
            {
                "planet": "Mercury",
                "sidereal_longitude": 85.0,
            },
            {
                "planet": "Jupiter",
                "sidereal_longitude": 160.0,
            },
            {
                "planet": "Venus",
                "sidereal_longitude": 250.0,
            },
            {
                "planet": "Saturn",
                "sidereal_longitude": 300.0,
            },
            {
                "planet": "Rahu",
                "sidereal_longitude": 30.0,
            },
            {
                "planet": "Ketu",
                "sidereal_longitude": 210.0,
            },
        ],
    }


# ============================================================
# 2. SUPPORTED VARGA TESTS
# ============================================================

def test_all_sixteen_vargas_are_supported():

    assert len(SUPPORTED_VARGAS) == 16

    assert SUPPORTED_VARGAS == (
        1, 2, 3, 4, 7, 9, 10, 12,
        16, 20, 24, 27, 30, 40, 45, 60
    )


def test_every_varga_has_a_name():

    for factor in SUPPORTED_VARGAS:

        assert factor in VARGA_NAMES
        assert VARGA_NAMES[factor]


def test_every_varga_has_a_calculator():

    for factor in SUPPORTED_VARGAS:

        assert factor in VARGA_CALCULATORS
        assert callable(VARGA_CALCULATORS[factor])


# ============================================================
# 3. VARGA SIGN ALLOCATION TESTS
# ============================================================

@pytest.mark.parametrize(
    "factor, longitude, expected_sign",
    [
        (1, 0.0, 0),
        (2, 10.0, 4),
        (3, 15.0, 4),
        (4, 8.0, 3),
        (7, 5.0, 1),
        (9, 4.0, 1),
        (10, 4.0, 1),
        (12, 5.0, 2),
        (16, 2.0, 1),
        (20, 2.0, 1),
        (24, 2.0, 5),
        (27, 2.0, 1),
        (30, 2.0, 0),
        (40, 2.0, 2),
        (45, 2.0, 3),
        (60, 2.0, 4),
    ],
)
def test_varga_calculators_return_expected_signs(
    factor,
    longitude,
    expected_sign,
):

    result = VARGA_CALCULATORS[factor](longitude)

    assert result["rashi_index"] == expected_sign

    assert 0 <= result["rashi_index"] < 12

    assert 0 <= result["degree_in_rashi"] < 30


# ============================================================
# 4. D2 HORA TESTS
# ============================================================

@pytest.mark.parametrize(
    "longitude, expected_sign",
    [
        (0.0, 4),
        (10.0, 4),
        (14.99, 4),
        (15.0, 3),
        (29.9, 3),
        (30.0, 3),
        (40.0, 3),
        (45.0, 4),
        (59.9, 4),
    ],
)
def test_d2_hora_sign_allocation(
    longitude,
    expected_sign,
):

    result = calculate_d2(longitude)

    assert result["rashi_index"] == expected_sign


def test_d2_degree_mapping():

    result = calculate_d2(7.5)

    assert result["degree_in_rashi"] == pytest.approx(15.0)


# ============================================================
# 5. D3 DREKKANA TESTS
# ============================================================

@pytest.mark.parametrize(
    "longitude, expected_sign",
    [
        (0.0, 0),
        (9.9, 0),
        (10.0, 4),
        (19.9, 4),
        (20.0, 8),
        (29.9, 8),
    ],
)
def test_d3_drekkana_sign_allocation(
    longitude,
    expected_sign,
):

    result = calculate_d3(longitude)

    assert result["rashi_index"] == expected_sign


# ============================================================
# 6. D4 CHATURTHAMSA TESTS
# ============================================================

@pytest.mark.parametrize(
    "longitude, expected_sign",
    [
        (0.0, 0),
        (7.49, 0),
        (7.5, 3),
        (14.99, 3),
        (15.0, 6),
        (22.49, 6),
        (22.5, 9),
        (29.9, 9),
    ],
)
def test_d4_chaturthamsa_sign_allocation(
    longitude,
    expected_sign,
):

    result = calculate_d4(longitude)

    assert result["rashi_index"] == expected_sign


# ============================================================
# 7. D7 SAPTAMSA TESTS
# ============================================================

def test_d7_odd_sign_starts_from_same_sign():

    result = calculate_d7(5.0)

    assert result["rashi_index"] == 1


def test_d7_even_sign_starts_from_seventh_sign():

    result = calculate_d7(35.0)

    assert result["rashi_index"] == 8


# ============================================================
# 8. D9 NAVAMSA TESTS
# ============================================================

@pytest.mark.parametrize(
    "longitude, expected_sign",
    [
        (0.0, 0),
        (3.33, 0),
        (3.34, 1),
        (30.0, 9),
        (60.0, 6),
        (90.0, 3),
    ],
)
def test_d9_navamsa_sign_allocation(
    longitude,
    expected_sign,
):

    result = calculate_d9(longitude)

    assert result["rashi_index"] == expected_sign


# ============================================================
# 9. D10 DASAMSA TESTS
# ============================================================

def test_d10_odd_sign_starts_from_same_sign():

    result = calculate_d10(5.0)

    assert result["rashi_index"] == 1


def test_d10_even_sign_starts_from_ninth_sign():

    result = calculate_d10(30.0)

    assert result["rashi_index"] == 9


# ============================================================
# 10. SPECIAL VARGA TESTS
# ============================================================

def test_d30_odd_sign_first_division():

    result = calculate_d30(2.0)

    assert result["rashi_index"] == 0


def test_d30_odd_sign_second_division():

    result = calculate_d30(7.0)

    assert result["rashi_index"] == 10


def test_d30_even_sign_first_division():

    result = calculate_d30(32.0)

    assert result["rashi_index"] == 1


def test_d30_boundary_at_five_degrees():

    result = calculate_d30(5.0)

    assert result["rashi_index"] == 10

    assert result["degree_in_rashi"] == pytest.approx(0.0)


def test_d40_odd_sign_starts_from_aries():

    result = calculate_d40(0.0)

    assert result["rashi_index"] == 0


def test_d40_even_sign_starts_from_libra():

    result = calculate_d40(30.0)

    assert result["rashi_index"] == 6


def test_d60_odd_sign_starts_from_aries():

    result = calculate_d60(0.0)

    assert result["rashi_index"] == 0


def test_d60_even_sign_starts_from_original_sign():

    result = calculate_d60(30.0)

    assert result["rashi_index"] == 1
    assert result["division_number"] == 1


# ============================================================
# 11. DIVISIONAL LAGNA TESTS
# ============================================================

@pytest.mark.parametrize(
    "factor",
    SUPPORTED_VARGAS,
)
def test_divisional_lagna_returns_valid_sign(factor):

    result = calculate_divisional_lagna(
        natal_sidereal_ascendant=45.0,
        divisional_factor=factor,
    )

    assert 0 <= result["rashi_index"] < 12

    assert result["rashi"]

    assert 0 <= result["degree_in_rashi"] < 30


def test_divisional_lagna_preserves_natal_longitude():

    result = calculate_divisional_lagna(
        45.0,
        9,
    )

    assert result["natal_sidereal_ascendant"] == 45.0


# ============================================================
# 12. PLANETARY RECORD TESTS
# ============================================================

def test_divisional_planet_record():

    planet = {
        "planet": "Sun",
        "sidereal_longitude": 120.0,
    }

    result = calculate_divisional_planet(
        planet_record=planet,
        divisional_factor=9,
        ascendant_rashi_index=0,
    )

    assert result["planet"] == "Sun"

    # Leo is a fixed sign.
    # Its Navamsa starts from Aries.
    assert result["rashi"] == "Mesha"

    assert result["rashi_index"] == 0

    assert result["house"] == 1

    assert result["house_lord"] == "Mars"


def test_divisional_planet_preserves_natal_longitude():

    planet = {
        "planet": "Moon",
        "sidereal_longitude": 210.0,
    }

    result = calculate_divisional_planet(
        planet,
        9,
        0,
    )

    assert result["natal_sidereal_longitude"] == 210.0


# ============================================================
# 13. DIVISIONAL HOUSE TESTS
# ============================================================

def test_divisional_houses_returns_twelve_houses():

    houses = calculate_divisional_houses(
        ascendant_rashi_index=0,
        planetary_records=[],
    )

    assert len(houses) == 12


def test_divisional_houses_start_from_lagna():

    houses = calculate_divisional_houses(
        ascendant_rashi_index=4,
        planetary_records=[],
    )

    assert houses[0]["rashi"] == "Simha"

    assert houses[1]["rashi"] == "Kanya"


def test_divisional_house_contains_planet():

    planets = [
        {
            "planet": "Jupiter",
            "house": 5,
        }
    ]

    houses = calculate_divisional_houses(
        ascendant_rashi_index=0,
        planetary_records=planets,
    )

    assert houses[4]["planets"] == ["Jupiter"]


# ============================================================
# 14. ALL 16 CHART INTEGRATION TESTS
# ============================================================

@pytest.mark.parametrize(
    "factor",
    SUPPORTED_VARGAS,
)
def test_individual_divisional_chart(
    sample_d1_chart,
    factor,
):

    chart = calculate_divisional_chart(
        sample_d1_chart,
        factor,
    )

    assert chart["divisional_factor"] == factor

    assert chart["total_houses"] == 12

    assert chart["total_planets"] == 9

    assert len(chart["houses"]) == 12

    assert len(chart["planets"]) == 9

    assert chart["chart_type"] == (
        f"D{factor} {VARGA_NAMES[factor]}"
    )


def test_all_divisional_charts_generation(
    sample_d1_chart,
):

    charts = calculate_all_divisional_charts(
        sample_d1_chart
    )

    assert len(charts) == 16

    for factor in SUPPORTED_VARGAS:

        key = f"D{factor}"

        assert key in charts

        assert charts[key]["total_houses"] == 12

        assert charts[key]["total_planets"] == 9


def test_priority_charts_are_generated(
    sample_d1_chart,
):

    charts = calculate_all_divisional_charts(
        sample_d1_chart
    )

    priority_charts = [
        "D1",
        "D2",
        "D3",
        "D4",
        "D7",
        "D9",
        "D10",
    ]

    for chart_name in priority_charts:

        assert chart_name in charts


# ============================================================
# 15. INVALID INPUT TESTS
# ============================================================

@pytest.mark.parametrize(
    "factor",
    [0, 5, 6, 8, 11, 13, 100],
)
def test_unsupported_varga_raises_error(
    sample_d1_chart,
    factor,
):

    with pytest.raises(ValueError):

        calculate_divisional_chart(
            sample_d1_chart,
            factor,
        )


@pytest.mark.parametrize(
    "factor",
    [2.5, "9", None, True],
)
def test_invalid_varga_type_raises_error(
    sample_d1_chart,
    factor,
):

    with pytest.raises(TypeError):

        calculate_divisional_chart(
            sample_d1_chart,
            factor,
        )


def test_invalid_d1_chart_type():

    with pytest.raises(TypeError):

        calculate_divisional_chart(
            [],
            9,
        )


def test_missing_ascendant_raises_error():

    with pytest.raises(ValueError):

        calculate_divisional_chart(
            {
                "planets": [],
            },
            9,
        )


def test_missing_planets_raises_error():

    with pytest.raises(ValueError):

        calculate_divisional_chart(
            {
                "ascendant": {
                    "sidereal_ascendant": 45.0,
                },
            },
            9,
        )


def test_invalid_sidereal_ascendant_raises_error():

    with pytest.raises(ValueError):

        calculate_divisional_chart(
            {
                "ascendant": {
                    "sidereal_ascendant": 400.0,
                },
                "planets": [],
            },
            9,
        )


def test_duplicate_planets_raise_error():

    d1 = {
        "ascendant": {
            "sidereal_ascendant": 45.0,
        },
        "planets": [
            {
                "planet": "Sun",
                "sidereal_longitude": 120.0,
            },
            {
                "planet": "Sun",
                "sidereal_longitude": 150.0,
            },
        ],
    }

    with pytest.raises(ValueError):

        calculate_divisional_chart(
            d1,
            9,
        )


def test_invalid_planet_record_raises_error():

    d1 = {
        "ascendant": {
            "sidereal_ascendant": 45.0,
        },
        "planets": [
            {
                "planet": "Sun",
            },
        ],
    }

    with pytest.raises(KeyError):

        calculate_divisional_chart(
            d1,
            9,
        )


def test_invalid_longitude_raises_error():

    planet = {
        "planet": "Sun",
        "sidereal_longitude": 400.0,
    }

    with pytest.raises(ValueError):

        calculate_divisional_planet(
            planet,
            9,
            0,
        )


# ============================================================
# 16. LONGITUDE BOUNDARY TESTS
# ============================================================

@pytest.mark.parametrize(
    "longitude",
    [
        0.0,
        0.001,
        29.999,
        30.0,
        59.999,
        90.0,
        180.0,
        270.0,
        359.999,
        360.0,
    ],
)
def test_all_vargas_handle_sign_boundaries(longitude):

    for factor in SUPPORTED_VARGAS:

        result = VARGA_CALCULATORS[factor](
            longitude
        )

        assert 0 <= result["rashi_index"] < 12

        assert 0 <= result["degree_in_rashi"] < 30


@pytest.mark.parametrize(
    "longitude",
    [
        5.0,
        10.0,
        12.0,
        18.0,
        20.0,
        25.0,
        29.999,
    ],
)
def test_d30_handles_division_boundaries(longitude):

    result = calculate_d30(longitude)

    assert 0 <= result["rashi_index"] < 12

    assert 0 <= result["degree_in_rashi"] < 30


# ============================================================
# END OF ASTROVEDA DIVISIONAL CHART TESTS
# ============================================================

@pytest.mark.parametrize(
    "sign_index, expected_sign",
    [
        (0, 0),   # Aries -> Aries
        (1, 3),   # Taurus -> Cancer
        (2, 6),   # Gemini -> Libra
        (3, 9),   # Cancer -> Capricorn
        (4, 0),   # Leo -> Aries
        (5, 3),   # Virgo -> Cancer
        (6, 6),   # Libra -> Libra
        (7, 9),   # Scorpio -> Capricorn
        (8, 0),   # Sagittarius -> Aries
        (9, 3),   # Capricorn -> Cancer
        (10, 6),  # Aquarius -> Libra
        (11, 9),  # Pisces -> Capricorn
    ],
)
def test_d27_element_starting_signs(
    sign_index,
    expected_sign,
):
    longitude = sign_index * 30.0 + 0.1

    result = VARGA_CALCULATORS[27](longitude)

    assert result["rashi_index"] == expected_sign


# ============================================================
# D45 AKSHAVEDAMSA TESTS
# ============================================================

@pytest.mark.parametrize(
    "longitude, expected_sign",
    [
        # Movable signs start from Aries
        (0.0, 0),
        (1.0, 1),

        # Fixed signs start from Leo
        (30.0, 4),

        # Dual signs start from Sagittarius
        (60.0, 8),

        # Cancer is movable
        (90.0, 0),
    ],
)
def test_d45_sign_allocation(longitude, expected_sign):

    result = calculate_d45(longitude)

    assert result["rashi_index"] == expected_sign
    assert 0 <= result["degree_in_rashi"] < 30


def test_d45_division_size():

    result = calculate_d45(0.0)

    assert result["division_size"] == pytest.approx(
        30.0 / 45
    )


def test_d45_returns_all_45_divisions():

    division_size = 30.0 / 45

    for division in range(45):

        longitude = (division + 0.5) * division_size

        result = calculate_d45(longitude)

        assert result["division_number"] == division + 1


def test_d45_uses_correct_starting_signs():

    assert calculate_d45(0.0)["rashi_index"] == 0
    assert calculate_d45(30.0)["rashi_index"] == 4
    assert calculate_d45(60.0)["rashi_index"] == 8



def test_d60_odd_sign_starts_from_original_sign():

    result = calculate_d60(0.0)

    assert result["rashi_index"] == 0
    assert result["division_number"] == 1


def test_d60_even_sign_starts_from_original_sign():

    result = calculate_d60(30.0)

    assert result["rashi_index"] == 1
    assert result["division_number"] == 1


def test_d60_counts_divisions_sequentially():

    result = calculate_d60(30.5)

    assert result["rashi_index"] == 2
    assert result["division_number"] == 2