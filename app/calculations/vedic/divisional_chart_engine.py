
# ============================================================
# ASTROVEDA - DIVISIONAL CHART ENGINE
# Shodasha Vargas - Parashari Vedic Astrology
# Version: 1.0
#
# Supported charts:
# D1, D2, D3, D4, D7, D9, D10, D12,
# D16, D20, D24, D27, D30, D40, D45, D60
#
# Input:
# Output from d1_chart_engine.calculate_d1_chart()
#
# House system:
# Whole Sign
# ============================================================

import math

from .d1_chart_engine import RASHIS, HOUSE_LORDS


# ============================================================
# 1. CONSTANTS
# ============================================================

SUPPORTED_VARGAS = (
    1, 2, 3, 4, 7, 9, 10, 12,
    16, 20, 24, 27, 30, 40, 45, 60
)

VARGA_NAMES = {
    1: "Rashi",
    2: "Hora",
    3: "Drekkana",
    4: "Chaturthamsa",
    7: "Saptamsa",
    9: "Navamsa",
    10: "Dasamsa",
    12: "Dwadasamsa",
    16: "Shodasamsa",
    20: "Vimsamsa",
    24: "Chaturvimsamsa",
    27: "Saptavimsamsa",
    30: "Trimsamsa",
    40: "Khavedamsa",
    45: "Akshavedamsa",
    60: "Shashtiamsa",
}

DEGREES_PER_SIGN = 30.0
TOTAL_SIGNS = 12

MOVABLE_SIGNS = {0, 3, 6, 9}
FIXED_SIGNS = {1, 4, 7, 10}
DUAL_SIGNS = {2, 5, 8, 11}


# ============================================================
# 2. BASIC VALIDATION
# ============================================================

def validate_longitude(longitude, field_name="Longitude"):

    if isinstance(longitude, bool):
        raise TypeError(f"{field_name} must be numeric")

    if not isinstance(longitude, (int, float)):
        raise TypeError(f"{field_name} must be numeric")

    if not math.isfinite(longitude):
        raise ValueError(f"{field_name} must be finite")

    if not 0 <= longitude <= 360:
        raise ValueError(
            f"{field_name} must be between 0 and 360"
        )


def normalize_longitude(longitude):
    return float(longitude) % 360.0


