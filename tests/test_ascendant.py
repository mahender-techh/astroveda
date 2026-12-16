
from datetime import datetime, timezone

from app.calculations.astronomy.ascendant import (
    calculate_ascendant
)

# Birth details
birth_time = datetime(
    1978, 9, 14,
    2, 0, 0,
    tzinfo=timezone.utc
)

# Replace with verified Kothagudem coordinates
latitude = 17.5511
longitude = 80.6178

# Temporary test values.
# We will connect the actual Ayanamsha engine next.
mean_ayanamsha = 23.5595671
true_ayanamsha = 23.5594433

result = calculate_ascendant(
    birth_time,
    latitude,
    longitude,
    mean_ayanamsha,
    true_ayanamsha
)

print("\nASTROVEDA - ASCENDANT TEST")
print("=" * 55)

for key, value in result.items():
    print(f"{key:30}: {value}")

print("=" * 55)
