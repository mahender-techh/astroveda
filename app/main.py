
from calculations.planets import generate_planet_records


def main():

    # Illustrative longitudes, not real planetary positions
    longitudes = {
        "Sun": 165,
        "Moon": 45,
        "Mars": 125,
        "Mercury": 80,
        "Jupiter": 165,
        "Venus": 210,
        "Saturn": 280,
        "Rahu": 320,
        "Ketu": 140
    }

    records = generate_planet_records(longitudes)

    print("\nASTROVEDA - PLANETARY DATA")
    print("-" * 75)

    for record in records:

        print(
            f"{record['planet']:10} | "
            f"{record['rashi']:15} | "
            f"{record['degree_in_sign']:7.2f} | "
            f"{record['nakshatra']:20} | "
            f"Pada {record['pada']}"
        )


if __name__ == "__main__":
    main()
