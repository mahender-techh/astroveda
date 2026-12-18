
import csv
import json
from pathlib import Path


# ============================================================
# COMMON CSV EXPORT
# ============================================================

def _write_csv(records, filename, fieldnames=None):

    if not records:
        raise ValueError("No records to export")

    output_folder = Path("data/processed")

    output_folder.mkdir(
        parents=True,
        exist_ok=True
    )

    output_file = output_folder / filename

    if fieldnames is None:
        fieldnames = list(records[0].keys())

    with open(
        output_file,
        "w",
        newline="",
        encoding="utf-8-sig"
    ) as file:

        writer = csv.DictWriter(
            file,
            fieldnames=fieldnames,
            extrasaction="ignore"
        )

        writer.writeheader()
        writer.writerows(records)

    print(f"CSV exported successfully: {output_file}")

    return output_file


# ============================================================
# EXPORT D1 KUNDALI CSV
# ============================================================

def export_kundali_csv(records, filename):

    return _write_csv(
        records=records,
        filename=filename
    )


# ============================================================
# EXPORT ALL 16 DIVISIONAL CHARTS
# ============================================================

def export_divisional_charts_csv(charts):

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

    # --------------------------------------------------------
    # 1. DIVISIONAL SUMMARY
    # --------------------------------------------------------

    summary_records = []

    # --------------------------------------------------------
    # 2. PLANETARY POSITIONS
    # --------------------------------------------------------

    planetary_records = []

    # --------------------------------------------------------
    # 3. HOUSE DETAILS
    # --------------------------------------------------------

    house_records = []

    for chart in chart_values:

        ascendant = chart.get("ascendant", {})

        summary_records.append({

            "chart_type": chart.get("chart_type"),

            "divisional_factor": chart.get(
                "divisional_factor"
            ),

            "ascendant_rashi": ascendant.get("rashi"),

            "ascendant_degree": ascendant.get(
                "degree_in_rashi"
            ),

            "ascendant_longitude": ascendant.get(
                "divisional_longitude"
            ),

            "total_planets": chart.get("total_planets"),

            "total_houses": chart.get("total_houses"),

            "ayanamsha_mode": chart.get("ayanamsha_mode"),

        })

        for planet in chart.get("planets", []):

            record = {

                "chart_type": chart.get("chart_type"),

                "divisional_factor": chart.get(
                    "divisional_factor"
                ),

            }

            record.update(planet)

            planetary_records.append(record)

        for house in chart.get("houses", []):

            record = {

                "chart_type": chart.get("chart_type"),

                "divisional_factor": chart.get(
                    "divisional_factor"
                ),

                "house_number": house.get("house_number"),

                "rashi": house.get("rashi"),

                "rashi_index": house.get("rashi_index"),

                "house_lord": house.get("lord"),

                "planets": json.dumps(
                    house.get("planets", []),
                    ensure_ascii=False
                ),

            }

            house_records.append(record)

    # --------------------------------------------------------
    # 4. EXPORT FILES
    # --------------------------------------------------------

    summary_file = _write_csv(
        summary_records,
        "astroveda_divisional_summary.csv"
    )

    planetary_file = _write_csv(
        planetary_records,
        "astroveda_divisional_planets.csv"
    )

    house_file = _write_csv(
        house_records,
        "astroveda_divisional_houses.csv"
    )

    # --------------------------------------------------------
    # 5. EXPORT SUMMARY
    # --------------------------------------------------------

    print("\nDIVISIONAL CSV EXPORT SUMMARY")

    print("Charts:", len(summary_records))

    print("Planetary records:", len(planetary_records))

    print("House records:", len(house_records))

    return {
        "summary": summary_file,
        "planets": planetary_file,
        "houses": house_file,
    }
