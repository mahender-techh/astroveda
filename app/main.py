
from datetime import datetime
from typing import Literal

from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel, Field, field_validator

from app.calculations.birth_chart_service import generate_birth_chart
from app.database.chart_repository import (
    save_birth_chart,
    get_birth_chart,
)


# --------------------------------------------------
# FASTAPI APPLICATION
# --------------------------------------------------

app = FastAPI(
    title="Astroveda API",
    description="Vedic Astrology Calculation and Kundali Services",
    version="1.0.0",
)


# --------------------------------------------------
# CORS CONFIGURATION
# --------------------------------------------------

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


# --------------------------------------------------
# BIRTH CHART REQUEST MODEL
# --------------------------------------------------

class BirthChartRequest(BaseModel):
    birth_datetime: datetime
    latitude: float = Field(ge=-90, le=90)
    longitude: float = Field(ge=-180, le=180)
    birth_place: str = Field(min_length=2, max_length=255)
    ayanamsha_mode: Literal["mean", "true"] | None = None

    @field_validator("birth_datetime")
    @classmethod
    def validate_birth_datetime(cls, value):
        if value.tzinfo is None or value.utcoffset() is None:
            raise ValueError(
                "Birth datetime must include a timezone offset."
            )
        return value


# --------------------------------------------------
# ROOT ENDPOINT
# --------------------------------------------------

@app.get("/")
def root():
    return {
        "application": "Astroveda",
        "message": "Welcome to Astroveda API",
        "version": "1.0.0",
        "status": "running",
    }


# --------------------------------------------------
# HEALTH CHECK
# --------------------------------------------------

@app.get("/health")
def health_check():
    return {
        "application": "Astroveda",
        "status": "healthy",
    }


# --------------------------------------------------
# GENERATE AND SAVE BIRTH CHART
# --------------------------------------------------

@app.post("/birth-chart")
def generate_birth_chart_api(request: BirthChartRequest):

    try:
        chart = generate_birth_chart(
            birth_datetime=request.birth_datetime,
            latitude=request.latitude,
            longitude=request.longitude,
            birth_place=request.birth_place,
            ayanamsha_mode=request.ayanamsha_mode,
        )

    except (ValueError, TypeError) as error:
        raise HTTPException(
            status_code=422,
            detail=str(error),
        ) from error

    except Exception as error:
        raise HTTPException(
            status_code=500,
            detail="Birth chart calculation failed.",
        ) from error

    try:
        chart_id = save_birth_chart(chart)

    except Exception as error:
        raise HTTPException(
            status_code=500,
            detail="Birth chart generated, but database saving failed.",
        ) from error

    return {
        "status": "success",
        "message": "Birth chart generated and saved successfully",
        "chart_id": chart_id,
        "chart": chart,
    }


# --------------------------------------------------
# RETRIEVE SAVED BIRTH CHART
# --------------------------------------------------

@app.get("/birth-chart/{chart_id}")
def retrieve_birth_chart_api(chart_id: str):

    try:
        chart = get_birth_chart(chart_id)

        if chart is None:
            raise HTTPException(
                status_code=404,
                detail="Birth chart not found.",
            )

        return {
            "status": "success",
            "message": "Birth chart retrieved successfully",
            "chart": chart,
        }

    except HTTPException:
        raise

    except Exception as error:
        raise HTTPException(
            status_code=500,
            detail="Failed to retrieve birth chart.",
        ) from error
