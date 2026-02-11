"""Service layer for patient note management."""

from fastapi import HTTPException, status
from sqlalchemy.orm import Session

from app.models.patient import Patient
from app.models.patient_note import PatientNote
from app.schemas.patient_note import PatientNoteCreate


class PatientNoteService:
    """Service class for patient note-related operations."""

    def __init__(self, db: Session):
        """Initialize the PatientNoteService with a database session."""
        self.db = db

    def create_note(self, patient_id: str, note_data: PatientNoteCreate) -> PatientNote:
        """Create a new note for a patient."""
        # Verify patient exists
        patient = self.db.query(Patient).filter(Patient.id == patient_id).first()
        if not patient:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="Patient not found",
            )

        note = PatientNote(
            patient_id=patient_id,
            **note_data.model_dump(),
        )
        self.db.add(note)
        self.db.commit()
        self.db.refresh(note)
        return note

    def list_notes(
        self,
        patient_id: str,
        skip: int = 0,
        limit: int = 10,
    ) -> tuple[list[PatientNote], int]:
        """List notes for a patient with pagination, ordered by taken_at desc."""
        # Verify patient exists
        patient = self.db.query(Patient).filter(Patient.id == patient_id).first()
        if not patient:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="Patient not found",
            )

        # Get total count
        total = self.db.query(PatientNote).filter(PatientNote.patient_id == patient_id).count()

        # Get notes ordered by taken_at descending
        notes = (
            self.db.query(PatientNote)
            .filter(PatientNote.patient_id == patient_id)
            .order_by(PatientNote.taken_at.desc())
            .offset(skip)
            .limit(limit)
            .all()
        )

        return notes, total

    def delete_note(self, patient_id: str, note_id: str) -> bool:
        """Delete a note by ID, ensuring it belongs to the patient."""
        note = (
            self.db.query(PatientNote)
            .filter(
                PatientNote.id == note_id,
                PatientNote.patient_id == patient_id,
            )
            .first()
        )

        if not note:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="Note not found or does not belong to this patient",
            )

        self.db.delete(note)
        self.db.commit()
        return True
