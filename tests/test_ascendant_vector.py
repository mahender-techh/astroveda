
# ============================================================
# ASTROVEDA - INDEPENDENT VECTOR ASCENDANT VALIDATION
# Version 1.1
#
# Independent vector geometry vs production Ascendant engine
# ============================================================

import math
from datetime import datetime, timezone

from skyfield.api import load
import erfa

from app.calculations.astronomy.ascendant import (
    calculate_ascendant
)


# ============================================================
# 1. TEST CONFIGURATION
# ============================================================

# Kothagudem birth details

LATITUDE = 17.5511
LONGITUDE = 80.6178

BIRTH_TIME = datetime(
    1978, 9, 14,
    2, 0,
    tzinfo=timezone.utc
)

# Existing Lahiri test reference values.
# These are test inputs, not independently certified values.

MEAN_AYANAMSHA = 23.5595671
TRUE_AYANAMSHA = 23.5594433

J2000_JD = 2451545.0

# Provisional numerical comparison tolerance
TOLERANCE_ARCSECONDS = 0.01


# ============================================================
# 2. ANGULAR DIFFERENCE
# ============================================================

def angular_difference(angle1, angle2):
    """
    Calculate shortest signed angular difference.

    Result is between -180 and +180 degrees.
    """

    return (
        (angle1 - angle2 + 180.0) % 360.0
    ) - 180.0


def degrees_to_arcseconds(degrees):

    return degrees * 3600.0


# ============================================================
# 3. INDEPENDENT VECTOR ASCENDANT
# ============================================================

def independent_ascendant():
    """
    Calculate tropical Ascendant independently using
    ERFA GAST, ERFA true obliquity and vector geometry.
    """

    # --------------------------------------------------------
    # STEP 1: Calculate astronomical time
    # --------------------------------------------------------

    timescale = load.timescale()

    time = timescale.from_datetime(
        BIRTH_TIME
    )

    jd_tt = time.tt
    jd_ut1 = time.ut1

    # --------------------------------------------------------
    # STEP 2: Independent ERFA GAST
    # --------------------------------------------------------

    gast_radians = erfa.gst06a(
        J2000_JD,
        jd_ut1 - J2000_JD,
        J2000_JD,
        jd_tt - J2000_JD
    )

    gast_degrees = (
        math.degrees(gast_radians)
    ) % 360.0

    # --------------------------------------------------------
    # STEP 3: Calculate mean obliquity
    # --------------------------------------------------------

    mean_obliquity = erfa.obl06(
        J2000_JD,
        jd_tt - J2000_JD
    )

    # --------------------------------------------------------
    # STEP 4: Calculate nutation
    # --------------------------------------------------------

    delta_psi, delta_epsilon = erfa.nut06a(
        J2000_JD,
        jd_tt - J2000_JD
    )

    # True obliquity

    true_obliquity = (
        mean_obliquity + delta_epsilon
    )

    # --------------------------------------------------------
    # STEP 5: Convert to radians
    # --------------------------------------------------------

    theta = (
        gast_radians
        + math.radians(LONGITUDE)
    )

    phi = math.radians(
        LATITUDE
    )

    epsilon = true_obliquity

    # --------------------------------------------------------
    # STEP 6: Independent vector geometry
    # --------------------------------------------------------

    a = (
        math.cos(phi)
        * math.cos(theta)
    )

    b = (
        math.cos(phi)
        * math.sin(theta)
        * math.cos(epsilon)

        + math.sin(phi)
        * math.sin(epsilon)
    )

    tropical_ascendant = (
        math.degrees(
            math.atan2(a, -b)
        )
    ) % 360.0

    # --------------------------------------------------------
    # STEP 7: Return independent results
    # --------------------------------------------------------

    return {

        "julian_day_tt": jd_tt,

        "julian_day_ut1": jd_ut1,

        "gast_degrees": gast_degrees,

        "mean_obliquity_degrees": (
            math.degrees(mean_obliquity)
        ),

        "true_obliquity_degrees": (
            math.degrees(true_obliquity)
        ),

        "nutation_longitude_arcsec": (
            math.degrees(delta_psi) * 3600.0
        ),

        "nutation_obliquity_arcsec": (
            math.degrees(delta_epsilon) * 3600.0
        ),

        "tropical_ascendant": (
            tropical_ascendant
        )
    }


# ============================================================
# 4. PRODUCTION ENGINE CALCULATION
# ============================================================

def production_ascendant():

    return calculate_ascendant(
        utc_datetime=BIRTH_TIME,
        latitude_degrees=LATITUDE,
        longitude_degrees=LONGITUDE,
        mean_ayanamsha=MEAN_AYANAMSHA,
        true_ayanamsha=TRUE_AYANAMSHA
    )


# ============================================================
# 5. PRINT INDEPENDENT REFERENCE
# ============================================================

def print_reference(reference):

    print("\nINDEPENDENT VECTOR REFERENCE")

    print("-" * 70)

    print(
        f"Julian Day TT       : "
        f"{reference['julian_day_tt']:.10f}"
    )

    print(
        f"Julian Day UT1      : "
        f"{reference['julian_day_ut1']:.10f}"
    )

    print(
        f"GAST                : "
        f"{reference['gast_degrees']:.10f}"
    )

    print(
        f"Mean Obliquity      : "
        f"{reference['mean_obliquity_degrees']:.10f}"
    )

    print(
        f"True Obliquity      : "
        f"{reference['true_obliquity_degrees']:.10f}"
    )

    print(
        f"Tropical Ascendant  : "
        f"{reference['tropical_ascendant']:.10f}"
    )


