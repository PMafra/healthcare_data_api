"""Tests for patient summary generation."""

from datetime import UTC, date, datetime
from unittest.mock import Mock, patch

from fastapi import status
import pytest

from app.config import Settings
from app.models.patient import Patient
from app.models.patient_note import PatientNote
from app.schemas.summary import PatientSummaryResponse
from app.services.summary_service import (
    HeuristicSummaryGenerator,
    LLMSummaryGenerator,
    SummaryService,
)


@pytest.fixture
def sample_patient():
    """Create a sample patient for testing."""
    patient = Patient(
        id="patient-123",
        mrn="MRN001",
        name="John Doe",
        date_of_birth=date(1980, 5, 15),
    )
    patient.created_at = datetime(2024, 1, 1, tzinfo=UTC)
    patient.updated_at = datetime(2024, 1, 1, tzinfo=UTC)
    return patient


@pytest.fixture
def sample_notes():
    """Create sample SOAP notes for testing."""
    return [
        PatientNote(
            id="note-1",
            patient_id="patient-123",
            taken_at=datetime(2024, 1, 1, 10, 0, tzinfo=UTC),
            content="""Subjective: Patient reports persistent headaches for the past week.
Objective: Blood pressure 130/85, temperature 98.6F, alert and oriented.
Assessment: Tension headaches, likely stress-related.
Plan: Prescribed ibuprofen 400mg as needed. Follow up in 2 weeks.""",
        ),
        PatientNote(
            id="note-2",
            patient_id="patient-123",
            taken_at=datetime(2024, 1, 15, 14, 30, tzinfo=UTC),
            content="""Subjective: Headaches have improved with medication.
Objective: Blood pressure 125/80, appears well.
Assessment: Tension headaches resolving.
Plan: Continue ibuprofen as needed. Patient advised on stress management techniques.""",
        ),
    ]


class TestHeuristicSummaryGenerator:
    """Tests for heuristic summary generator."""

    def test_generate_summary_with_notes(self, sample_patient, sample_notes):
        """Test generating summary with valid notes."""
        generator = HeuristicSummaryGenerator()
        summary, generator_info = generator.generate(sample_patient, sample_notes)

        assert isinstance(summary, str)
        assert len(summary) > 0
        assert "John Doe" in summary
        assert "MRN001" in summary
        assert generator_info.type == "heuristic"
        assert generator_info.model is None

    def test_generate_summary_no_notes(self, sample_patient):
        """Test generating summary with no notes."""
        generator = HeuristicSummaryGenerator()
        summary, generator_info = generator.generate(sample_patient, [])

        assert isinstance(summary, str)
        assert "no medical notes" in summary.lower()
        assert generator_info.type == "heuristic"

    def test_parse_soap_sections(self, sample_notes):
        """Test SOAP section parsing."""
        generator = HeuristicSummaryGenerator()
        sections = generator._parse_soap_sections(sample_notes[0].content)

        assert "subjective" in sections
        assert "objective" in sections
        assert "assessment" in sections
        assert "plan" in sections
        assert "headaches" in sections["subjective"].lower()

    def test_extract_diagnoses(self, sample_notes):
        """Test diagnosis extraction."""
        generator = HeuristicSummaryGenerator()
        diagnoses = generator._extract_diagnoses(sample_notes)

        assert isinstance(diagnoses, list)
        assert any("tension headache" in d.lower() for d in diagnoses)

    def test_extract_medications(self, sample_notes):
        """Test medication extraction."""
        generator = HeuristicSummaryGenerator()
        medications = generator._extract_medications(sample_notes)

        assert isinstance(medications, list)
        assert any("ibuprofen" in m.lower() for m in medications)


class TestLLMSummaryGenerator:
    """Tests for LLM summary generator."""

    @patch("app.services.summary_service.OpenAI")
    def test_generate_summary_with_llm(self, mock_openai_class, sample_patient, sample_notes):
        """Test LLM-based summary generation."""
        mock_client = Mock()
        mock_openai_class.return_value = mock_client

        mock_response = Mock()
        mock_response.choices = [
            Mock(
                message=Mock(
                    content="Patient John Doe presents with tension headaches that have "
                    "improved with ibuprofen treatment. Blood pressure stable."
                )
            )
        ]
        mock_client.chat.completions.create.return_value = mock_response

        generator = LLMSummaryGenerator(api_key="test-key", model="gpt-4o-mini")
        summary, generator_info = generator.generate(sample_patient, sample_notes)

        assert isinstance(summary, str)
        assert len(summary) > 0
        assert "John Doe" in summary
        assert generator_info.type == "llm"
        assert generator_info.model == "gpt-4o-mini"
        mock_client.chat.completions.create.assert_called_once()

    @patch("app.services.summary_service.OpenAI")
    def test_generate_summary_llm_failure_fallback(
        self, mock_openai_class, sample_patient, sample_notes
    ):
        """Test fallback to heuristic when LLM fails."""
        mock_client = Mock()
        mock_openai_class.return_value = mock_client
        mock_client.chat.completions.create.side_effect = Exception("API Error")

        generator = LLMSummaryGenerator(api_key="test-key", model="gpt-4o-mini")
        summary, generator_info = generator.generate(sample_patient, sample_notes)

        assert isinstance(summary, str)
        assert len(summary) > 0
        assert generator_info.type == "heuristic"

    @patch("app.services.summary_service.OpenAI")
    def test_generate_summary_no_notes_llm(self, mock_openai_class, sample_patient):
        """Test LLM generator with no notes."""
        mock_openai_class.return_value = Mock()

        generator = LLMSummaryGenerator(api_key="test-key", model="gpt-4o-mini")
        summary, generator_info = generator.generate(sample_patient, [])

        assert "no medical notes" in summary.lower()
        assert generator_info.type == "llm"

    def test_format_notes_for_llm(self, sample_notes):
        """Test note formatting for LLM."""
        generator = LLMSummaryGenerator(api_key="test-key", model="gpt-4o-mini")
        formatted = generator._format_notes_for_llm(sample_notes)

        assert isinstance(formatted, str)
        assert "2024-01-01" in formatted
        assert "2024-01-15" in formatted
        assert "---" in formatted

    def test_calculate_age(self, sample_patient):
        """Test age calculation."""
        generator = LLMSummaryGenerator(api_key="test-key", model="gpt-4o-mini")
        age = generator._calculate_age(sample_patient.date_of_birth)

        assert isinstance(age, int)
        assert age > 0


