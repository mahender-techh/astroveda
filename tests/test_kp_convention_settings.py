
import pytest

from app.config.calculation_settings import (
    CalculationSettings,
    AyanamshaSystem,
    KPConvention,
)


def test_default_kp_convention_is_original():
    settings = CalculationSettings(
        ayanamsha_system=AyanamshaSystem.KP
    )
    assert settings.kp_convention == KPConvention.ORIGINAL_KP


def test_vp291_convention_can_be_selected():
    settings = CalculationSettings(
        ayanamsha_system=AyanamshaSystem.KP,
        kp_convention=KPConvention.VP291,
    )
    assert settings.kp_convention == KPConvention.VP291


def test_original_kp_convention_can_be_selected():
    settings = CalculationSettings(
        ayanamsha_system=AyanamshaSystem.KP,
        kp_convention=KPConvention.ORIGINAL_KP,
    )
    assert settings.kp_convention == KPConvention.ORIGINAL_KP


def test_kp_convention_serialization():
    settings = CalculationSettings(
        ayanamsha_system=AyanamshaSystem.KP,
        kp_convention=KPConvention.VP291,
    )
    assert settings.to_dict()["kp_convention"] == "vp291"


def test_vp291_rejected_for_lahiri():
    with pytest.raises(ValueError):
        CalculationSettings(
            ayanamsha_system=AyanamshaSystem.STANDARD_LAHIRI,
            kp_convention=KPConvention.VP291,
        )


def test_default_lahiri_settings_remain_unchanged():
    settings = CalculationSettings()

    assert settings.ayanamsha_system == AyanamshaSystem.STANDARD_LAHIRI
    assert settings.kp_convention == KPConvention.ORIGINAL_KP
