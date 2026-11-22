from fastapi import APIRouter

from szakdolgozat_backend.response_models.healthResponses import HealthResponse

router = APIRouter()

@router.get("/health", response_model=HealthResponse)
def read_health() -> HealthResponse:
    return HealthResponse(status="healthy")
