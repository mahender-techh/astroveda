
from pathlib import Path
import json

from openpyxl import Workbook
from openpyxl.styles import Font, PatternFill, Alignment


# ============================================================
# COMMON EXCEL FORMATTING
# ============================================================

def format_sheet(sheet):

    sheet.freeze_panes = "A2"
    sheet.auto_filter.ref = sheet.dimensions

    for cell in sheet[1]:
        cell.font = Font(
            bold=True,
            color="FFFFFF"
        )

        cell.fill = PatternFill(
            "solid",
            fgColor="243F60"
        )

        cell.alignment = Alignment(
            horizontal="center"
        )

    for column in sheet.columns:

        max_length = max(
            len(str(cell.value or ""))
            for cell in column
        )

        sheet.column_dimensions[
            column[0].column_letter
        ].width = min(max_length + 3, 35)


# ============================================================
# EXPORT D1 KUNDALI TO EXCEL
# ============================================================

def export_kundali_excel(
    records,
    birth_details,
    filename
):

    if not records:
        raise ValueError("No planetary records")

    output_folder = Path("data/processed")

    output_folder.mkdir(
        parents=True,
        exist_ok=True
    )

    output_file = output_folder / filename

    workbook = Workbook()

    # SHEET 1 - BIRTH DETAILS

    birth_sheet = workbook.active
    birth_sheet.title = "Birth Details"

    birth_sheet.append([
        "Parameter",
        "Value"
    ])

    for key, value in birth_details.items():

        birth_sheet.append([
            key,
            value
        ])

    format_sheet(birth_sheet)

    # SHEET 2 - PLANETARY POSITIONS

    planet_sheet = workbook.create_sheet(
        "Planetary Positions"
    )

    headers = list(records[0].keys())

    planet_sheet.append(headers)

    for record in records:

        planet_sheet.append([
            record.get(header)
            for header in headers
        ])

    format_sheet(planet_sheet)

    # SHEET 3 - CALCULATION METADATA

    metadata_sheet = workbook.create_sheet(
        "Calculation Metadata"
    )

    metadata = {
        "Application": "Astroveda",
        "Version": "1.0",
        "Ephemeris": "NASA JPL DE440s",
        "Ayanamsha": "Lahiri",
        "Time Standard": "UTC / TT",
        "Astrology System": "Vedic",
        "Export Format": "XLSX"
    }

    metadata_sheet.append([
        "Parameter",
        "Value"
    ])

    for key, value in metadata.items():

        metadata_sheet.append([
            key,
            value
        ])

    format_sheet(metadata_sheet)

    workbook.save(output_file)

    print(
        f"Excel exported successfully: {output_file}"
    )

    return output_file


# ============================================================
# EXPORT ALL 16 DIVISIONAL CHARTS TO EXCEL
# ============================================================

