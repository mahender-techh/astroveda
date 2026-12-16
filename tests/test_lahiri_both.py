
from datetime import datetime, timezone

from app.calculations.ayanamsha_engine import (
    calculate_lahiri_ayanamshas
)


# J2000: 1 January 2000, 12:00 TT
# Equivalent UTC: 11:58:55.816

test_date = datetime(
    2000, 1, 1,
    11, 58, 55, 816000,
    tzinfo=timezone.utc
)

results = calculate_lahiri_ayanamshas(
    test_date
)

expected_mean = (
    23 + 51 / 60 + 25.5324 / 3600
)

mean_difference = (
    results["mean"] - expected_mean
) * 3600

true_mean_difference = (
    results["true"] - results["mean"]
) * 3600

print("\nASTROVEDA - LAHIRI VALIDATION")
print("=" * 55)

print(
    f"Mean Lahiri  : {results['mean']:.10f} degrees"
)

print(
    f"True Lahiri  : {results['true']:.10f} degrees"
)

print(
    f"Nutation     : {results['nutation_arcsec']:.6f} arcseconds"
)

print("-" * 55)

print(
    f"Mean reference error : {mean_difference:.6f} arcseconds"
)

print(
    f"True - Mean           : {true_mean_difference:.6f} arcseconds"
)

print(
    f"TT Julian Day         : {results['julian_day_tt']:.8f}"
)

assert abs(mean_difference) < 0.01, (
    "Mean Lahiri reference validation failed"
)

assert abs(
    true_mean_difference
    - results["nutation_arcsec"]
) < 0.0001, (
    "True Lahiri nutation validation failed"
)

print("\nAll Lahiri tests passed!")
