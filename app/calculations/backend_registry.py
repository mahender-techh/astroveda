
# ============================================================
# ASTROVEDA - CALCULATION BACKEND REGISTRY
# Version: 1.0
#
# Purpose:
# Central selection of astronomical calculation backends.
#
# Primary:
# JPL DE440s + ERFA
#
# Optional:
# Swiss Ephemeris
#
# No automatic fallback is permitted.
# ============================================================

from app.config.calculation_settings import (
    CalculationSettings,
    CalculationBackend,
)


# ============================================================
# 1. BACKEND EXCEPTIONS
# ============================================================

class CalculationBackendError(Exception):
    """Base exception for backend errors."""


class BackendNotImplementedError(
    CalculationBackendError
):
    """Raised when a backend is unavailable."""


# ============================================================
# 2. JPL BACKEND
# ============================================================

def load_jpl_backend():

    try:

        from app.calculations.planetary_engine import (
            load_ephemeris
        )

        return load_ephemeris()

    except Exception as error:

        raise CalculationBackendError(
            f"Unable to load JPL DE440s: {error}"
        ) from error


# ============================================================
# 3. SWISS EPHEMERIS BACKEND
# ============================================================

def load_swiss_backend():

    try:

        import swisseph

        return swisseph

    except (ImportError, OSError) as error:

        raise BackendNotImplementedError(
            "Swiss Ephemeris is unavailable in this "
            "environment. Check its installation and "
            f"Windows security restrictions: {error}"
        ) from error


# ============================================================
# 4. CENTRAL BACKEND DISPATCHER
# ============================================================

def load_calculation_backend(
    settings: CalculationSettings
):

    if not isinstance(
        settings,
        CalculationSettings
    ):

        raise TypeError(
            "Expected CalculationSettings object"
        )

    if (
        settings.calculation_backend
        == CalculationBackend.JPL_ERFA
    ):

        return {

            "backend": "jpl_erfa",

            "ephemeris_source": "jpl_de440s",

            "engine": load_jpl_backend()
        }

    if (
        settings.calculation_backend
        == CalculationBackend.SWISS_EPHEMERIS
    ):

        return {

            "backend": "swiss_ephemeris",

            "ephemeris_source": "swiss_ephemeris",

            "engine": load_swiss_backend()
        }

    raise CalculationBackendError(
        "Unsupported calculation backend"
    )


# ============================================================
# 5. BACKEND STATUS
# ============================================================

def get_backend_status():

    return {

        "jpl_erfa": "AVAILABLE",

        "swiss_ephemeris": "OPTIONAL_DEPENDENCY"
    }


# ============================================================
# END OF BACKEND REGISTRY
# ============================================================
