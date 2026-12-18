
from unittest.mock import patch

import pytest
from fastapi.testclient import TestClient

from app.api.main import app


client = TestClient(app)


TEST_CHART_ID = "db9ab40c-702b-48ca-b264-8d19151d683e"


SAMPLE_CHART = {
    "chart_id": TEST_CHART_ID,
    "birth_details": {
        "birth_datetime_local": "1978-09-14T07:15:00+05:30",
        "birth_datetime_utc": "1978-09-14T01:45:00+00:00",
        "birth_place": "Kothagudem, Telangana, India",
        "latitude": 17.5511,
        "longitude": 80.6178,
    },
    "ayanamsha_mode": "Mean Lahiri",
    "calculation_status": "COMPLETED - REQUIRES REFERENCE VALIDATION",
    "planets": [],
    "houses": [],
    "calculation_settings": {},
    "astronomy": {},
    "vimshottari_dasha": {},
}


# --------------------------------------------------
# ROOT AND HEALTH ENDPOINT TESTS
# --------------------------------------------------

def test_root_endpoint():
    response = client.get("/")

    assert response.status_code == 200
    assert response.json()["application"] == "Astroveda"
    assert response.json()["status"] == "running"


def test_health_endpoint():
    response = client.get("/health")

    assert response.status_code == 200
    assert response.json() == {
        "application": "Astroveda",
        "status": "healthy",
    }


# --------------------------------------------------
# BIRTH CHART REQUEST VALIDATION
# --------------------------------------------------

def test_birth_chart_rejects_missing_timezone():
    response = client.post(
        "/birth-chart",
        json={
            "birth_datetime": "1978-09-14T07:15:00",
            "latitude": 17.5511,
            "longitude": 80.6178,
            "birth_place": "Kothagudem, Telangana, India",
            "ayanamsha_mode": "mean",
        },
    )

    assert response.status_code == 422


def test_birth_chart_rejects_invalid_coordinates():
    response = client.post(
        "/birth-chart",
        json={
            "birth_datetime": "1978-09-14T07:15:00+05:30",
            "latitude": 95,
            "longitude": 80.6178,
            "birth_place": "Kothagudem, Telangana, India",
            "ayanamsha_mode": "mean",
        },
    )

    assert response.status_code == 422


# --------------------------------------------------
# BIRTH CHART GENERATION AND DATABASE SAVE
# --------------------------------------------------

@patch("app.api.main.save_birth_chart")
@patch("app.api.main.generate_birth_chart")
def test_generate_and_save_birth_chart(
    mock_generate,
    mock_save,
):
    mock_generate.return_value = SAMPLE_CHART
    mock_save.return_value = TEST_CHART_ID

    response = client.post(
        "/birth-chart",
        json={
            "birth_datetime": "1978-09-14T07:15:00+05:30",
            "latitude": 17.5511,
            "longitude": 80.6178,
            "birth_place": "Kothagudem, Telangana, India",
            "ayanamsha_mode": "mean",
        },
    )

    assert response.status_code == 200
    assert response.json()["status"] == "success"
    assert response.json()["chart_id"] == TEST_CHART_ID

    mock_generate.assert_called_once()
    mock_save.assert_called_once_with(SAMPLE_CHART)


# --------------------------------------------------
# RETRIEVE EXISTING BIRTH CHART
# --------------------------------------------------

@patch("app.api.main.get_birth_chart")
def test_retrieve_existing_birth_chart(mock_get):
    mock_get.return_value = SAMPLE_CHART

    response = client.get(
        f"/birth-chart/{TEST_CHART_ID}"
    )

    assert response.status_code == 200
    assert response.json()["status"] == "success"
    assert response.json()["chart"]["chart_id"] == TEST_CHART_ID

    mock_get.assert_called_once_with(TEST_CHART_ID)


# --------------------------------------------------
# RETRIEVE NONEXISTENT BIRTH CHART
# --------------------------------------------------

@patch("app.api.main.get_birth_chart")
def test_retrieve_nonexistent_birth_chart(mock_get):
    mock_get.return_value = None

    response = client.get(
        "/birth-chart/nonexistent-chart-id"
    )

    assert response.status_code == 404
    assert response.json()["detail"] == "Birth chart not found."


# --------------------------------------------------
# DATABASE SAVE FAILURE
# --------------------------------------------------

@patch("app.api.main.save_birth_chart")
@patch("app.api.main.generate_birth_chart")
def test_birth_chart_database_save_failure(
    mock_generate,
    mock_save,
):
    mock_generate.return_value = SAMPLE_CHART
    mock_save.side_effect = Exception("Database unavailable")

    response = client.post(
        "/birth-chart",
        json={
            "birth_datetime": "1978-09-14T07:15:00+05:30",
            "latitude": 17.5511,
            "longitude": 80.6178,
            "birth_place": "Kothagudem, Telangana, India",
            "ayanamsha_mode": "mean",
        },
    )

    assert response.status_code == 500
    assert response.json()["detail"] == (
        "Birth chart generated, but database saving failed."
    )
