"""
routers/health.py — GET /health endpoint.
"""

from fastapi import APIRouter
from pydantic import BaseModel

router = APIRouter()


class HealthResponse(BaseModel):
    status: str
    service: str


@router.get("/health", response_model=HealthResponse, summary="Health check")
def health() -> HealthResponse:
    """Returns the current status of the service."""
    return HealthResponse(status="ok", service="egy-rag-agent")
