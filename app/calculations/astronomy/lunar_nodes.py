
# ============================================================
# ASTROVEDA - MEAN LUNAR NODE ENGINE
# Rahu and Ketu
# Version: 1.0
#
# Calculation method:
# Meeus mean ascending lunar node polynomial
#
# Time standard:
# Julian Day TT
#
# Output:
# Tropical geocentric ecliptic longitude
# ============================================================

import math
from datetime import datetime, timezone

from skyfield.api import load


# ============================================================
# 1. CONSTANTS
# ============================================================

J2000_JD = 2451545.0

DEGREES_PER_CIRCLE = 360.0

MEAN_NODE_MODEL = "Meeus Mean Lunar Node"

PLANET_NAMES = ("Rahu", "Ketu")


# ============================================================
# 2. VALIDATION
# ============================================================

def validate_datetime(utc_datetime):
    """
    Validate timezone-aware datetime.
    """

    if not isinstance(utc_datetime, datetime):
        raise TypeError(
            "Input must be a datetime object"
        )

    if utc_datetime.tzinfo is None:
        raise ValueError(
            "Timezone-aware datetime required"
        )

    if utc_datetime.utcoffset() is None:
        raise ValueError(
            "Valid timezone information required"
        )


def normalize_longitude(longitude):
    """
    Normalize longitude to the range [0, 360).
    """

    if isinstance(longitude, bool):
        raise TypeError(
            "Longitude must be numeric"
        )

    if not isinstance(longitude, (int, float)):
        raise TypeError(
            "Longitude must be numeric"
        )

    if not math.isfinite(longitude):
        raise ValueError(
            "Longitude must be finite"
        )

    return float(longitude) % DEGREES_PER_CIRCLE


# ============================================================
# 3. JULIAN DAY TT
# ============================================================

def get_julian_day_tt(utc_datetime):
    """
    Convert timezone-aware datetime to Julian Day TT.
    """

    validate_datetime(utc_datetime)

    utc_datetime = utc_datetime.astimezone(
        timezone.utc
    )

    timescale = load.timescale()

    skyfield_time = timescale.from_datetime(
        utc_datetime
    )

    return float(skyfield_time.tt)


# ============================================================
# 4. MEAN ASCENDING NODE CALCULATION
# ============================================================

def calculate_mean_rahu(
    julian_day_tt
):
    """
    Calculate mean ascending lunar node longitude.

    Formula (Meeus):

    Omega = 125.04455501
            - 1934.1361849 * T
            + 0.0020762 * T^2
            + T^3 / 467410
            - T^4 / 60616000

    where:

    T = Julian centuries from J2000.

    Returns:
        Tropical mean Rahu longitude in degrees.
    """

    if isinstance(julian_day_tt, bool):
        raise TypeError(
            "Julian Day must be numeric"
        )

    if not isinstance(
        julian_day_tt,
        (int, float)
    ):
        raise TypeError(
            "Julian Day must be numeric"
        )

    if not math.isfinite(julian_day_tt):
        raise ValueError(
            "Julian Day must be finite"
        )

    # Julian centuries from J2000

    t = (
        julian_day_tt - J2000_JD
    ) / 36525.0

    # Meeus mean ascending lunar node polynomial

    omega = (
        125.04455501
        - 1934.1361849 * t
        + 0.0020762 * t**2
        + (t**3 / 467410.0)
        - (t**4 / 60616000.0)
    )

    return normalize_longitude(omega)


# ============================================================
# 5. KETU CALCULATION
# ============================================================

def calculate_ketu(
    rahu_longitude
):
    """
    Calculate Ketu exactly opposite Rahu.
    """

    rahu_longitude = normalize_longitude(
        rahu_longitude
    )

    return normalize_longitude(
        rahu_longitude + 180.0
    )


# ============================================================
# 6. CALCULATE BOTH LUNAR NODES
# ============================================================

def calculate_mean_lunar_nodes(
    utc_datetime
):
    """
    Calculate Mean Rahu and Mean Ketu.

    Parameters:
        utc_datetime:
            Timezone-aware datetime.

    Returns:
        Dictionary containing:
            Julian Day TT
            Mean Rahu longitude
            Mean Ketu longitude
            Node calculation method
    """

    jd_tt = get_julian_day_tt(
        utc_datetime
    )

    rahu_longitude = calculate_mean_rahu(
        jd_tt
    )

    ketu_longitude = calculate_ketu(
        rahu_longitude
    )

    return {

        "node_type": "mean",

        "calculation_model": MEAN_NODE_MODEL,

        "julian_day_tt": jd_tt,

        "rahu": {
            "planet": "Rahu",
            "tropical_longitude": rahu_longitude,
            "ecliptic_latitude": 0.0,
            "node_type": "Ascending"
        },

        "ketu": {
            "planet": "Ketu",
            "tropical_longitude": ketu_longitude,
            "ecliptic_latitude": 0.0,
            "node_type": "Descending"
        }
    }


# ============================================================
# 7. PLANETARY RECORD FORMAT
# ============================================================

def calculate_mean_lunar_node_positions(
    utc_datetime
):
    """
    Return Rahu and Ketu in the same record format
    expected by the D1 chart engine.

    Output:
        List containing two planetary records.
    """

    nodes = calculate_mean_lunar_nodes(
        utc_datetime
    )

    results = []

    for node_name in PLANET_NAMES:

        node = nodes[node_name.lower()]

        results.append({

            "planet": node["planet"],

            "tropical_longitude": (
                node["tropical_longitude"]
            ),

            "ecliptic_latitude": (
                node["ecliptic_latitude"]
            ),

            "node_type": node["node_type"],

            "calculation_model": (
                nodes["calculation_model"]
            ),

            "julian_day_tt": (
                nodes["julian_day_tt"]
            )
        })

    return results


# ============================================================
# 8. MANUAL TEST
# ============================================================

if __name__ == "__main__":

    birth_datetime = datetime(
        1978, 9, 14,
        2, 0,
        tzinfo=timezone.utc
    )

    results = calculate_mean_lunar_nodes(
        birth_datetime
    )

    rahu = results["rahu"]
    ketu = results["ketu"]

    print("\nASTROVEDA - MEAN LUNAR NODE ENGINE")

    print("=" * 65)

    print(
        "Calculation Model:",
        results["calculation_model"]
    )

    print(
        "Julian Day TT:",
        f"{results['julian_day_tt']:.8f}"
    )

    print("\nRAHU")

    print("-" * 65)

    print(
        f"Tropical Longitude: "
        f"{rahu['tropical_longitude']:.8f}"
    )

    print("\nKETU")

    print("-" * 65)

    print(
        f"Tropical Longitude: "
        f"{ketu['tropical_longitude']:.8f}"
    )

    difference = (
        ketu["tropical_longitude"]
        - rahu["tropical_longitude"]
    ) % 360.0

    print("\nNODE OPPOSITION")

    print("-" * 65)

    print(
        f"Rahu to Ketu: {difference:.8f} degrees"
    )

    assert abs(difference - 180.0) < 1e-10

    print("\nMEAN LUNAR NODE TEST PASSED")

    print("=" * 65)


# ============================================================
# END OF ASTROVEDA MEAN LUNAR NODE ENGINE
# ============================================================
