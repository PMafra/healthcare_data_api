"""Health check endpoint."""

from fastapi import APIRouter, Depends
from sqlalchemy import text
from sqlalchemy.orm import Session

from app.database import get_db

router = APIRouter()


@router.get("/health")
def health_check(db: Session = Depends(get_db)) -> dict[str, str]:
    """
    Health check endpoint.

    Returns the API status and verifies database connectivity.

    Returns:
        dict: Status response with "ok" if healthy

    Example response:
        {"status": "ok"}
    """
    try:
        # Verify database connection
        db.execute(text("SELECT 1"))
        return {"status": "ok"}
    except Exception as e:
        return {"status": "error", "detail": str(e)}
