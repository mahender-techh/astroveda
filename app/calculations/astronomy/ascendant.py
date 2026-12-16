
# ============================================================
# ASTROVEDA - ASCENDANT ENGINE
# IAU 2006 Precession + IAU 2000A Nutation
# ============================================================

import math
from datetime import timezone

import erfa
from skyfield.api import load


# ------------------------------------------------------------
# CONSTANTS
# ------------------------------------------------------------

J2000_JD = 2451545.0

RAD_TO_DEGREES = 180.0 / math.pi


# ------------------------------------------------------------
# VALIDATE INPUTS
# ------------------------------------------------------------

def validate_ascendant_inputs(
    utc_datetime,
    latitude_degrees,
    longitude_degrees
):

    if utc_datetime.tzinfo is None:
        raise ValueError(
            "Timezone-aware datetime required"
        )

    if not isinstance(latitude_degrees, (int, float)):
        raise TypeError("Latitude must be numeric")

    if not isinstance(longitude_degrees, (int, float)):
        raise TypeError("Longitude must be numeric")

    if not math.isfinite(latitude_degrees):
        raise ValueError("Latitude must be finite")

    if not math.isfinite(longitude_degrees):
        raise ValueError("Longitude must be finite")

    if not -90 <= latitude_degrees <= 90:
        raise ValueError("Invalid latitude")

    if not -180 <= longitude_degrees <= 180:
        raise ValueError("Invalid longitude")


# ------------------------------------------------------------
# CALCULATE OBLIQUITY
# ------------------------------------------------------------

def calculate_obliquity(julian_day_tt):

    jd1 = J2000_JD
    jd2 = julian_day_tt - J2000_JD

    # IAU 2006 mean obliquity
    mean_obliquity = erfa.obl06(
        jd1,
        jd2
    )

    # IAU 2000A nutation adjusted for IAU 2006
    nutation_dpsi, nutation_deps = erfa.nut06a(
        jd1,
        jd2
    )

    true_obliquity = (
        mean_obliquity + nutation_deps
    )

    return {
        "mean_obliquity": mean_obliquity,
        "nutation_longitude": nutation_dpsi,
        "nutation_obliquity": nutation_deps,
        "true_obliquity": true_obliquity
    }


# ------------------------------------------------------------
# CALCULATE ASCENDANT FROM LOCAL SIDEREAL TIME
# ------------------------------------------------------------

def calculate_tropical_ascendant(
    local_sidereal_degrees,
    latitude_degrees,
    obliquity_radians
):

    theta = math.radians(
        local_sidereal_degrees
    )

    latitude = math.radians(
        latitude_degrees
    )

    epsilon = obliquity_radians

    y = math.cos(theta)

    x = -(
        math.sin(epsilon) * math.tan(latitude)
        + math.cos(epsilon) * math.sin(theta)
    )

    ascendant = math.degrees(
        math.atan2(y, x)
    ) % 360.0

    return ascendant


# ------------------------------------------------------------
# MAIN ASCENDANT CALCULATION
# ------------------------------------------------------------

def calculate_ascendant(
    utc_datetime,
    latitude_degrees,
    longitude_degrees,
    mean_ayanamsha=None,
    true_ayanamsha=None
):

    # --------------------------------------------------------
    # 1. Validate inputs
    # --------------------------------------------------------

    validate_ascendant_inputs(
        utc_datetime,
        latitude_degrees,
        longitude_degrees
    )

    utc_datetime = utc_datetime.astimezone(
        timezone.utc
    )

    # --------------------------------------------------------
    # 2. Calculate Julian dates and sidereal time
    # --------------------------------------------------------

    timescale = load.timescale()

    time = timescale.from_datetime(
        utc_datetime
    )

    jd_tt = time.tt
    jd_ut1 = time.ut1

    # Greenwich mean and apparent sidereal time
    gmst_hours = time.gmst
    gast_hours = time.gast

    gmst_degrees = (
        gmst_hours * 15.0
    ) % 360.0

    gast_degrees = (
        gast_hours * 15.0
    ) % 360.0

    # Local sidereal time
    mean_lst = (
        gmst_degrees + longitude_degrees
    ) % 360.0

    true_lst = (
        gast_degrees + longitude_degrees
    ) % 360.0

    # --------------------------------------------------------
    # 3. Calculate mean and true obliquity
    # --------------------------------------------------------

    obliquity_data = calculate_obliquity(
        jd_tt
    )

    # --------------------------------------------------------
    # 4. Calculate Mean Tropical Ascendant
    # --------------------------------------------------------

    mean_tropical_ascendant = (
        calculate_tropical_ascendant(
            local_sidereal_degrees=mean_lst,
            latitude_degrees=latitude_degrees,
            obliquity_radians=(
                obliquity_data["mean_obliquity"]
            )
        )
    )

    # --------------------------------------------------------
    # 5. Calculate True Tropical Ascendant
    # --------------------------------------------------------

    true_tropical_ascendant = (
        calculate_tropical_ascendant(
            local_sidereal_degrees=true_lst,
            latitude_degrees=latitude_degrees,
            obliquity_radians=(
                obliquity_data["true_obliquity"]
            )
        )
    )

    # --------------------------------------------------------
    # 6. Calculate Mean and True Sidereal Ascendant
    # --------------------------------------------------------

    mean_sidereal_ascendant = None
    true_sidereal_ascendant = None

    if mean_ayanamsha is not None:

        mean_sidereal_ascendant = (
            mean_tropical_ascendant
            - mean_ayanamsha
        ) % 360.0

    if true_ayanamsha is not None:

        true_sidereal_ascendant = (
            true_tropical_ascendant
            - true_ayanamsha
        ) % 360.0

    # --------------------------------------------------------
    # 7. Return results
    # --------------------------------------------------------

    return {

        "utc_datetime": utc_datetime.isoformat(),

        "julian_day_tt": jd_tt,

        "julian_day_ut1": jd_ut1,

        "gmst_hours": gmst_hours,

        "gast_hours": gast_hours,

        "mean_local_sidereal_time": mean_lst,

        "true_local_sidereal_time": true_lst,

        "mean_obliquity": (
            obliquity_data["mean_obliquity"]
            * RAD_TO_DEGREES
        ),

        "true_obliquity": (
            obliquity_data["true_obliquity"]
            * RAD_TO_DEGREES
        ),

        "nutation_longitude_arcsec": (
            obliquity_data["nutation_longitude"]
            * RAD_TO_DEGREES * 3600.0
        ),

        "nutation_obliquity_arcsec": (
            obliquity_data["nutation_obliquity"]
            * RAD_TO_DEGREES * 3600.0
        ),

        "mean_tropical_ascendant": (
            mean_tropical_ascendant
        ),

        "true_tropical_ascendant": (
            true_tropical_ascendant
        ),

        # Backward-compatible default
        "tropical_ascendant": (
            true_tropical_ascendant
        ),

        "mean_sidereal_ascendant": (
            mean_sidereal_ascendant
        ),

        "true_sidereal_ascendant": (
            true_sidereal_ascendant
        )
    }


# ------------------------------------------------------------
# END OF ASCENDANT ENGINE
# ------------------------------------------------------------