# ============================================================
# 6. PRINT PRODUCTION RESULTS
# ============================================================

def print_production(production):

    print("\nPRODUCTION ASCENDANT ENGINE")

    print("-" * 70)

    print(
        f"Mean Tropical       : "
        f"{production['mean_tropical_ascendant']:.10f}"
    )

    print(
        f"True Tropical       : "
        f"{production['true_tropical_ascendant']:.10f}"
    )

    print(
        f"Mean Sidereal       : "
        f"{production['mean_sidereal_ascendant']:.10f}"
    )

    print(
        f"True Sidereal       : "
        f"{production['true_sidereal_ascendant']:.10f}"
    )


# ============================================================
# 7. VALIDATE GAST
# ============================================================

def validate_gast(reference, production):

    difference = angular_difference(
        reference["gast_degrees"],
        production["gast_hours"] * 15.0
    )

    error_arcseconds = degrees_to_arcseconds(
        difference
    )

    print("\nGAST VALIDATION")

    print("-" * 70)

    print(
        f"Independent GAST : "
        f"{reference['gast_degrees']:.10f}"
    )

    print(
        f"Production GAST  : "
        f"{(production['gast_hours'] * 15.0) % 360.0:.10f}"
    )

    print(
        f"Difference       : "
        f"{error_arcseconds:.8f} arcseconds"
    )

    assert abs(error_arcseconds) < 0.01, (
        "GAST validation failed"
    )

    print("GAST VALIDATION PASSED")


# ============================================================
# 8. VALIDATE TRUE TROPICAL ASCENDANT
# ============================================================

def validate_true_tropical(reference, production):

    difference = angular_difference(
        reference["tropical_ascendant"],
        production["true_tropical_ascendant"]
    )

    error_arcseconds = degrees_to_arcseconds(
        difference
    )

    print("\nTRUE TROPICAL ASCENDANT VALIDATION")

    print("-" * 70)

    print(
        f"Independent Vector : "
        f"{reference['tropical_ascendant']:.10f}"
    )

    print(
        f"Production Engine  : "
        f"{production['true_tropical_ascendant']:.10f}"
    )

    print(
        f"Difference         : "
        f"{error_arcseconds:.8f} arcseconds"
    )

    assert abs(error_arcseconds) < TOLERANCE_ARCSECONDS, (
        "True tropical Ascendant validation failed"
    )

    print("TRUE TROPICAL ASCENDANT VALIDATION PASSED")


# ============================================================
# 9. VALIDATE MEAN SIDEREAL ASCENDANT
# ============================================================

def validate_mean_sidereal(production):

    expected = (
        production["mean_tropical_ascendant"]
        - MEAN_AYANAMSHA
    ) % 360.0

    difference = angular_difference(
        expected,
        production["mean_sidereal_ascendant"]
    )

    error_arcseconds = degrees_to_arcseconds(
        difference
    )

    print("\nMEAN SIDEREAL ASCENDANT VALIDATION")

    print("-" * 70)

    print(
        f"Expected : {expected:.10f}"
    )

    print(
        f"Actual   : "
        f"{production['mean_sidereal_ascendant']:.10f}"
    )

    print(
        f"Error    : {error_arcseconds:.8f} arcseconds"
    )

    assert abs(error_arcseconds) < TOLERANCE_ARCSECONDS

    print("MEAN SIDEREAL ASCENDANT VALIDATION PASSED")


# ============================================================
# 10. VALIDATE TRUE SIDEREAL ASCENDANT
# ============================================================

def validate_true_sidereal(reference, production):

    expected = (
        reference["tropical_ascendant"]
        - TRUE_AYANAMSHA
    ) % 360.0

    difference = angular_difference(
        expected,
        production["true_sidereal_ascendant"]
    )

    error_arcseconds = degrees_to_arcseconds(
        difference
    )

    print("\nTRUE SIDEREAL ASCENDANT VALIDATION")

    print("-" * 70)

    print(
        f"Expected : {expected:.10f}"
    )

    print(
        f"Actual   : "
        f"{production['true_sidereal_ascendant']:.10f}"
    )

    print(
        f"Error    : {error_arcseconds:.8f} arcseconds"
    )

    assert abs(error_arcseconds) < TOLERANCE_ARCSECONDS

    print("TRUE SIDEREAL ASCENDANT VALIDATION PASSED")


# ============================================================
# 11. MAIN TEST
# ============================================================

def main():

    print("\n" + "=" * 70)

    print("ASTROVEDA - VECTOR ASCENDANT VALIDATION")

    print("=" * 70)

    print("Birth UTC:", BIRTH_TIME.isoformat())

    print("Latitude :", LATITUDE)

    print("Longitude:", LONGITUDE)

    # Independent calculation

    reference = independent_ascendant()

    # Production calculation

    production = production_ascendant()

    # Display results

    print_reference(reference)

    print_production(production)

    # Run validations

    validate_gast(
        reference,
        production
    )

    validate_true_tropical(
        reference,
        production
    )

    validate_mean_sidereal(
        production
    )

    validate_true_sidereal(
        reference,
        production
    )

    print("\n" + "=" * 70)

    print("ALL ASCENDANT VECTOR TESTS PASSED")

    print("=" * 70)


# ============================================================
# ENTRY POINT
# ============================================================

if __name__ == "__main__":

    main()


# ============================================================
# END OF ASTROVEDA VECTOR ASCENDANT TEST
# ============================================================
