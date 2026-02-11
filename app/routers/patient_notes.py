"""Patient note API endpoints."""

from fastapi import APIRouter, Depends, Query, status
from sqlalchemy.orm import Session

from app.core.dependencies import get_current_user, get_db
from app.core.enums import NoteType
from app.models.user import User
from app.schemas.patient_note import (
    PatientNoteCreate,
    PatientNoteListResponse,
    PatientNoteResponse,
)
from app.services.patient_note_service import PatientNoteService

router = APIRouter(prefix="/patients", tags=["Patient Notes"])


@router.post(
    "/{patient_id}/notes",
    response_model=PatientNoteResponse,
    status_code=status.HTTP_201_CREATED,
)
def create_patient_note(
    patient_id: str,
    note_data: PatientNoteCreate,
    _: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    """
    Create a new note for a patient.

    Supports optional fields for stretch goals:
    - note_type: Classification of the note (SOAP, PROGRESS, ADMISSION, etc.)
    - file_path: Path to attached file (PDF, image, etc.)
    - file_type: MIME type of the attached file
    - extra_data: Structured metadata (vitals, lab results, etc.)
    """
    service = PatientNoteService(db)
    return service.create_note(patient_id, note_data)


@router.get("/{patient_id}/notes", response_model=PatientNoteListResponse)
def list_patient_notes(
    patient_id: str,
    _: User = Depends(get_current_user),
    db: Session = Depends(get_db),
    skip: int = Query(0, ge=0, description="Number of items to skip"),
    limit: int = Query(10, ge=1, le=100, description="Maximum number of items to return"),
    note_type: NoteType | None = Query(None, description="Filter by note type"),
):
    """
    List all notes for a patient, ordered by taken_at descending.

    Supports filtering by note_type (stretch goal).
    """
    service = PatientNoteService(db)
    notes, total = service.list_notes(patient_id, skip=skip, limit=limit, note_type=note_type)
    return {"data": notes, "total": total, "skip": skip, "limit": limit}


@router.delete("/{patient_id}/notes/{note_id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_patient_note(
    patient_id: str,
    note_id: str,
    _: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    """Delete a note by ID."""
    service = PatientNoteService(db)
    service.delete_note(patient_id, note_id)
