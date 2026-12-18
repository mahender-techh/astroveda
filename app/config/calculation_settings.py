
# ============================================================
# ASTROVEDA - CENTRAL CALCULATION SETTINGS
# Version: 2.1
#
# Purpose:
# Central configuration for all astrology calculations.
#
# Primary backend:
# JPL DE440s + ERFA
#
# Optional backend:
# Swiss Ephemeris
#
# This module defines configuration and validation.
# It does not implement astronomical calculations.
# ============================================================

from dataclasses import dataclass, asdict
from enum import Enum
from typing import Optional


# ============================================================
# 1. CALCULATION BACKEND
# ============================================================

class CalculationBackend(str, Enum):

    JPL_ERFA = "jpl_erfa"

    SWISS_EPHEMERIS = "swiss_ephemeris"


# ============================================================
# 2. AYANAMSHA SYSTEM
# ============================================================

class AyanamshaSystem(str, Enum):

    STANDARD_LAHIRI = "standard_lahiri"

    LAHIRI_ICRC = "lahiri_icrc"

    KP = "kp"

    RAMAN = "raman"

    YUKTESHWAR = "yukteshwar"

    FAGAN_BRADLEY = "fagan_bradley"

    CUSTOM = "custom"


# ============================================================
# 3. KP AYANAMSHA CONVENTION
# ============================================================

class KPConvention(str, Enum):

    ORIGINAL_KP = "original_kp"

    VP291 = "vp291"


# ============================================================
# 4. AYANAMSHA MODE
# ============================================================

class AyanamshaMode(str, Enum):

    MEAN = "mean"

    TRUE = "true"


# ============================================================
# 5. PRECESSION MODEL
# ============================================================

class PrecessionModel(str, Enum):

    IAU_2006 = "iau_2006"

    IAU_2000 = "iau_2000"

    IAU_1976 = "iau_1976"


# ============================================================
# 6. NUTATION MODEL
# ============================================================

class NutationModel(str, Enum):

    IAU_2000A = "iau_2000a"

    IAU_2000B = "iau_2000b"

    IAU_1980 = "iau_1980"


# ============================================================
# 7. EPHEMERIS SOURCE
# ============================================================

class EphemerisSource(str, Enum):

    JPL_DE440S = "jpl_de440s"

    SWISS_EPHEMERIS = "swiss_ephemeris"


# ============================================================
# 8. LUNAR NODE MODE
# ============================================================

class LunarNodeMode(str, Enum):

    MEAN = "mean"

    TRUE = "true"


# ============================================================
# 9. ZODIAC TYPE
# ============================================================

class ZodiacType(str, Enum):

    SIDEREAL = "sidereal"

    TROPICAL = "tropical"


# ============================================================
# 10. HOUSE SYSTEM
# ============================================================

class HouseSystem(str, Enum):

    WHOLE_SIGN = "whole_sign"

    EQUAL = "equal"

    PLACIDUS = "placidus"

    KP = "kp"


# ============================================================
# 11. CHART DISPLAY STYLE
# ============================================================

class ChartStyle(str, Enum):

    NORTH_INDIAN = "north_indian"

    SOUTH_INDIAN = "south_indian"

    EAST_INDIAN = "east_indian"


# ============================================================
# 12. CENTRAL CALCULATION SETTINGS
# ============================================================

