
from pathlib import Path

from openpyxl import Workbook
from openpyxl.styles import Font, PatternFill, Alignment


def format_sheet(sheet):

    sheet.freeze_panes = "A2"
    sheet.auto_filter.ref = sheet.dimensions

    for cell in sheet[1]:
        cell.font = Font(bold=True, color="FFFFFF")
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

    birth_sheet.append(["Parameter", "Value"])

    for key, value in birth_details.items():
        birth_sheet.append([key, value])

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
        "Ayanamsha": "Lahiri / Chitrapaksha",
        "Ayanamsha Modes": "Mean and True",
        "Time Standard": "UTC / TT",
        "Astrology Systems": "Vedic, KP, Jaimini",
        "Export Format": "XLSX"
    }

    metadata_sheet.append(["Parameter", "Value"])

    for key, value in metadata.items():
        metadata_sheet.append([key, value])

    format_sheet(metadata_sheet)

    workbook.save(output_file)

    print(
        f"Excel exported successfully: {output_file}"
    )

    return output_file
