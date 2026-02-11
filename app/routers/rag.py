"""Router for RAG-based patient Q&A."""

from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session

from app.config import get_settings
from app.core.dependencies import get_current_user, get_db
from app.models.patient import Patient
from app.models.user import User
from app.schemas.rag import PatientQuestionRequest, PatientQuestionResponse
from app.services.rag_service import RAGGenerator, RAGService, RetrievalService
from app.services.vectorization_service import OpenAIEmbeddingService

router = APIRouter(prefix="/patients", tags=["RAG Q&A"])


@router.post(
    "/{patient_id}/ask",
    response_model=PatientQuestionResponse,
    status_code=status.HTTP_200_OK,
    summary="Ask a question about a patient",
    description=(
        "Ask a natural language question about a patient's medical history. "
        "Uses RAG (Retrieval-Augmented Generation) to find relevant information "
        "from the patient's notes and generate an answer. Requires notes to be "
        "vectorized first using the vectorization script. "
        "Note: This endpoint requires an OpenAI API key to function properly. "
        "Without it, the system cannot perform semantic search over patient notes."
    ),
)
def ask_patient_question(
    patient_id: str,
    request: PatientQuestionRequest,
    db: Session = Depends(get_db),
    _: User = Depends(get_current_user),
) -> PatientQuestionResponse:
    """Ask a question about a patient using RAG."""
    # Get patient
    patient = db.query(Patient).filter(Patient.id == patient_id).first()

    if not patient:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Patient with id {patient_id} not found",
        )

    # Initialize services
    settings = get_settings()

    # RAG requires OpenAI for embeddings - check if available
    if not settings.has_openai_key:
        raise HTTPException(
            status_code=status.HTTP_503_SERVICE_UNAVAILABLE,
            detail=(
                "RAG Q&A service is unavailable. This feature requires an OpenAI API key "
                "to generate embeddings for semantic search. Please configure OPENAI_API_KEY "
                "in your environment variables."
            ),
        )

    embedding_service = OpenAIEmbeddingService(
        api_key=settings.openai_api_key, model="text-embedding-3-small"
    )
    embedding_model = "text-embedding-3-small"

    retrieval_service = RetrievalService(db=db, embedding_service=embedding_service)
    rag_generator = RAGGenerator(settings=settings)
    rag_service = RAGService(
        db=db,
        retrieval_service=retrieval_service,
        rag_generator=rag_generator,
        embedding_model=embedding_model,
    )

    # Answer the question
    return rag_service.answer_question(patient, request.question, request.top_k)
