"""Service for RAG (Retrieval-Augmented Generation) Q&A."""

from datetime import UTC, datetime
import logging

from openai import OpenAI
from sqlalchemy import select
from sqlalchemy.orm import Session

from app.config import Settings
from app.models.patient import Patient
from app.models.patient_note import PatientNote
from app.models.patient_note_embedding import PatientNoteEmbedding
from app.schemas.rag import (
    GeneratorInfoRAG,
    PatientInfoRAG,
    PatientQuestionResponse,
    RetrievalInfo,
    SourceChunk,
)
from app.services.vectorization_service import EmbeddingService

logger = logging.getLogger(__name__)


class RetrievalService:
    """Service for retrieving relevant chunks using vector similarity search."""

    def __init__(self, db: Session, embedding_service: EmbeddingService):
        """Initialize retrieval service."""
        self.db = db
        self.embedding_service = embedding_service

    def retrieve_relevant_chunks(
        self, patient_id: str, question: str, top_k: int = 3
    ) -> list[tuple[PatientNoteEmbedding, PatientNote, float]]:
        """Retrieve the most relevant chunks for a question using vector similarity.

        Args:
            patient_id: The patient ID to search within
            question: The question to find relevant chunks for
            top_k: Number of top results to return

        Returns:
            List of tuples: (embedding, note, similarity_score)
        """
        # Embed the question
        try:
            question_embedding = self.embedding_service.embed_text(question)
        except Exception:
            logger.exception("Failed to embed question")
            raise

        # Perform vector similarity search using cosine distance
        # pgvector's <=> operator computes cosine distance (0 = identical, 2 = opposite)
        # We convert to similarity score: 1 - (distance / 2)
        query = (
            select(
                PatientNoteEmbedding,
                PatientNote,
                (
                    1 - (PatientNoteEmbedding.embedding.cosine_distance(question_embedding) / 2)
                ).label("similarity"),
            )
            .join(PatientNote, PatientNoteEmbedding.note_id == PatientNote.id)
            .where(PatientNoteEmbedding.patient_id == patient_id)
            .order_by(PatientNoteEmbedding.embedding.cosine_distance(question_embedding))
            .limit(top_k)
        )

        results = self.db.execute(query).all()
        return [(row[0], row[1], float(row[2])) for row in results]


class RAGGenerator:
    """Generator for answering questions using retrieved context."""

    def __init__(self, settings: Settings):
        """Initialize RAG generator."""
        self.settings = settings
        if settings.has_openai_key:
            self.client = OpenAI(api_key=settings.openai_api_key)
            self.model = settings.openai_model
        else:
            self.client = None
            self.model = None

    def generate_answer(
        self,
        question: str,
        chunks: list[tuple[PatientNoteEmbedding, PatientNote, float]],
        patient: Patient,
    ) -> tuple[str, GeneratorInfoRAG]:
        """Generate an answer to the question using retrieved chunks.

        Args:
            question: The question to answer
            chunks: Retrieved chunks with their notes and scores
            patient: The patient

        Returns:
            Tuple of (answer, generator_info)
        """
        if not chunks:
            answer = (
                f"I don't have enough information in {patient.name}'s medical notes "
                "to answer this question."
            )
            return answer, GeneratorInfoRAG(type="heuristic", model=None)

        if self.client and self.model:
            return self._generate_with_llm(question, chunks, patient)
        return self._generate_heuristic(question, chunks, patient)

    def _generate_with_llm(
        self,
        question: str,
        chunks: list[tuple[PatientNoteEmbedding, PatientNote, float]],
        patient: Patient,
    ) -> tuple[str, GeneratorInfoRAG]:
        """Generate answer using LLM."""
        context = self._build_context(chunks)

        prompt = f"""You are a medical AI assistant. Answer the following question about the patient based ONLY on the provided medical notes context. Be concise and accurate.

Patient: {patient.name} (MRN: {patient.mrn})
Question: {question}

Relevant Medical Notes Context:
{context}

Answer the question based on the context above. If the context doesn't contain enough information to answer the question, say so clearly."""

        try:
            response = self.client.chat.completions.create(
                model=self.model,
                messages=[
                    {
                        "role": "system",
                        "content": "You are a helpful medical AI assistant that answers questions based on patient medical notes.",
                    },
                    {"role": "user", "content": prompt},
                ],
                temperature=0.3,
                max_tokens=300,
            )

            answer = response.choices[0].message.content.strip()
            return answer, GeneratorInfoRAG(type="llm", model=self.model)

        except Exception:
            logger.exception("LLM answer generation failed, falling back to heuristic")
            return self._generate_heuristic(question, chunks, patient)

    def _generate_heuristic(
        self,
        _question: str,
        chunks: list[tuple[PatientNoteEmbedding, PatientNote, float]],
        patient: Patient,
    ) -> tuple[str, GeneratorInfoRAG]:
        """Generate answer using heuristic approach."""
        # Build a simple answer by concatenating the most relevant chunks
        context_parts = []
        for embedding, note, _score in chunks[:2]:  # Use top 2 chunks
            context_parts.append(
                f"From note on {note.taken_at.date()}: {embedding.content[:200]}..."
            )

        answer = (
            f"Based on {patient.name}'s medical notes, here are the most relevant findings:\n\n"
            + "\n\n".join(context_parts)
            + "\n\n(Note: This is a basic text search result. For more accurate answers, "
            "configure an OpenAI API key.)"
        )

        return answer, GeneratorInfoRAG(type="heuristic", model=None)

    def _build_context(self, chunks: list[tuple[PatientNoteEmbedding, PatientNote, float]]) -> str:
        """Build context string from chunks."""
        context_parts = []
        for embedding, note, score in chunks:
            context_parts.append(
                f"[Note from {note.taken_at.date()}, relevance: {score:.2f}]\n{embedding.content}"
            )
        return "\n\n---\n\n".join(context_parts)


