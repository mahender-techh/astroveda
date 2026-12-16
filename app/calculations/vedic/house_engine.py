
# app/calculations/vedic/house_engine.py

import math


RASHIS = [
    "Mesha",
    "Vrishabha",
    "Mithuna",
    "Karka",
    "Simha",
    "Kanya",
    "Tula",
    "Vrischika",
    "Dhanu",
    "Makara",
    "Kumbha",
    "Meena"
]


def normalize_longitude(longitude):
    """Normalize longitude between 0 and 360 degrees."""

    if not isinstance(longitude, (int, float)):
        raise TypeError("Longitude must be numeric")

    if not math.isfinite(longitude):
        raise ValueError("Longitude must be finite")

    return longitude % 360.0


def get_rashi_index(longitude):
    """Return Rashi index from sidereal longitude."""

    longitude = normalize_longitude(longitude)

    return int(longitude // 30)


def get_rashi(longitude):
    """Return Rashi name."""

    return RASHIS[get_rashi_index(longitude)]


def get_degree_in_rashi(longitude):
    """Return degree within the Rashi."""

    longitude = normalize_longitude(longitude)

    return longitude % 30.0


def calculate_whole_sign_houses(
    ascendant_longitude,
    planet_records,
    ayanamsha_mode="mean"
):
    """
    Calculate 12 Whole Sign houses for Regular Vedic astrology.

    ascendant_longitude:
        Sidereal Ascendant in degrees.

    planet_records:
        List of planetary dictionaries containing sidereal longitudes.

    ayanamsha_mode:
        'mean' or 'true'.

    Important:
        Input longitudes must already be sidereal.
        Do not subtract Ayanamsha again here.
    """

    if ayanamsha_mode not in ("mean", "true"):
        raise ValueError(
            "ayanamsha_mode must be 'mean' or 'true'"
        )

    ascendant_longitude = normalize_longitude(
        ascendant_longitude
    )

    ascendant_rashi_index = get_rashi_index(
        ascendant_longitude
    )

    ascendant_rashi = RASHIS[
        ascendant_rashi_index
    ]

    houses = []

    # Generate all 12 Whole Sign houses
    for house_number in range(1, 13):

        rashi_index = (
            ascendant_rashi_index + house_number - 1
        ) % 12

        houses.append({
            "house_number": house_number,
            "rashi": RASHIS[rashi_index],
            "rashi_index": rashi_index,
            "start_longitude": rashi_index * 30.0,
            "end_longitude": (rashi_index + 1) * 30.0,
            "planets": []
        })

    # Assign planets to houses
    for planet in planet_records:

        planet_name = planet["planet"]

        if ayanamsha_mode == "mean":
            longitude_keys = [
                "mean_sidereal_longitude",
                "mean_sideral_longitude",
                "mean_sidere al_longitude",
                "mean_longitude"
            ]
        else:
            longitude_keys = [
                "true_sidereal_longitude",
                "true_sideral_longitude",
                "true_sidere al_longitude",
                "true_longitude"
            ]

        planet_longitude = None

        for key in longitude_keys:
            if key in planet:
                planet_longitude = planet[key]
                break

        if planet_longitude is None:
            raise KeyError(
                f"Sidereal longitude not found for {planet_name}"
            )

        planet_longitude = normalize_longitude(
            planet_longitude
        )

        planet_rashi_index = get_rashi_index(
            planet_longitude
        )

        house_number = (
            (planet_rashi_index - ascendant_rashi_index)
            % 12
        ) + 1

        houses[house_number - 1]["planets"].append({
            "planet": planet_name,
            "longitude": planet_longitude,
            "rashi": RASHIS[planet_rashi_index],
            "degree_in_rashi": get_degree_in_rashi(
                planet_longitude
            )
        })

    return {
        "system": "Whole Sign",
        "ayanamsha_mode": ayanamsha_mode,
        "ascendant_longitude": ascendant_longitude,
        "ascendant_rashi": ascendant_rashi,
        "ascendant_degree": get_degree_in_rashi(
            ascendant_longitude
        ),
        "total_houses": 12,
        "houses": houses
    }
