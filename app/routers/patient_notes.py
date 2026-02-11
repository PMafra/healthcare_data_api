"""Patient note API endpoints."""

from fastapi import APIRouter, Depends, Query, status
from sqlalchemy.orm import Session

from app.core.dependencies import get_current_user, get_db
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
    """Create a new note for a patient."""
    service = PatientNoteService(db)
    return service.create_note(patient_id, note_data)


@router.get("/{patient_id}/notes", response_model=PatientNoteListResponse)
def list_patient_notes(
    patient_id: str,
    _: User = Depends(get_current_user),
    db: Session = Depends(get_db),
    skip: int = Query(0, ge=0, description="Number of items to skip"),
    limit: int = Query(10, ge=1, le=100, description="Maximum number of items to return"),
):
    """List all notes for a patient, ordered by taken_at descending."""
    service = PatientNoteService(db)
    notes, total = service.list_notes(patient_id, skip=skip, limit=limit)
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
