"""Script to manually vectorize patient notes.

This script chunks and embeds all patient notes, storing the embeddings
in the database for use with the RAG Q&A system.

Usage:
    # Vectorize all patients' notes
    uv run python scripts/vectorize_notes.py

    # Vectorize specific patient
    uv run python scripts/vectorize_notes.py --patient-id <patient_id>

    # Dry run (show what would be done)
    uv run python scripts/vectorize_notes.py --dry-run
"""

import argparse
import sys
from pathlib import Path

# Add parent directory to path to import app modules
sys.path.insert(0, str(Path(__file__).parent.parent))

from app.config import get_settings
from app.database import SessionLocal
from app.models.patient import Patient
from app.models.patient_note import PatientNote
from app.services.vectorization_service import (
    ChunkingService,
    OpenAIEmbeddingService,
    VectorizationService,
)


def vectorize_all_patients(dry_run: bool = False):
    """Vectorize notes for all patients."""
    settings = get_settings()

    if not settings.has_openai_key:
        print("❌ Error: OPENAI_API_KEY is not configured.")
        print("   Please set OPENAI_API_KEY in your .env file to use vectorization.")
        sys.exit(1)

    print(f"🔑 Using OpenAI API key: {settings.openai_api_key[:8]}...")
    print(f"📦 Embedding model: text-embedding-3-small")
    print()

    db = SessionLocal()
    try:
        patients = db.query(Patient).all()
        print(f"📊 Found {len(patients)} patient(s)")

        if dry_run:
            print("\n🔍 DRY RUN MODE - No changes will be made\n")

        for i, patient in enumerate(patients, 1):
            print(f"\n[{i}/{len(patients)}] Processing patient: {patient.name} (MRN: {patient.mrn})")

            notes = db.query(PatientNote).filter(PatientNote.patient_id == patient.id).all()
            print(f"   📝 Found {len(notes)} note(s)")

            if dry_run:
                for note in notes:
                    print(f"      - Note {note.id[:8]}... ({len(note.content)} chars)")
                continue

            if not notes:
                print("   ⏭️  Skipping (no notes)")
                continue

            # Initialize services
            chunking_service = ChunkingService(chunk_size=1000, overlap=200)
            embedding_service = OpenAIEmbeddingService(
                api_key=settings.openai_api_key, model="text-embedding-3-small"
            )
            vectorization_service = VectorizationService(
                db=db,
                chunking_service=chunking_service,
                embedding_service=embedding_service,
            )

            # Vectorize all notes for this patient
            try:
                results = vectorization_service.vectorize_patient_notes(patient.id)
                total_chunks = sum(results.values())
                print(f"   ✅ Vectorized {len(results)} note(s), created {total_chunks} embedding(s)")
            except Exception as e:
                print(f"   ❌ Error vectorizing patient notes: {e}")

        if not dry_run:
            print("\n✅ Vectorization complete!")
        else:
            print("\n✅ Dry run complete!")

    finally:
        db.close()


def vectorize_patient(patient_id: str, dry_run: bool = False):
    """Vectorize notes for a specific patient."""
    settings = get_settings()

    if not settings.has_openai_key:
        print("❌ Error: OPENAI_API_KEY is not configured.")
        sys.exit(1)

    db = SessionLocal()
    try:
        patient = db.query(Patient).filter(Patient.id == patient_id).first()
        if not patient:
            print(f"❌ Error: Patient with ID {patient_id} not found")
            sys.exit(1)

        print(f"👤 Patient: {patient.name} (MRN: {patient.mrn})")

        notes = db.query(PatientNote).filter(PatientNote.patient_id == patient.id).all()
        print(f"📝 Found {len(notes)} note(s)")

        if dry_run:
            print("\n🔍 DRY RUN MODE - No changes will be made")
            for note in notes:
                print(f"   - Note {note.id[:8]}... ({len(note.content)} chars)")
            return

        if not notes:
            print("⏭️  No notes to vectorize")
            return

        # Initialize services
        chunking_service = ChunkingService(chunk_size=1000, overlap=200)
        embedding_service = OpenAIEmbeddingService(
            api_key=settings.openai_api_key, model="text-embedding-3-small"
        )
        vectorization_service = VectorizationService(
            db=db,
            chunking_service=chunking_service,
            embedding_service=embedding_service,
        )

        # Vectorize
        results = vectorization_service.vectorize_patient_notes(patient.id)
        total_chunks = sum(results.values())
        print(f"\n✅ Vectorized {len(results)} note(s), created {total_chunks} embedding(s)")

    finally:
        db.close()


def main():
    """Main entry point."""
    parser = argparse.ArgumentParser(
        description="Vectorize patient notes for RAG Q&A system",
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog=__doc__,
    )
    parser.add_argument(
        "--patient-id", help="Vectorize notes for a specific patient ID", type=str
    )
    parser.add_argument(
        "--dry-run",
        action="store_true",
        help="Show what would be done without making changes",
    )

    args = parser.parse_args()

    print("🚀 Healthcare Data API - Note Vectorization Script")
    print("=" * 60)
    print()

    if args.patient_id:
        vectorize_patient(args.patient_id, dry_run=args.dry_run)
    else:
        vectorize_all_patients(dry_run=args.dry_run)


if __name__ == "__main__":
    main()
