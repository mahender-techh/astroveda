
import pytest

from app.config.calculation_settings import (
    CalculationSettings,
    DEFAULT_SETTINGS,
    AyanamshaSystem,
    AyanamshaMode,
    EphemerisSource,
    LunarNodeMode,
    ZodiacType,
    HouseSystem,
    create_standard_lahiri_profile
)


def test_default_settings():

    assert DEFAULT_SETTINGS.ayanamsha_system == (
        AyanamshaSystem.STANDARD_LAHIRI
    )

    assert DEFAULT_SETTINGS.ayanamsha_mode == (
        AyanamshaMode.MEAN
    )

    assert DEFAULT_SETTINGS.ephemeris_source == (
        EphemerisSource.JPL_DE440S
    )

    assert DEFAULT_SETTINGS.lunar_node_mode == (
        LunarNodeMode.MEAN
    )

    assert DEFAULT_SETTINGS.zodiac_type == (
        ZodiacType.SIDEREAL
    )

    assert DEFAULT_SETTINGS.house_system == (
        HouseSystem.WHOLE_SIGN
    )


def test_custom_ayanamsha():

    settings = CalculationSettings(
        ayanamsha_system=AyanamshaSystem.CUSTOM,
        custom_ayanamsha_degrees=23.5
    )

    assert settings.custom_ayanamsha_degrees == 23.5


def test_custom_ayanamsha_required():

    with pytest.raises(ValueError):

        CalculationSettings(
            ayanamsha_system=AyanamshaSystem.CUSTOM
        )


def test_invalid_custom_ayanamsha():

    with pytest.raises(ValueError):

        CalculationSettings(
            ayanamsha_system=AyanamshaSystem.CUSTOM,
            custom_ayanamsha_degrees=400
        )


def test_custom_value_not_allowed_for_standard_lahiri():

    with pytest.raises(ValueError):

        CalculationSettings(
            ayanamsha_system=AyanamshaSystem.STANDARD_LAHIRI,
            custom_ayanamsha_degrees=23.5
        )


def test_tropical_chart_rejects_sidereal_ayanamsha():

    with pytest.raises(ValueError):

        CalculationSettings(
            zodiac_type=ZodiacType.TROPICAL,
            ayanamsha_system=AyanamshaSystem.KP
        )


def test_standard_lahiri_profile():

    settings = create_standard_lahiri_profile()

    assert settings.profile_name == "Standard Lahiri"

    assert settings.ayanamsha_system == (
        AyanamshaSystem.STANDARD_LAHIRI
    )


def test_settings_serialization():

    result = DEFAULT_SETTINGS.to_dict()

    assert result["ayanamsha_system"] == "standard_lahiri"

    assert result["ayanamsha_mode"] == "mean"

    assert result["ephemeris_source"] == "jpl_de440s"
