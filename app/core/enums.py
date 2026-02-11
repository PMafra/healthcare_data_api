"""Shared enumerations for the application."""

from enum import StrEnum


class NoteType(StrEnum):
    """Enumeration of note types for patient notes."""

    SOAP = "SOAP"
    PROGRESS = "PROGRESS"
    ADMISSION = "ADMISSION"
    DISCHARGE = "DISCHARGE"
    CONSULTATION = "CONSULTATION"
    PROCEDURE = "PROCEDURE"
    OTHER = "OTHER"
