
from app.calculations.birth_processor import (
    convert_birth_time,
    calculate_julian_day
)


birth_date = "1978-09-14"
birth_time = "07:30"
timezone_name = "Asia/Kolkata"

utc_time = convert_birth_time(
    birth_date,
    birth_time,
    timezone_name
)

julian_day = calculate_julian_day(utc_time)

print("ASTROVEDA - BIRTH PROCESSOR")
print("-" * 40)

print("Birth Date:", birth_date)
print("Local Time:", birth_time)
print("Timezone:", timezone_name)
print("UTC Time:", utc_time)
print("Julian Day:", julian_day)
