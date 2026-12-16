
from app.database.csv_exporter import export_kundali_csv
from app.database.excel_exporter import export_kundali_excel
from datetime import datetime, timezone

from app.calculations.planetary_engine import (
    load_ephemeris,
    calculate_planet_positions
)

from app.calculations.sidereal_engine import (
    generate_sidereal_records
)


birth_time = datetime(
    1978, 9, 14, 2, 0,
    tzinfo=timezone.utc
)

ephemeris = load_ephemeris()

tropical_records = calculate_planet_positions(
    ephemeris,
    birth_time
)

sidereal_records = generate_sidereal_records(
    tropical_records,
    birth_time
)

print("\nASTROVEDA - SIDEREAL KUNDALI")
print("=" * 110)

for record in sidereal_records:

    print(
        f"{record['planet']:10} | "
        f"Mean: {record['mean_sidereal_longitude']:10.6f} | "
        f"True: {record['true_sidereal_longitude']:10.6f} | "
        f"Rashi: {record['mean_rashi']:12} | "
        f"Nakshatra: {record['mean_nakshatra']:20} | "
        f"Pada: {record['mean_pada']}"
    )

print("=" * 110)

print("Total planetary records:", len(sidereal_records))

# Export planetary records to CSV

output_file = export_kundali_csv(
    sidereal_records,
    "mahender_kundali_planets.csv"
)

print("\nCSV EXPORT COMPLETED")
print("File:", output_file)


# Export planetary records to Excel


birth_details = {
    "Birth Date": "1978-09-14",
    "Local Birth Time": "07:30",
    "Birth Place": "Kothagudem, Telangana, India",
    "Latitude": "Verify exact coordinates",
    "Longitude": "Verify exact coordinates",
    "Timezone": "Asia/Kolkata",
    "UTC Time": "1978-09-14 02:00:00"
}

excel_file = export_kundali_excel(
    sidereal_records,
    birth_details,
    "mahender_kundali_complete.xlsx"
)

print("Complete Kundali workbook:", excel_file)


print("\nEXCEL EXPORT COMPLETED")
print("File:", excel_file)