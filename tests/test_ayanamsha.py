
from datetime import datetime, timezone

from app.calculations.ayanamsha_engine import (
    calculate_lahiri_ayanamsha,
    calculate_sidereal_longitude
)


birth_time = datetime(
    1978, 9, 14, 2, 0,
    tzinfo=timezone.utc
)

ayanamsha = calculate_lahiri_ayanamsha(
    birth_time
)

print("\nASTROVEDA - LAHIRI AYANAMSHA")
print("-" * 50)

print(f"Ayanamsha: {ayanamsha:.8f} degrees")

# Example Sun tropical longitude
sun_tropical = 170.913379

sun_sidereal = calculate_sidereal_longitude(
    sun_tropical,
    ayanamsha
)

print(f"Sun Tropical Longitude: {sun_tropical:.6f}")
print(f"Sun Sidereal Longitude: {sun_sidereal:.6f}")
