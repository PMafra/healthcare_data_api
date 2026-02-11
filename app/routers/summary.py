"""Router for patient summary generation."""

from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session

from app.config import get_settings
from app.core.dependencies import get_current_user, get_db
from app.models.patient import Patient
from app.models.user import User
from app.schemas.summary import PatientSummaryResponse
from app.services.summary_service import SummaryService

router = APIRouter(prefix="/patients", tags=["Summaries"])


@router.get(
    "/{patient_id}/summary",
    response_model=PatientSummaryResponse,
    status_code=status.HTTP_200_OK,
    summary="Generate patient summary",
    description=(
        "Generate a clinical summary for a patient based on their medical notes. "
        "Uses LLM if OpenAI API key is configured, otherwise uses heuristic parsing."
    ),
)
def generate_patient_summary(
    patient_id: str,
    db: Session = Depends(get_db),
    _: User = Depends(get_current_user),
) -> PatientSummaryResponse:
    """Generate a summary for the specified patient."""
    patient = db.query(Patient).filter(Patient.id == patient_id).first()

    if not patient:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Patient with id {patient_id} not found",
        )

    notes = patient.notes

    settings = get_settings()
    summary_service = SummaryService(settings)

    return summary_service.generate_summary(patient, notes)