class RAGService:
    """Main service for RAG-based Q&A."""

    def __init__(
        self,
        db: Session,
        retrieval_service: RetrievalService,
        rag_generator: RAGGenerator,
        embedding_model: str = "text-embedding-3-small",
    ):
        """Initialize RAG service."""
        self.db = db
        self.retrieval_service = retrieval_service
        self.rag_generator = rag_generator
        self.embedding_model = embedding_model

    def answer_question(
        self, patient: Patient, question: str, top_k: int = 3
    ) -> PatientQuestionResponse:
        """Answer a question about a patient using RAG.

        Args:
            patient: The patient
            question: The question to answer
            top_k: Number of relevant chunks to retrieve

        Returns:
            PatientQuestionResponse with answer and sources
        """
        # Check if patient has embeddings
        embedding_count = (
            self.db.query(PatientNoteEmbedding)
            .filter(PatientNoteEmbedding.patient_id == patient.id)
            .count()
        )

        if embedding_count == 0:
            # No embeddings available
            answer = (
                f"No vectorized notes are available for {patient.name}. "
                "Please run the vectorization script first."
            )
            return PatientQuestionResponse(
                patient=PatientInfoRAG(
                    id=patient.id,
                    name=patient.name,
                    date_of_birth=patient.date_of_birth,
                    mrn=patient.mrn,
                ),
                question=question,
                answer=answer,
                sources=[],
                retrieval=RetrievalInfo(
                    top_k=top_k, provider="pgvector", embedding_model=self.embedding_model
                ),
                generated_at=datetime.now(UTC),
                generator=GeneratorInfoRAG(type="heuristic", model=None),
            )

        # Retrieve relevant chunks
        chunks = self.retrieval_service.retrieve_relevant_chunks(patient.id, question, top_k)

        # Generate answer
        answer, generator_info = self.rag_generator.generate_answer(question, chunks, patient)

        # Build source chunks
        sources = [
            SourceChunk(
                note_id=note.id,
                snippet=embedding.content[:300],  # Limit snippet length
                taken_at=note.taken_at,
                score=score,
            )
            for embedding, note, score in chunks
        ]

        return PatientQuestionResponse(
            patient=PatientInfoRAG(
                id=patient.id,
                name=patient.name,
                date_of_birth=patient.date_of_birth,
                mrn=patient.mrn,
            ),
            question=question,
            answer=answer,
            sources=sources,
            retrieval=RetrievalInfo(
                top_k=top_k, provider="pgvector", embedding_model=self.embedding_model
            ),
            generated_at=datetime.now(UTC),
            generator=generator_info,
        )
