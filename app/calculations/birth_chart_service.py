
# ============================================================
# ASTROVEDA - BIRTH CHART SERVICE
# Regular Vedic Astrology - D1 Chart
# Version: 1.4
#
# Primary backend:
# JPL DE440s + ERFA
#
# Supports:
# - Configurable CalculationSettings
# - Backend registry integration
# - Mean and True Lahiri Ayanamsha
# - Ascendant calculation
# - Mean Rahu and Ketu
# - Nine Grahas
# - Whole Sign Houses
# - House Lords
#
# Unsupported configurations are explicitly rejected.
# No automatic backend fallback.
# ============================================================

from datetime import datetime, timezone
import math
from dataclasses import replace

from app.config.calculation_settings import (
    CalculationSettings,
    CalculationBackend,
    AyanamshaSystem,
    AyanamshaMode,
    PrecessionModel,
    NutationModel,
    EphemerisSource,
    LunarNodeMode,
    ZodiacType,
    HouseSystem,
    DEFAULT_SETTINGS,
)

from app.calculations.backend_registry import (
    load_calculation_backend,
    BackendNotImplementedError,
)

from app.calculations.planetary_engine import (
    calculate_planet_positions,
)

from app.calculations.ayanamsha_engine import (
    calculate_lahiri_ayanamshas,
)

from app.calculations.astronomy.ascendant import (
    calculate_ascendant,
)

from app.calculations.astronomy.lunar_nodes import (
    calculate_mean_lunar_node_positions,
)

from app.calculations.vedic.d1_chart_engine import (
    calculate_d1_chart,
)



from app.calculations.vedic.vimshottari_dasha_engine import (
    calculate_vimshottari_dasha,
)

from app.calculations.vedic.house_engine import (
    calculate_whole_sign_houses,
)

from app.calculations.vedic.house_lords import (
    calculate_house_lords,
)

# ============================================================
# 1. INPUT VALIDATION
# ============================================================

def validate_birth_inputs(
    birth_datetime,
    latitude,
    longitude,
    birth_place,
    ayanamsha_mode,
):

    if not isinstance(birth_datetime, datetime):
        raise TypeError(
            "Birth datetime must be a datetime object"
        )

    if birth_datetime.tzinfo is None:
        raise ValueError(
            "Timezone-aware birth datetime required"
        )

    if birth_datetime.utcoffset() is None:
        raise ValueError(
            "Valid timezone information required"
        )

    if isinstance(latitude, bool):
        raise TypeError("Latitude must be numeric")

    if not isinstance(latitude, (int, float)):
        raise TypeError("Latitude must be numeric")

    if isinstance(longitude, bool):
        raise TypeError("Longitude must be numeric")

    if not isinstance(longitude, (int, float)):
        raise TypeError("Longitude must be numeric")

    if not math.isfinite(latitude):
        raise ValueError("Latitude must be finite")

    if not math.isfinite(longitude):
        raise ValueError("Longitude must be finite")

    if not -90 <= latitude <= 90:
        raise ValueError(
            "Latitude must be between -90 and 90"
        )

    if not -180 <= longitude <= 180:
        raise ValueError(
            "Longitude must be between -180 and 180"
        )

    if not isinstance(birth_place, str):
        raise TypeError(
            "Birth place must be a string"
        )

    if not birth_place.strip():
        raise ValueError("Birth place is required")

    if ayanamsha_mode not in ("mean", "true"):
        raise ValueError(
            "Ayanamsha mode must be 'mean' or 'true'"
        )


# ============================================================
# 2. SETTINGS VALIDATION
# ============================================================

