"""Service for generating patient summaries from medical notes."""

from datetime import UTC, date, datetime
import logging
import re
from typing import Protocol

from openai import OpenAI

from app.config import Settings
from app.models.patient import Patient
from app.models.patient_note import PatientNote
from app.schemas.summary import GeneratorInfo, PatientInfo, PatientSummaryResponse

logger = logging.getLogger(__name__)


class SummaryGenerator(Protocol):
    """Protocol for summary generation implementations."""

    def generate(self, patient: Patient, notes: list[PatientNote]) -> tuple[str, GeneratorInfo]: ...


class HeuristicSummaryGenerator:
    """Heuristic-based summary generator using SOAP note parsing."""

    def generate(self, patient: Patient, notes: list[PatientNote]) -> tuple[str, GeneratorInfo]:
        """Generate summary using heuristic SOAP parsing."""
        if not notes:
            summary = f"Patient {patient.name} (MRN: {patient.mrn}) has no medical notes on record."
            return summary, GeneratorInfo(type="heuristic", model=None)

        sorted_notes = sorted(notes, key=lambda n: n.taken_at, reverse=True)
        first_note_date = sorted_notes[-1].taken_at
        last_note_date = sorted_notes[0].taken_at

        most_recent_note = sorted_notes[0]
        parsed_sections = self._parse_soap_sections(most_recent_note.content)

        diagnoses = self._extract_diagnoses(notes)
        medications = self._extract_medications(notes)

        summary_parts = [
            f"Patient {patient.name} (MRN: {patient.mrn}, DOB: {patient.date_of_birth}) "
            f"has {len(notes)} medical note(s) spanning from {first_note_date.date()} "
            f"to {last_note_date.date()}."
        ]

        if parsed_sections.get("assessment"):
            summary_parts.append(
                f"\nMost Recent Assessment ({last_note_date.date()}): "
                f"{parsed_sections['assessment'][:300]}"
            )

        if parsed_sections.get("plan"):
            summary_parts.append(f"\nCurrent Plan: {parsed_sections['plan'][:300]}")

        if diagnoses:
            summary_parts.append(f"\nRecurring Diagnoses: {', '.join(diagnoses[:5])}")

        if medications:
            summary_parts.append(f"\nMedications Mentioned: {', '.join(medications[:5])}")

        summary = "".join(summary_parts)
        return summary, GeneratorInfo(type="heuristic", model=None)

    def _parse_soap_sections(self, content: str) -> dict[str, str]:
        """Parse SOAP note sections from content."""
        sections = {}
        patterns = {
            "subjective": r"Subjective:?\s*(.+?)(?=Objective:|Assessment:|Plan:|$)",
            "objective": r"Objective:?\s*(.+?)(?=Assessment:|Plan:|$)",
            "assessment": r"Assessment:?\s*(.+?)(?=Plan:|$)",
            "plan": r"Plan:?\s*(.+?)$",
        }

        for section, pattern in patterns.items():
            match = re.search(pattern, content, re.IGNORECASE | re.DOTALL)
            if match:
                sections[section] = match.group(1).strip()

        return sections

    def _extract_diagnoses(self, notes: list[PatientNote]) -> list[str]:
        """Extract common diagnoses from notes."""
        diagnosis_patterns = [
            r"(?:diagnosis|diagnosed with|dx):?\s*([^.\n]+)",
            r"(?:assessment|impression):?\s*([^.\n]+)",
        ]

        diagnoses = set()
        for note in notes:
            for pattern in diagnosis_patterns:
                matches = re.findall(pattern, note.content, re.IGNORECASE)
                for match in matches:
                    clean = match.strip()
                    if len(clean) > 3 and len(clean) < 100:
                        diagnoses.add(clean)

        return sorted(diagnoses)[:10]

    def _extract_medications(self, notes: list[PatientNote]) -> list[str]:
        """Extract medications mentioned in notes."""
        med_patterns = [
            r"(?:medication|med|rx|prescribed):?\s*([^.\n]+)",
            r"(?:taking|continue|start|stop):?\s*([A-Z][a-z]+(?:in|ol|ide|ate|one|ine)\b)",
        ]

        medications = set()
        for note in notes:
            for pattern in med_patterns:
                matches = re.findall(pattern, note.content, re.IGNORECASE)
                for match in matches:
                    clean = match.strip()
                    if len(clean) > 2 and len(clean) < 50:
                        medications.add(clean)

        return sorted(medications)[:10]


