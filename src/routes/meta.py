"""Health and stats endpoints."""

from fastapi import APIRouter

from src.models import HealthResponse, StatsResponse

router = APIRouter(tags=["meta"])


def _get_store():
    from src.main import store

    return store


@router.get("/health", response_model=HealthResponse)
def health():
    return HealthResponse(status="ok")


@router.get("/stats", response_model=StatsResponse)
def stats():
    s = _get_store()
    return StatsResponse(
        total_models=s.total_models,
        total_tasks=s.total_tasks,
        total_benchmarks=len(s.benchmarks),
        last_update=s.load_time.isoformat() if s.load_time else None,
    )