class TestSummaryService:
    """Tests for summary service."""

    def test_service_with_heuristic_generator(self, sample_patient, sample_notes):
        """Test service initialization with heuristic generator."""
        settings = Settings(openai_api_key="")
        service = SummaryService(settings)

        result = service.generate_summary(sample_patient, sample_notes)

        assert isinstance(result, PatientSummaryResponse)
        assert result.patient.id == sample_patient.id
        assert result.patient.name == sample_patient.name
        assert result.source_notes_count == len(sample_notes)
        assert result.generator.type == "heuristic"

    @patch("app.services.summary_service.OpenAI")
    def test_service_with_llm_generator(self, mock_openai_class, sample_patient, sample_notes):
        """Test service initialization with LLM generator."""
        mock_client = Mock()
        mock_openai_class.return_value = mock_client

        mock_response = Mock()
        mock_response.choices = [Mock(message=Mock(content="Test summary"))]
        mock_client.chat.completions.create.return_value = mock_response

        settings = Settings(openai_api_key="test-key", openai_model="gpt-4o-mini")
        service = SummaryService(settings)

        result = service.generate_summary(sample_patient, sample_notes)

        assert isinstance(result, PatientSummaryResponse)
        assert result.generator.type == "llm"
        assert result.generator.model == "gpt-4o-mini"

    def test_patient_info_includes_age(self, sample_patient, sample_notes):
        """Test that patient info includes calculated age."""
        settings = Settings(openai_api_key="")
        service = SummaryService(settings)

        result = service.generate_summary(sample_patient, sample_notes)

        assert result.patient.age > 0
        assert isinstance(result.patient.age, int)


class TestSummaryEndpoint:
    """Tests for summary API endpoint."""

    def test_generate_summary_success(self, client, auth_headers):
        """Test successful summary generation."""
        patient_data = {
            "name": "John Doe",
            "date_of_birth": "1980-05-15",
            "mrn": "MRN-TEST-001",
        }
        patient_response = client.post("/patients", json=patient_data, headers=auth_headers)
        patient_id = patient_response.json()["id"]

        note_data_1 = {
            "taken_at": "2024-01-01T10:00:00Z",
            "content": """Subjective: Patient reports persistent headaches.
Objective: Blood pressure 130/85.
Assessment: Tension headaches.
Plan: Prescribed ibuprofen 400mg.""",
        }
        note_data_2 = {
            "taken_at": "2024-01-15T14:30:00Z",
            "content": """Subjective: Headaches improved.
Objective: Blood pressure 125/80.
Assessment: Tension headaches resolving.
Plan: Continue ibuprofen.""",
        }
        client.post(f"/patients/{patient_id}/notes", json=note_data_1, headers=auth_headers)
        client.post(f"/patients/{patient_id}/notes", json=note_data_2, headers=auth_headers)

        response = client.get(f"/patients/{patient_id}/summary", headers=auth_headers)

        assert response.status_code == status.HTTP_200_OK
        data = response.json()
        assert "patient" in data
        assert "summary" in data
        assert "generated_at" in data
        assert "source_notes_count" in data
        assert "generator" in data
        assert data["patient"]["id"] == patient_id
        assert data["source_notes_count"] == 2

    def test_generate_summary_patient_not_found(self, client, auth_headers):
        """Test summary generation for non-existent patient."""
        response = client.get("/patients/nonexistent-id/summary", headers=auth_headers)

        assert response.status_code == status.HTTP_404_NOT_FOUND
        assert "not found" in response.json()["detail"].lower()

    def test_generate_summary_no_notes(self, client, auth_headers):
        """Test summary generation for patient with no notes."""
        patient_data = {
            "name": "Jane Smith",
            "date_of_birth": "1990-03-20",
            "mrn": "MRN-TEST-002",
        }
        patient_response = client.post("/patients", json=patient_data, headers=auth_headers)
        patient_id = patient_response.json()["id"]

        response = client.get(f"/patients/{patient_id}/summary", headers=auth_headers)

        assert response.status_code == status.HTTP_200_OK
        data = response.json()
        assert data["source_notes_count"] == 0
        assert "no medical notes" in data["summary"].lower()

    def test_generate_summary_requires_auth(self, client):
        """Test that summary endpoint requires authentication."""
        response = client.get("/patients/some-id/summary")

        assert response.status_code == status.HTTP_401_UNAUTHORIZED