def validate_calculation_settings(settings):
    """
    Validate settings against the calculation methods
    currently implemented in Astroveda.

    This service currently supports:
    - JPL DE440s + ERFA
    - Standard Lahiri
    - Mean or True Lahiri mode
    - IAU 2006 precession
    - IAU 2000A nutation
    - Mean lunar node
    - Sidereal zodiac
    - Whole Sign houses
    """

    if not isinstance(settings, CalculationSettings):
        raise TypeError(
            "Expected CalculationSettings object"
        )

    if settings.calculation_backend != CalculationBackend.JPL_ERFA:
        raise BackendNotImplementedError(
            "Swiss Ephemeris birth-chart calculations "
            "are not implemented yet. Select JPL_ERFA."
        )

    if settings.ephemeris_source != EphemerisSource.JPL_DE440S:
        raise ValueError(
            "Current birth-chart engine requires JPL DE440s."
        )

    if settings.ayanamsha_system != AyanamshaSystem.STANDARD_LAHIRI:
        raise NotImplementedError(
            "Current birth-chart engine supports "
            "Standard Lahiri only."
        )

    if settings.precession_model != PrecessionModel.IAU_2006:
        raise NotImplementedError(
            "Current astronomy engine supports "
            "IAU 2006 precession only."
        )

    if settings.nutation_model != NutationModel.IAU_2000A:
        raise NotImplementedError(
            "Current astronomy engine supports "
            "IAU 2000A nutation only."
        )

    if settings.lunar_node_mode != LunarNodeMode.MEAN:
        raise NotImplementedError(
            "True lunar node calculation is not implemented yet."
        )

    if settings.zodiac_type != ZodiacType.SIDEREAL:
        raise NotImplementedError(
            "Current D1 birth-chart engine supports "
            "Sidereal zodiac only."
        )

    if settings.house_system != HouseSystem.WHOLE_SIGN:
        raise NotImplementedError(
            "Current house engine supports "
            "Whole Sign houses only."
        )

    if settings.ayanamsha_mode not in (
        AyanamshaMode.MEAN,
        AyanamshaMode.TRUE,
    ):
        raise ValueError("Unsupported ayanamsha mode")


# ============================================================
# 3. GENERATE BIRTH CHART
# ============================================================

