"""Health and stats endpoints."""

from fastapi import APIRouter, Request

from src.data_loader import DataStore
from src.models import StatsResponse

router = APIRouter(tags=["health"])


def get_store(request: Request) -> DataStore:
    return request.app.state.store


@router.get("/health")
async def health():
    return {"status": "ok"}


@router.get("/stats", response_model=StatsResponse)
async def stats(request: Request):
    store = get_store(request)
    return StatsResponse(
        total_models=store.total_models,
        total_tasks=store.total_tasks,
        total_benchmarks=store.total_benchmarks,
    )
