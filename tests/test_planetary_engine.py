
# ============================================================
# ASTROVEDA - PLANETARY ENGINE TESTS
# JPL DE440s + IAU 2006/2000A
# ============================================================

from datetime import datetime, timezone

import pytest

from app.calculations.planetary_engine import (
    load_ephemeris,
    calculate_planet_positions
)


# ============================================================
# 1. TEST CONFIGURATION
# ============================================================

BIRTH_TIME = datetime(
    1978, 9, 14,
    2, 0,
    tzinfo=timezone.utc
)

EXPECTED_PLANETS = [
    "Sun",
    "Moon",
    "Mercury",
    "Venus",
    "Mars",
    "Jupiter",
    "Saturn"
]


# ============================================================
# 2. PYTEST FIXTURES
# ============================================================

@pytest.fixture(scope="module")
def ephemeris():

    return load_ephemeris()


@pytest.fixture(scope="module")
def mean_results(ephemeris):

    return calculate_planet_positions(
        ephemeris=ephemeris,
        utc_datetime=BIRTH_TIME,
        coordinate_mode="mean"
    )


@pytest.fixture(scope="module")
def true_results(ephemeris):

    return calculate_planet_positions(
        ephemeris=ephemeris,
        utc_datetime=BIRTH_TIME,
        coordinate_mode="true"
    )


# ============================================================
# 3. PLANET COUNT
# ============================================================

def test_planet_count(mean_results, true_results):

    assert len(mean_results) == 7
    assert len(true_results) == 7


# ============================================================
# 4. PLANET NAMES
# ============================================================

def test_planet_names(mean_results, true_results):

    assert [
        planet["planet"]
        for planet in mean_results
    ] == EXPECTED_PLANETS

    assert [
        planet["planet"]
        for planet in true_results
    ] == EXPECTED_PLANETS


# ============================================================
# 5. COORDINATE VALIDATION
# ============================================================

@pytest.mark.parametrize(
    "coordinate_mode",
    ["mean", "true"]
)
def test_coordinate_ranges(
    ephemeris,
    coordinate_mode
):

    results = calculate_planet_positions(
        ephemeris=ephemeris,
        utc_datetime=BIRTH_TIME,
        coordinate_mode=coordinate_mode
    )

    for planet in results:

        longitude = planet["tropical_longitude"]
        latitude = planet["ecliptic_latitude"]
        distance = planet["distance_au"]

        assert 0.0 <= longitude < 360.0

        assert -90.0 <= latitude <= 90.0

        assert distance > 0.0


# ============================================================
# 6. MEAN AND TRUE COORDINATES
# ============================================================

def test_mean_and_true_coordinates(
    mean_results,
    true_results
):

    assert len(mean_results) == len(true_results)

    for mean_planet, true_planet in zip(
        mean_results,
        true_results
    ):

        assert (
            mean_planet["planet"]
            == true_planet["planet"]
        )

        assert (
            0.0 <= mean_planet["mean_tropical_longitude"] < 360.0
        )

        assert (
            0.0 <= true_planet["true_tropical_longitude"] < 360.0
        )

        assert -90.0 <= (
            mean_planet["mean_ecliptic_latitude"]
        ) <= 90.0

        assert -90.0 <= (
            true_planet["true_ecliptic_latitude"]
        ) <= 90.0


# ============================================================
# 7. SELECTED COORDINATE MODE
# ============================================================

def test_mean_coordinate_mode(mean_results):

    for planet in mean_results:

        assert planet["coordinate_mode"] == "mean"

        assert planet["tropical_longitude"] == pytest.approx(
            planet["mean_tropical_longitude"],
            abs=1e-10
        )

        assert planet["ecliptic_latitude"] == pytest.approx(
            planet["mean_ecliptic_latitude"],
            abs=1e-10
        )


def test_true_coordinate_mode(true_results):

    for planet in true_results:

        assert planet["coordinate_mode"] == "true"

        assert planet["tropical_longitude"] == pytest.approx(
            planet["true_tropical_longitude"],
            abs=1e-10
        )

        assert planet["ecliptic_latitude"] == pytest.approx(
            planet["true_ecliptic_latitude"],
            abs=1e-10
        )


# ============================================================
# 8. DISTANCE VALIDATION
# ============================================================

def test_planetary_distances(mean_results, true_results):

    for planet in mean_results + true_results:

        assert planet["distance_au"] > 0.0

        assert planet["distance_au"] < 100.0


# ============================================================
# 9. INVALID COORDINATE MODE
# ============================================================

def test_invalid_coordinate_mode_rejected(ephemeris):

    with pytest.raises(ValueError):

        calculate_planet_positions(
            ephemeris=ephemeris,
            utc_datetime=BIRTH_TIME,
            coordinate_mode="invalid"
        )


# ============================================================
# 10. TIMEZONE VALIDATION
# ============================================================

def test_timezone_naive_datetime_rejected(ephemeris):

    naive_datetime = datetime(
        1978, 9, 14,
        2, 0
    )

    with pytest.raises(ValueError):

        calculate_planet_positions(
            ephemeris=ephemeris,
            utc_datetime=naive_datetime,
            coordinate_mode="mean"
        )


# ============================================================
# END OF PLANETARY ENGINE TESTS
# ============================================================
