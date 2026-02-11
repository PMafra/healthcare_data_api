from datetime import date

from sqlalchemy import Date, String
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.models.base import Base, UpdateTimestampMixin, generate_uuid


class Patient(Base, UpdateTimestampMixin):
    __tablename__ = "patients"

    id: Mapped[str] = mapped_column(String(36), primary_key=True, default=generate_uuid)
    mrn: Mapped[str] = mapped_column(String(50), unique=True, nullable=False, index=True)
    name: Mapped[str] = mapped_column(String(255), nullable=False)
    date_of_birth: Mapped[date] = mapped_column(Date, nullable=False)

    # Relationships
    notes: Mapped[list["PatientNote"]] = relationship(  # noqa: F821
        "PatientNote", back_populates="patient", cascade="all, delete-orphan"
    )
    embeddings: Mapped[list["PatientNoteEmbedding"]] = relationship(  # noqa: F821
        "PatientNoteEmbedding", back_populates="patient", cascade="all, delete-orphan"
    )

    def __repr__(self) -> str:
        return f"<Patient(id={self.id}, mrn={self.mrn}, name={self.name})>"
