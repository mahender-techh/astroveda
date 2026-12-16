
# ============================================================
# ASTROVEDA - CALCULATION BACKEND TESTS
# Version: 1.0
# ============================================================

import pytest

from app.config.calculation_settings import (
    CalculationSettings,
    CalculationBackend,
    EphemerisSource,
    AyanamshaSystem,
    AyanamshaMode,
    create_standard_lahiri_profile,
    create_swiss_ephemeris_profile,
)


# ============================================================
# 1. DEFAULT BACKEND
# ============================================================

def test_default_backend_is_jpl_erfa():

    settings = CalculationSettings()

    assert settings.calculation_backend == (
        CalculationBackend.JPL_ERFA
    )

    assert settings.ephemeris_source == (
        EphemerisSource.JPL_DE440S
    )


# ============================================================
# 2. STANDARD LAHIRI PROFILE
# ============================================================

def test_standard_lahiri_profile_uses_jpl():

    settings = create_standard_lahiri_profile()

    assert settings.calculation_backend == (
        CalculationBackend.JPL_ERFA
    )

    assert settings.ephemeris_source == (
        EphemerisSource.JPL_DE440S
    )

    assert settings.ayanamsha_system == (
        AyanamshaSystem.STANDARD_LAHIRI
    )

    assert settings.ayanamsha_mode == (
        AyanamshaMode.MEAN
    )


# ============================================================
# 3. SWISS EPHEMERIS PROFILE
# ============================================================

def test_swiss_compatibility_profile():

    settings = create_swiss_ephemeris_profile()

    assert settings.calculation_backend == (
        CalculationBackend.SWISS_EPHEMERIS
    )

    assert settings.ephemeris_source == (
        EphemerisSource.SWISS_EPHEMERIS
    )


# ============================================================
# 4. INVALID JPL BACKEND CONFIGURATION
# ============================================================

def test_jpl_backend_rejects_swiss_ephemeris():

    with pytest.raises(ValueError):

        CalculationSettings(

            calculation_backend=(
                CalculationBackend.JPL_ERFA
            ),

            ephemeris_source=(
                EphemerisSource.SWISS_EPHEMERIS
            )
        )


# ============================================================
# 5. INVALID SWISS BACKEND CONFIGURATION
# ============================================================

def test_swiss_backend_rejects_jpl_ephemeris():

    with pytest.raises(ValueError):

        CalculationSettings(

            calculation_backend=(
                CalculationBackend.SWISS_EPHEMERIS
            ),

            ephemeris_source=(
                EphemerisSource.JPL_DE440S
            )
        )


# ============================================================
# 6. BACKEND SERIALIZATION
# ============================================================

def test_jpl_backend_serialization():

    settings = CalculationSettings()

    result = settings.to_dict()

    assert result["calculation_backend"] == "jpl_erfa"

    assert result["ephemeris_source"] == "jpl_de440s"


def test_swiss_backend_serialization():

    settings = create_swiss_ephemeris_profile()

    result = settings.to_dict()

    assert (
        result["calculation_backend"]
        == "swiss_ephemeris"
    )

    assert (
        result["ephemeris_source"]
        == "swiss_ephemeris"
    )


# ============================================================
# 7. INVALID BACKEND TYPE
# ============================================================

def test_invalid_backend_type_rejected():

    with pytest.raises(ValueError):

        CalculationSettings(
            calculation_backend="invalid_backend"
        )


# ============================================================
# 8. PROFILE NAMES
# ============================================================

def test_profile_names():

    jpl = create_standard_lahiri_profile()

    swiss = create_swiss_ephemeris_profile()

    assert jpl.profile_name == "Standard Lahiri"

    assert swiss.profile_name == (
        "Swiss Ephemeris Compatibility"
    )


# ============================================================
# END OF BACKEND TESTS
# ============================================================
