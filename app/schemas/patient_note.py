"""Pydantic schemas for patient notes."""

from datetime import datetime

from pydantic import BaseModel, ConfigDict, Field

from app.core.enums import NoteType


class PatientNoteBase(BaseModel):
    """Base schema for patient note data."""

    taken_at: datetime = Field(..., description="Timestamp when the note was taken")
    content: str = Field(..., min_length=1, description="Content of the note")
    note_type: NoteType | None = Field(
        default=None, description="Type of note (SOAP, Progress, etc.)"
    )
    file_path: str | None = Field(
        default=None, max_length=500, description="Path to attached file (PDF, image, etc.)"
    )
    file_type: str | None = Field(
        default=None, max_length=100, description="MIME type of attached file"
    )
    extra_data: dict | None = Field(
        default=None, description="Structured metadata (vitals, labs, etc.)"
    )


class PatientNoteCreate(PatientNoteBase):
    """Schema for creating a new patient note."""


class PatientNoteResponse(PatientNoteBase):
    """Schema for patient note response."""

    model_config = ConfigDict(from_attributes=True)

    id: str = Field(..., description="Note ID")
    patient_id: str = Field(..., description="Patient ID")
    created_at: datetime = Field(..., description="Timestamp of note creation")
    updated_at: datetime = Field(..., description="Timestamp of last update")


class PatientNoteListResponse(BaseModel):
    """Schema for listing multiple patient notes with pagination."""

    data: list[PatientNoteResponse] = Field(..., description="List of patient notes")
    total: int = Field(..., description="Total number of notes for this patient")
    skip: int = Field(..., description="Number of items skipped")
    limit: int = Field(..., description="Maximum number of items returned")
