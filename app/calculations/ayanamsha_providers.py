
# ============================================================
# ASTROVEDA - AYANAMSHA PROVIDER REGISTRY
# Version: 1.0
#
# Purpose:
# Select and execute the configured ayanamsha provider.
#
# IMPORTANT:
# Standard Lahiri is not yet implemented here.
# It must be independently validated before activation.
# ============================================================

from datetime import datetime
from typing import Any

from app.config.calculation_settings import (
    CalculationSettings,
    AyanamshaSystem,
    AyanamshaMode,
    ZodiacType,
)


# ============================================================
# 1. PROVIDER EXCEPTIONS
# ============================================================

class AyanamshaProviderError(Exception):
    """Base exception for ayanamsha provider errors."""


class AyanamshaNotImplementedError(AyanamshaProviderError):
    """Raised when a selected provider is not implemented."""


# ============================================================
# 2. RESULT BUILDER
# ============================================================

def build_result(
    ayanamsha_degrees: float,
    settings: CalculationSettings,
    provider_name: str,
    reference_status: str,
    utc_datetime: datetime,
    additional_data: dict | None = None,
) -> dict[str, Any]:

    result = {
        "ayanamsha_degrees": ayanamsha_degrees % 360.0,
        "ayanamsha_system": settings.ayanamsha_system.value,
        "ayanamsha_mode": settings.ayanamsha_mode.value,
        "provider": provider_name,
        "reference_status": reference_status,
        "calculation_datetime": utc_datetime.isoformat(),
    }

    if additional_data:
        result.update(additional_data)

    return result


# ============================================================
# 3. CUSTOM AYANAMSHA PROVIDER
# ============================================================

def calculate_custom_ayanamsha(
    settings: CalculationSettings,
    utc_datetime: datetime,
) -> dict:

    if settings.custom_ayanamsha_degrees is None:
        raise AyanamshaProviderError(
            "Custom ayanamsha value is required."
        )

    if settings.ayanamsha_mode == AyanamshaMode.TRUE:
        raise AyanamshaProviderError(
            "True mode is not supported for a fixed custom "
            "ayanamsha value. Use Mean mode."
        )

    return build_result(
        ayanamsha_degrees=settings.custom_ayanamsha_degrees,
        settings=settings,
        provider_name="custom_fixed_ayanamsha",
        reference_status="USER_DEFINED",
        utc_datetime=utc_datetime,
    )


# ============================================================
# 4. STANDARD LAHIRI PROVIDER
# ============================================================

def calculate_standard_lahiri(
    settings: CalculationSettings,
    utc_datetime: datetime,
) -> dict:

    # Do not silently substitute the existing custom
    # IAU 2006 polynomial for standard Lahiri.

    raise AyanamshaNotImplementedError(
        "Standard Lahiri provider is not activated yet. "
        "It requires an independently validated implementation."
    )


# ============================================================
# 5. OTHER AYANAMSHA PROVIDERS
# ============================================================

def calculate_unimplemented_provider(
    settings: CalculationSettings,
    utc_datetime: datetime,
) -> dict:

    system_name = settings.ayanamsha_system.value

    raise AyanamshaNotImplementedError(
        f"The {system_name} ayanamsha provider "
        "has not been implemented and validated."
    )


# ============================================================
# 6. PROVIDER REGISTRY
# ============================================================

AYANAMSHA_PROVIDERS = {

    AyanamshaSystem.STANDARD_LAHIRI:
        calculate_standard_lahiri,

    AyanamshaSystem.LAHIRI_ICRC:
        calculate_unimplemented_provider,

    AyanamshaSystem.KP:
        calculate_unimplemented_provider,

    AyanamshaSystem.RAMAN:
        calculate_unimplemented_provider,

    AyanamshaSystem.YUKTESHWAR:
        calculate_unimplemented_provider,

    AyanamshaSystem.FAGAN_BRADLEY:
        calculate_unimplemented_provider,

    AyanamshaSystem.CUSTOM:
        calculate_custom_ayanamsha,
}


# ============================================================
# 7. CENTRAL AYANAMSHA DISPATCHER
# ============================================================

def calculate_ayanamsha(
    settings: CalculationSettings,
    utc_datetime: datetime,
) -> dict:
    """
    Calculate ayanamsha using the selected settings.

    Returns a result dictionary containing the angle,
    selected system, mode and provider information.
    """

    if not isinstance(settings, CalculationSettings):
        raise TypeError(
            "settings must be a CalculationSettings object"
        )

    if not isinstance(utc_datetime, datetime):
        raise TypeError(
            "utc_datetime must be a datetime object"
        )

    if utc_datetime.tzinfo is None:
        raise ValueError(
            "Timezone-aware datetime required"
        )

    if settings.zodiac_type == ZodiacType.TROPICAL:
        raise AyanamshaProviderError(
            "Tropical calculations do not use an ayanamsha. "
            "Use a tropical calculation path instead."
        )

    provider = AYANAMSHA_PROVIDERS.get(
        settings.ayanamsha_system
    )

    if provider is None:
        raise AyanamshaProviderError(
            "No provider registered for the selected system."
        )

    return provider(
        settings=settings,
        utc_datetime=utc_datetime,
    )


# ============================================================
# 8. PROVIDER AVAILABILITY
# ============================================================

def get_ayanamsha_provider_status() -> dict:

    return {

        "standard_lahiri": "PENDING_VALIDATION",

        "lahiri_icrc": "NOT_IMPLEMENTED",

        "kp": "NOT_IMPLEMENTED",

        "raman": "NOT_IMPLEMENTED",

        "yukteshwar": "NOT_IMPLEMENTED",

        "fagan_bradley": "NOT_IMPLEMENTED",

        "custom": "AVAILABLE",
    }


# ============================================================
# END OF AYANAMSHA PROVIDERS
# ============================================================
