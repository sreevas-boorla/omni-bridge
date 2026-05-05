"""
Omni-Bridge AI — Health Check Route
"""

from fastapi import APIRouter

router = APIRouter()


@router.get("/health")
async def health_check():
    """Service health check endpoint."""
    from app.config import settings

    return {
        "status": "healthy",
        "service": "omni-bridge-ai",
        "llm_available": settings.llm_available,
        "model": settings.groq_model if settings.llm_available else "fuzzy-fallback",
        "confidence_threshold": settings.confidence_threshold,
    }
