
# ============================================================
# ASTROVEDA - D1 RASHI CHART ENGINE
# Regular Vedic Astrology
# Version: 1.1
#
# Supports:
# - Seven classical planets
# - Rahu and Ketu (Mean Lunar Nodes)
# - Lahiri Ayanamsha
# - Rashi, Nakshatra and Pada
# - Whole Sign Houses
# ============================================================

from .dignity_engine import calculate_dignity


# ============================================================
# 1. CONSTANTS
# ============================================================

RASHIS = [
    "Mesha", "Vrishabha", "Mithuna", "Karka",
    "Simha", "Kanya", "Tula", "Vrischika",
    "Dhanu", "Makara", "Kumbha", "Meena"
]

NAKSHATRAS = [
    "Ashwini", "Bharani", "Krittika", "Rohini",
    "Mrigashira", "Ardra", "Punarvasu", "Pushya",
    "Ashlesha", "Magha", "Purva Phalguni",
    "Uttara Phalguni", "Hasta", "Chitra", "Swati",
    "Vishakha", "Anuradha", "Jyeshtha", "Mula",
    "Purva Ashadha", "Uttara Ashadha", "Shravana",
    "Dhanishta", "Shatabhisha", "Purva Bhadrapada",
    "Uttara Bhadrapada", "Revati"
]

HOUSE_LORDS = {
    "Mesha": "Mars",
    "Vrishabha": "Venus",
    "Mithuna": "Mercury",
    "Karka": "Moon",
    "Simha": "Sun",
    "Kanya": "Mercury",
    "Tula": "Venus",
    "Vrischika": "Mars",
    "Dhanu": "Jupiter",
    "Makara": "Saturn",
    "Kumbha": "Saturn",
    "Meena": "Jupiter"
}

CLASSICAL_PLANETS = {
    "Sun", "Moon", "Mars", "Mercury",
    "Jupiter", "Venus", "Saturn"
}

LUNAR_NODES = {
    "Rahu", "Ketu"
}

NAKSHATRA_SPAN = 360.0 / 27.0
PADA_SPAN = NAKSHATRA_SPAN / 4.0


# ============================================================
# 2. BASIC VALIDATION
# ============================================================

def normalize_longitude(longitude):
    return float(longitude) % 360.0


def validate_longitude(longitude):

    if isinstance(longitude, bool):
        raise TypeError("Longitude must be numeric")

    if not isinstance(longitude, (int, float)):
        raise TypeError("Longitude must be numeric")

    if not 0 <= longitude <= 360:
        raise ValueError(
            "Longitude must be between 0 and 360"
        )


# ============================================================
# 3. RASHI CALCULATION
# ============================================================

def calculate_rashi(longitude):

    longitude = normalize_longitude(longitude)

    rashi_index = int(longitude // 30)

    degree_in_rashi = longitude % 30

    return {
        "rashi": RASHIS[rashi_index],
        "rashi_index": rashi_index,
        "degree_in_rashi": degree_in_rashi
    }


# ============================================================
# 4. NAKSHATRA CALCULATION
# ============================================================

def calculate_nakshatra(longitude):

    longitude = normalize_longitude(longitude)

    nakshatra_index = int(
        longitude / NAKSHATRA_SPAN
    )

    nakshatra_position = (
        longitude - nakshatra_index * NAKSHATRA_SPAN
    )

    pada = int(
        nakshatra_position / PADA_SPAN
    ) + 1

    return {
        "nakshatra": NAKSHATRAS[nakshatra_index],
        "nakshatra_number": nakshatra_index + 1,
        "pada": pada,
        "nakshatra_degree": nakshatra_position
    }


# ============================================================
# 5. SIDEREAL LONGITUDE
# ============================================================

def calculate_sidereal_longitude(
    tropical_longitude,
    ayanamsha_degrees
):

    validate_longitude(tropical_longitude)

    return normalize_longitude(
        tropical_longitude - ayanamsha_degrees
    )


# ============================================================
# 6. PLANETARY CHART RECORD
# ============================================================

def calculate_planet_record(
    planet,
    tropical_longitude,
    ayanamsha_degrees,
    ascendant_rashi_index
):

    # Validate planet name

    if planet not in CLASSICAL_PLANETS | LUNAR_NODES:
        raise ValueError(
            f"Unsupported planet or node: {planet}"
        )

    # Convert tropical to sidereal longitude

    sidereal_longitude = calculate_sidereal_longitude(
        tropical_longitude,
        ayanamsha_degrees
    )

    # Rashi

    rashi_data = calculate_rashi(
        sidereal_longitude
    )

    # Nakshatra and Pada

    nakshatra_data = calculate_nakshatra(
        sidereal_longitude
    )

    # Whole Sign house

    house_number = (
        rashi_data["rashi_index"]
        - ascendant_rashi_index
    ) % 12 + 1

    # Dignity
    # Classical planets use the existing dignity engine.
    # Rahu and Ketu are deliberately not assigned
    # dignity rules at this stage.

    if planet in CLASSICAL_PLANETS:

        dignity_data = calculate_dignity(
            planet=planet,
            rashi=rashi_data["rashi"],
            degree_in_rashi=rashi_data["degree_in_rashi"]
        )

        dignity = dignity_data["dignity"]

    else:
        dignity = "Not Configured"

    return {
        "planet": planet,

        "tropical_longitude": normalize_longitude(
            tropical_longitude
        ),

        "sidereal_longitude": sidereal_longitude,

        "rashi": rashi_data["rashi"],

        "degree_in_rashi": rashi_data[
            "degree_in_rashi"
        ],

        "nakshatra": nakshatra_data["nakshatra"],

        "nakshatra_number": nakshatra_data[
            "nakshatra_number"
        ],

        "pada": nakshatra_data["pada"],

        "house": house_number,

        "house_lord": HOUSE_LORDS[
            rashi_data["rashi"]
        ],

        "dignity": dignity
    }


# ============================================================
# 7. ASCENDANT / LAGNA CALCULATION
# ============================================================

def calculate_lagna(
    tropical_ascendant,
    ayanamsha_degrees
):

    sidereal_ascendant = calculate_sidereal_longitude(
        tropical_ascendant,
        ayanamsha_degrees
    )

    rashi_data = calculate_rashi(
        sidereal_ascendant
    )

    nakshatra_data = calculate_nakshatra(
        sidereal_ascendant
    )

    return {
        "tropical_ascendant": normalize_longitude(
            tropical_ascendant
        ),

        "sidereal_ascendant": sidereal_ascendant,

        "rashi": rashi_data["rashi"],

        "degree_in_rashi": rashi_data[
            "degree_in_rashi"
        ],

        "nakshatra": nakshatra_data["nakshatra"],

        "pada": nakshatra_data["pada"]
    }


# ============================================================
# 8. WHOLE SIGN HOUSE CALCULATION
# ============================================================

def calculate_d1_houses(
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
            "lord": HOUSE_LORDS[rashi],
            "planets": planets
        })

    return houses


