
from datetime import datetime, timezone

from app.calculations.ayanamsha_engine import (
    calculate_lahiri_ayanamshas
)


TEST_CASES = [
    {
        "name": "J2000",
        "date": datetime(
            2000, 1, 1, 11, 58, 55, 816000,
            tzinfo=timezone.utc
        ),
        "expected": 23 + 51/60 + 25.5324/3600
    },
    {
        "name": "2019",
        "date": datetime(
            2019, 1, 1, 11, 58, 50, 816000,
            tzinfo=timezone.utc
        ),
        "expected": 24 + 7/60 + 21.1353/3600
    },
    {
        "name": "2020",
        "date": datetime(
            2020, 1, 1, 11, 58, 50, 816000,
            tzinfo=timezone.utc
        ),
        "expected": 24 + 8/60 + 11.3962/3600
    }
]


print("\nASTROVEDA - MULTI-EPOCH VALIDATION")
print("=" * 75)

for case in TEST_CASES:

    result = calculate_lahiri_ayanamshas(
        case["date"]
    )

    mean = result["mean"]
    true = result["true"]
    expected = case["expected"]

    error = (mean - expected) * 3600

    print(f"\nTest: {case['name']}")
    print(f"Expected Mean : {expected:.10f}")
    print(f"Calculated    : {mean:.10f}")
    print(f"True Lahiri   : {true:.10f}")
    print(f"Mean Error    : {error:.6f} arcseconds")

    assert abs(error) < 0.1, (
        f"Mean Lahiri validation failed: {case['name']}"
    )

print("\nALL MULTI-EPOCH TESTS PASSED")