class LLMSummaryGenerator:
    """LLM-based summary generator using OpenAI."""

    def __init__(self, api_key: str, model: str):
        """Initialize LLM generator with API credentials."""
        self.client = OpenAI(api_key=api_key)
        self.model = model

    def generate(self, patient: Patient, notes: list[PatientNote]) -> tuple[str, GeneratorInfo]:
        """Generate summary using LLM."""
        if not notes:
            summary = f"Patient {patient.name} (MRN: {patient.mrn}) has no medical notes on record."
            return summary, GeneratorInfo(type="llm", model=self.model)

        sorted_notes = sorted(notes, key=lambda n: n.taken_at)
        notes_text = self._format_notes_for_llm(sorted_notes)

        prompt = self._build_prompt(patient, notes_text, len(notes))

        try:
            response = self.client.chat.completions.create(
                model=self.model,
                messages=[
                    {
                        "role": "system",
                        "content": (
                            "You are a medical documentation assistant. Generate concise, "
                            "accurate clinical summaries from patient notes. Focus on key "
                            "diagnoses, medications, treatments, and clinical observations."
                        ),
                    },
                    {"role": "user", "content": prompt},
                ],
                temperature=0.3,
                max_tokens=500,
            )

            summary = response.choices[0].message.content.strip()
            return summary, GeneratorInfo(type="llm", model=self.model)

        except Exception:
            logger.exception("LLM summary generation failed")
            fallback = HeuristicSummaryGenerator()
            logger.info("Falling back to heuristic generator")
            return fallback.generate(patient, notes)

    def _format_notes_for_llm(self, notes: list[PatientNote]) -> str:
        """Format notes for LLM consumption with token budget awareness."""
        max_chars = 12000
        formatted = []

        for note in notes:
            note_text = f"[{note.taken_at.date()}]\n{note.content}\n"
            if sum(len(n) for n in formatted) + len(note_text) > max_chars:
                break
            formatted.append(note_text)

        return "\n---\n".join(formatted)

    def _build_prompt(self, patient: Patient, notes_text: str, note_count: int) -> str:
        """Build the LLM prompt."""
        age = self._calculate_age(patient.date_of_birth)
        return f"""Generate a concise clinical summary for the following patient:

Patient Information:
- Name: {patient.name}
- MRN: {patient.mrn}
- Date of Birth: {patient.date_of_birth}
- Age: {age} years
- Total Notes: {note_count}

Medical Notes (chronological order):
{notes_text}

Please provide a structured summary including:
1. Key diagnoses and conditions
2. Current medications and treatments
3. Recent clinical observations
4. Overall health trajectory

Keep the summary concise (under 400 words) and clinically relevant."""

    def _calculate_age(self, dob: date) -> int:
        """Calculate age from date of birth."""
        today = datetime.now(UTC).date()
        return today.year - dob.year - ((today.month, today.day) < (dob.month, dob.day))


class SummaryService:
    """Service for generating patient summaries."""

    def __init__(self, settings: Settings):
        """Initialize summary service with appropriate generator."""
        self.settings = settings
        self._generator: SummaryGenerator

        if settings.has_openai_key:
            logger.info("Initializing LLM summary generator with model: %s", settings.openai_model)
            self._generator = LLMSummaryGenerator(settings.openai_api_key, settings.openai_model)
        else:
            logger.info("Initializing heuristic summary generator (no OpenAI key)")
            self._generator = HeuristicSummaryGenerator()

    def generate_summary(
        self, patient: Patient, notes: list[PatientNote]
    ) -> PatientSummaryResponse:
        """Generate a summary for the given patient and notes."""
        summary_text, generator_info = self._generator.generate(patient, notes)

        patient_info = PatientInfo(
            id=patient.id,
            name=patient.name,
            date_of_birth=patient.date_of_birth,
            mrn=patient.mrn,
            age=self._calculate_age(patient.date_of_birth),
        )

        return PatientSummaryResponse(
            patient=patient_info,
            summary=summary_text,
            generated_at=datetime.now(UTC),
            source_notes_count=len(notes),
            generator=generator_info,
        )

    def _calculate_age(self, dob: date) -> int:
        """Calculate age from date of birth."""
        today = datetime.now(UTC).date()
        return today.year - dob.year - ((today.month, today.day) < (dob.month, dob.day))
