"""Services for chunking, embedding, and vectorizing patient notes."""

import logging
import re
from typing import Protocol

from openai import OpenAI
from sqlalchemy.orm import Session

from app.models.patient_note import PatientNote
from app.models.patient_note_embedding import PatientNoteEmbedding

logger = logging.getLogger(__name__)


class Chunk:
    """Represents a chunk of text from a note."""

    def __init__(self, content: str, index: int):
        """Initialize a chunk."""
        self.content = content
        self.index = index


class ChunkingService:
    """Service for chunking patient notes into smaller pieces."""

    def __init__(self, chunk_size: int = 1000, overlap: int = 200):
        """Initialize chunking service.

        Args:
            chunk_size: Target size for each chunk in characters
            overlap: Number of characters to overlap between chunks
        """
        self.chunk_size = chunk_size
        self.overlap = overlap

    def chunk_note(self, note: PatientNote) -> list[Chunk]:
        """Chunk a patient note using SOAP-aware strategy.

        Strategy:
        1. Try to split by SOAP sections first (preserves semantic boundaries)
        2. If sections are too large, split by sentences
        3. If sentences are too large, split by character with overlap

        Args:
            note: The patient note to chunk

        Returns:
            List of chunks with content and index
        """
        content = note.content.strip()
        if not content:
            return []

        # Try SOAP-aware chunking first
        soap_chunks = self._chunk_by_soap_sections(content)
        if soap_chunks:
            return [Chunk(content=c, index=i) for i, c in enumerate(soap_chunks)]

        # Fall back to sentence-based chunking
        sentence_chunks = self._chunk_by_sentences(content)
        return [Chunk(content=c, index=i) for i, c in enumerate(sentence_chunks)]

    def _chunk_by_soap_sections(self, content: str) -> list[str]:
        """Chunk by SOAP sections if present."""
        soap_pattern = r"(Subjective:|Objective:|Assessment:|Plan:)"
        sections = re.split(soap_pattern, content, flags=re.IGNORECASE)

        if len(sections) <= 1:
            return []

        chunks = []
        current_chunk = ""

        for i, section in enumerate(sections):
            if i == 0 and section.strip():
                current_chunk = section.strip()
                continue

            if re.match(soap_pattern, section, re.IGNORECASE):
                if current_chunk and len(current_chunk) > self.chunk_size:
                    chunks.append(current_chunk)
                    current_chunk = section
                else:
                    current_chunk += ("\n" if current_chunk else "") + section
            else:
                current_chunk += " " + section.strip()

                if len(current_chunk) > self.chunk_size:
                    chunks.append(current_chunk.strip())
                    current_chunk = ""

        if current_chunk:
            chunks.append(current_chunk.strip())

        return [c for c in chunks if c]

    def _chunk_by_sentences(self, content: str) -> list[str]:
        """Chunk by sentences with overlap."""
        sentences = re.split(r"(?<=[.!?])\s+", content)
        chunks = []
        current_chunk = ""

        for sentence in sentences:
            if len(current_chunk) + len(sentence) > self.chunk_size and current_chunk:
                chunks.append(current_chunk.strip())
                overlap_text = " ".join(current_chunk.split()[-self.overlap // 5 :])
                current_chunk = overlap_text + " " + sentence
            else:
                current_chunk += (" " if current_chunk else "") + sentence

        if current_chunk:
            chunks.append(current_chunk.strip())

        return chunks


class EmbeddingService(Protocol):
    """Protocol for embedding services."""

    def embed_text(self, text: str) -> list[float]: ...

    def embed_batch(self, texts: list[str]) -> list[list[float]]: ...


class OpenAIEmbeddingService:
    """OpenAI-based embedding service."""

    def __init__(self, api_key: str, model: str = "text-embedding-3-small"):
        """Initialize OpenAI embedding service."""
        self.client = OpenAI(api_key=api_key)
        self.model = model

    def embed_text(self, text: str) -> list[float]:
        """Embed a single text."""
        response = self.client.embeddings.create(input=[text], model=self.model)
        return response.data[0].embedding

    def embed_batch(self, texts: list[str]) -> list[list[float]]:
        """Embed multiple texts in a single API call."""
        if not texts:
            return []

        response = self.client.embeddings.create(input=texts, model=self.model)
        return [item.embedding for item in response.data]


class FallbackEmbeddingService:
    """Fallback embedding service that returns zero vectors (for testing without API key)."""

    def __init__(self, dimensions: int = 1536):
        """Initialize fallback embedding service."""
        self.dimensions = dimensions

    def embed_text(self, text: str) -> list[float]:  # noqa: ARG002
        """Return a zero vector for any text."""
        return [0.0] * self.dimensions

    def embed_batch(self, texts: list[str]) -> list[list[float]]:
        """Return zero vectors for all texts."""
        return [[0.0] * self.dimensions for _ in texts]


class VectorizationService:
    """Service for vectorizing patient notes (chunk + embed + store)."""

    def __init__(
        self,
        db: Session,
        chunking_service: ChunkingService,
        embedding_service: EmbeddingService,
    ):
        """Initialize vectorization service."""
        self.db = db
        self.chunking_service = chunking_service
        self.embedding_service = embedding_service

    def vectorize_note(self, note: PatientNote) -> int:
        """Vectorize a single note: chunk, embed, and store.

        Args:
            note: The patient note to vectorize

        Returns:
            Number of embeddings created
        """
        # Delete existing embeddings for this note (idempotency)
        self.db.query(PatientNoteEmbedding).filter(PatientNoteEmbedding.note_id == note.id).delete()

        # Chunk the note
        chunks = self.chunking_service.chunk_note(note)
        if not chunks:
            logger.warning("Note %s has no content to vectorize", note.id)
            return 0

        # Embed all chunks in batch
        chunk_texts = [chunk.content for chunk in chunks]
        try:
            embeddings = self.embedding_service.embed_batch(chunk_texts)
        except Exception:
            logger.exception("Failed to embed chunks for note %s", note.id)
            raise

        # Store embeddings
        for chunk, embedding in zip(chunks, embeddings, strict=False):
            embedding_record = PatientNoteEmbedding(
                patient_id=note.patient_id,
                note_id=note.id,
                chunk_index=chunk.index,
                content=chunk.content,
                embedding=embedding,
            )
            self.db.add(embedding_record)

        self.db.commit()
        logger.info("Vectorized note %s: %d chunks", note.id, len(chunks))
        return len(chunks)

    def vectorize_patient_notes(self, patient_id: str) -> dict[str, int]:
        """Vectorize all notes for a patient.

        Args:
            patient_id: The patient ID

        Returns:
            Dictionary with note_id -> chunk_count mapping
        """
        notes = self.db.query(PatientNote).filter(PatientNote.patient_id == patient_id).all()

        results = {}
        for note in notes:
            try:
                count = self.vectorize_note(note)
                results[note.id] = count
            except Exception:
                logger.exception("Failed to vectorize note %s", note.id)
                results[note.id] = 0

        return results
