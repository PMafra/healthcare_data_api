"""Main FastAPI application entry point."""

from contextlib import asynccontextmanager
import logging

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from app.config import get_settings
from app.middleware.logging import RequestLoggingMiddleware

settings = get_settings()

# Configure logging
logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s - %(name)s - %(levelname)s - %(message)s",
)
logger = logging.getLogger("healthcare_api")


@asynccontextmanager
async def lifespan(app: FastAPI):
    """Application lifespan events."""
    print(f"🚀 Healthcare Data API starting in {settings.app_env} environment")
    print(f"📊 Database: {settings.database_url.split('@')[-1]}")
    print(f"🔑 OpenAI integration: {'enabled' if settings.has_openai_key else 'disabled'}")
    yield
    print("👋 Healthcare Data API shutting down")


app = FastAPI(
    title="Healthcare Data Processing API",
    description="API for managing and processing healthcare data and medical records",
    version="0.1.0",
    docs_url="/docs",
    redoc_url="/redoc",
    openapi_url="/openapi.json",
    lifespan=lifespan,
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"] if not settings.is_production else [],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Add request logging middleware
app.add_middleware(RequestLoggingMiddleware)

from app.routers import auth, health, patient_notes, patients, rag, summary  # noqa: E402

app.include_router(health.router, tags=["Health"])
app.include_router(auth.router)
app.include_router(patients.router)
app.include_router(patient_notes.router)
app.include_router(summary.router)
app.include_router(rag.router)
