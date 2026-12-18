from app.database.connection import engine
from app.database.models import Base


def initialize_database():
    """Create missing Astroveda database tables."""

    Base.metadata.create_all(bind=engine)

    print("Astroveda database initialization successful.")

    for table_name in Base.metadata.tables:
        print(f"Verified model table: {table_name}")


if __name__ == "__main__":
    initialize_database()