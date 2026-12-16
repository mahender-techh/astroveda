
# ============================================================
# ASTROVEDA - AYANAMSHA REFERENCE CONSISTENCY TESTS
# Version: 1.0
#
# Purpose:
# Validate offline reference data structure,
# Julian dates, decimal angles, DMS values,
# conventions and reference precision.
#
# IMPORTANT:
# These tests validate reference-data consistency.
# They do not prove astronomical accuracy of
# the Standard Lahiri calculation algorithm.
# ============================================================

import json

from pathlib import Path
from datetime import datetime

import pytest


# ============================================================
# 1. REFERENCE FILE
# ============================================================

REFERENCE_FILE = (
    Path(__file__).parent
    / "reference_data"
    / "ayanamsha_reference.json"
)


# ============================================================
# 2. LOAD REFERENCE DATA
# ============================================================

@pytest.fixture(scope="module")
def reference_data():

    if not REFERENCE_FILE.exists():

        pytest.fail(
            f"Reference file not found: {REFERENCE_FILE}"
        )

    with open(
        REFERENCE_FILE,
        "r",
        encoding="utf-8"
    ) as file:

        data = json.load(file)

    return data


# ============================================================
# 3. DATE TO JULIAN DAY VALIDATION
# ============================================================

def gregorian_to_julian_day(date_text):

    date = datetime.fromisoformat(date_text)

    year = date.year
    month = date.month

    day = (
        date.day
        + date.hour / 24.0
        + date.minute / 1440.0
        + date.second / 86400.0
        + date.microsecond / 86400000000.0
    )

    if month <= 2:

        year -= 1
        month += 12

    century = year // 100

    correction = (
        2
        - century
        + century // 4
    )

    julian_day = (
        int(365.25 * (year + 4716))
        + int(30.6001 * (month + 1))
        + day
        + correction
        - 1524.5
    )

    return julian_day


def test_reference_dates_match_julian_days(
    reference_data
):

    for record in reference_data["references"]:

        calculated_jd = gregorian_to_julian_day(
            record["date_tt"]
        )

        assert calculated_jd == pytest.approx(
            record["julian_day_tt"],
            abs=0.000001
        ), (
            f"Julian day mismatch for "
            f"{record['id']}"
        )


# ============================================================
# 4. DECIMAL ANGLE VALIDATION
# ============================================================

def test_decimal_angles_are_valid(
    reference_data
):

    for record in reference_data["references"]:

        angle = record["ayanamsha_degrees"]

        assert isinstance(angle, (int, float))

        assert 0.0 <= angle < 360.0


# ============================================================
# 5. DMS CONVERSION
# ============================================================

def convert_dms_to_degrees(dms):

    degrees, minutes, seconds = map(
        float,
        dms.split(":")
    )

    if not 0 <= minutes < 60:

        raise ValueError(
            "Invalid DMS minutes"
        )

    if not 0 <= seconds < 60:

        raise ValueError(
            "Invalid DMS seconds"
        )

    return (
        degrees
        + minutes / 60.0
        + seconds / 3600.0
    )


def test_dms_matches_decimal_values(
    reference_data
):

    for record in reference_data["references"]:

        dms_degrees = convert_dms_to_degrees(
            record["ayanamsha_dms"]
        )

        assert dms_degrees == pytest.approx(
            record["ayanamsha_degrees"],
            abs=1e-9
        ), (
            f"DMS mismatch for "
            f"{record['id']}"
        )


# ============================================================
# 6. REFERENCE CONVENTION VALIDATION
# ============================================================

def test_1956_standard_lahiri_convention(
    reference_data
):

    record = next(
        item
        for item in reference_data["references"]
        if item["id"] == "lahiri_1956_standard"
    )

    assert record["convention"] == (
        "revised_standard_lahiri"
    )

    assert record["ayanamsha_dms"] == (
        "23:15:00.658"
    )


def test_j2000_mean_lahiri_convention(
    reference_data
):

    record = next(
        item
        for item in reference_data["references"]
        if item["id"] == "lahiri_j2000_mean"
    )

    assert record["convention"] == (
        "standard_lahiri"
    )

    assert record["nutation_status"] == (
        "mean_no_nutation"
    )

    assert record["julian_day_tt"] == 2451545.0


# ============================================================
# 7. REFERENCE PRECISION VALIDATION
# ============================================================

def test_reference_precision_is_valid(
    reference_data
):

    for record in reference_data["references"]:

        precision = record["precision_arcseconds"]

        assert precision > 0

        assert precision <= 1.0


# ============================================================
# 8. REFERENCE IDENTIFIER VALIDATION
# ============================================================

def test_reference_identifiers_are_unique(
    reference_data
):

    identifiers = [

        record["id"]

        for record in reference_data["references"]
    ]

    assert len(identifiers) == len(
        set(identifiers)
    )


# ============================================================
# 9. REQUIRED REFERENCE RECORDS
# ============================================================

def test_required_reference_records_exist(
    reference_data
):

    identifiers = {

        record["id"]

        for record in reference_data["references"]
    }

    assert "lahiri_1956_standard" in identifiers

    assert "lahiri_j2000_mean" in identifiers


# ============================================================
# 10. REFERENCE SOURCE VALIDATION
# ============================================================

def test_reference_source_is_documented(
    reference_data
):

    assert reference_data["source"]

    for record in reference_data["references"]:

        assert record["source_note"].strip()


# ============================================================
# END OF ASTROVEDA REFERENCE CONSISTENCY TESTS
# ============================================================
