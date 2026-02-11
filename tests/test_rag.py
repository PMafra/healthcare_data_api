"""Tests for RAG (Retrieval-Augmented Generation) Q&A system."""

from datetime import UTC, datetime
from unittest.mock import Mock, patch

from fastapi import status
import pytest

from app.config import Settings
from app.models.patient import Patient
from app.models.patient_note import PatientNote
from app.models.patient_note_embedding import PatientNoteEmbedding
from app.services.rag_service import RAGGenerator, RetrievalService
from app.services.vectorization_service import (
    ChunkingService,
    OpenAIEmbeddingService,
    VectorizationService,
)


@pytest.fixture
def sample_patient():
    """Create a sample patient for testing."""
    return Patient(
        id="patient-rag-123",
        mrn="MRN-RAG-001",
        name="Alice Johnson",
        date_of_birth=datetime(1975, 8, 20, tzinfo=UTC).date(),
    )


@pytest.fixture
def sample_note():
    """Create a sample note for testing."""
    return PatientNote(
        id="note-rag-1",
        patient_id="patient-rag-123",
        taken_at=datetime(2024, 1, 10, 10, 0, tzinfo=UTC),
        content="""Subjective: Patient reports chronic back pain, worse in the morning.
Objective: Tenderness in lower lumbar region, limited range of motion.
Assessment: Chronic lower back pain, likely muscular origin.
Plan: Prescribed physical therapy 3x/week, ibuprofen 600mg as needed.""",
    )


class TestChunkingService:
    """Tests for chunking service."""

    def test_chunk_soap_note(self, sample_note):
        """Test chunking a SOAP-formatted note."""
        chunking_service = ChunkingService(chunk_size=100, overlap=20)
        chunks = chunking_service.chunk_note(sample_note)

        assert len(chunks) > 0
        assert all(hasattr(c, "content") for c in chunks)
        assert all(hasattr(c, "index") for c in chunks)
        assert chunks[0].index == 0

    def test_chunk_empty_note(self):
        """Test chunking an empty note."""
        note = PatientNote(
            id="empty-note",
            patient_id="patient-123",
            taken_at=datetime.now(UTC),
            content="",
        )
        chunking_service = ChunkingService()
        chunks = chunking_service.chunk_note(note)

        assert len(chunks) == 0

    def test_chunk_by_soap_sections(self, sample_note):
        """Test SOAP-aware chunking."""
        chunking_service = ChunkingService(chunk_size=200, overlap=50)
        chunks = chunking_service.chunk_note(sample_note)

        # Should have multiple chunks for SOAP sections
        assert len(chunks) >= 1
        # Check that content is preserved
        all_content = " ".join(c.content for c in chunks)
        assert "Subjective" in all_content or "subjective" in all_content.lower()


class TestOpenAIEmbeddingService:
    """Tests for OpenAI embedding service."""

    @patch("app.services.vectorization_service.OpenAI")
    def test_embed_text(self, mock_openai_class):
        """Test embedding a single text."""
        mock_client = Mock()
        mock_openai_class.return_value = mock_client

        mock_response = Mock()
        mock_response.data = [Mock(embedding=[0.1] * 1536)]
        mock_client.embeddings.create.return_value = mock_response

        service = OpenAIEmbeddingService(api_key="test-key")
        embedding = service.embed_text("test text")

        assert len(embedding) == 1536
        assert all(isinstance(x, float) for x in embedding)
        mock_client.embeddings.create.assert_called_once()

    @patch("app.services.vectorization_service.OpenAI")
    def test_embed_batch(self, mock_openai_class):
        """Test embedding multiple texts in batch."""
        mock_client = Mock()
        mock_openai_class.return_value = mock_client

        mock_response = Mock()
        mock_response.data = [
            Mock(embedding=[0.1] * 1536),
            Mock(embedding=[0.2] * 1536),
        ]
        mock_client.embeddings.create.return_value = mock_response

        service = OpenAIEmbeddingService(api_key="test-key")
        embeddings = service.embed_batch(["text1", "text2"])

        assert len(embeddings) == 2
        assert all(len(e) == 1536 for e in embeddings)

    @patch("app.services.vectorization_service.OpenAI")
    def test_embed_empty_batch(self, mock_openai_class):
        """Test embedding empty batch."""
        mock_openai_class.return_value = Mock()
        service = OpenAIEmbeddingService(api_key="test-key")
        embeddings = service.embed_batch([])

        assert embeddings == []


