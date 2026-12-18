
import os

from sqlalchemy import create_engine, text
from sqlalchemy.engine import URL


# SQL Server configuration
SQL_SERVER = os.getenv(
    "ASTROVEDA_SQL_SERVER",
    r"localhost\SQLEXPRESS"
)

SQL_DATABASE = os.getenv(
    "ASTROVEDA_SQL_DATABASE",
    "Astroveda"
)

SQL_DRIVER = os.getenv(
    "ASTROVEDA_SQL_DRIVER",
    "ODBC Driver 18 for SQL Server"
)


def get_database_url():
    """Build SQL Server connection URL using Windows Authentication."""

    return URL.create(
        "mssql+pyodbc",
        host=SQL_SERVER,
        database=SQL_DATABASE,
        query={
            "driver": SQL_DRIVER,
            "trusted_connection": "yes",
            "TrustServerCertificate": "yes",
        },
    )


# Reusable SQLAlchemy engine
engine = create_engine(
    get_database_url(),
    pool_pre_ping=True,
    echo=False,
)


def test_connection():
    """Test connectivity to the Astroveda database."""

    with engine.connect() as connection:
        result = connection.execute(
            text("SELECT DB_NAME() AS database_name")
        )
        return result.scalar()
