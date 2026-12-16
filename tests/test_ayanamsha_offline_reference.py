
# ============================================================
# ASTROVEDA - OFFLINE AYANAMSHA REFERENCE VALIDATION
# ============================================================

import json
from pathlib import Path

import pytest


REFERENCE_FILE = (
    Path(__file__).parent
    / "reference_data"
    / "ayanamsha_reference.json"
)


# ============================================================
# 1. LOAD REFERENCE DATA
# ============================================================

@pytest.fixture(scope="module")
def reference_data():

    assert REFERENCE_FILE.exists(), (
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
# 2. DATASET STRUCTURE
# ============================================================

def test_reference_dataset_name(reference_data):

    assert reference_data["reference_name"] == (
        "Astroveda Standard Lahiri Reference Dataset"
    )


def test_reference_dataset_version(reference_data):

    assert reference_data["version"] == "1.0"


def test_reference_records_exist(reference_data):

    assert len(reference_data["references"]) == 2


# ============================================================
# 3. REFERENCE RECORD VALIDATION
# ============================================================

def test_reference_record_fields(reference_data):

    required_fields = [

        "id",
        "date_tt",
        "julian_day_tt",
        "ayanamsha_degrees",
        "ayanamsha_dms",
        "convention",
        "nutation_status",
        "precision_arcseconds",
        "source_note",
    ]

    for record in reference_data["references"]:

        for field in required_fields:

            assert field in record, (
                f"Missing field: {field}"
            )


def test_reference_ids_are_unique(reference_data):

    ids = [
        record["id"]
        for record in reference_data["references"]
    ]

    assert len(ids) == len(set(ids))


# ============================================================
# 4. JULIAN DAY VALIDATION
# ============================================================

def test_julian_day_values(reference_data):

    expected_values = {

        "lahiri_1956_standard": 2435553.5,

        "lahiri_j2000_mean": 2451545.0,
    }

    for record in reference_data["references"]:

        expected = expected_values[record["id"]]

        assert record["julian_day_tt"] == pytest.approx(
            expected,
            abs=0.000001
        )


# ============================================================
# 5. ANGLE RANGE VALIDATION
# ============================================================

def test_ayanamsha_angle_range(reference_data):

    for record in reference_data["references"]:

        angle = record["ayanamsha_degrees"]

        assert isinstance(angle, (int, float))

        assert 0.0 <= angle < 360.0


# ============================================================
# 6. DMS AND DECIMAL CONSISTENCY
# ============================================================

def dms_to_degrees(dms):

    degrees, minutes, seconds = map(
        float,
        dms.split(":")
    )

    return (
        degrees
        + minutes / 60.0
        + seconds / 3600.0
    )


@pytest.mark.parametrize(
    "reference_id",
    [
        "lahiri_1956_standard",
        "lahiri_j2000_mean",
    ]
)
def test_dms_matches_decimal_angle(
    reference_data,
    reference_id
):

    record = next(
        item
        for item in reference_data["references"]
        if item["id"] == reference_id
    )

    calculated_degrees = dms_to_degrees(
        record["ayanamsha_dms"]
    )

    assert calculated_degrees == pytest.approx(
        record["ayanamsha_degrees"],
        abs=1e-9
    )


# ============================================================
# 7. CONVENTION VALIDATION
# ============================================================

def test_standard_lahiri_convention(reference_data):

    record = next(
        item
        for item in reference_data["references"]
        if item["id"] == "lahiri_1956_standard"
    )

    assert record["convention"] == (
        "revised_standard_lahiri"
    )


def test_j2000_mean_convention(reference_data):

    record = next(
        item
        for item in reference_data["references"]
        if item["id"] == "lahiri_j2000_mean"
    )

    assert record["convention"] == "standard_lahiri"

    assert record["nutation_status"] == (
        "mean_no_nutation"
    )


# ============================================================
# 8. REFERENCE PRECISION VALIDATION
# ============================================================

def test_reference_precision(reference_data):

    for record in reference_data["references"]:

        assert record["precision_arcseconds"] > 0

        assert record["precision_arcseconds"] <= 1.0


# ============================================================
# END OF OFFLINE REFERENCE TESTS
# ============================================================
