
from app.calculations.ayanamsha_engine import (
    calculate_lahiri_ayanamshas,
    calculate_sidereal_longitude
)

from app.calculations.zodiac import calculate_zodiac


def generate_sidereal_records(
    tropical_records,
    utc_datetime
):

    ayanamshas = calculate_lahiri_ayanamshas(
        utc_datetime
    )

    records = []

    for planet in tropical_records:

        tropical = planet["tropical_longitude"]

        mean_sidereal = calculate_sidereal_longitude(
            tropical,
            ayanamshas["mean"]
        )

        true_sidereal = calculate_sidereal_longitude(
            tropical,
            ayanamshas["true"]
        )

        mean_zodiac = calculate_zodiac(
            mean_sidereal
        )

        true_zodiac = calculate_zodiac(
            true_sidereal
        )

        records.append({

            "planet": planet["planet"],

            "tropical_longitude": tropical,

            "mean_ayanamsha": ayanamshas["mean"],

            "true_ayanamsha": ayanamshas["true"],

            "mean_sidereal_longitude": mean_sidereal,

            "true_sidereal_longitude": true_sidereal,

            "mean_rashi": mean_zodiac["rashi"],

            "mean_nakshatra": mean_zodiac["nakshatra"],

            "mean_pada": mean_zodiac["pada"],

            "true_rashi": true_zodiac["rashi"],

            "true_nakshatra": true_zodiac["nakshatra"],

            "true_pada": true_zodiac["pada"]

        })

    return records