def generate_birth_chart(
    birth_datetime,
    latitude,
    longitude,
    birth_place,
    ayanamsha_mode=None,
    ephemeris=None,
    settings=None,
):
    """
    Generate a Regular Vedic D1 birth chart.

    Existing positional arguments remain compatible.

    Parameters
    ----------
    birth_datetime:
        Timezone-aware local birth datetime.

    latitude:
        Geographic latitude.
        North positive, South negative.

    longitude:
        Geographic longitude.
        East positive, West negative.

    birth_place:
        Birth location name.

    ayanamsha_mode:
        Optional legacy override: 'mean' or 'true'.
        If omitted, settings.ayanamsha_mode is used.

    ephemeris:
        Optional already-loaded Skyfield ephemeris.

    settings:
        Optional CalculationSettings object.
        DEFAULT_SETTINGS is used when omitted.

    Returns
    -------
    Complete D1 birth chart dictionary.
    """

    # --------------------------------------------------------
    # STEP 1: Load settings
    # --------------------------------------------------------

    if settings is None:
        settings = DEFAULT_SETTINGS

    if not isinstance(settings, CalculationSettings):
        raise TypeError(
            "settings must be a CalculationSettings object"
        )

    # --------------------------------------------------------
    # STEP 2: Preserve legacy ayanamsha_mode argument
    # --------------------------------------------------------

    if ayanamsha_mode is not None:

        if ayanamsha_mode not in ("mean", "true"):
            raise ValueError(
                "Ayanamsha mode must be 'mean' or 'true'"
            )

        selected_mode = (
            AyanamshaMode.MEAN
            if ayanamsha_mode == "mean"
            else AyanamshaMode.TRUE
        )

        settings = replace(
            settings,
            ayanamsha_mode=selected_mode,
        )

    ayanamsha_mode = settings.ayanamsha_mode.value

    # --------------------------------------------------------
    # STEP 3: Validate settings and birth inputs
    # --------------------------------------------------------

    validate_calculation_settings(settings)

    validate_birth_inputs(
        birth_datetime=birth_datetime,
        latitude=latitude,
        longitude=longitude,
        birth_place=birth_place,
        ayanamsha_mode=ayanamsha_mode,
    )

    # --------------------------------------------------------
    # STEP 4: Convert local birth time to UTC
    # --------------------------------------------------------

    utc_datetime = birth_datetime.astimezone(
        timezone.utc
    )

    # --------------------------------------------------------
    # STEP 5: Load selected calculation backend
    # --------------------------------------------------------

    if ephemeris is None:

        backend_result = load_calculation_backend(
            settings
        )

        ephemeris = backend_result["engine"]

    else:

        # An externally supplied ephemeris is retained
        # for backward compatibility.
        backend_result = {
            "backend": "jpl_erfa",
            "ephemeris_source": "jpl_de440s",
            "engine": ephemeris,
        }

    # --------------------------------------------------------
    # STEP 6: Calculate seven classical planets
    # --------------------------------------------------------

    tropical_planets = calculate_planet_positions(
        ephemeris=ephemeris,
        utc_datetime=utc_datetime,
    )

    if len(tropical_planets) != 7:
        raise ValueError(
            "Expected seven classical planetary positions"
        )

    # --------------------------------------------------------
    # STEP 7: Calculate Mean Rahu and Ketu
    # --------------------------------------------------------

    tropical_nodes = calculate_mean_lunar_node_positions(
        utc_datetime
    )

    if len(tropical_nodes) != 2:
        raise ValueError(
            "Expected two lunar node positions"
        )

    tropical_planets.extend(tropical_nodes)

    if len(tropical_planets) != 9:
        raise ValueError(
            "Expected nine Graha positions"
        )

    # --------------------------------------------------------
    # STEP 8: Calculate Lahiri Ayanamsha
    # --------------------------------------------------------

    ayanamsha_data = calculate_lahiri_ayanamshas(
        utc_datetime
    )

    selected_ayanamsha = ayanamsha_data[
        ayanamsha_mode
    ]

    ayanamsha_label = (
        "Mean Lahiri"
        if ayanamsha_mode == "mean"
        else "True Lahiri"
    )

    # --------------------------------------------------------
    # STEP 9: Calculate Ascendant
    # --------------------------------------------------------

    ascendant_data = calculate_ascendant(
        utc_datetime=utc_datetime,
        latitude_degrees=latitude,
        longitude_degrees=longitude,
        mean_ayanamsha=ayanamsha_data["mean"],
        true_ayanamsha=ayanamsha_data["true"],
    )

    if ayanamsha_mode == "mean":

        tropical_ascendant = ascendant_data[
            "mean_tropical_ascendant"
        ]

        sidereal_ascendant = ascendant_data[
            "mean_sidereal_ascendant"
        ]

    else:

        tropical_ascendant = ascendant_data[
            "true_tropical_ascendant"
        ]

        sidereal_ascendant = ascendant_data[
            "true_sidereal_ascendant"
        ]

    # --------------------------------------------------------
    # STEP 10: Prepare birth details
    # --------------------------------------------------------

    birth_details = {

        "birth_datetime_local": (
            birth_datetime.isoformat()
        ),

        "birth_datetime_utc": (
            utc_datetime.isoformat()
        ),

        "birth_place": birth_place,

        "latitude": latitude,

        "longitude": longitude,
    }

    # --------------------------------------------------------
    # STEP 11: Generate D1 chart
    # --------------------------------------------------------

    chart = calculate_d1_chart(
        tropical_planets=tropical_planets,
        tropical_ascendant=tropical_ascendant,
        ayanamsha_degrees=selected_ayanamsha,
        ayanamsha_mode=ayanamsha_label,
        birth_details=birth_details,
    )

    # --------------------------------------------------------
    # STEP 12: Prepare sidereal planetary records
    # --------------------------------------------------------

    sidereal_planets = []

    for planet in tropical_planets:

        tropical_longitude = planet[
            "tropical_longitude"
        ]

        sidereal_longitude = (
            tropical_longitude - selected_ayanamsha
        ) % 360.0

        planet_record = {
            "planet": planet["planet"]
        }

        if ayanamsha_mode == "mean":

            planet_record[
                "mean_sidereal_longitude"
            ] = sidereal_longitude

        else:

            planet_record[
                "true_sidereal_longitude"
            ] = sidereal_longitude

        sidereal_planets.append(planet_record)

    # --------------------------------------------------------
    # STEP 13: Calculate Whole Sign houses
    # --------------------------------------------------------

    house_data = calculate_whole_sign_houses(
        ascendant_longitude=sidereal_ascendant,
        planet_records=sidereal_planets,
        ayanamsha_mode=ayanamsha_mode,
    )

    houses = house_data["houses"]

    # --------------------------------------------------------
    # STEP 14: Calculate house lords
    # --------------------------------------------------------

    house_lords = calculate_house_lords(houses)

    lord_lookup = {
        item["house_number"]: item["house_lord"]
        for item in house_lords
    }

    for house in houses:

        house["lord"] = lord_lookup.get(
            house["house_number"]
        )

    # --------------------------------------------------------
    # STEP 15: Update D1 chart with houses
    # --------------------------------------------------------

    chart["houses"] = houses

    chart["house_data"] = house_data

    chart["house_lords"] = house_lords

    # --------------------------------------------------------
    # STEP 16: Add birth details
    # --------------------------------------------------------

    chart["birth_details"] = birth_details

    # --------------------------------------------------------
    # STEP 17: Add astronomy metadata
    # --------------------------------------------------------

    chart["astronomy"] = {

        "ephemeris": "JPL DE440s",

        "julian_day_tt": (
            ayanamsha_data["julian_day_tt"]
        ),

        "mean_ayanamsha": (
            ayanamsha_data["mean"]
        ),

        "true_ayanamsha": (
            ayanamsha_data["true"]
        ),

        "selected_ayanamsha": selected_ayanamsha,

        "nutation_arcsec": (
            ayanamsha_data["nutation_arcsec"]
        ),

        "ayanamsha_mode": ayanamsha_mode,
    }

    # --------------------------------------------------------
    # STEP 18: Store ascendant astronomy
    # --------------------------------------------------------

    chart["ascendant_astronomy"] = ascendant_data

    # --------------------------------------------------------
    # STEP 19: Store all nine tropical positions
    # --------------------------------------------------------

    chart["planetary_positions"] = tropical_planets

    # --------------------------------------------------------
    # STEP 20: Lunar node metadata
    # --------------------------------------------------------

    chart["lunar_nodes"] = {

        "calculation_method": "Mean Lunar Node",

        "default_node_type": "mean",

        "rahu": next(
            node for node in tropical_nodes
            if node["planet"] == "Rahu"
        ),

        "ketu": next(
            node for node in tropical_nodes
            if node["planet"] == "Ketu"
        ),
    }

    # --------------------------------------------------------
    # STEP 21: Calculation settings metadata
    # --------------------------------------------------------

    chart["calculation_settings"] = {

        "profile_name": settings.profile_name,

        "backend": backend_result["backend"],

        "ephemeris_source": (
            backend_result["ephemeris_source"]
        ),

        "ayanamsha_system": (
            settings.ayanamsha_system.value
        ),

        "ayanamsha_mode": ayanamsha_mode,

        "precession_model": (
            settings.precession_model.value
        ),

        "nutation_model": (
            settings.nutation_model.value
        ),

        "lunar_node_mode": (
            settings.lunar_node_mode.value
        ),

        "zodiac_type": settings.zodiac_type.value,

        "house_system": settings.house_system.value,

        "chart_style": settings.chart_style.value,

        "settings": settings.to_dict(),
    }

    # --------------------------------------------------------
    # STEP 22: Final chart metadata
    # --------------------------------------------------------

    chart["ayanamsha_mode"] = ayanamsha_label

    chart["total_planets"] = len(chart["planets"])

    chart["total_grahas"] = len(chart["planets"])

    chart["calculation_status"] = (
        "COMPLETED - REQUIRES REFERENCE VALIDATION"
    )

    # --------------------------------------------------------
    # STEP 23: Calculate Vimshottari Dasha
    # --------------------------------------------------------

    chart["vimshottari_dasha"] = (
        calculate_vimshottari_dasha(
            d1_chart=chart,
            birth_datetime=birth_datetime,
            year_days=365.25,
        )
    )
    return chart


