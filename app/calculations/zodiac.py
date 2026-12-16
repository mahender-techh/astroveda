
from decimal import Decimal, ROUND_FLOOR

RASHIS = [
    "Mesha", "Vrishabha", "Mithuna",
    "Karka", "Simha", "Kanya",
    "Tula", "Vrischika", "Dhanu",
    "Makara", "Kumbha", "Meena"
]

NAKSHATRAS = [
    "Ashwini", "Bharani", "Krittika",
    "Rohini", "Mrigashira", "Ardra",
    "Punarvasu", "Pushya", "Ashlesha",
    "Magha", "Purva Phalguni", "Uttara Phalguni",
    "Hasta", "Chitra", "Swati",
    "Vishakha", "Anuradha", "Jyeshtha",
    "Mula", "Purva Ashadha", "Uttara Ashadha",
    "Shravana", "Dhanishta", "Shatabhisha",
    "Purva Bhadrapada", "Uttara Bhadrapada",
    "Revati"
]


def calculate_zodiac(longitude):

    longitude = Decimal(str(longitude)) % Decimal("360")

    # Convert longitude into arcminutes
    total_minutes = longitude * Decimal("60")

    # Calculate Rashi
    rashi_index = int(
        (total_minutes / Decimal("1800"))
        .to_integral_value(rounding=ROUND_FLOOR)
    )

    degree_in_sign = longitude % Decimal("30")

    # Calculate Nakshatra
    nakshatra_index = int(
        (total_minutes / Decimal("800"))
        .to_integral_value(rounding=ROUND_FLOOR)
    )

    nakshatra_position = (
        total_minutes % Decimal("800")
    )

    # Calculate Pada
    pada = int(
        (nakshatra_position / Decimal("200"))
        .to_integral_value(rounding=ROUND_FLOOR)
    ) + 1

    return {
        "longitude": float(longitude),
        "rashi": RASHIS[rashi_index],
        "degree_in_sign": float(degree_in_sign),
        "nakshatra": NAKSHATRAS[nakshatra_index],
        "pada": pada
    }
