"""Schemas for patient summary generation."""

from datetime import date, datetime
from typing import Literal

from pydantic import BaseModel, Field


class PatientInfo(BaseModel):
    """Basic patient information included in summary."""

    id: str
    name: str
    date_of_birth: date
    mrn: str
    age: int = Field(..., description="Patient age in years")


class GeneratorInfo(BaseModel):
    """Information about the summary generator used."""

    type: Literal["llm", "heuristic"] = Field(..., description="Type of generator used")
    model: str | None = Field(None, description="Model name if LLM was used")


class PatientSummaryResponse(BaseModel):
    """Response schema for patient summary endpoint."""

    patient: PatientInfo
    summary: str = Field(..., description="Generated clinical summary")
    generated_at: datetime = Field(..., description="Timestamp when summary was generated")
    source_notes_count: int = Field(..., description="Number of notes used for summary")
    generator: GeneratorInfo = Field(..., description="Information about the generator used")
