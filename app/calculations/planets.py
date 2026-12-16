
from calculations.zodiac import calculate_zodiac

PLANETS = [
    "Sun",
    "Moon",
    "Mars",
    "Mercury",
    "Jupiter",
    "Venus",
    "Saturn",
    "Rahu",
    "Ketu"
]


def generate_planet_records(longitudes):

    records = []

    for planet in PLANETS:

        longitude = longitudes[planet]

        result = calculate_zodiac(longitude)

        record = {
            "planet": planet,
            **result
        }

        records.append(record)

    return records
