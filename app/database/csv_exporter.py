
import csv
from pathlib import Path


def export_kundali_csv(records, filename):

    output_folder = Path("data/processed")
    output_folder.mkdir(
        parents=True,
        exist_ok=True
    )

    output_file = output_folder / filename

    if not records:
        raise ValueError("No planetary records to export")

    with open(
        output_file,
        "w",
        newline="",
        encoding="utf-8-sig"
    ) as file:

        writer = csv.DictWriter(
            file,
            fieldnames=records[0].keys()
        )

        writer.writeheader()
        writer.writerows(records)

    print(f"CSV exported successfully: {output_file}")

    return output_file