@dataclass(frozen=True)
class CalculationSettings:

    # --------------------------------------------------------
    # Calculation backend
    # --------------------------------------------------------

    calculation_backend: CalculationBackend = (
        CalculationBackend.JPL_ERFA
    )

    # --------------------------------------------------------
    # Ayanamsha
    # --------------------------------------------------------

    ayanamsha_system: AyanamshaSystem = (
        AyanamshaSystem.STANDARD_LAHIRI
    )

    ayanamsha_mode: AyanamshaMode = (
        AyanamshaMode.MEAN
    )

    # --------------------------------------------------------
    # KP convention
    # --------------------------------------------------------

    kp_convention: KPConvention = (
        KPConvention.ORIGINAL_KP
    )

    # --------------------------------------------------------
    # Astronomical models
    # --------------------------------------------------------

    precession_model: PrecessionModel = (
        PrecessionModel.IAU_2006
    )

    nutation_model: NutationModel = (
        NutationModel.IAU_2000A
    )

    # --------------------------------------------------------
    # Ephemeris
    # --------------------------------------------------------

    ephemeris_source: EphemerisSource = (
        EphemerisSource.JPL_DE440S
    )

    # --------------------------------------------------------
    # Lunar nodes
    # --------------------------------------------------------

    lunar_node_mode: LunarNodeMode = (
        LunarNodeMode.MEAN
    )

    # --------------------------------------------------------
    # Zodiac
    # --------------------------------------------------------

    zodiac_type: ZodiacType = (
        ZodiacType.SIDEREAL
    )

    # --------------------------------------------------------
    # House system
    # --------------------------------------------------------

    house_system: HouseSystem = (
        HouseSystem.WHOLE_SIGN
    )

    # --------------------------------------------------------
    # Chart display
    # --------------------------------------------------------

    chart_style: ChartStyle = (
        ChartStyle.SOUTH_INDIAN
    )

    # --------------------------------------------------------
    # Custom ayanamsha
    # --------------------------------------------------------

    custom_ayanamsha_degrees: Optional[float] = None

    # --------------------------------------------------------
    # Profile
    # --------------------------------------------------------

    profile_name: str = "Astroveda Standard"

    # --------------------------------------------------------
    # VALIDATION
    # --------------------------------------------------------

    def __post_init__(self):

        enum_fields = {

            "calculation_backend": CalculationBackend,

            "ayanamsha_system": AyanamshaSystem,

            "ayanamsha_mode": AyanamshaMode,

            "kp_convention": KPConvention,

            "precession_model": PrecessionModel,

            "nutation_model": NutationModel,

            "ephemeris_source": EphemerisSource,

            "lunar_node_mode": LunarNodeMode,

            "zodiac_type": ZodiacType,

            "house_system": HouseSystem,

            "chart_style": ChartStyle
        }

        # Validate enum values

        for field_name, enum_type in enum_fields.items():

            value = getattr(self, field_name)

            if not isinstance(value, enum_type):

                raise ValueError(
                    f"{field_name} must be a valid "
                    f"{enum_type.__name__} value"
                )

        # Validate profile name

        if (
            not isinstance(self.profile_name, str)
            or not self.profile_name.strip()
        ):

            raise ValueError(
                "Profile name cannot be empty"
            )

        # Validate custom ayanamsha

        if self.ayanamsha_system == AyanamshaSystem.CUSTOM:

            if self.custom_ayanamsha_degrees is None:

                raise ValueError(
                    "Custom ayanamsha value is required"
                )

            if isinstance(
                self.custom_ayanamsha_degrees,
                bool
            ) or not isinstance(
                self.custom_ayanamsha_degrees,
                (int, float)
            ):

                raise ValueError(
                    "Custom ayanamsha must be numeric"
                )

            if not (
                0.0 <= self.custom_ayanamsha_degrees < 360.0
            ):

                raise ValueError(
                    "Custom ayanamsha must be between "
                    "0 and 360 degrees"
                )

        elif self.custom_ayanamsha_degrees is not None:

            raise ValueError(
                "Custom ayanamsha value is allowed only "
                "when ayanamsha_system is CUSTOM"
            )

        # Validate KP convention selection

        if (
            self.ayanamsha_system != AyanamshaSystem.KP
            and self.kp_convention != KPConvention.ORIGINAL_KP
        ):

            raise ValueError(
                "KP convention can only be selected "
                "when ayanamsha_system is KP"
            )

        # Validate backend and ephemeris consistency

        if (
            self.calculation_backend
            == CalculationBackend.JPL_ERFA
        ):

            if (
                self.ephemeris_source
                != EphemerisSource.JPL_DE440S
            ):

                raise ValueError(
                    "JPL_ERFA backend requires "
                    "JPL_DE440S ephemeris"
                )

        elif (
            self.calculation_backend
            == CalculationBackend.SWISS_EPHEMERIS
        ):

            if (
                self.ephemeris_source
                != EphemerisSource.SWISS_EPHEMERIS
            ):

                raise ValueError(
                    "SWISS_EPHEMERIS backend requires "
                    "SWISS_EPHEMERIS source"
                )

        # Validate tropical chart configuration

        if self.zodiac_type == ZodiacType.TROPICAL:

            if (
                self.ayanamsha_system
                != AyanamshaSystem.STANDARD_LAHIRI
            ):

                raise ValueError(
                    "A sidereal ayanamsha cannot be selected "
                    "for a tropical chart"
                )

            if self.ayanamsha_mode != AyanamshaMode.MEAN:

                raise ValueError(
                    "Ayanamsha mode is not applicable "
                    "to a tropical chart"
                )

    # --------------------------------------------------------
    # SERIALIZATION
    # --------------------------------------------------------

    def to_dict(self):

        result = asdict(self)

        for key, value in result.items():

            if isinstance(value, Enum):

                result[key] = value.value

        return result


