
# ============================================================
# ASTROVEDA - INDEPENDENT GAST VALIDATION
# Skyfield vs ERFA IAU 2006/2000A
# ============================================================

import math
from datetime import datetime, timezone

import erfa
from skyfield.api import load


def normalize_angle_difference(angle):
    """Return angular difference between -180 and +180 degrees."""

    return (angle + 180.0) % 360.0 - 180.0


def main():

    # --------------------------------------------------------
    # 1. Birth date: 14 September 1978, 07:30 AM IST
    # --------------------------------------------------------

    utc_datetime = datetime(
        1978, 9, 14,
        2, 0,
        tzinfo=timezone.utc
    )

    # --------------------------------------------------------
    # 2. Calculate time using Skyfield
    # --------------------------------------------------------

    timescale = load.timescale()

    time = timescale.from_datetime(
        utc_datetime
    )

    jd_tt = time.tt
    jd_ut1 = time.ut1

    skyfield_gast_hours = time.gast

    skyfield_gast_degrees = (
        skyfield_gast_hours * 15.0
    ) % 360.0

    # --------------------------------------------------------
    # 3. Independent ERFA GAST calculation
    # --------------------------------------------------------

    j2000 = 2451545.0

    erfa_gast_radians = erfa.gst06a(
        j2000,
        jd_ut1 - j2000,
        j2000,
        jd_tt - j2000
    )

    erfa_gast_degrees = (
        math.degrees(erfa_gast_radians)
    ) % 360.0

    # --------------------------------------------------------
    # 4. Calculate difference
    # --------------------------------------------------------

    difference = normalize_angle_difference(
        skyfield_gast_degrees - erfa_gast_degrees
    )

    error_arcseconds = difference * 3600.0

    # --------------------------------------------------------
    # 5. Display results
    # --------------------------------------------------------

    print("\nASTROVEDA - INDEPENDENT GAST VALIDATION")

    print("=" * 65)

    print("UTC Date:", utc_datetime.isoformat())

    print(f"Julian Day TT  : {jd_tt:.9f}")
    print(f"Julian Day UT1 : {jd_ut1:.9f}")

    print("-" * 65)

    print(
        f"Skyfield GAST : "
        f"{skyfield_gast_degrees:.10f} degrees"
    )

    print(
        f"ERFA GAST     : "
        f"{erfa_gast_degrees:.10f} degrees"
    )

    print(
        f"Difference    : "
        f"{error_arcseconds:.6f} arcseconds"
    )

    print("=" * 65)

    # Provisional numerical consistency check.
    # Review the measured difference before tightening this.
    assert abs(error_arcseconds) < 1.0, (
        "Skyfield and ERFA GAST differ by more than "
        "the provisional 1-arcsecond tolerance"
    )

    print("\nGAST VALIDATION PASSED")


if __name__ == "__main__":
    main()
