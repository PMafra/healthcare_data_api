"""SQLAlchemy PatientNote model."""

from datetime import datetime

from sqlalchemy import DateTime, ForeignKey, String, Text
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.models.base import Base, UpdateTimestampMixin, generate_uuid


class PatientNote(Base, UpdateTimestampMixin):
    """Patient note model."""

    __tablename__ = "patient_notes"

    id: Mapped[str] = mapped_column(String(36), primary_key=True, default=generate_uuid)
    patient_id: Mapped[str] = mapped_column(
        String(36), ForeignKey("patients.id", ondelete="CASCADE"), nullable=False, index=True
    )
    taken_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), nullable=False, index=True)
    content: Mapped[str] = mapped_column(Text, nullable=False)

    # Relationship to patient
    patient: Mapped["Patient"] = relationship("Patient", back_populates="notes")  # noqa: F821

    def __repr__(self) -> str:
        """Represent patient note."""
        return (
            f"<PatientNote(id={self.id}, patient_id={self.patient_id}, taken_at='{self.taken_at}')>"
        )