# ============================================================
# 13. DEFAULT ASTROVEDA PROFILE
# ============================================================

DEFAULT_SETTINGS = CalculationSettings()


# ============================================================
# 14. STANDARD LAHIRI PROFILE
# ============================================================

def create_standard_lahiri_profile():

    return CalculationSettings(

        profile_name="Standard Lahiri",

        calculation_backend=(
            CalculationBackend.JPL_ERFA
        ),

        ayanamsha_system=(
            AyanamshaSystem.STANDARD_LAHIRI
        ),

        ayanamsha_mode=(
            AyanamshaMode.MEAN
        ),

        precession_model=(
            PrecessionModel.IAU_2006
        ),

        nutation_model=(
            NutationModel.IAU_2000A
        ),

        ephemeris_source=(
            EphemerisSource.JPL_DE440S
        ),

        lunar_node_mode=(
            LunarNodeMode.MEAN
        ),

        zodiac_type=(
            ZodiacType.SIDEREAL
        ),

        house_system=(
            HouseSystem.WHOLE_SIGN
        ),

        chart_style=(
            ChartStyle.SOUTH_INDIAN
        )
    )


# ============================================================
# 15. SWISS EPHEMERIS COMPATIBILITY PROFILE
# ============================================================

def create_swiss_ephemeris_profile():

    return CalculationSettings(

        profile_name="Swiss Ephemeris Compatibility",

        calculation_backend=(
            CalculationBackend.SWISS_EPHEMERIS
        ),

        ayanamsha_system=(
            AyanamshaSystem.STANDARD_LAHIRI
        ),

        ayanamsha_mode=(
            AyanamshaMode.MEAN
        ),

        ephemeris_source=(
            EphemerisSource.SWISS_EPHEMERIS
        ),

        lunar_node_mode=(
            LunarNodeMode.MEAN
        ),

        zodiac_type=(
            ZodiacType.SIDEREAL
        ),

        house_system=(
            HouseSystem.WHOLE_SIGN
        ),

        chart_style=(
            ChartStyle.SOUTH_INDIAN
        )
    )


# ============================================================
# 16. SETTINGS SUMMARY
# ============================================================

def print_calculation_settings(settings):

    if not isinstance(
        settings,
        CalculationSettings
    ):

        raise TypeError(
            "Expected CalculationSettings object"
        )

    print("\nASTROVEDA CALCULATION SETTINGS")

    print("=" * 65)

    for key, value in settings.to_dict().items():

        print(f"{key:32}: {value}")

    print("=" * 65)


# ============================================================
# END OF CALCULATION SETTINGS
# ============================================================
