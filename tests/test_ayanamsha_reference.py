
# ============================================================
# ASTROVEDA - STANDARD LAHIRI REFERENCE VALIDATION
#
# Independent Reference:
#   Swiss Ephemeris - SE_SIDM_LAHIRI
#
# Modes:
#   Mean - Nutation excluded
#   True - Nutation included
#
# ============================================================

from datetime import datetime, timezone

import pytest

from app.calculations.ayanamsha_engine import (
    get_julian_day_tt,
)

from app.config.calculation_settings import (
    CalculationSettings,
    AyanamshaSystem,
    AyanamshaMode,
)

from app.calculations.ayanamsha_providers import (
    calculate_ayanamsha,
    get_ayanamsha_provider_status,
)


# ============================================================
# 1. TEST DATES
# ============================================================

REFERENCE_DATES = [

    datetime(
        2000, 1, 1, 12, 0,
        tzinfo=timezone.utc
    ),

    datetime(
        1978, 9, 14, 2, 0,
        tzinfo=timezone.utc
    ),

    datetime(
        2020, 1, 1, 0, 0,
        tzinfo=timezone.utc
    ),

    datetime(
        2050, 1, 1, 0, 0,
        tzinfo=timezone.utc
    ),
]


TOLERANCE_ARCSEC = 1.0


# ============================================================
# 2. LOAD SWISS EPHEMERIS
# ============================================================

@pytest.fixture(scope="module")
def swiss_ephemeris():

    try:

        import swisseph as swe

    except (ImportError, OSError) as error:

        pytest.skip(
            "Swiss Ephemeris unavailable: "
            f"{error}"
        )

    required_attributes = [

        "SIDM_LAHIRI",
        "FLG_SWIEPH",
        "FLG_NONUT",
        "get_ayanamsa_ex",
        "set_sid_mode",
    ]

    for attribute in required_attributes:

        if not hasattr(swe, attribute):

            pytest.skip(
                f"Missing Swiss Ephemeris attribute: "
                f"{attribute}"
            )

    # Standard Lahiri mode
    swe.set_sid_mode(
        swe.SIDM_LAHIRI,
        0,
        0,
    )

    return swe


# ============================================================
# 3. SWISS EPHEMERIS REFERENCE CALCULATION
# ============================================================

def calculate_swiss_reference(
    swe,
    utc_datetime,
    mode,
):

    jd_tt = get_julian_day_tt(
        utc_datetime
    )

    flags = swe.FLG_SWIEPH

    if mode == "mean":

        flags |= swe.FLG_NONUT

    elif mode != "true":

        raise ValueError(
            "Mode must be mean or true"
        )

    result = swe.get_ayanamsa_ex(
        jd_tt,
        flags,
    )

    if not isinstance(result, tuple) or len(result) < 2:

        raise RuntimeError(
            "Unexpected Swiss Ephemeris result"
        )

    return {

        "julian_day_tt": jd_tt,

        "ayanamsha_degrees": (
            float(result[1]) % 360.0
        ),

        "mode": mode,

        "reference": "Swiss Ephemeris Standard Lahiri",
    }


# ============================================================
# 4. REFERENCE VALUE RANGE TEST
# ============================================================

@pytest.mark.parametrize(
    "utc_datetime",
    REFERENCE_DATES,
)
def test_swiss_reference_value_range(
    swiss_ephemeris,
    utc_datetime,
):

    result = calculate_swiss_reference(
        swiss_ephemeris,
        utc_datetime,
        "mean",
    )

    value = result["ayanamsha_degrees"]

    assert 20.0 < value < 30.0

    assert 0.0 <= value < 360.0


# ============================================================
# 5. MEAN AND TRUE REFERENCE TEST
# ============================================================

@pytest.mark.parametrize(
    "utc_datetime",
    REFERENCE_DATES,
)
def test_swiss_mean_and_true_modes(
    swiss_ephemeris,
    utc_datetime,
):

    mean_result = calculate_swiss_reference(
        swiss_ephemeris,
        utc_datetime,
        "mean",
    )

    true_result = calculate_swiss_reference(
        swiss_ephemeris,
        utc_datetime,
        "true",
    )

    difference_arcsec = abs(
        true_result["ayanamsha_degrees"]
        - mean_result["ayanamsha_degrees"]
    ) * 3600.0

    assert difference_arcsec < 100.0


# ============================================================
# 6. CHECK ASTROVEDA PROVIDER AVAILABILITY
# ============================================================

def require_standard_lahiri_provider():

    status = get_ayanamsha_provider_status()

    if status.get("standard_lahiri") != "AVAILABLE":

        pytest.skip(
            "Astroveda Standard Lahiri provider "
            "is not implemented yet."
        )


# ============================================================
# 7. ASTROVEDA MEAN LAHIRI COMPARISON
# ============================================================

@pytest.mark.parametrize(
    "utc_datetime",
    REFERENCE_DATES,
)
def test_astroveda_mean_lahiri_against_swiss(
    swiss_ephemeris,
    utc_datetime,
):

    require_standard_lahiri_provider()

    settings = CalculationSettings(

        ayanamsha_system=(
            AyanamshaSystem.STANDARD_LAHIRI
        ),

        ayanamsha_mode=(
            AyanamshaMode.MEAN
        ),
    )

    astroveda_result = calculate_ayanamsha(
        settings,
        utc_datetime,
    )

    swiss_result = calculate_swiss_reference(
        swiss_ephemeris,
        utc_datetime,
        "mean",
    )

    difference_arcsec = abs(
        astroveda_result["ayanamsha_degrees"]
        - swiss_result["ayanamsha_degrees"]
    ) * 3600.0

    assert difference_arcsec <= TOLERANCE_ARCSEC, (

        f"Mean Lahiri mismatch: {utc_datetime}. "

        f"Astroveda: "
        f"{astroveda_result['ayanamsha_degrees']:.10f}. "

        f"Swiss: "
        f"{swiss_result['ayanamsha_degrees']:.10f}. "

        f"Difference: "
        f"{difference_arcsec:.6f} arcsec"
    )


# ============================================================
# 8. ASTROVEDA TRUE LAHIRI COMPARISON
# ============================================================

@pytest.mark.parametrize(
    "utc_datetime",
    REFERENCE_DATES,
)
def test_astroveda_true_lahiri_against_swiss(
    swiss_ephemeris,
    utc_datetime,
):

    require_standard_lahiri_provider()

    settings = CalculationSettings(

        ayanamsha_system=(
            AyanamshaSystem.STANDARD_LAHIRI
        ),

        ayanamsha_mode=(
            AyanamshaMode.TRUE
        ),
    )

    astroveda_result = calculate_ayanamsha(
        settings,
        utc_datetime,
    )

    swiss_result = calculate_swiss_reference(
        swiss_ephemeris,
        utc_datetime,
        "true",
    )

    difference_arcsec = abs(
        astroveda_result["ayanamsha_degrees"]
        - swiss_result["ayanamsha_degrees"]
    ) * 3600.0

    assert difference_arcsec <= TOLERANCE_ARCSEC, (

        f"True Lahiri mismatch: {utc_datetime}. "

        f"Astroveda: "
        f"{astroveda_result['ayanamsha_degrees']:.10f}. "

        f"Swiss: "
        f"{swiss_result['ayanamsha_degrees']:.10f}. "

        f"Difference: "
        f"{difference_arcsec:.6f} arcsec"
    )


# ============================================================
# END OF ASTROVEDA STANDARD LAHIRI REFERENCE TESTS
# ============================================================
