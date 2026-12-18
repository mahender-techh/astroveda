
from datetime import datetime
from uuid import uuid4

from sqlalchemy import (
    DateTime,
    Float,
    ForeignKey,
    Integer,
    String,
    Text,
)
from sqlalchemy.orm import (
    DeclarativeBase,
    Mapped,
    mapped_column,
    relationship,
)


# ============================================================
# 1. BASE MODEL
# ============================================================

class Base(DeclarativeBase):
    pass


# ============================================================
# 2. BIRTH CHART
# ============================================================

class BirthChart(Base):
    __tablename__ = "birth_charts"

    chart_id: Mapped[str] = mapped_column(
        String(36),
        primary_key=True,
        default=lambda: str(uuid4()),
    )

    birth_datetime_local: Mapped[str] = mapped_column(
        String(50),
        nullable=False,
    )

    birth_datetime_utc: Mapped[str] = mapped_column(
        String(50),
        nullable=False,
    )

    birth_place: Mapped[str] = mapped_column(
        String(255),
        nullable=False,
    )

    latitude: Mapped[float] = mapped_column(
        Float,
        nullable=False,
    )

    longitude: Mapped[float] = mapped_column(
        Float,
        nullable=False,
    )

    ayanamsha_mode: Mapped[str] = mapped_column(
        String(30),
        nullable=False,
    )

    calculation_status: Mapped[str] = mapped_column(
        String(100),
        nullable=False,
    )

    calculation_metadata_json: Mapped[str | None] = mapped_column(
        Text,
        nullable=True,
    )

    astronomy_metadata_json: Mapped[str | None] = mapped_column(
        Text,
        nullable=True,
    )

    dasha_json: Mapped[str | None] = mapped_column(
        Text,
        nullable=True,
    )

    created_at: Mapped[datetime] = mapped_column(
        DateTime,
        default=datetime.utcnow,
        nullable=False,
    )

    planets: Mapped[list["PlanetaryPosition"]] = relationship(
        back_populates="birth_chart",
        cascade="all, delete-orphan",
    )

    houses: Mapped[list["HouseDetail"]] = relationship(
        back_populates="birth_chart",
        cascade="all, delete-orphan",
    )


# ============================================================
# 3. D1 PLANETARY POSITIONS
# ============================================================

class PlanetaryPosition(Base):
    __tablename__ = "planetary_positions"

    id: Mapped[int] = mapped_column(
        Integer,
        primary_key=True,
        autoincrement=True,
    )

    chart_id: Mapped[str] = mapped_column(
        String(36),
        ForeignKey("birth_charts.chart_id"),
        nullable=False,
    )

    planet: Mapped[str] = mapped_column(
        String(30),
        nullable=False,
    )

    tropical_longitude: Mapped[float | None] = mapped_column(
        Float,
        nullable=True,
    )

    sidereal_longitude: Mapped[float | None] = mapped_column(
        Float,
        nullable=True,
    )

    rashi: Mapped[str | None] = mapped_column(
        String(30),
        nullable=True,
    )

    degree_in_rashi: Mapped[float | None] = mapped_column(
        Float,
        nullable=True,
    )

    nakshatra: Mapped[str | None] = mapped_column(
        String(50),
        nullable=True,
    )

    nakshatra_number: Mapped[int | None] = mapped_column(
        Integer,
        nullable=True,
    )

    pada: Mapped[int | None] = mapped_column(
        Integer,
        nullable=True,
    )

    house: Mapped[int | None] = mapped_column(
        Integer,
        nullable=True,
    )

    house_lord: Mapped[str | None] = mapped_column(
        String(30),
        nullable=True,
    )

    dignity: Mapped[str | None] = mapped_column(
        String(50),
        nullable=True,
    )

    optional_fields_json: Mapped[str | None] = mapped_column(
        Text,
        nullable=True,
    )

    birth_chart: Mapped["BirthChart"] = relationship(
        back_populates="planets",
    )


# ============================================================
# 4. D1 HOUSE DETAILS
# ============================================================

class HouseDetail(Base):
    __tablename__ = "house_details"

    id: Mapped[int] = mapped_column(
        Integer,
        primary_key=True,
        autoincrement=True,
    )

    chart_id: Mapped[str] = mapped_column(
        String(36),
        ForeignKey("birth_charts.chart_id"),
        nullable=False,
    )

    house_number: Mapped[int] = mapped_column(
        Integer,
        nullable=False,
    )

    rashi: Mapped[str | None] = mapped_column(
        String(30),
        nullable=True,
    )

    house_lord: Mapped[str | None] = mapped_column(
        String(30),
        nullable=True,
    )

    planets_json: Mapped[str | None] = mapped_column(
        Text,
        nullable=True,
    )

    birth_chart: Mapped["BirthChart"] = relationship(
        back_populates="houses",
    )


