
from datetime import datetime
from zoneinfo import ZoneInfo

import pytest

from app.config.calculation_settings import (
    CalculationSettings,
    AyanamshaSystem,
    AyanamshaMode,
    ZodiacType,
)

from app.calculations.ayanamsha_providers import (
    calculate_ayanamsha,
    calculate_custom_ayanamsha,
    AyanamshaProviderError,
    AyanamshaNotImplementedError,
    get_ayanamsha_provider_status,
)


BIRTH_TIME = datetime(
    1978, 9, 14,
    7, 30,
    tzinfo=ZoneInfo("Asia/Kolkata")
)


def test_custom_ayanamsha():

    settings = CalculationSettings(
        ayanamsha_system=AyanamshaSystem.CUSTOM,
        custom_ayanamsha_degrees=23.5,
    )

    result = calculate_ayanamsha(
        settings,
        BIRTH_TIME,
    )

    assert result["ayanamsha_degrees"] == 23.5
    assert result["provider"] == "custom_fixed_ayanamsha"
    assert result["reference_status"] == "USER_DEFINED"


def test_custom_ayanamsha_normalizes_longitude():

    settings = CalculationSettings(
        ayanamsha_system=AyanamshaSystem.CUSTOM,
        custom_ayanamsha_degrees=359.5,
    )

    result = calculate_ayanamsha(
        settings,
        BIRTH_TIME,
    )

    assert 0 <= result["ayanamsha_degrees"] < 360


def test_custom_true_mode_rejected():

    settings = CalculationSettings(
        ayanamsha_system=AyanamshaSystem.CUSTOM,
        ayanamsha_mode=AyanamshaMode.TRUE,
        custom_ayanamsha_degrees=23.5,
    )

    with pytest.raises(AyanamshaProviderError):

        calculate_ayanamsha(
            settings,
            BIRTH_TIME,
        )


def test_standard_lahiri_not_silently_substituted():

    settings = CalculationSettings()

    with pytest.raises(AyanamshaNotImplementedError):

        calculate_ayanamsha(
            settings,
            BIRTH_TIME,
        )


def test_unimplemented_kp_provider():

    settings = CalculationSettings(
        ayanamsha_system=AyanamshaSystem.KP,
    )

    with pytest.raises(AyanamshaNotImplementedError):

        calculate_ayanamsha(
            settings,
            BIRTH_TIME,
        )


def test_naive_datetime_rejected():

    settings = CalculationSettings(
        ayanamsha_system=AyanamshaSystem.CUSTOM,
        custom_ayanamsha_degrees=23.5,
    )

    with pytest.raises(ValueError):

        calculate_ayanamsha(
            settings,
            datetime(1978, 9, 14, 7, 30),
        )


def test_wrong_settings_type_rejected():

    with pytest.raises(TypeError):

        calculate_ayanamsha(
            {},
            BIRTH_TIME,
        )


def test_tropical_chart_does_not_use_ayanamsha():

    settings = CalculationSettings(
        zodiac_type=ZodiacType.TROPICAL,
    )

    with pytest.raises(AyanamshaProviderError):

        calculate_ayanamsha(
            settings,
            BIRTH_TIME,
        )


def test_provider_status():

    status = get_ayanamsha_provider_status()

    assert status["standard_lahiri"] == "PENDING_VALIDATION"

    assert status["custom"] == "AVAILABLE"

    assert status["kp"] == "NOT_IMPLEMENTED"
