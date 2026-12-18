
from datetime import datetime
from typing import Literal

from fastapi import FastAPI, HTTPException, Query
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel, Field, field_validator

from app.calculations.birth_chart_service import generate_birth_chart
from app.database.chart_repository import (
    save_birth_chart,
    get_birth_chart,
)
from app.calculations.vedic.divisional_chart_engine import (
    calculate_all_divisional_charts,
)
from app.database.divisional_chart_repository import (
    save_divisional_charts,
    get_divisional_charts,
)


# ==========================================
# APPLICATION CONFIGURATION
# ==========================================

app = FastAPI(
    title="Astroveda API",
    description="Vedic Astrology, Kundali and Birth Location Services",
    version="1.1.0",
)


# ==========================================
# CORS CONFIGURATION
# ==========================================

app.add_middleware(
    CORSMiddleware,
    allow_origins=[
        "http://localhost:5173",
        "http://127.0.0.1:5173",
    ],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


# ==========================================
# REQUEST MODEL
# ==========================================

class BirthChartRequest(BaseModel):
    birth_datetime: datetime

    latitude: float = Field(
        ge=-90,
        le=90,
    )

    longitude: float = Field(
        ge=-180,
        le=180,
    )

    birth_place: str = Field(
        min_length=2,
        max_length=255,
    )

    ayanamsha_mode: Literal["mean", "true"] | None = None

    @field_validator("birth_datetime")
    @classmethod
    def validate_birth_datetime(cls, value):
        if value.tzinfo is None or value.utcoffset() is None:
            raise ValueError(
                "Birth datetime must include a timezone offset."
            )

        return value


# ==========================================
# INDIA LOCATION DATA
# Initial sample data for API testing
# ==========================================

INDIA_LOCATIONS = [
    {
        "id": "IN-TG-KOTHAGUDEM",
        "name": "Kothagudem",
        "district": "Bhadradri Kothagudem",
        "state": "Telangana",
        "country": "India",
        "country_code": "IN",
        "latitude": 17.55,
        "longitude": 80.62,
        "timezone": "Asia/Kolkata",
    },
    {
        "id": "IN-TG-HYDERABAD",
        "name": "Hyderabad",
        "district": "Hyderabad",
        "state": "Telangana",
        "country": "India",
        "country_code": "IN",
        "latitude": 17.385,
        "longitude": 78.4867,
        "timezone": "Asia/Kolkata",
    },
    {
        "id": "IN-TG-WARANGAL",
        "name": "Warangal",
        "district": "Hanamkonda",
        "state": "Telangana",
        "country": "India",
        "country_code": "IN",
        "latitude": 17.9689,
        "longitude": 79.5941,
        "timezone": "Asia/Kolkata",
    },
    {
        "id": "IN-TG-KHAMMAM",
        "name": "Khammam",
        "district": "Khammam",
        "state": "Telangana",
        "country": "India",
        "country_code": "IN",
        "latitude": 17.2473,
        "longitude": 80.1514,
        "timezone": "Asia/Kolkata",
    },
    {
        "id": "IN-TG-NALGONDA",
        "name": "Nalgonda",
        "district": "Nalgonda",
        "state": "Telangana",
        "country": "India",
        "country_code": "IN",
        "latitude": 17.0575,
        "longitude": 79.2684,
        "timezone": "Asia/Kolkata",
    },
    {
        "id": "IN-TG-KARIMNAGAR",
        "name": "Karimnagar",
        "district": "Karimnagar",
        "state": "Telangana",
        "country": "India",
        "country_code": "IN",
        "latitude": 18.4386,
        "longitude": 79.1288,
        "timezone": "Asia/Kolkata",
    },
    {
        "id": "IN-TG-NIZAMABAD",
        "name": "Nizamabad",
        "district": "Nizamabad",
        "state": "Telangana",
        "country": "India",
        "country_code": "IN",
        "latitude": 18.6725,
        "longitude": 78.0941,
        "timezone": "Asia/Kolkata",
    },
    {
        "id": "IN-TG-SIDDIPET",
        "name": "Siddipet",
        "district": "Siddipet",
        "state": "Telangana",
        "country": "India",
        "country_code": "IN",
        "latitude": 18.1018,
        "longitude": 78.852,
        "timezone": "Asia/Kolkata",
    },
    {
        "id": "IN-TG-MAHBUBNAGAR",
        "name": "Mahbubnagar",
        "district": "Mahbubnagar",
        "state": "Telangana",
        "country": "India",
        "country_code": "IN",
        "latitude": 16.7375,
        "longitude": 78.0081,
        "timezone": "Asia/Kolkata",
    },
    {
        "id": "IN-TG-ADILABAD",
        "name": "Adilabad",
        "district": "Adilabad",
        "state": "Telangana",
        "country": "India",
        "country_code": "IN",
        "latitude": 19.6641,
        "longitude": 78.532,
        "timezone": "Asia/Kolkata",
    },
    {
        "id": "IN-TG-MALLAMPET",
        "name": "Mallampet",
        "district": "Medchal-Malkajgiri",
        "state": "Telangana",
        "country": "India",
        "country_code": "IN",
        "latitude": 17.55,
        "longitude": 78.36,
        "timezone": "Asia/Kolkata",
    },
    {
        "id": "IN-TG-BACHUPALLY",
        "name": "Bachupally",
        "district": "Medchal-Malkajgiri",
        "state": "Telangana",
        "country": "India",
        "country_code": "IN",
        "latitude": 17.545,
        "longitude": 78.365,
        "timezone": "Asia/Kolkata",
    },
]


# ==========================================
# ROOT ENDPOINT
# ==========================================

@app.get("/")
def root():
    return {
        "application": "Astroveda",
        "message": "Welcome to Astroveda API",
        "version": "1.1.0",
        "status": "running",
    }


# ==========================================
# HEALTH CHECK
# ==========================================

@app.get("/health")
def health_check():
    return {
        "application": "Astroveda",
        "status": "healthy",
    }


# ==========================================
# SEARCH BIRTH LOCATIONS
# ==========================================

@app.get("/locations/search")
def search_locations(
    q: str = Query(
        min_length=2,
        max_length=100,
        description="Search by city, town, village or district",
    ),
    limit: int = Query(
        default=10,
        ge=1,
        le=50,
    ),
):
    search_term = q.strip().casefold()

    if len(search_term) < 2:
        raise HTTPException(
            status_code=422,
            detail="Enter at least two characters.",
        )

    results = []

    for location in INDIA_LOCATIONS:

        searchable_fields = [
            location["name"],
            location["district"],
            location["state"],
        ]

        if any(
            search_term in field.casefold()
            for field in searchable_fields
        ):
            results.append(location)

    return {
        "status": "success",
        "query": q,
        "count": len(results[:limit]),
        "locations": results[:limit],
    }


# ==========================================
# GET LOCATION DETAILS
# ==========================================

@app.get("/locations/{location_id}")
def get_location_details(location_id: str):

    for location in INDIA_LOCATIONS:
        if location["id"] == location_id:
            return {
                "status": "success",
                "location": location,
            }

    raise HTTPException(
        status_code=404,
        detail="Location not found.",
    )


# ==========================================
# LIST SUPPORTED COUNTRIES
# ==========================================

@app.get("/locations/countries")
def get_supported_countries():

    return {
        "status": "success",
        "countries": [
            {
                "code": "IN",
                "name": "India",
                "supported": True,
            }
        ],
    }


# ==========================================
# LIST INDIAN STATES
# ==========================================

@app.get("/locations/states")
def get_indian_states():

    states = sorted({
        location["state"]
        for location in INDIA_LOCATIONS
    })

    return {
        "status": "success",
        "country": "India",
        "states": states,
    }


# ==========================================
# GENERATE AND SAVE BIRTH CHART
# ==========================================

@app.post("/birth-chart")
def generate_birth_chart_api(request: BirthChartRequest):

    # STEP 1: Calculate the natal D1 chart.
    try:
        chart = generate_birth_chart(
            birth_datetime=request.birth_datetime,
            latitude=request.latitude,
            longitude=request.longitude,
            birth_place=request.birth_place,
            ayanamsha_mode=request.ayanamsha_mode,
        )

        # STEP 2: Calculate all 16 supported Shodasha Vargas from D1.
        divisional_charts = calculate_all_divisional_charts(chart)

    except (ValueError, TypeError) as error:
        raise HTTPException(
            status_code=422,
            detail=str(error),
        ) from error

    except Exception as error:
        raise HTTPException(
            status_code=500,
            detail="Birth or divisional chart calculation failed.",
        ) from error

    # STEP 3: Save the D1 chart first, then its 16 divisional charts.
    try:
        chart_id = save_birth_chart(chart)

        saved_count = save_divisional_charts(
            chart_id,
            divisional_charts,
        )

        if saved_count != 16:
            raise RuntimeError(
                f"Expected to save 16 divisional charts, saved {saved_count}."
            )

    except Exception as error:
        # The D1 save and divisional save use separate repository transactions.
        # If the second operation fails, the D1 record may already exist.
        raise HTTPException(
            status_code=500,
            detail=(
                "Birth chart was calculated, but saving the complete chart "
                f"set failed. Details: {error}"
            ),
        ) from error

    return {
        "status": "success",
        "message": "Birth chart and all 16 divisional charts generated and saved successfully.",
        "chart_id": chart_id,
        "chart": chart,
        "divisional_charts": divisional_charts,
    }


# ==========================================
# RETRIEVE SAVED BIRTH CHART
# ==========================================

@app.get("/birth-chart/{chart_id}")
def retrieve_birth_chart_api(chart_id: str):

    try:
        chart = get_birth_chart(chart_id)

        if chart is None:
            raise HTTPException(
                status_code=404,
                detail="Birth chart not found.",
            )

        saved_divisional_charts = get_divisional_charts(chart_id)

        # The repository returns a list. Convert it to the same D1/D2/.../D60
        # dictionary structure used by the calculation engine and POST endpoint.
        divisional_charts = {
            f"D{item['divisional_factor']}": item
            for item in saved_divisional_charts
        }

    except HTTPException:
        raise

    except Exception as error:
        raise HTTPException(
            status_code=500,
            detail="Unable to retrieve birth chart and divisional charts.",
        ) from error

    return {
        "status": "success",
        "message": "Birth chart and saved divisional charts retrieved successfully.",
        "chart": chart,
        "divisional_charts": divisional_charts,
        "divisional_chart_count": len(divisional_charts),
    }