# ============================================================
# 5. DIVISIONAL CHARTS
# ============================================================

class DivisionalChart(Base):
    __tablename__ = "divisional_charts"

    id: Mapped[int] = mapped_column(
        Integer,
        primary_key=True,
        autoincrement=True,
    )

    chart_id: Mapped[str] = mapped_column(
        String(36),
        ForeignKey("birth_charts.chart_id"),
        nullable=False,
    )

    divisional_factor: Mapped[int] = mapped_column(
        Integer,
        nullable=False,
    )

    chart_type: Mapped[str] = mapped_column(
        String(100),
        nullable=False,
    )

    house_system: Mapped[str] = mapped_column(
        String(30),
        nullable=False,
    )

    ayanamsha_mode: Mapped[str | None] = mapped_column(
        String(30),
        nullable=True,
    )

    ayanamsha_degrees: Mapped[float | None] = mapped_column(
        Float,
        nullable=True,
    )

    ascendant_json: Mapped[str | None] = mapped_column(
        Text,
        nullable=True,
    )

    total_planets: Mapped[int] = mapped_column(
        Integer,
        nullable=False,
    )

    total_houses: Mapped[int] = mapped_column(
        Integer,
        nullable=False,
    )

    planetary_positions: Mapped[
        list["DivisionalPlanetaryPosition"]
    ] = relationship(
        back_populates="divisional_chart",
        cascade="all, delete-orphan",
    )

    houses: Mapped[
        list["DivisionalHouse"]
    ] = relationship(
        back_populates="divisional_chart",
        cascade="all, delete-orphan",
    )


# ============================================================
# 6. DIVISIONAL PLANETARY POSITIONS
# ============================================================

class DivisionalPlanetaryPosition(Base):
    __tablename__ = "divisional_planetary_positions"

    id: Mapped[int] = mapped_column(
        Integer,
        primary_key=True,
        autoincrement=True,
    )

    divisional_chart_id: Mapped[int] = mapped_column(
        Integer,
        ForeignKey("divisional_charts.id"),
        nullable=False,
    )

    planet: Mapped[str] = mapped_column(
        String(30),
        nullable=False,
    )

    natal_sidereal_longitude: Mapped[float] = mapped_column(
        Float,
        nullable=False,
    )

    rashi: Mapped[str] = mapped_column(
        String(30),
        nullable=False,
    )

    rashi_index: Mapped[int] = mapped_column(
        Integer,
        nullable=False,
    )

    degree_in_rashi: Mapped[float] = mapped_column(
        Float,
        nullable=False,
    )

    divisional_longitude: Mapped[float] = mapped_column(
        Float,
        nullable=False,
    )

    house: Mapped[int] = mapped_column(
        Integer,
        nullable=False,
    )

    house_lord: Mapped[str] = mapped_column(
        String(30),
        nullable=False,
    )

    division_number: Mapped[int] = mapped_column(
        Integer,
        nullable=False,
    )

    division_size: Mapped[float] = mapped_column(
        Float,
        nullable=False,
    )

    divisional_chart: Mapped["DivisionalChart"] = relationship(
        back_populates="planetary_positions",
    )


# ============================================================
# 7. DIVISIONAL HOUSE DETAILS
# ============================================================

class DivisionalHouse(Base):
    __tablename__ = "divisional_houses"

    id: Mapped[int] = mapped_column(
        Integer,
        primary_key=True,
        autoincrement=True,
    )

    divisional_chart_id: Mapped[int] = mapped_column(
        Integer,
        ForeignKey("divisional_charts.id"),
        nullable=False,
    )

    house_number: Mapped[int] = mapped_column(
        Integer,
        nullable=False,
    )

    rashi: Mapped[str] = mapped_column(
        String(30),
        nullable=False,
    )

    rashi_index: Mapped[int] = mapped_column(
        Integer,
        nullable=False,
    )

    house_lord: Mapped[str] = mapped_column(
        String(30),
        nullable=False,
    )

    planets_json: Mapped[str] = mapped_column(
        Text,
        nullable=False,
    )

    divisional_chart: Mapped["DivisionalChart"] = relationship(
        back_populates="houses",
    )
