
from app.calculations.vedic.house_engine import (
    calculate_whole_sign_houses
)

from app.calculations.vedic.house_lords import (
    calculate_house_lords
)


ascendant = 169.181813

planets = []

chart = calculate_whole_sign_houses(
    ascendant,
    planets
)

lords = calculate_house_lords(
    chart["houses"]
)

print("\nASTROVEDA - HOUSE LORD VALIDATION")
print("=" * 60)

for item in lords:

    print(
        f"House {item['house_number']:2} | "
        f"{item['rashi']:12} | "
        f"Lord: {item['house_lord']}"
    )

assert len(lords) == 12

assert lords[0]["house_lord"] == "Mercury"
assert lords[6]["house_lord"] == "Jupiter"

print("=" * 60)
print("HOUSE LORD TEST PASSED")
