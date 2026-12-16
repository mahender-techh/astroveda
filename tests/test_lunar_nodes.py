
from datetime import datetime, timezone

import pytest

from app.calculations.astronomy.lunar_nodes import (
    calculate_mean_lunar_nodes,
    calculate_mean_lunar_node_positions,
    calculate_mean_rahu,
    calculate_ketu,
    get_julian_day_tt,
)


# Test birth details
BIRTH_DATE = datetime(
    1978, 9, 14,
    2, 0,
    tzinfo=timezone.utc
)


def test_julian_day_tt():
    jd = get_julian_day_tt(BIRTH_DATE)

    assert isinstance(jd, float)
    assert 2443765.0 < jd < 2443766.0


def test_rahu_longitude_range():
    jd = get_julian_day_tt(BIRTH_DATE)

    rahu = calculate_mean_rahu(jd)

    assert 0.0 <= rahu < 360.0


def test_ketu_exactly_opposite_rahu():
    jd = get_julian_day_tt(BIRTH_DATE)

    rahu = calculate_mean_rahu(jd)
    ketu = calculate_ketu(rahu)

    separation = (ketu - rahu) % 360.0

    assert separation == pytest.approx(
        180.0,
        abs=1e-10
    )


def test_both_nodes_are_returned():
    result = calculate_mean_lunar_nodes(
        BIRTH_DATE
    )

    assert "rahu" in result
    assert "ketu" in result

    assert result["rahu"]["planet"] == "Rahu"
    assert result["ketu"]["planet"] == "Ketu"


def test_node_output_format():
    records = calculate_mean_lunar_node_positions(
        BIRTH_DATE
    )

    assert len(records) == 2

    assert records[0]["planet"] == "Rahu"
    assert records[1]["planet"] == "Ketu"

    for record in records:
        assert "tropical_longitude" in record
        assert "ecliptic_latitude" in record
        assert "node_type" in record


def test_node_positions_change_with_date():
    later_date = datetime(
        1979, 9, 14,
        2, 0,
        tzinfo=timezone.utc
    )

    first = calculate_mean_lunar_nodes(
        BIRTH_DATE
    )

    second = calculate_mean_lunar_nodes(
        later_date
    )

    assert (
        first["rahu"]["tropical_longitude"]
        != second["rahu"]["tropical_longitude"]
    )


def test_timezone_naive_datetime_rejected():
    naive_datetime = datetime(
        1978, 9, 14,
        2, 0
    )

    with pytest.raises(ValueError):
        calculate_mean_lunar_nodes(
            naive_datetime
        )


def test_invalid_julian_day_rejected():
    with pytest.raises(ValueError):
        calculate_mean_rahu(float("nan"))
