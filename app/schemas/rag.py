"""Schemas for RAG (Retrieval-Augmented Generation) Q&A."""

from datetime import date, datetime

from pydantic import BaseModel, Field


class PatientInfoRAG(BaseModel):
    """Basic patient information for RAG responses."""

    id: str
    name: str
    date_of_birth: date
    mrn: str


class SourceChunk(BaseModel):
    """A source chunk retrieved for answering the question."""

    note_id: str
    snippet: str = Field(..., description="The relevant text snippet from the note")
    taken_at: datetime = Field(..., description="When the note was taken")
    score: float = Field(..., description="Similarity score (0-1, higher is more relevant)")


class RetrievalInfo(BaseModel):
    """Information about the retrieval process."""

    top_k: int = Field(..., description="Number of chunks retrieved")
    provider: str = Field(default="pgvector", description="Vector search provider")
    embedding_model: str = Field(..., description="Embedding model used")


class GeneratorInfoRAG(BaseModel):
    """Information about the answer generator used."""

    type: str = Field(..., description="Type of generator: llm or heuristic")
    model: str | None = Field(None, description="Model name if LLM was used")


class PatientQuestionRequest(BaseModel):
    """Request schema for asking a question about a patient."""

    question: str = Field(..., min_length=1, max_length=500, description="The question to ask")
    top_k: int = Field(default=3, ge=1, le=10, description="Number of relevant chunks to retrieve")


class PatientQuestionResponse(BaseModel):
    """Response schema for patient Q&A endpoint."""

    patient: PatientInfoRAG
    question: str
    answer: str = Field(..., description="Generated answer to the question")
    sources: list[SourceChunk] = Field(..., description="Source chunks used to generate the answer")
    retrieval: RetrievalInfo
    generated_at: datetime
    generator: GeneratorInfoRAG
