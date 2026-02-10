"""Main FastAPI application entry point."""

from contextlib import asynccontextmanager

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from app.config import get_settings
from app.routers import health


settings = get_settings()

@asynccontextmanager
async def lifespan(app: FastAPI):
    """Application lifespan events."""
    # Startup
    print(f"🚀 Healthcare Data API starting in {settings.app_env} environment")
    print(f"📊 Database: {settings.database_url.split('@')[-1]}")  # Hide credentials
    print(f"🔑 OpenAI integration: {'enabled' if settings.has_openai_key else 'disabled'}")
    
    yield
    
    # Shutdown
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

app.include_router(health.router, tags=["Health"])
