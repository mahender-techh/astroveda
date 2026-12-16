
# ============================================================
# ASTROVEDA - INDEPENDENT PLANETARY REFERENCE VALIDATION
#
# Local Engine:
#   Skyfield + JPL DE440s + ERFA
#
# Independent Reference:
#   NASA/JPL Horizons API
#
# Reference Quantity:
#   45 - Inertial Frame Apparent RA and DEC
#
# Observer:
#   Earth Geocenter (500@399)
#
# Birth Date:
#   14 September 1978, 02:00 UTC
#
# ============================================================

import csv
import io
import math
import os
import re
import ssl
from datetime import datetime, timezone
from urllib.parse import urlencode
from urllib.request import Request, urlopen

import certifi
import numpy as np
import pytest
import erfa

from skyfield.api import load

from app.calculations.planetary_engine import (
    load_ephemeris,
    calculate_planet_positions
)


# ============================================================
# 1. CONFIGURATION
# ============================================================

BIRTH_TIME = datetime(
    1978, 9, 14,
    2, 0,
    tzinfo=timezone.utc
)


HORIZONS_API = (
    "https://ssd.jpl.nasa.gov/api/horizons.api"
)


EARTH_GEOCENTER = "500@399"

# Provisional engineering tolerance.
# This is not an official accuracy specification.

TOLERANCE_ARCSEC = 5.0

# External requests run only when explicitly enabled.

RUN_REFERENCE_TESTS = (
    os.getenv("ASTROVEDA_RUN_REFERENCE_TESTS") == "1"
)


# ============================================================
# 2. PLANET TARGET CONFIGURATION
# ============================================================

REFERENCE_TARGETS = {

    "Sun": "10",

    "Moon": "301",

    "Mercury": "199",

    "Venus": "299",

    "Mars": "4",

    "Jupiter": "5",

    "Saturn": "6"
}


# ============================================================
# 3. TIME CONFIGURATION
# ============================================================

def get_julian_day_tt():

    timescale = load.timescale()

    time = timescale.from_datetime(
        BIRTH_TIME
    )

    return float(time.tt)


# ============================================================
# 4. SSL CONTEXT
# ============================================================

def get_ssl_context():

    return ssl.create_default_context(
        cafile=certifi.where()
    )


# ============================================================
# 5. FETCH JPL HORIZONS REFERENCE POSITION
# ============================================================

def fetch_horizons_position(target_id):
    """
    Fetch apparent geocentric ICRF coordinates
    from NASA/JPL Horizons.

    Quantity 45:
        Inertial Frame Apparent RA and DEC.

    Center:
        500@399 = Earth geocenter.

    Input time:
        UTC.

    Output:
        RA and DEC in decimal degrees.
    """

    params = {

        "format": "text",

        "COMMAND": f"'{target_id}'",

        "OBJ_DATA": "NO",

        "MAKE_EPHEM": "YES",

        "EPHEM_TYPE": "OBSERVER",

        "CENTER": f"'{EARTH_GEOCENTER}'",

        "TLIST": f"'{BIRTH_TIME.strftime('%Y-%m-%d %H:%M')}'",

        "TLIST_TYPE": "CAL",

        "TIME_TYPE": "UT",

        "CAL_FORMAT": "JD",

        "ANG_FORMAT": "DEG",

        "QUANTITIES": "'45'",

        "CSV_FORMAT": "YES",

        "EXTRA_PREC": "YES"
    }

    url = (
        HORIZONS_API
        + "?"
        + urlencode(params)
    )

    request = Request(
        url,
        headers={
            "User-Agent": "Astroveda-Reference-Validation/1.0"
        }
    )

    ssl_context = get_ssl_context()

    try:

        with urlopen(
            request,
            timeout=60,
            context=ssl_context
        ) as response:

            raw_data = response.read().decode(
                "utf-8"
            )

    except Exception as error:

        raise RuntimeError(
            f"Horizons request failed for target "
            f"{target_id}: {error}"
        ) from error

    # --------------------------------------------------------
    # Check Horizons response
    # --------------------------------------------------------

    if "$$SOE" not in raw_data:

        raise RuntimeError(
            f"Horizons returned no ephemeris data "
            f"for target {target_id}.\n"
            f"Response:\n{raw_data[:1500]}"
        )

    if "$$EOE" not in raw_data:

        raise RuntimeError(
            "Incomplete Horizons response"
        )

    data_section = (
        raw_data
        .split("$$SOE", 1)[1]
        .split("$$EOE", 1)[0]
        .strip()
    )

    rows = list(
        csv.reader(
            io.StringIO(data_section)
        )
    )

    if not rows:

        raise RuntimeError(
            "Horizons returned an empty CSV table"
        )

    # --------------------------------------------------------
    # Parse numeric values
    # --------------------------------------------------------

    row = rows[0]

    numeric_values = []

    for field in row:

        field = field.strip()

        try:

            numeric_values.append(
                float(field)
            )

        except ValueError:

            # Ignore non-numeric fields.
            # Horizons may include formatting markers.

            continue

    # Expected first three numeric fields:
    #
    # Julian Day
    # Apparent RA
    # Apparent DEC

    if len(numeric_values) < 3:

        raise RuntimeError(
            f"Unable to parse Horizons CSV row: {row}"
        )

    returned_jd = numeric_values[0]

    ra_degrees = numeric_values[1]

    dec_degrees = numeric_values[2]

    # --------------------------------------------------------
    # Validate reference coordinates
    # --------------------------------------------------------

    if not 0.0 <= ra_degrees < 360.0:

        raise ValueError(
            f"Invalid Horizons RA: {ra_degrees}"
        )

    if not -90.0 <= dec_degrees <= 90.0:

        raise ValueError(
            f"Invalid Horizons DEC: {dec_degrees}"
        )

    return {

        "target_id": target_id,

        "julian_day": returned_jd,

        "ra_degrees": ra_degrees,

        "dec_degrees": dec_degrees
    }


