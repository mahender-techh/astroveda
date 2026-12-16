
# ============================================================
# ASTROVEDA - LAHIRI AYANAMSHA ENGINE
# IAU 2006 Precession + IAU 2000A Nutation
# ============================================================

from datetime import timezone

import erfa
from skyfield.api import load


# ------------------------------------------------------------
# J2000 REFERENCE
# ------------------------------------------------------------

J2000_JD = 2451545.0

J2000_LAHIRI_MEAN = (
    23 + 51 / 60 + 25.5324 / 3600
)

ARCSEC_TO_DEGREES = 1.0 / 3600.0
RAD_TO_ARCSEC = 180.0 * 3600.0 / 3.141592653589793


# ------------------------------------------------------------
# JULIAN DAY TT
# ------------------------------------------------------------

def get_julian_day_tt(utc_datetime):

    if utc_datetime.tzinfo is None:
        raise ValueError(
            "Timezone-aware datetime required"
        )

    utc_datetime = utc_datetime.astimezone(
        timezone.utc
    )

    timescale = load.timescale()

    skyfield_time = timescale.from_datetime(
        utc_datetime
    )

    return skyfield_time.tt


# ------------------------------------------------------------
# NUTATION - IAU 2000A ADJUSTED FOR IAU 2006
# ------------------------------------------------------------

def calculate_nutation(jd_tt):

    dpsi, deps = erfa.nut06a(
        J2000_JD,
        jd_tt - J2000_JD
    )

    return {
        "longitude_radians": dpsi,
        "obliquity_radians": deps,
        "longitude_arcsec": dpsi * RAD_TO_ARCSEC,
        "obliquity_arcsec": deps * RAD_TO_ARCSEC
    }


# ------------------------------------------------------------
# MEAN LAHIRI AYANAMSHA
# ------------------------------------------------------------

def calculate_mean_lahiri(jd_tt):

    t = (jd_tt - J2000_JD) / 36525.0

    # IAU 2006-compatible general precession
    # Polynomial in arcseconds from J2000.
    precession_arcsec = (
        5028.796195 * t
        + 1.1054348 * t**2
        - 0.00007964 * t**3
        - 0.000023857 * t**4
        - 0.0000000383 * t**5
    )

    mean_ayanamsha = (
        J2000_LAHIRI_MEAN
        + precession_arcsec * ARCSEC_TO_DEGREES
    ) % 360.0

    return mean_ayanamsha


# ------------------------------------------------------------
# MEAN AND TRUE LAHIRI AYANAMSHA
# ------------------------------------------------------------

def calculate_lahiri_ayanamshas(utc_datetime):

    jd_tt = get_julian_day_tt(
        utc_datetime
    )

    mean_ayanamsha = calculate_mean_lahiri(
        jd_tt
    )

    nutation = calculate_nutation(
        jd_tt
    )

    # True ayanamsha = Mean ayanamsha + nutation in longitude
    true_ayanamsha = (
        mean_ayanamsha
        + nutation["longitude_arcsec"] / 3600.0
    ) % 360.0

    return {
        "mean": mean_ayanamsha,
        "true": true_ayanamsha,
        "nutation_arcsec": (
            nutation["longitude_arcsec"]
        ),
        "nutation_obliquity_arcsec": (
            nutation["obliquity_arcsec"]
        ),
        "julian_day_tt": jd_tt,
        "precession_model": "IAU 2006",
        "nutation_model": "IAU 2000A adjusted for IAU 2006"
    }


# ------------------------------------------------------------
# SINGLE AYANAMSHA VALUE
# ------------------------------------------------------------

def calculate_lahiri_ayanamsha(
    utc_datetime,
    mode="mean"
):

    if mode not in ("mean", "true"):
        raise ValueError(
            "Mode must be 'mean' or 'true'"
        )

    results = calculate_lahiri_ayanamshas(
        utc_datetime
    )

    return results[mode]


# ------------------------------------------------------------
# TROPICAL TO SIDEREAL LONGITUDE
# ------------------------------------------------------------

def calculate_sidereal_longitude(
    tropical_longitude,
    ayanamsha
):

    return (
        tropical_longitude - ayanamsha
    ) % 360.0


# ------------------------------------------------------------
# END OF AYANAMSHA ENGINE
# ------------------------------------------------------------
