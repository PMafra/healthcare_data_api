from datetime import date, datetime

from pydantic import BaseModel, ConfigDict, Field


class PatientBase(BaseModel):
    name: str = Field(..., min_length=1, max_length=255, description="Patient full name")
    date_of_birth: date = Field(..., description="Patient date of birth")
    mrn: str = Field(..., min_length=1, max_length=50, description="Medical Record Number")


class PatientCreate(PatientBase):
    pass


class PatientUpdate(BaseModel):
    name: str | None = Field(None, min_length=1, max_length=255, description="Patient full name")
    date_of_birth: date | None = Field(None, description="Patient date of birth")
    mrn: str | None = Field(None, min_length=1, max_length=50, description="Medical Record Number")


class PatientResponse(PatientBase):
    model_config = ConfigDict(from_attributes=True)

    id: str
    created_at: datetime
    updated_at: datetime
