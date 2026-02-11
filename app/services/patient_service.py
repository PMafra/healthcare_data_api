from sqlalchemy.orm import Session

from app.models.patient import Patient
from app.schemas.patient import PatientCreate, PatientUpdate


class PatientService:
    @staticmethod
    def get_patient_by_id(db: Session, patient_id: str) -> Patient | None:
        return db.query(Patient).filter(Patient.id == patient_id).first()

    @staticmethod
    def get_patient_by_mrn(db: Session, mrn: str) -> Patient | None:
        return db.query(Patient).filter(Patient.mrn == mrn).first()

    @staticmethod
    def get_patients(
        db: Session,
        skip: int = 0,
        limit: int = 10,
        sort_by: str = "created_at",
        sort_dir: str = "desc",
        q: str | None = None,
    ) -> tuple[list[Patient], int]:
        query = db.query(Patient)

        if q:
            search_pattern = f"%{q}%"
            query = query.filter(
                (Patient.name.ilike(search_pattern)) | (Patient.mrn.ilike(search_pattern))
            )

        total = query.count()

        sort_column = getattr(Patient, sort_by, Patient.created_at)
        if sort_dir == "asc":
            query = query.order_by(sort_column.asc())
        else:
            query = query.order_by(sort_column.desc())

        patients = query.offset(skip).limit(limit).all()

        return patients, total

    @staticmethod
    def create_patient(db: Session, patient_data: PatientCreate) -> Patient:
        new_patient = Patient(
            name=patient_data.name,
            date_of_birth=patient_data.date_of_birth,
            mrn=patient_data.mrn,
        )

        db.add(new_patient)
        db.commit()
        db.refresh(new_patient)

        return new_patient

    @staticmethod
    def update_patient(db: Session, patient: Patient, patient_data: PatientUpdate) -> Patient:
        update_data = patient_data.model_dump(exclude_unset=True)

        for field, value in update_data.items():
            setattr(patient, field, value)

        db.commit()
        db.refresh(patient)

        return patient

    @staticmethod
    def delete_patient(db: Session, patient: Patient) -> None:
        db.delete(patient)
        db.commit()