# ============================================================
# 4. PRINT BIRTH CHART
# ============================================================

def print_birth_chart(chart):

    print("\n" + "=" * 100)

    print("ASTROVEDA - REGULAR VEDIC BIRTH CHART")

    print("=" * 100)

    # --------------------------------------------------------
    # BIRTH DETAILS
    # --------------------------------------------------------

    print("\nBIRTH DETAILS")

    print("-" * 100)

    print(
        "Birth Place:",
        chart["birth_details"]["birth_place"]
    )

    print(
        "Birth Time:",
        chart["birth_details"]["birth_datetime_local"]
    )

    print(
        "UTC Time:",
        chart["birth_details"]["birth_datetime_utc"]
    )

    print(
        "Ayanamsha:",
        chart["ayanamsha_mode"]
    )

    print(
        "Ayanamsha Value:",
        f"{chart['astronomy']['selected_ayanamsha']:.8f}"
    )

    # --------------------------------------------------------
    # ASCENDANT
    # --------------------------------------------------------

    print("\nASCENDANT")

    print("-" * 100)

    lagna = chart["ascendant"]

    print(
        f"Rashi: {lagna['rashi']} | "
        f"Degree: {lagna['degree_in_rashi']:.6f}"
    )

    # --------------------------------------------------------
    # PLANETARY POSITIONS
    # --------------------------------------------------------

    print("\nPLANETARY POSITIONS")

    print("-" * 100)

    print(
        f"{'Planet':12}"
        f"{'Rashi':14}"
        f"{'Degree':12}"
        f"{'Nakshatra':20}"
        f"{'Pada':8}"
        f"{'House':8}"
        f"{'Dignity'}"
    )

    print("-" * 100)

    for planet in chart["planets"]:

        print(
            f"{planet['planet']:12}"
            f"{planet['rashi']:14}"
            f"{planet['degree_in_rashi']:12.5f}"
            f"{planet['nakshatra']:20}"
            f"{planet['pada']:<8}"
            f"{planet['house']:<8}"
            f"{planet['dignity']}"
        )

    # --------------------------------------------------------
    # LUNAR NODE INFORMATION
    # --------------------------------------------------------

    print("\nLUNAR NODE INFORMATION")

    print("-" * 100)

    nodes = chart["lunar_nodes"]

    print(
        "Calculation Method:",
        nodes["calculation_method"]
    )

    print(
        "Rahu Tropical Longitude:",
        f"{nodes['rahu']['tropical_longitude']:.8f}"
    )

    print(
        "Ketu Tropical Longitude:",
        f"{nodes['ketu']['tropical_longitude']:.8f}"
    )

    # --------------------------------------------------------
    # TWELVE WHOLE SIGN HOUSES
    # --------------------------------------------------------

    print("\nTWELVE WHOLE SIGN HOUSES")

    print("-" * 100)

    print(
        f"{'House':8}"
        f"{'Rashi':14}"
        f"{'Lord':14}"
        f"{'Planets'}"
    )

    print("-" * 100)

    for house in chart["houses"]:

        planet_names = [
            planet["planet"]
            if isinstance(planet, dict)
            else planet
            for planet in house["planets"]
        ]

        planets_text = (
            ", ".join(planet_names)
            if planet_names
            else "-"
        )

        print(
            f"{house['house_number']:<8}"
            f"{house['rashi']:14}"
            f"{house.get('lord') or '-':14}"
            f"{planets_text}"
        )

    print("-" * 100)

    # --------------------------------------------------------
    # CALCULATION CONFIGURATION
    # --------------------------------------------------------

    print("\nCALCULATION CONFIGURATION")

    print("-" * 100)

    config = chart["calculation_settings"]

    print("Profile:", config["profile_name"])
    print("Backend:", config["backend"])
    print("Ephemeris:", config["ephemeris_source"])
    print("Ayanamsha:", config["ayanamsha_system"])
    print("Ayanamsha Mode:", config["ayanamsha_mode"])
    print("House System:", config["house_system"])
    print("Zodiac:", config["zodiac_type"])
    print("Chart Style:", config["chart_style"])

    # --------------------------------------------------------
    # FINAL STATUS
    # --------------------------------------------------------

    print("-" * 100)

    print("Total Grahas:", chart["total_grahas"])

    print(
        "Calculation Status:",
        chart["calculation_status"]
    )

    print("=" * 100)


# ============================================================
# END OF ASTROVEDA BIRTH CHART SERVICE
# ============================================================