def get_sign_index(longitude):
    return int(normalize_longitude(longitude) // 30)


def get_degree_in_sign(longitude):
    return normalize_longitude(longitude) % 30.0


def get_sign_modality(sign_index):

    if sign_index in MOVABLE_SIGNS:
        return "movable"

    if sign_index in FIXED_SIGNS:
        return "fixed"

    return "dual"


# ============================================================
# 3. GENERAL VARGA CALCULATION
# ============================================================

def calculate_equal_varga(
    longitude,
    divisional_factor,
    starting_sign_index
):
    """
    Calculates equal divisions within a 30-degree sign.

    Each division is mapped to 30 degrees in its
    destination divisional sign.
    """

    sign_index = get_sign_index(longitude)
    degree = get_degree_in_sign(longitude)

    division_size = 30.0 / divisional_factor

    division_index = min(
        int(degree / division_size),
        divisional_factor - 1
    )

    position_in_division = (
        degree - division_index * division_size
    )

    divisional_degree = (
        position_in_division / division_size
    ) * 30.0

    destination_sign = (
        starting_sign_index + division_index
    ) % 12

    return {
        "rashi_index": destination_sign,
        "degree_in_rashi": divisional_degree,
        "division_number": division_index + 1,
        "division_size": division_size,
    }


# ============================================================
# 4. SIGN-BASED VARGA CALCULATIONS
# ============================================================

def calculate_d1(longitude):

    return calculate_equal_varga(
        longitude, 1, get_sign_index(longitude)
    )


def calculate_d2(longitude):
    """
    Hora.

    Odd signs:
        First half: Sun Hora (Leo)
        Second half: Moon Hora (Cancer)

    Even signs:
        First half: Moon Hora (Cancer)
        Second half: Sun Hora (Leo)
    """

    sign_index = get_sign_index(longitude)
    degree = get_degree_in_sign(longitude)

    division_index = 0 if degree < 15.0 else 1

    if sign_index % 2 == 0:
        destination = (
            4 if division_index == 0 else 3
        )
    else:
        destination = (
            3 if division_index == 0 else 4
        )

    divisional_degree = (
        (degree % 15.0) / 15.0
    ) * 30.0

    return {
        "rashi_index": destination,
        "degree_in_rashi": divisional_degree,
        "division_number": division_index + 1,
        "division_size": 15.0,
    }


def calculate_d3(longitude):
    """
    Drekkana:
    1st part: Same sign
    2nd part: 5th sign
    3rd part: 9th sign
    """

    return calculate_equal_varga(
        longitude, 3, get_sign_index(longitude)
    ) | {
        "rashi_index": (
            get_sign_index(longitude)
            + (int(get_degree_in_sign(longitude) / 10.0) * 4)
        ) % 12
    }


def calculate_d4(longitude):
    """
    Chaturthamsa:
    Same sign, 4th, 7th and 10th signs.
    """

    sign_index = get_sign_index(longitude)

    return calculate_equal_varga(
        longitude, 4, sign_index
    ) | {
        "rashi_index": (
            sign_index
            + int(get_degree_in_sign(longitude) / 7.5) * 3
        ) % 12
    }


def calculate_d7(longitude):
    """
    Saptamsa:
    Odd signs start from themselves.
    Even signs start from the 7th sign.
    """

    sign_index = get_sign_index(longitude)

    starting_sign = (
        sign_index
        if sign_index % 2 == 0
        else (sign_index + 6) % 12
    )

    return calculate_equal_varga(
        longitude, 7, starting_sign
    )


def calculate_d9(longitude):
    """
    Navamsa:
    Movable signs start from themselves.
    Fixed signs start from the 9th sign.
    Dual signs start from the 5th sign.
    """

    sign_index = get_sign_index(longitude)
    modality = get_sign_modality(sign_index)

    offsets = {
        "movable": 0,
        "fixed": 8,
        "dual": 4,
    }

    return calculate_equal_varga(
        longitude,
        9,
        (sign_index + offsets[modality]) % 12
    )


def calculate_d10(longitude):
    """
    Dasamsa:
    Odd signs start from themselves.
    Even signs start from the 9th sign.
    """

    sign_index = get_sign_index(longitude)

    starting_sign = (
        sign_index
        if sign_index % 2 == 0
        else (sign_index + 8) % 12
    )

    return calculate_equal_varga(
        longitude, 10, starting_sign
    )


def calculate_d12(longitude):
    """
    Dwadasamsa:
    Starts from the natal sign and proceeds sequentially.
    """

    return calculate_equal_varga(
        longitude, 12, get_sign_index(longitude)
    )


def calculate_d16(longitude):
    """
    Shodasamsa:
    Movable: Aries
    Fixed: Leo
    Dual: Sagittarius
    """

    sign_index = get_sign_index(longitude)
    modality = get_sign_modality(sign_index)

    starting_signs = {
        "movable": 0,
        "fixed": 4,
        "dual": 8,
    }

    return calculate_equal_varga(
        longitude, 16, starting_signs[modality]
    )


def calculate_d20(longitude):
    """
    Vimsamsa:
    Movable: Aries
    Fixed: Sagittarius
    Dual: Leo
    """

    sign_index = get_sign_index(longitude)
    modality = get_sign_modality(sign_index)

    starting_signs = {
        "movable": 0,
        "fixed": 8,
        "dual": 4,
    }

    return calculate_equal_varga(
        longitude, 20, starting_signs[modality]
    )


def calculate_d24(longitude):
    """
    Chaturvimsamsa:
    Odd signs start from Leo.
    Even signs start from Cancer.
    """

    sign_index = get_sign_index(longitude)

    starting_sign = (
        4 if sign_index % 2 == 0 else 3
    )

    return calculate_equal_varga(
        longitude, 24, starting_sign
    )


def calculate_d27(longitude):
    """
    Saptavimshamsa (D27).

    Parashari elemental starting-sign convention:

    Fire  signs: Aries
    Earth signs: Cancer
    Air   signs: Libra
    Water signs: Capricorn
    """

    sign_index = get_sign_index(longitude)

    element_starting_signs = {
        "fire": 0,
        "earth": 3,
        "air": 6,
        "water": 9,
    }

    sign_elements = {
        0: "fire",    # Aries
        1: "earth",   # Taurus
        2: "air",     # Gemini
        3: "water",   # Cancer
        4: "fire",    # Leo
        5: "earth",   # Virgo
        6: "air",     # Libra
        7: "water",   # Scorpio
        8: "fire",    # Sagittarius
        9: "earth",   # Capricorn
        10: "air",    # Aquarius
        11: "water",  # Pisces
    }

    element = sign_elements[sign_index]

    starting_sign = element_starting_signs[element]

    return calculate_equal_varga(
        longitude,
        27,
        starting_sign
    )


# ============================================================
# 5. SPECIAL VARGA CALCULATIONS
# ============================================================

def calculate_d30(longitude):
    """
    Trimsamsa.

    Unequal divisions.

    Odd signs:
        0-5   Mars     Aries
        5-10  Saturn   Aquarius
        10-18 Jupiter  Sagittarius
        18-25 Mercury  Gemini
        25-30 Venus    Libra

    Even signs:
        0-5   Venus    Taurus
        5-12  Mercury  Virgo
        12-20 Jupiter  Pisces
        20-25 Saturn   Capricorn
        25-30 Mars     Scorpio
    """

    sign_index = get_sign_index(longitude)
    degree = get_degree_in_sign(longitude)

    if sign_index % 2 == 0:

        divisions = [
            (5.0, 0),
            (5.0, 10),
            (8.0, 8),
            (7.0, 2),
            (5.0, 6),
        ]

    else:

        divisions = [
            (5.0, 1),
            (7.0, 5),
            (8.0, 11),
            (5.0, 9),
            (5.0, 7),
        ]

    lower_bound = 0.0

    for division_number, (width, destination) in enumerate(
        divisions, start=1
    ):

        upper_bound = lower_bound + width

        if degree < upper_bound or math.isclose(
            degree, upper_bound, abs_tol=1e-12
        ) and division_number == 5:

            position = degree - lower_bound

            divisional_degree = (
                position / width
            ) * 30.0

            return {
                "rashi_index": destination,
                "degree_in_rashi": divisional_degree,
                "division_number": division_number,
                "division_size": width,
            }

        lower_bound = upper_bound

    raise ValueError("Unable to calculate D30")


def calculate_d40(longitude):
    """
    Khavedamsa:
    Odd signs start from Aries.
    Even signs start from Libra.
    """

    sign_index = get_sign_index(longitude)

    starting_sign = (
        0 if sign_index % 2 == 0 else 6
    )

    return calculate_equal_varga(
        longitude, 40, starting_sign
    )


def calculate_d45(longitude):
    """
    Akshavedamsa:
    Movable: Aries
    Fixed: Leo
    Dual: Sagittarius
    """

    sign_index = get_sign_index(longitude)
    modality = get_sign_modality(sign_index)

    starting_signs = {
        "movable": 0,
        "fixed": 4,
        "dual": 8,
    }

    return calculate_equal_varga(
        longitude, 45, starting_signs[modality]
    )


def calculate_d60(longitude):
    """
    Shashtiamsa (D60).

    Count all 60 divisions sequentially from
    the original natal sign itself.

    Each division = 0.5 degrees.
    """

    sign_index = get_sign_index(longitude)

    return calculate_equal_varga(
        longitude,
        60,
        sign_index
    )


# ============================================================
# 6. VARGA CALCULATOR REGISTRY
# ============================================================

VARGA_CALCULATORS = {
    1: calculate_d1,
    2: calculate_d2,
    3: calculate_d3,
    4: calculate_d4,
    7: calculate_d7,
    9: calculate_d9,
    10: calculate_d10,
    12: calculate_d12,
    16: calculate_d16,
    20: calculate_d20,
    24: calculate_d24,
    27: calculate_d27,
    30: calculate_d30,
    40: calculate_d40,
    45: calculate_d45,
    60: calculate_d60,
}


# ============================================================
# 7. DIVISIONAL PLANET RECORD
# ============================================================

def calculate_divisional_planet(
    planet_record,
    divisional_factor,
    ascendant_rashi_index
):

    planet = planet_record["planet"]

    natal_longitude = planet_record[
        "sidereal_longitude"
    ]

    validate_longitude(
        natal_longitude,
        f"{planet} sidereal longitude"
    )

    result = VARGA_CALCULATORS[
        divisional_factor
    ](natal_longitude)

    rashi_index = result["rashi_index"]
    rashi = RASHIS[rashi_index]

    degree = result["degree_in_rashi"]

    house_number = (
        rashi_index - ascendant_rashi_index
    ) % 12 + 1

    return {
        "planet": planet,
        "natal_sidereal_longitude": float(
            natal_longitude
        ),
        "rashi": rashi,
        "rashi_index": rashi_index,
        "degree_in_rashi": degree,
        "divisional_longitude": (
            rashi_index * 30.0 + degree
        ),
        "house": house_number,
        "house_lord": HOUSE_LORDS[rashi],
        "division_number": result["division_number"],
        "division_size": result["division_size"],
    }


# ============================================================
# 8. DIVISIONAL LAGNA
# ============================================================

def calculate_divisional_lagna(
    natal_sidereal_ascendant,
    divisional_factor
):

    validate_longitude(
        natal_sidereal_ascendant,
        "Natal sidereal ascendant"
    )

    result = VARGA_CALCULATORS[
        divisional_factor
    ](natal_sidereal_ascendant)

    rashi_index = result["rashi_index"]
    rashi = RASHIS[rashi_index]

    degree = result["degree_in_rashi"]

    return {
        "natal_sidereal_ascendant": float(
            natal_sidereal_ascendant
        ),
        "rashi": rashi,
        "rashi_index": rashi_index,
        "degree_in_rashi": degree,
        "divisional_longitude": (
            rashi_index * 30.0 + degree
        ),
        "division_number": result["division_number"],
    }


# ============================================================
# 9. DIVISIONAL HOUSE CALCULATION
# ============================================================

def calculate_divisional_houses(
    ascendant_rashi_index,
    planetary_records
):

    houses = []

    for house_number in range(1, 13):

        rashi_index = (
            ascendant_rashi_index
            + house_number - 1
        ) % 12

        rashi = RASHIS[rashi_index]

        planets = [
            record["planet"]
            for record in planetary_records
            if record["house"] == house_number
        ]

        houses.append({
            "house_number": house_number,
            "rashi": rashi,
            "rashi_index": rashi_index,
            "lord": HOUSE_LORDS[rashi],
            "planets": planets,
        })

    return houses


# ============================================================
# 10. MAIN DIVISIONAL CHART ENGINE
# ============================================================

def calculate_divisional_chart(
    d1_chart,
    divisional_factor
):
    """
    Calculate one divisional chart from an existing D1 chart.

    Example:
        d9 = calculate_divisional_chart(d1_chart, 9)
    """

    if not isinstance(d1_chart, dict):
        raise TypeError("d1_chart must be a dictionary")

    if isinstance(divisional_factor, bool):
        raise TypeError(
            "Divisional factor must be an integer"
        )

    if not isinstance(divisional_factor, int):
        raise TypeError(
            "Divisional factor must be an integer"
        )

    if divisional_factor not in SUPPORTED_VARGAS:
        raise ValueError(
            f"Unsupported divisional chart: D{divisional_factor}"
        )

    required_fields = [
        "ascendant",
        "planets",
    ]

    for field in required_fields:
        if field not in d1_chart:
            raise ValueError(
                f"D1 chart missing required field: {field}"
            )

    if not isinstance(d1_chart["planets"], list):
        raise TypeError("D1 planets must be a list")

    natal_ascendant = d1_chart[
        "ascendant"
    ].get("sidereal_ascendant")

    if natal_ascendant is None:
        raise ValueError(
            "D1 chart missing sidereal ascendant"
        )

    # Calculate divisional Lagna

    lagna = calculate_divisional_lagna(
        natal_ascendant,
        divisional_factor
    )

    ascendant_rashi_index = lagna["rashi_index"]

    # Calculate divisional planetary positions

    planetary_records = []
    processed_planets = set()

    for planet_record in d1_chart["planets"]:

        if not isinstance(planet_record, dict):
            raise TypeError(
                "Each planetary record must be a dictionary"
            )

        planet = planet_record.get("planet")

        if not planet:
            raise ValueError(
                "Planetary record missing planet name"
            )

        if planet in processed_planets:
            raise ValueError(
                f"Duplicate planet in D1 chart: {planet}"
            )

        processed_planets.add(planet)

        planetary_records.append(
            calculate_divisional_planet(
                planet_record,
                divisional_factor,
                ascendant_rashi_index
            )
        )

    # Calculate divisional houses

    houses = calculate_divisional_houses(
        ascendant_rashi_index,
        planetary_records
    )

    chart_name = VARGA_NAMES[divisional_factor]

    return {
        "application": "Astroveda",
        "chart_type": f"D{divisional_factor} {chart_name}",
        "divisional_factor": divisional_factor,
        "house_system": "Whole Sign",
        "ayanamsha_mode": d1_chart.get(
            "ayanamsha_mode"
        ),
        "ayanamsha_degrees": d1_chart.get(
            "ayanamsha_degrees"
        ),
        "birth_details": d1_chart.get(
            "birth_details", {}
        ),
        "ascendant": lagna,
        "planets": planetary_records,
        "houses": houses,
        "total_planets": len(planetary_records),
        "total_houses": len(houses),
    }


# ============================================================
# 11. CALCULATE ALL SHODASHA VARGAS
# ============================================================

def calculate_all_divisional_charts(d1_chart):
    """
    Calculates all 16 Shodasha Vargas.

    Returns a dictionary keyed by D1, D2, D3 ... D60.
    """

    charts = {}

    for divisional_factor in SUPPORTED_VARGAS:

        chart = calculate_divisional_chart(
            d1_chart,
            divisional_factor
        )

        charts[f"D{divisional_factor}"] = chart

    return charts


# ============================================================
# 12. CHART DISPLAY
# ============================================================

def print_divisional_chart(chart):

    factor = chart["divisional_factor"]

    print("\nASTROVEDA -", chart["chart_type"])
    print("=" * 90)

    lagna = chart["ascendant"]

    print(
        f"Divisional Lagna: {lagna['rashi']} "
        f"| Degree: {lagna['degree_in_rashi']:.6f}"
    )

    print("-" * 90)

    print(
        f"{'Planet':12}"
        f"{'Rashi':15}"
        f"{'Degree':14}"
        f"{'House':8}"
        f"{'Lord':12}"
    )

    print("-" * 90)

    for planet in chart["planets"]:

        print(
            f"{planet['planet']:12}"
            f"{planet['rashi']:15}"
            f"{planet['degree_in_rashi']:14.6f}"
            f"{planet['house']:<8}"
            f"{planet['house_lord']:12}"
        )

    print("\nWHOLE SIGN HOUSES")
    print("-" * 70)

    for house in chart["houses"]:

        planets = ", ".join(
            house["planets"]
        ) or "-"

        print(
            f"House {house['house_number']:2} | "
            f"{house['rashi']:12} | "
            f"Lord: {house['lord']:10} | "
            f"Planets: {planets}"
        )

    print("=" * 90)


# ============================================================
# END OF ASTROVEDA DIVISIONAL CHART ENGINE
# ============================================================