# ============================================================
# 9. MAIN D1 CHART ENGINE
# ============================================================

def calculate_d1_chart(
    tropical_planets,
    tropical_ascendant,
    ayanamsha_degrees,
    ayanamsha_mode="Mean Lahiri",
    birth_details=None
):

    # Validate ayanamsha

    if isinstance(ayanamsha_degrees, bool):
        raise TypeError("Ayanamsha must be numeric")

    if not isinstance(
        ayanamsha_degrees, (int, float)
    ):
        raise TypeError("Ayanamsha must be numeric")

    if not 0 <= ayanamsha_degrees < 360:
        raise ValueError("Invalid ayanamsha")

    if not isinstance(tropical_planets, list):
        raise TypeError(
            "tropical_planets must be a list"
        )

    if not tropical_planets:
        raise ValueError(
            "No planetary records supplied"
        )

    validate_longitude(tropical_ascendant)

    # Calculate Lagna

    lagna = calculate_lagna(
        tropical_ascendant,
        ayanamsha_degrees
    )

    ascendant_rashi_index = RASHIS.index(
        lagna["rashi"]
    )

    # Calculate planets and lunar nodes

    planetary_records = []

    processed_planets = set()

    for record in tropical_planets:

        planet = record["planet"]

        if planet in processed_planets:
            raise ValueError(
                f"Duplicate planet: {planet}"
            )

        processed_planets.add(planet)

        tropical_longitude = record[
            "tropical_longitude"
        ]

        planetary_record = calculate_planet_record(
            planet=planet,
            tropical_longitude=tropical_longitude,
            ayanamsha_degrees=ayanamsha_degrees,
            ascendant_rashi_index=ascendant_rashi_index
        )

        # Preserve optional source fields

        optional_fields = [
            "ecliptic_latitude",
            "distance_au",
            "node_type",
            "calculation_model",
            "julian_day_tt"
        ]

        for field in optional_fields:

            if field in record:
                planetary_record[field] = record[field]

        planetary_records.append(
            planetary_record
        )

    # Calculate twelve houses

    houses = calculate_d1_houses(
        ascendant_rashi_index,
        planetary_records
    )

    # Final chart

    return {
        "application": "Astroveda",

        "chart_type": "D1 Rashi Chart",

        "house_system": "Whole Sign",

        "ayanamsha_mode": ayanamsha_mode,

        "ayanamsha_degrees": float(
            ayanamsha_degrees
        ),

        "birth_details": birth_details or {},

        "ascendant": lagna,

        "planets": planetary_records,

        "houses": houses,

        "total_planets": len(planetary_records),

        "total_houses": len(houses)
    }


# ============================================================
# 10. CHART DISPLAY
# ============================================================

def print_d1_chart(chart):

    print("\nASTROVEDA - D1 RASHI CHART")

    print("=" * 105)

    print(
        f"Ayanamsha: {chart['ayanamsha_mode']} "
        f"| {chart['ayanamsha_degrees']:.8f} degrees"
    )

    lagna = chart["ascendant"]

    print(
        f"Lagna: {lagna['rashi']} "
        f"| Degree: {lagna['degree_in_rashi']:.6f}"
    )

    print("=" * 105)

    print(
        f"{'Planet':12} "
        f"{'Longitude':12} "
        f"{'Rashi':12} "
        f"{'Nakshatra':20} "
        f"{'Pada':6} "
        f"{'House':6} "
        f"{'Dignity':15}"
    )

    print("-" * 105)

    for planet in chart["planets"]:

        print(
            f"{planet['planet']:12} "
            f"{planet['sidereal_longitude']:12.6f} "
            f"{planet['rashi']:12} "
            f"{planet['nakshatra']:20} "
            f"{planet['pada']:<6} "
            f"{planet['house']:<6} "
            f"{planet['dignity']:15}"
        )

    print("\nWHOLE SIGN HOUSES")

    print("-" * 75)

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

    print("=" * 105)


# ============================================================
# END OF ASTROVEDA D1 CHART ENGINE
# ============================================================