def export_divisional_charts_excel(
    charts,
    birth_details,
    filename
):
    """
    Export all 16 divisional charts into a separate Excel
    workbook.

    Expected input:
        charts = {
            "D1": {...},
            "D2": {...},
            ...
            "D60": {...}
        }

    Creates five Excel sheets:
        1. Birth Details
        2. Divisional Summary
        3. Divisional Planets
        4. Divisional Houses
        5. Calculation Metadata
    """

    if not isinstance(charts, dict):
        raise ValueError(
            "Divisional charts must be provided as a dictionary."
        )

    if len(charts) != 16:
        raise ValueError(
            f"Expected 16 divisional charts, received {len(charts)}."
        )

    chart_values = list(charts.values())

    if not all(isinstance(chart, dict) for chart in chart_values):
        raise ValueError(
            "Each divisional chart must be a dictionary."
        )

    output_folder = Path("data/processed")

    output_folder.mkdir(
        parents=True,
        exist_ok=True
    )

    output_file = output_folder / filename

    workbook = Workbook()

    # --------------------------------------------------------
    # SHEET 1 - BIRTH DETAILS
    # --------------------------------------------------------

    birth_sheet = workbook.active

    birth_sheet.title = "Birth Details"

    birth_sheet.append([
        "Parameter",
        "Value"
    ])

    for key, value in birth_details.items():

        birth_sheet.append([
            key,
            value
        ])

    format_sheet(birth_sheet)

    # --------------------------------------------------------
    # SHEET 2 - DIVISIONAL SUMMARY
    # --------------------------------------------------------

    summary_sheet = workbook.create_sheet(
        "Divisional Summary"
    )

    summary_sheet.append([
        "Chart Type",
        "Divisional Factor",
        "Ascendant Rashi",
        "Ascendant Degree",
        "Ascendant Longitude",
        "Total Planets",
        "Total Houses",
        "Ayanamsha Mode"
    ])

    for chart in chart_values:

        ascendant = chart.get("ascendant", {})

        summary_sheet.append([
            chart.get("chart_type"),
            chart.get("divisional_factor"),
            ascendant.get("rashi"),
            ascendant.get("degree_in_rashi"),
            ascendant.get("divisional_longitude"),
            chart.get("total_planets"),
            chart.get("total_houses"),
            chart.get("ayanamsha_mode")
        ])

    format_sheet(summary_sheet)

    # --------------------------------------------------------
    # SHEET 3 - DIVISIONAL PLANETARY POSITIONS
    # --------------------------------------------------------

    planet_sheet = workbook.create_sheet(
        "Divisional Planets"
    )

    planet_headers = [
        "Chart Type",
        "Divisional Factor",
        "Planet",
        "Natal Sidereal Longitude",
        "Rashi",
        "Rashi Index",
        "Degree in Rashi",
        "Divisional Longitude",
        "House",
        "House Lord",
        "Division Number",
        "Division Size"
    ]

    planet_sheet.append(planet_headers)

    for chart in chart_values:

        for planet in chart.get("planets", []):

            planet_sheet.append([
                chart.get("chart_type"),
                chart.get("divisional_factor"),
                planet.get("planet"),
                planet.get("natal_sidereal_longitude"),
                planet.get("rashi"),
                planet.get("rashi_index"),
                planet.get("degree_in_rashi"),
                planet.get("divisional_longitude"),
                planet.get("house"),
                planet.get("house_lord"),
                planet.get("division_number"),
                planet.get("division_size")
            ])

    format_sheet(planet_sheet)

    # --------------------------------------------------------
    # SHEET 4 - DIVISIONAL HOUSES
    # --------------------------------------------------------

    house_sheet = workbook.create_sheet(
        "Divisional Houses"
    )

    house_sheet.append([
        "Chart Type",
        "Divisional Factor",
        "House Number",
        "Rashi",
        "Rashi Index",
        "House Lord",
        "Planets"
    ])

    for chart in chart_values:

        for house in chart.get("houses", []):

            house_sheet.append([
                chart.get("chart_type"),
                chart.get("divisional_factor"),
                house.get("house_number"),
                house.get("rashi"),
                house.get("rashi_index"),
                house.get("lord"),
                json.dumps(
                    house.get("planets", []),
                    ensure_ascii=False
                )
            ])

    format_sheet(house_sheet)

    # --------------------------------------------------------
    # SHEET 5 - CALCULATION METADATA
    # --------------------------------------------------------

    metadata_sheet = workbook.create_sheet(
        "Calculation Metadata"
    )

    planetary_record_count = sum(
        len(chart.get("planets", []))
        for chart in chart_values
    )

    house_record_count = sum(
        len(chart.get("houses", []))
        for chart in chart_values
    )

    metadata = {
        "Application": "Astroveda",
        "Version": "1.0",
        "Astrology System": "Vedic",
        "Ephemeris": "NASA JPL DE440s",
        "Ayanamsha": "Lahiri",
        "House System": "Whole Sign",
        "Divisional Charts": len(chart_values),
        "Planetary Records": planetary_record_count,
        "House Records": house_record_count,
        "Export Format": "XLSX"
    }

    metadata_sheet.append([
        "Parameter",
        "Value"
    ])

    for key, value in metadata.items():

        metadata_sheet.append([
            key,
            value
        ])

    format_sheet(metadata_sheet)

    # --------------------------------------------------------
    # SAVE WORKBOOK
    # --------------------------------------------------------

    workbook.save(output_file)

    print(
        f"Divisional Excel exported successfully: {output_file}"
    )

    print(
        f"Divisional charts: {len(chart_values)}"
    )

    print(
        f"Planetary records: {planetary_record_count}"
    )

    print(
        f"House records: {house_record_count}"
    )

    return output_file
