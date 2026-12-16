
from app.calculations.vedic.house_engine import (
    calculate_whole_sign_houses
)


# Example Virgo Ascendant
ascendant = 169.181813

planets = [
    {"planet": "Sun", "mean_sidereal_longitude": 147.353811},
    {"planet": "Moon", "mean_sidereal_longitude": 290.421049},
    {"planet": "Mars", "mean_sidereal_longitude": 182.573488},
    {"planet": "Mercury", "mean_sidereal_longitude": 133.337416},
    {"planet": "Jupiter", "mean_sidereal_longitude": 98.063755},
    {"planet": "Venus", "mean_sidereal_longitude": 192.365917},
    {"planet": "Saturn", "mean_sidereal_longitude": 132.616404}
]


result = calculate_whole_sign_houses(
    ascendant_longitude=ascendant,
    planet_records=planets,
    ayanamsha_mode="mean"
)


print("\nASTROVEDA - REGULAR VEDIC HOUSE CHART")
print("=" * 65)

print("Ascendant:", result["ascendant_rashi"])
print("Ascendant Degree:", result["ascendant_degree"])

print("-" * 65)

for house in result["houses"]:

    planet_names = [
        p["planet"] for p in house["planets"]
    ]

    print(
        f"House {house['house_number']:2} | "
        f"{house['rashi']:12} | "
        f"Planets: {', '.join(planet_names) if planet_names else '-'}"
    )

print("=" * 65)

assert len(result["houses"]) == 12

assert result["ascendant_rashi"] == "Kanya"

print("WHOLE SIGN HOUSE TEST PASSED")

# Independent planetary house validation

expected_houses = {
    "Sun": 12,
    "Moon": 5,
    "Mars": 2,
    "Mercury": 12,
    "Jupiter": 11,
    "Venus": 2,
    "Saturn": 12
}

for house in result["houses"]:
    for planet in house["planets"]:
        expected = expected_houses[planet["planet"]]

        assert house["house_number"] == expected, (
            f"{planet['planet']} house mismatch"
        )

assert sum(
    len(house["planets"])
    for house in result["houses"]
) == 7

print("ALL PLANETARY HOUSE ASSERTIONS PASSED")
