"""SQLAlchemy PatientNote model."""

from datetime import datetime

from sqlalchemy import JSON, DateTime, ForeignKey, String, Text
from sqlalchemy import Enum as SQLEnum
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.core.enums import NoteType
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

    # Stretch goal: Note type classification
    note_type: Mapped[str | None] = mapped_column(
        SQLEnum(NoteType, name="note_type_enum", values_callable=lambda x: [e.value for e in x]),
        nullable=True,
        index=True,
    )

    # Stretch goal: File attachments support
    file_path: Mapped[str | None] = mapped_column(String(500), nullable=True)
    file_type: Mapped[str | None] = mapped_column(String(100), nullable=True)

    # Stretch goal: Structured patient data
    extra_data: Mapped[dict | None] = mapped_column(JSON, nullable=True)

    # Relationships
    patient: Mapped["Patient"] = relationship("Patient", back_populates="notes")  # noqa: F821
    embeddings: Mapped[list["PatientNoteEmbedding"]] = relationship(  # noqa: F821
        "PatientNoteEmbedding", back_populates="note", cascade="all, delete-orphan"
    )

    def __repr__(self) -> str:
        """Represent patient note."""
        return (
            f"<PatientNote(id={self.id}, patient_id={self.patient_id}, "
            f"note_type='{self.note_type}', taken_at='{self.taken_at}')>"
        )
