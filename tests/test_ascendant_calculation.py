
# ============================================================
# ASTROVEDA - ASCENDANT CALCULATION TEST
# ============================================================

from datetime import datetime, timezone

from app.calculations.ayanamsha_engine import (
    calculate_lahiri_ayanamshas
)

from app.calculations.astronomy.ascendant import (
    calculate_ascendant
)


def main():

    # Birth details
    utc_datetime = datetime(
        1978, 9, 14,
        2, 0,
        tzinfo=timezone.utc
    )

    latitude = 17.5511
    longitude = 80.6178

    # Calculate Ayanamsha
    ayanamsha = calculate_lahiri_ayanamshas(
        utc_datetime
    )

    # Calculate Ascendant
    result = calculate_ascendant(
        utc_datetime=utc_datetime,
        latitude_degrees=latitude,
        longitude_degrees=longitude,
        mean_ayanamsha=ayanamsha["mean"],
        true_ayanamsha=ayanamsha["true"]
    )

    print("\nASTROVEDA - ASCENDANT VALIDATION")
    print("=" * 65)

    print("Birth UTC:", utc_datetime.isoformat())

    print("\nMEAN ASCENDANT")
    print("-" * 65)

    print(
        f"Tropical: "
        f"{result['mean_tropical_ascendant']:.8f}"
    )

    print(
        f"Sidereal: "
        f"{result['mean_sidereal_ascendant']:.8f}"
    )

    print("\nTRUE ASCENDANT")
    print("-" * 65)

    print(
        f"Tropical: "
        f"{result['true_tropical_ascendant']:.8f}"
    )

    print(
        f"Sidereal: "
        f"{result['true_sidereal_ascendant']:.8f}"
    )

    print("\nOBLIQUITY")
    print("-" * 65)

    print(
        f"Mean: "
        f"{result['mean_obliquity']:.8f}"
    )

    print(
        f"True: "
        f"{result['true_obliquity']:.8f}"
    )

    print("=" * 65)

    assert 0 <= result["mean_sidereal_ascendant"] < 360
    assert 0 <= result["true_sidereal_ascendant"] < 360

    print("\nASCENDANT STRUCTURAL TEST PASSED")


if __name__ == "__main__":
    main()
