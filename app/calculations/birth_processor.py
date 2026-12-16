
from datetime import datetime, timezone
from zoneinfo import ZoneInfo
import math


def convert_birth_time(
    birth_date,
    birth_time,
    timezone_name
):
    """
    Convert local birth time into UTC.
    """

    local_datetime = datetime.strptime(
        f"{birth_date} {birth_time}",
        "%Y-%m-%d %H:%M"
    )

    local_timezone = ZoneInfo(timezone_name)

    local_datetime = local_datetime.replace(
        tzinfo=local_timezone
    )

    utc_datetime = local_datetime.astimezone(
        timezone.utc
    )

    return utc_datetime


def calculate_julian_day(utc_datetime):

    if utc_datetime.tzinfo is None:
        raise ValueError("Timezone-aware datetime required")

    utc_datetime = utc_datetime.astimezone(timezone.utc)

    year = utc_datetime.year
    month = utc_datetime.month

    day_fraction = (
        utc_datetime.hour * 3600
        + utc_datetime.minute * 60
        + utc_datetime.second
        + utc_datetime.microsecond / 1_000_000
    ) / 86400

    day = utc_datetime.day + day_fraction

    if month <= 2:
        year -= 1
        month += 12

    a = year // 100
    b = 2 - a + a // 4

    jdn = (
        math.floor(365.25 * (year + 4716))
        + math.floor(30.6001 * (month + 1))
        + day + b - 1524.5
    )

    return jdn
