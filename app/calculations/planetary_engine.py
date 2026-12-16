
# ============================================================
# ASTROVEDA - PLANETARY POSITION ENGINE
# JPL DE440s + IAU 2006/2000A
# ============================================================

import numpy as np
import erfa

from skyfield.api import load


# ------------------------------------------------------------
# CONFIGURATION
# ------------------------------------------------------------

EPHEMERIS_PATH = "data/raw/de440s.bsp"

J2000_JD = 2451545.0

PLANET_TARGETS = {
    "Sun": 10,
    "Moon": 301,
    "Mercury": 199,
    "Venus": 299,
    "Mars": 4,
    "Jupiter": 5,
    "Saturn": 6
}


# ------------------------------------------------------------
# LOAD EPHEMERIS
# ------------------------------------------------------------

def load_ephemeris():

    return load(EPHEMERIS_PATH)


# ------------------------------------------------------------
# NORMALIZE LONGITUDE
# ------------------------------------------------------------

def normalize_longitude(longitude):

    return longitude % 360.0


# ------------------------------------------------------------
# CARTESIAN TO ECLIPTIC COORDINATES
# ------------------------------------------------------------

def cartesian_to_ecliptic(vector):

    x, y, z = vector

    distance = np.sqrt(
        x*x + y*y + z*z
    )

    longitude = np.degrees(
        np.arctan2(y, x)
    ) % 360.0

    latitude = np.degrees(
        np.arctan2(
            z,
            np.sqrt(x*x + y*y)
        )
    )

    return longitude, latitude, distance


# ------------------------------------------------------------
# CALCULATE MEAN AND TRUE ECLIPTIC POSITIONS
# ------------------------------------------------------------

def calculate_planet_positions(
    ephemeris,
    utc_datetime,
    coordinate_mode="true"
):

    if coordinate_mode not in ("mean", "true"):
        raise ValueError(
            "coordinate_mode must be 'mean' or 'true'"
        )

    if utc_datetime.tzinfo is None:
        raise ValueError(
            "Timezone-aware datetime required"
        )

    timescale = load.timescale()

    time = timescale.from_datetime(
        utc_datetime
    )

    earth = ephemeris["earth"]

    # Two-part Julian Date in TT
    jd1 = J2000_JD
    jd2 = time.tt - J2000_JD

    # --------------------------------------------------------
    # IAU 2006 MEAN ECLIPTIC MATRIX
    # --------------------------------------------------------

    mean_ecliptic_matrix = erfa.ecm06(
        jd1,
        jd2
    )

    # --------------------------------------------------------
    # IAU 2006/2000A TRUE EQUATOR MATRIX
    # --------------------------------------------------------

    true_equator_matrix = erfa.pnm06a(
        jd1,
        jd2
    )

    # Mean obliquity
    mean_obliquity = erfa.obl06(
        jd1,
        jd2
    )

    # Nutation
    dpsi, deps = erfa.nut06a(
        jd1,
        jd2
    )

    # True obliquity
    true_obliquity = (
        mean_obliquity + deps
    )

    # Rotate true equator coordinates into true ecliptic
    c = np.cos(-true_obliquity)
    s = np.sin(-true_obliquity)

    rotation_x = np.array([
        [1.0, 0.0, 0.0],
        [0.0, c, -s],
        [0.0, s, c]
    ])

    true_ecliptic_matrix = (
        rotation_x @ true_equator_matrix
    )

    results = []

    # --------------------------------------------------------
    # PLANET LOOP
    # --------------------------------------------------------

    for planet, target_id in PLANET_TARGETS.items():

        observation = earth.at(time).observe(
            ephemeris[target_id]
        )

        apparent = observation.apparent()

        # Apparent geocentric position in the ICRS frame
        icrs_vector = np.asarray(
            apparent.position.au,
            dtype=float
        )

        # Mean ecliptic coordinates
        mean_vector = (
            mean_ecliptic_matrix @ icrs_vector
        )

        mean_lon, mean_lat, distance = (
            cartesian_to_ecliptic(mean_vector)
        )

        # True ecliptic coordinates
        true_vector = (
            true_ecliptic_matrix @ icrs_vector
        )

        true_lon, true_lat, true_distance = (
            cartesian_to_ecliptic(true_vector)
        )

        selected_longitude = (
            mean_lon
            if coordinate_mode == "mean"
            else true_lon
        )

        selected_latitude = (
            mean_lat
            if coordinate_mode == "mean"
            else true_lat
        )

        results.append({

            "planet": planet,

            # Selected coordinate mode
            "tropical_longitude": (
                selected_longitude
            ),

            "ecliptic_latitude": (
                selected_latitude
            ),

            "distance_au": distance,

            # Explicit mean coordinates
            "mean_tropical_longitude": (
                mean_lon
            ),

            "mean_ecliptic_latitude": (
                mean_lat
            ),

            # Explicit true coordinates
            "true_tropical_longitude": (
                true_lon
            ),

            "true_ecliptic_latitude": (
                true_lat
            ),

            "coordinate_mode": coordinate_mode,

            "nutation_longitude_radians": dpsi,

            "nutation_obliquity_radians": deps
        })

    return results


# ------------------------------------------------------------
# END OF PLANETARY ENGINE
# ------------------------------------------------------------
