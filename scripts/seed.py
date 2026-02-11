"""Database seeding script for development and testing.

This script populates the database with sample data including:
- Demo users
- Demo patients
- Sample medical notes from SOAP files

Usage:
    python scripts/seed.py
    # or from docker:
    docker compose exec api uv run python scripts/seed.py
"""

from datetime import date, datetime, timezone
from pathlib import Path
import sys

# Add parent directory to path to import app modules
sys.path.insert(0, str(Path(__file__).parent.parent))

from app.config import get_settings  # noqa: E402
from app.core.security import get_password_hash  # noqa: E402
from app.database import SessionLocal  # noqa: E402
from app.models.patient import Patient  # noqa: E402
from app.models.patient_note import PatientNote  # noqa: E402
from app.models.user import User  # noqa: E402

settings = get_settings()


def seed_database():
    """Seed the database with sample data."""
    print("🌱 Starting database seeding...")

    db = SessionLocal()
    try:
        # 1. Create demo user
        print("  → Creating demo user...")
        existing_user = db.query(User).filter(User.email == "demo@example.com").first()
        if existing_user:
            print("    ℹ️  Demo user already exists")
            demo_user = existing_user
        else:
            demo_user = User(
                email="demo@example.com",
                password_hash=get_password_hash("demopass123"),
            )
            db.add(demo_user)
            db.commit()
            db.refresh(demo_user)
            print("    ✓ Demo user created (email: demo@example.com, password: demopass123)")

        # 2. Create demo patient
        print("  → Creating demo patient...")
        existing_patient = db.query(Patient).filter(Patient.mrn == "DEMO001").first()
        if existing_patient:
            print("    ℹ️  Demo patient already exists")
            demo_patient = existing_patient
        else:
            demo_patient = Patient(
                mrn="DEMO001",
                name="John Doe",
                date_of_birth=date(1985, 3, 15),
            )
            db.add(demo_patient)
            db.commit()
            db.refresh(demo_patient)
            print("    ✓ Demo patient created (MRN: DEMO001, Name: John Doe)")

        # 3. Load SOAP notes from medical-notes/ directory
        print("  → Loading SOAP notes from medical-notes/...")
        medical_notes_dir = Path(__file__).parent.parent / "medical-notes"

        # Check if patient already has notes
        existing_notes_count = (
            db.query(PatientNote).filter(PatientNote.patient_id == demo_patient.id).count()
        )

        if existing_notes_count > 0:
            print(f"    ℹ️  Patient already has {existing_notes_count} notes")
        else:
            # Read and create notes from all SOAP files
            soap_files = sorted(medical_notes_dir.glob("soap_*.txt"))

            if not soap_files:
                print("    ⚠️  No SOAP files found in medical-notes/")
            else:
                notes_created = 0
                for soap_file in soap_files:
                    content = soap_file.read_text()

                    # Extract date from first line (format: "SOAP Note - Encounter Date: YYYY-MM-DD")
                    first_line = content.split("\n")[0]
                    try:
                        date_str = first_line.split("Encounter Date: ")[1].strip()
                        taken_at = datetime.strptime(date_str, "%Y-%m-%d").replace(
                            tzinfo=timezone.utc
                        )
                    except (IndexError, ValueError):
                        # Fallback to current date if parsing fails
                        taken_at = datetime.now(timezone.utc)

                    note = PatientNote(
                        patient_id=demo_patient.id,
                        taken_at=taken_at,
                        content=content,
                    )
                    db.add(note)
                    notes_created += 1

                db.commit()
                print(f"    ✓ Created {notes_created} notes from SOAP files")

        print()
        print("✅ Database seeding complete!")
        print()
        print("📊 Summary:")
        print("  - Users: demo@example.com (password: demopass123)")
        print("  - Patients: John Doe (MRN: DEMO001)")
        print(
            f"  - Notes: {db.query(PatientNote).filter(PatientNote.patient_id == demo_patient.id).count()} notes for demo patient"
        )
        print()
        print("🚀 You can now:")
        print("  1. Login: POST /auth/token (username: demo@example.com, password: demopass123)")
        print("  2. List patients: GET /patients")
        print("  3. View notes: GET /patients/{patient_id}/notes")

    except Exception as e:
        print(f"❌ Error during seeding: {e}")
        db.rollback()
        raise
    finally:
        db.close()


if __name__ == "__main__":
    seed_database()
