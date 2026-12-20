from app.core.database import SessionLocal
from app.services.catalog_seed import seed_catalog


def main() -> None:
    db = SessionLocal()
    try:
        result = seed_catalog(db)
        print(f"Seed selesai: {result}")
    finally:
        db.close()


if __name__ == "__main__":
    main()