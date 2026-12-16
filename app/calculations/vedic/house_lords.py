
# app/calculations/vedic/house_lords.py

from app.calculations.vedic.house_engine import RASHIS


RASHI_LORDS = {
    "Mesha": "Mars",
    "Vrishabha": "Venus",
    "Mithuna": "Mercury",
    "Karka": "Moon",
    "Simha": "Sun",
    "Kanya": "Mercury",
    "Tula": "Venus",
    "Vrischika": "Mars",
    "Dhanu": "Jupiter",
    "Makara": "Saturn",
    "Kumbha": "Saturn",
    "Meena": "Jupiter"
}


def calculate_house_lords(houses):

    results = []

    for house in houses:

        rashi = house["rashi"]

        lord = RASHI_LORDS[rashi]

        results.append({
            "house_number": house["house_number"],
            "rashi": rashi,
            "house_lord": lord
        })

    return results