# ============================================================
# 6. ASTROVEDA ECLIPTIC TO ICRF TRANSFORMATION
# ============================================================

def ecliptic_to_icrf(
    longitude_degrees,
    latitude_degrees,
    coordinate_mode,
    julian_day_tt
):
    """
    Reverse the exact coordinate matrix used by
    planetary_engine.py.

    This allows the calculated apparent direction
    to be compared with Horizons ICRF RA/DEC.
    """

    longitude = math.radians(
        longitude_degrees
    )

    latitude = math.radians(
        latitude_degrees
    )

    # Ecliptic unit vector.

    ecliptic_vector = np.array([

        math.cos(latitude) * math.cos(longitude),

        math.cos(latitude) * math.sin(longitude),

        math.sin(latitude)
    ])

    # Two-part Julian Date.

    jd1 = 2451545.0

    jd2 = julian_day_tt - jd1

    # --------------------------------------------------------
    # MEAN ECLIPTIC MATRIX
    # --------------------------------------------------------

    if coordinate_mode == "mean":

        forward_matrix = erfa.ecm06(
            jd1,
            jd2
        )

    # --------------------------------------------------------
    # TRUE ECLIPTIC MATRIX
    # --------------------------------------------------------

    elif coordinate_mode == "true":

        true_equator_matrix = erfa.pnm06a(
            jd1,
            jd2
        )

        mean_obliquity = erfa.obl06(
            jd1,
            jd2
        )

        _, nutation_obliquity = erfa.nut06a(
            jd1,
            jd2
        )

        true_obliquity = (
            mean_obliquity
            + nutation_obliquity
        )

        c = math.cos(-true_obliquity)

        s = math.sin(-true_obliquity)

        rotation_x = np.array([

            [1.0, 0.0, 0.0],

            [0.0, c, -s],

            [0.0, s, c]
        ])

        forward_matrix = (
            rotation_x @ true_equator_matrix
        )

    else:

        raise ValueError(
            "coordinate_mode must be mean or true"
        )

    # Reverse the forward rotation.

    icrf_vector = (
        forward_matrix.T @ ecliptic_vector
    )

    x, y, z = icrf_vector

    ra = math.degrees(
        math.atan2(y, x)
    ) % 360.0

    dec = math.degrees(
        math.atan2(
            z,
            math.sqrt(x*x + y*y)
        )
    )

    return {

        "ra_degrees": ra,

        "dec_degrees": dec
    }


# ============================================================
# 7. ANGULAR SEPARATION
# ============================================================

def calculate_angular_separation_arcsec(
    ra1,
    dec1,
    ra2,
    dec2
):
    """
    Calculate angular separation between two
    celestial directions.

    Returns arcseconds.
    """

    ra1 = math.radians(ra1)

    dec1 = math.radians(dec1)

    ra2 = math.radians(ra2)

    dec2 = math.radians(dec2)

    vector1 = np.array([

        math.cos(dec1) * math.cos(ra1),

        math.cos(dec1) * math.sin(ra1),

        math.sin(dec1)
    ])

    vector2 = np.array([

        math.cos(dec2) * math.cos(ra2),

        math.cos(dec2) * math.sin(ra2),

        math.sin(dec2)
    ])

    dot_product = np.clip(
        np.dot(vector1, vector2),
        -1.0,
        1.0
    )

    angle = math.acos(
        dot_product
    )

    return (
        math.degrees(angle) * 3600.0
    )


