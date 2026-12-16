
# ============================================================
# ASTROVEDA - PLANETARY DIGNITY ENGINE
# Regular Vedic Astrology
# Version: 1.2
# ============================================================

import math


# ============================================================
# 1. RASHI NORMALIZATION
# ============================================================

RASHI_ALIASES = {
    "mesha": "Mesha",
    "aries": "Mesha",

    "vrishabha": "Vrishabha",
    "taurus": "Vrishabha",

    "mithuna": "Mithuna",
    "gemini": "Mithuna",

    "karka": "Karka",
    "cancer": "Karka",

    "simha": "Simha",
    "leo": "Simha",

    "kanya": "Kanya",
    "virgo": "Kanya",

    "tula": "Tula",
    "libra": "Tula",

    "vrischika": "Vrischika",
    "vrishchika": "Vrischika",
    "scorpio": "Vrischika",

    "dhanu": "Dhanu",
    "sagittarius": "Dhanu",

    "makara": "Makara",
    "capricorn": "Makara",

    "kumbha": "Kumbha",
    "aquarius": "Kumbha",

    "meena": "Meena",
    "pisces": "Meena"
}


def normalize_rashi(rashi):

    if not isinstance(rashi, str):
        raise TypeError("Rashi must be a string")

    normalized = RASHI_ALIASES.get(
        rashi.strip().lower()
    )

    if normalized is None:
        raise ValueError(f"Unknown Rashi: {rashi}")

    return normalized


# ============================================================
# 2. PLANETARY DIGNITY CONFIGURATION
# ============================================================

# Degree intervals:
# Start degree is inclusive.
# End degree is exclusive.
#
# These are the initial Astroveda configuration
# conventions and should be independently validated
# against the selected Jyotish reference.

DIGNITY = {

    "Sun": {
        "exalted": "Mesha",
        "debilitated": "Tula",
        "deep_exaltation_degree": 10,

        "moolatrikona": "Simha",
        "moolatrikona_range": (0, 20),

        "own": ["Simha"]
    },

    "Moon": {
        "exalted": "Vrishabha",
        "debilitated": "Vrischika",
        "deep_exaltation_degree": 3,

        "moolatrikona": "Vrishabha",
        "moolatrikona_range": (4, 30),

        "own": ["Karka"]
    },

    "Mars": {
        "exalted": "Makara",
        "debilitated": "Karka",
        "deep_exaltation_degree": 28,

        "moolatrikona": "Mesha",
        "moolatrikona_range": (0, 12),

        "own": ["Mesha", "Vrischika"]
    },

    "Mercury": {
        "exalted": "Kanya",
        "debilitated": "Meena",
        "deep_exaltation_degree": 15,

        "exaltation_range": (0, 15),

        "moolatrikona": "Kanya",
        "moolatrikona_range": (15, 20),

        "own": ["Mithuna", "Kanya"]
    },

    "Jupiter": {
        "exalted": "Karka",
        "debilitated": "Makara",
        "deep_exaltation_degree": 5,

        "moolatrikona": "Dhanu",
        "moolatrikona_range": (0, 10),

        "own": ["Dhanu", "Meena"]
    },

    "Venus": {
        "exalted": "Meena",
        "debilitated": "Kanya",
        "deep_exaltation_degree": 27,

        "moolatrikona": "Tula",
        "moolatrikona_range": (0, 15),

        "own": ["Vrishabha", "Tula"]
    },

    "Saturn": {
        "exalted": "Tula",
        "debilitated": "Mesha",
        "deep_exaltation_degree": 20,

        "moolatrikona": "Kumbha",
        "moolatrikona_range": (0, 20),

        "own": ["Makara", "Kumbha"]
    }
}


# ============================================================
# 3. PLANET VALIDATION
# ============================================================

def validate_planet(planet):

    if not isinstance(planet, str):
        raise TypeError("Planet must be a string")

    if planet not in DIGNITY:
        raise ValueError(
            f"Unknown planet: {planet}"
        )


# ============================================================
# 4. DEGREE VALIDATION
# ============================================================

def validate_degree(degree):

    if isinstance(degree, bool) or not isinstance(
        degree, (int, float)
    ):
        raise TypeError(
            "Degree must be numeric"
        )

    if not math.isfinite(degree):
        raise ValueError(
            "Degree must be finite"
        )

    if not 0 <= degree < 30:
        raise ValueError(
            "Degree must be between 0 and 30"
        )


# ============================================================
# 5. DEGREE RANGE HELPER
# ============================================================

def is_in_range(degree, degree_range):

    start, end = degree_range

    return start <= degree < end


# ============================================================
# 6. EXALTATION DISTANCE
# ============================================================

def calculate_exaltation_distance(
    planet,
    rashi,
    degree
):

    data = DIGNITY[planet]

    if rashi != data["exalted"]:
        return None

    return abs(
        degree - data["deep_exaltation_degree"]
    )


