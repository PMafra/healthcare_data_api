"""SQLAlchemy PatientNoteEmbedding model."""

from datetime import datetime

from pgvector.sqlalchemy import Vector
from sqlalchemy import DateTime, ForeignKey, Integer, String, Text
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.models.base import Base, generate_uuid


class PatientNoteEmbedding(Base):
    """Patient note embedding model for vector similarity search."""

    __tablename__ = "patient_note_embeddings"

    id: Mapped[str] = mapped_column(String(36), primary_key=True, default=generate_uuid)
    patient_id: Mapped[str] = mapped_column(
        String(36), ForeignKey("patients.id", ondelete="CASCADE"), nullable=False, index=True
    )
    note_id: Mapped[str] = mapped_column(
        String(36),
        ForeignKey("patient_notes.id", ondelete="CASCADE"),
        nullable=False,
        index=True,
    )
    chunk_index: Mapped[int] = mapped_column(Integer, nullable=False)
    content: Mapped[str] = mapped_column(Text, nullable=False)
    embedding: Mapped[Vector] = mapped_column(Vector(1536), nullable=False)
    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), nullable=False, server_default="CURRENT_TIMESTAMP"
    )

    # Relationships
    patient: Mapped["Patient"] = relationship("Patient", back_populates="embeddings")  # noqa: F821
    note: Mapped["PatientNote"] = relationship(  # noqa: F821
        "PatientNote", back_populates="embeddings"
    )

    def __repr__(self) -> str:
        """Represent patient note embedding."""
        return (
            f"<PatientNoteEmbedding(id={self.id}, patient_id={self.patient_id}, "
            f"note_id={self.note_id}, chunk_index={self.chunk_index})>"
        )