class TestVectorizationService:
    """Tests for vectorization service."""

    @pytest.mark.skip(reason="Requires PostgreSQL with pgvector extension")
    @patch("app.services.vectorization_service.OpenAI")
    def test_vectorize_note(self, mock_openai_class, db_session, sample_patient, sample_note):
        """Test vectorizing a single note."""
        # Use proper datetime for created_at/updated_at
        sample_patient.created_at = datetime.now(UTC)
        sample_patient.updated_at = datetime.now(UTC)
        sample_note.created_at = datetime.now(UTC)
        sample_note.updated_at = datetime.now(UTC)

        db_session.add(sample_patient)
        db_session.add(sample_note)
        db_session.commit()

        # Mock OpenAI client
        mock_client = Mock()
        mock_openai_class.return_value = mock_client
        mock_response = Mock()
        mock_response.data = [Mock(embedding=[0.1] * 1536)]
        mock_client.embeddings.create.return_value = mock_response

        chunking_service = ChunkingService(chunk_size=200, overlap=50)
        embedding_service = OpenAIEmbeddingService(api_key="test-key")
        vectorization_service = VectorizationService(
            db=db_session,
            chunking_service=chunking_service,
            embedding_service=embedding_service,
        )

        count = vectorization_service.vectorize_note(sample_note)

        assert count > 0
        embeddings = (
            db_session.query(PatientNoteEmbedding)
            .filter(PatientNoteEmbedding.note_id == sample_note.id)
            .all()
        )
        assert len(embeddings) == count

    @pytest.mark.skip(reason="Requires PostgreSQL with pgvector extension")
    @patch("app.services.vectorization_service.OpenAI")
    def test_vectorize_note_idempotent(
        self, mock_openai_class, db_session, sample_patient, sample_note
    ):
        """Test that vectorizing the same note twice is idempotent."""
        # Use proper datetime for created_at/updated_at
        sample_patient.created_at = datetime.now(UTC)
        sample_patient.updated_at = datetime.now(UTC)
        sample_note.created_at = datetime.now(UTC)
        sample_note.updated_at = datetime.now(UTC)

        db_session.add(sample_patient)
        db_session.add(sample_note)
        db_session.commit()

        # Mock OpenAI client
        mock_client = Mock()
        mock_openai_class.return_value = mock_client
        mock_response = Mock()
        mock_response.data = [Mock(embedding=[0.1] * 1536)]
        mock_client.embeddings.create.return_value = mock_response

        chunking_service = ChunkingService(chunk_size=200, overlap=50)
        embedding_service = OpenAIEmbeddingService(api_key="test-key")
        vectorization_service = VectorizationService(
            db=db_session,
            chunking_service=chunking_service,
            embedding_service=embedding_service,
        )

        count1 = vectorization_service.vectorize_note(sample_note)
        count2 = vectorization_service.vectorize_note(sample_note)

        assert count1 == count2
        embeddings = (
            db_session.query(PatientNoteEmbedding)
            .filter(PatientNoteEmbedding.note_id == sample_note.id)
            .all()
        )
        assert len(embeddings) == count1


class TestRetrievalService:
    """Tests for retrieval service."""

    @pytest.mark.skip(reason="Requires PostgreSQL with pgvector extension")
    @patch("app.services.vectorization_service.OpenAI")
    def test_retrieve_relevant_chunks(
        self, mock_openai_class, db_session, sample_patient, sample_note
    ):
        """Test retrieving relevant chunks."""
        # Use proper datetime for created_at/updated_at
        sample_patient.created_at = datetime.now(UTC)
        sample_patient.updated_at = datetime.now(UTC)
        sample_note.created_at = datetime.now(UTC)
        sample_note.updated_at = datetime.now(UTC)

        db_session.add(sample_patient)
        db_session.add(sample_note)
        db_session.commit()

        # Create mock embedding with proper datetime
        embedding = PatientNoteEmbedding(
            patient_id=sample_patient.id,
            note_id=sample_note.id,
            chunk_index=0,
            content="Test content about back pain",
            embedding=[0.1] * 1536,
            created_at=datetime.now(UTC),
        )
        db_session.add(embedding)
        db_session.commit()

        # Mock OpenAI client
        mock_client = Mock()
        mock_openai_class.return_value = mock_client
        mock_response = Mock()
        mock_response.data = [Mock(embedding=[0.1] * 1536)]
        mock_client.embeddings.create.return_value = mock_response

        embedding_service = OpenAIEmbeddingService(api_key="test-key")
        retrieval_service = RetrievalService(db=db_session, embedding_service=embedding_service)

        results = retrieval_service.retrieve_relevant_chunks(
            patient_id=sample_patient.id, question="What is the patient's back pain?", top_k=1
        )

        assert len(results) > 0
        assert len(results[0]) == 3  # (embedding, note, score)


