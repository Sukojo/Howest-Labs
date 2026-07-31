# seed.py (Located in /honeypot/, NOT in /app/)
from app.database import SessionLocal, engine, Base
from app.seed_cars import seed_cars

def run_seed():
    print("🌱 Starting database seed...")

    # 1. Ensure tables exist (creates honeypot.db if missing)
    Base.metadata.create_all(bind=engine)

    # 2. Run the seed
    db = SessionLocal()
    try:
        seed_cars(db)
        print("✅ Done!")
    except Exception as e:
        print(f"❌ Error seeding: {e}")
    finally:
        db.close()

if __name__ == "__main__":
    run_seed()
