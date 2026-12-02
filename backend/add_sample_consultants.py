
from app.core.database import SessionLocal
from app.models.consultant import Consultant

db = SessionLocal()

sample_consultants = [
    {
        "name": "Aarav Sharma",
        "specialization": "Family Law",
        "experience_years": 5,
        "qualification": "LL.B.",
        "bio": "Sample profile for family-related legal matters.",
        "city": "Indore",
        "email": "aarav.sample@example.com",
        "is_available": True,
    },
    {
        "name": "Priya Verma",
        "specialization": "Employment Law",
        "experience_years": 4,
        "qualification": "LL.B.",
        "bio": "Sample profile for employment and workplace concerns.",
        "city": "Bhopal",
        "email": "priya.sample@example.com",
        "is_available": True,
    },
    {
        "name": "Rohan Mehta",
        "specialization": "Property Law",
        "experience_years": 7,
        "qualification": "LL.B., LL.M.",
        "bio": "Sample profile for property and tenancy-related matters.",
        "city": "Indore",
        "email": "rohan.sample@example.com",
        "is_available": True,
    },
    {
        "name": "Neha Patel",
        "specialization": "Consumer Law",
        "experience_years": 3,
        "qualification": "LL.B.",
        "bio": "Sample profile for consumer complaints and disputes.",
        "city": "Ujjain",
        "email": "neha.sample@example.com",
        "is_available": True,
    },
]

try:
    existing_count = db.query(Consultant).count()

    if existing_count > 0:
        print(
            f"Found {existing_count} existing consultant records. "
            "No sample records were added."
        )
    else:
        db.add_all([
            Consultant(**data)
            for data in sample_consultants
        ])
        db.commit()
        print(f"Added {len(sample_consultants)} sample consultants.")

except Exception:
    db.rollback()
    raise

finally:
    db.close()
