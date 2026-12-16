
from datetime import datetime, timezone

from app.calculations.planetary_engine import (
    load_ephemeris,
    calculate_planet_positions
)


ephemeris = load_ephemeris()

birth_time = datetime(
    1978, 9, 14, 2, 0,
    tzinfo=timezone.utc
)

results = calculate_planet_positions(
    ephemeris,
    birth_time
)

print("\nASTROVEDA - TROPICAL LONGITUDES")
print("-" * 75)

for planet in results:

    print(
        f"{planet['planet']:10} | "
        f"Longitude: {planet['tropical_longitude']:12.6f} | "
        f"Latitude: {planet['ecliptic_latitude']:10.6f}"
    )

print("-" * 75)
print("Total planets calculated:", len(results))
