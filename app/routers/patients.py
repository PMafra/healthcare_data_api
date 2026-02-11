from fastapi import APIRouter, Depends, HTTPException, Query, status
from sqlalchemy.orm import Session

from app.core.dependencies import get_current_user
from app.database import get_db
from app.models.user import User
from app.schemas.patient import PatientCreate, PatientResponse, PatientUpdate
from app.services.patient_service import PatientService

router = APIRouter(prefix="/patients", tags=["Patients"])


@router.get("", response_model=dict)
def list_patients(
    skip: int = Query(0, ge=0, description="Number of records to skip"),
    limit: int = Query(10, ge=1, le=100, description="Maximum number of records to return"),
    sort_by: str = Query(
        "created_at",
        description="Field to sort by",
        pattern="^(name|date_of_birth|created_at|mrn)$",
    ),
    sort_dir: str = Query("desc", description="Sort direction", pattern="^(asc|desc)$"),
    q: str | None = Query(None, description="Search query (name or MRN)"),
    _: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    patients, total = PatientService.get_patients(
        db=db, skip=skip, limit=limit, sort_by=sort_by, sort_dir=sort_dir, q=q
    )

    return {
        "data": [PatientResponse.model_validate(p) for p in patients],
        "total": total,
        "skip": skip,
        "limit": limit,
    }


@router.get("/{patient_id}", response_model=PatientResponse)
def get_patient(
    patient_id: str,
    _: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    patient = PatientService.get_patient_by_id(db, patient_id)
    if not patient:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Patient not found",
        )
    return patient


@router.post("", response_model=PatientResponse, status_code=status.HTTP_201_CREATED)
def create_patient(
    patient_data: PatientCreate,
    _: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    existing_patient = PatientService.get_patient_by_mrn(db, patient_data.mrn)
    if existing_patient:
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail="Patient with this MRN already exists",
        )

    return PatientService.create_patient(db, patient_data)


@router.put("/{patient_id}", response_model=PatientResponse)
def update_patient(
    patient_id: str,
    patient_data: PatientUpdate,
    _: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    patient = PatientService.get_patient_by_id(db, patient_id)
    if not patient:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Patient not found",
        )

    if patient_data.mrn and patient_data.mrn != patient.mrn:
        existing_patient = PatientService.get_patient_by_mrn(db, patient_data.mrn)
        if existing_patient:
            raise HTTPException(
                status_code=status.HTTP_409_CONFLICT,
                detail="Patient with this MRN already exists",
            )

    return PatientService.update_patient(db, patient, patient_data)


@router.delete("/{patient_id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_patient(
    patient_id: str,
    _: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    patient = PatientService.get_patient_by_id(db, patient_id)
    if not patient:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Patient not found",
        )

    PatientService.delete_patient(db, patient)