# ============================================================
# 8. PYTEST FIXTURES
# ============================================================

@pytest.fixture(scope="module")
def ephemeris():

    return load_ephemeris()


@pytest.fixture(scope="module")
def julian_day_tt():

    return get_julian_day_tt()


@pytest.fixture(scope="module")
def astroveda_results(ephemeris):

    return calculate_planet_positions(

        ephemeris=ephemeris,

        utc_datetime=BIRTH_TIME,

        coordinate_mode="true"
    )


# ============================================================
# 9. REFERENCE PLANET COMPARISON
# ============================================================

@pytest.mark.skipif(
    not RUN_REFERENCE_TESTS,
    reason=(
        "External Horizons tests disabled. "
        "Set ASTROVEDA_RUN_REFERENCE_TESTS=1."
    )
)
@pytest.mark.parametrize(
    "planet",
    list(REFERENCE_TARGETS.keys())
)
def test_planetary_positions_against_horizons(
    planet,
    astroveda_results,
    julian_day_tt
):

    # --------------------------------------------------------
    # Get Astroveda result
    # --------------------------------------------------------

    astroveda_planet = next(

        record
        for record in astroveda_results

        if record["planet"] == planet
    )

    # --------------------------------------------------------
    # Get independent Horizons result
    # --------------------------------------------------------

    reference = fetch_horizons_position(
        target_id=REFERENCE_TARGETS[planet]
    )

    # --------------------------------------------------------
    # Convert Astroveda ecliptic coordinates to ICRF
    # --------------------------------------------------------

    astroveda_icrf = ecliptic_to_icrf(

        longitude_degrees=(
            astroveda_planet[
                "true_tropical_longitude"
            ]
        ),

        latitude_degrees=(
            astroveda_planet[
                "true_ecliptic_latitude"
            ]
        ),

        coordinate_mode="true",

        julian_day_tt=julian_day_tt
    )

    # --------------------------------------------------------
    # Calculate angular difference
    # --------------------------------------------------------

    difference_arcsec = (
        calculate_angular_separation_arcsec(

            astroveda_icrf["ra_degrees"],

            astroveda_icrf["dec_degrees"],

            reference["ra_degrees"],

            reference["dec_degrees"]
        )
    )

    print(
        f"\n{planet:10} | "
        f"Astroveda RA: "
        f"{astroveda_icrf['ra_degrees']:.8f} | "
        f"Horizons RA: "
        f"{reference['ra_degrees']:.8f} | "
        f"Difference: "
        f"{difference_arcsec:.6f} arcsec"
    )

    # --------------------------------------------------------
    # Compare returned Julian Date
    # --------------------------------------------------------

    expected_jd_utc = 2443765.583333333

    assert abs(
        reference["julian_day"] - expected_jd_utc
    ) < 0.00001, (
        "Horizons returned an unexpected Julian Date"
    )

    # --------------------------------------------------------
    # Accuracy assertion
    # --------------------------------------------------------

    assert difference_arcsec <= TOLERANCE_ARCSEC, (

        f"{planet} angular difference "
        f"{difference_arcsec:.6f} arcsec "
        f"exceeds tolerance "
        f"{TOLERANCE_ARCSEC:.3f} arcsec"
    )


# ============================================================
# 10. LOCAL CONFIGURATION TESTS
# ============================================================

def test_reference_target_configuration():

    assert len(REFERENCE_TARGETS) == 7

    assert list(REFERENCE_TARGETS.keys()) == [

        "Sun",

        "Moon",

        "Mercury",

        "Venus",

        "Mars",

        "Jupiter",

        "Saturn"
    ]


def test_angular_separation_zero():

    difference = calculate_angular_separation_arcsec(

        100.0,

        20.0,

        100.0,

        20.0
    )

    assert difference == pytest.approx(
        0.0,
        abs=1e-8
    )


def test_angular_separation_wraparound():

    difference = calculate_angular_separation_arcsec(

        359.999,

        0.0,

        0.001,

        0.0
    )

    assert difference == pytest.approx(

        7.2,

        abs=0.001
    )


# ============================================================
# END OF ASTROVEDA REFERENCE VALIDATION
# ============================================================