class TestRAGGenerator:
    """Tests for RAG generator."""

    def test_generate_answer_no_chunks(self, sample_patient):
        """Test generating answer with no chunks."""
        settings = Settings(openai_api_key="")
        generator = RAGGenerator(settings)

        answer, gen_info = generator.generate_answer("test question", [], sample_patient)

        assert "don't have enough information" in answer.lower()
        assert gen_info.type == "heuristic"

    @patch("app.services.rag_service.OpenAI")
    def test_generate_answer_with_llm(self, mock_openai_class, sample_patient, sample_note):
        """Test generating answer with LLM."""
        mock_client = Mock()
        mock_openai_class.return_value = mock_client

        mock_response = Mock()
        mock_response.choices = [Mock(message=Mock(content="The patient has chronic back pain."))]
        mock_client.chat.completions.create.return_value = mock_response

        settings = Settings(openai_api_key="test-key", openai_model="gpt-4o-mini")
        generator = RAGGenerator(settings)

        embedding = PatientNoteEmbedding(
            patient_id=sample_patient.id,
            note_id=sample_note.id,
            chunk_index=0,
            content="Patient has back pain",
            embedding=[0.1] * 1536,
        )

        chunks = [(embedding, sample_note, 0.95)]
        answer, gen_info = generator.generate_answer("What is wrong?", chunks, sample_patient)

        assert len(answer) > 0
        assert gen_info.type == "llm"
        assert gen_info.model == "gpt-4o-mini"

    def test_generate_answer_heuristic(self, sample_patient, sample_note):
        """Test generating answer with heuristic."""
        settings = Settings(openai_api_key="")
        generator = RAGGenerator(settings)

        embedding = PatientNoteEmbedding(
            patient_id=sample_patient.id,
            note_id=sample_note.id,
            chunk_index=0,
            content="Patient has back pain",
            embedding=[0.1] * 1536,
        )

        chunks = [(embedding, sample_note, 0.95)]
        answer, gen_info = generator.generate_answer("What is wrong?", chunks, sample_patient)

        assert "back pain" in answer.lower()
        assert gen_info.type == "heuristic"


class TestRAGEndpoint:
    """Tests for RAG API endpoint."""

    def test_ask_question_no_api_key(self, client, auth_headers, db_session, sample_patient):
        """Test asking question without OpenAI API key (should return 503)."""
        # Use proper datetime for created_at/updated_at
        sample_patient.created_at = datetime.now(UTC)
        sample_patient.updated_at = datetime.now(UTC)

        db_session.add(sample_patient)
        db_session.commit()

        response = client.post(
            f"/patients/{sample_patient.id}/ask",
            json={"question": "What is the diagnosis?"},
            headers=auth_headers,
        )

        # Should return 503 since RAG requires OpenAI API key
        assert response.status_code == status.HTTP_503_SERVICE_UNAVAILABLE
        data = response.json()
        assert "OpenAI API key" in data["detail"]

    def test_ask_question_patient_not_found(self, client, auth_headers):
        """Test asking question for non-existent patient."""
        response = client.post(
            "/patients/nonexistent-id/ask",
            json={"question": "What is the diagnosis?"},
            headers=auth_headers,
        )

        assert response.status_code == status.HTTP_404_NOT_FOUND

    def test_ask_question_requires_auth(self, client, db_session, sample_patient):
        """Test that ask endpoint requires authentication."""
        db_session.add(sample_patient)
        db_session.commit()

        response = client.post(
            f"/patients/{sample_patient.id}/ask", json={"question": "What is the diagnosis?"}
        )

        assert response.status_code == status.HTTP_401_UNAUTHORIZED

    def test_ask_question_invalid_top_k(self, client, auth_headers, db_session, sample_patient):
        """Test asking question with invalid top_k."""
        # Use proper datetime for created_at/updated_at
        sample_patient.created_at = datetime.now(UTC)
        sample_patient.updated_at = datetime.now(UTC)

        db_session.add(sample_patient)
        db_session.commit()

        response = client.post(
            f"/patients/{sample_patient.id}/ask",
            json={"question": "What is the diagnosis?", "top_k": 20},
            headers=auth_headers,
        )

        # Should fail validation (max is 10)
        assert response.status_code == status.HTTP_422_UNPROCESSABLE_CONTENT