# ============================================================
# 7. SIGN-ONLY DIGNITY
# ============================================================

def calculate_sign_dignity(
    planet,
    rashi
):

    data = DIGNITY[planet]

    exalted_sign = data["exalted"]
    debilitated_sign = data["debilitated"]
    mt_sign = data["moolatrikona"]
    own_signs = data["own"]

    # Multiple classifications may apply
    # to different degrees of the same sign.

    if (
        rashi == mt_sign
        and (
            rashi == exalted_sign
            or rashi in own_signs
        )
    ):

        status = "Degree Required"

    elif rashi == exalted_sign:

        status = "Exalted"

    elif rashi == debilitated_sign:

        status = "Debilitated"

    elif rashi == mt_sign:

        status = "Moolatrikona"

    elif rashi in own_signs:

        status = "Own Sign"

    else:

        status = "Other"

    return {
        "planet": planet,
        "rashi": rashi,
        "degree_in_rashi": None,
        "dignity": status,
        "deep_exaltation_distance": None
    }


# ============================================================
# 8. DEGREE-BASED DIGNITY CALCULATION
# ============================================================

def calculate_dignity(
    planet,
    rashi,
    degree_in_rashi=None
):

    # Validate inputs

    validate_planet(planet)

    rashi = normalize_rashi(rashi)

    data = DIGNITY[planet]

    # Sign-only calculation

    if degree_in_rashi is None:

        return calculate_sign_dignity(
            planet,
            rashi
        )

    # Validate degree

    validate_degree(degree_in_rashi)

    degree = float(degree_in_rashi)

    exalted_sign = data["exalted"]
    debilitated_sign = data["debilitated"]

    mt_sign = data["moolatrikona"]
    mt_range = data["moolatrikona_range"]

    own_signs = data["own"]

    # Deep exaltation distance

    exaltation_distance = (
        calculate_exaltation_distance(
            planet,
            rashi,
            degree
        )
    )

    # --------------------------------------------------------
    # CLASSIFICATION
    # --------------------------------------------------------

    # 1. Debilitation

    if rashi == debilitated_sign:

        status = "Debilitated"

    # 2. Mercury special classification in Virgo

    # Virgo:
    # 0° - 15°  Exalted
    # 15° - 20° Moolatrikona
    # 20° - 30° Own Sign

    elif (
        planet == "Mercury"
        and rashi == "Kanya"
    ):

        if 0 <= degree < 15:

            status = "Exalted"

        elif 15 <= degree < 20:

            status = "Moolatrikona"

        else:

            status = "Own Sign"

    # 3. Moolatrikona classification

    elif (
        rashi == mt_sign
        and is_in_range(
            degree,
            mt_range
        )
    ):

        status = "Moolatrikona"

    # 4. Exaltation

    elif rashi == exalted_sign:

        status = "Exalted"

    # 5. Own sign

    elif rashi in own_signs:

        status = "Own Sign"

    # 6. Other

    else:

        status = "Other"

    return {
        "planet": planet,
        "rashi": rashi,
        "degree_in_rashi": degree,
        "dignity": status,
        "deep_exaltation_distance": exaltation_distance
    }


# ============================================================
# 9. BATCH DIGNITY CALCULATION
# ============================================================

def calculate_all_dignities(planet_records):

    results = []

    for record in planet_records:

        result = calculate_dignity(
            planet=record["planet"],
            rashi=record["rashi"],
            degree_in_rashi=record.get(
                "degree_in_rashi"
            )
        )

        results.append(result)

    return results


# ============================================================
# 10. DIGNITY SUMMARY
# ============================================================

def get_dignity_summary(planet_records):

    results = calculate_all_dignities(
        planet_records
    )

    summary = {
        "Exalted": 0,
        "Debilitated": 0,
        "Moolatrikona": 0,
        "Own Sign": 0,
        "Other": 0,
        "Degree Required": 0
    }

    for result in results:

        status = result["dignity"]

        summary[status] += 1

    return summary


# ============================================================
# 11. TESTING / MANUAL EXECUTION
# ============================================================

if __name__ == "__main__":

    print("\nASTROVEDA - DIGNITY ENGINE")
    print("=" * 55)

    test_cases = [
        ("Sun", "Mesha", 10),
        ("Moon", "Vrischika", 15),
        ("Mars", "Makara", 28),
        ("Mercury", "Kanya", 10),
        ("Mercury", "Kanya", 18),
        ("Mercury", "Kanya", 25),
        ("Jupiter", "Karka", 5),
        ("Venus", "Meena", 27),
        ("Saturn", "Tula", 20)
    ]

    for planet, rashi, degree in test_cases:

        result = calculate_dignity(
            planet,
            rashi,
            degree
        )

        print(
            f"{planet:10} | "
            f"{rashi:12} | "
            f"{degree:5.2f} | "
            f"{result['dignity']}"
        )

    print("=" * 55)
