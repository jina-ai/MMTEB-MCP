"""Health and stats endpoints."""

from fastapi import APIRouter, Request

from src.data_loader import DataStore
from src.models import StatsResponse

router = APIRouter(tags=["health"])


def get_store(request: Request) -> DataStore:
    return request.app.state.store


@router.get("/health")
async def health(request: Request):
    loading = getattr(request.app.state, "loading", True)
    store = getattr(request.app.state, "store", None)
    if loading:
        return {"status": "loading"}
    if store is None:
        return {"status": "error"}
    return {"status": "ok", "models": store.total_models, "tasks": store.total_tasks}


@router.get("/stats", response_model=StatsResponse)
async def stats(request: Request):
    store = get_store(request)
    return StatsResponse(
        total_models=store.total_models,
        total_tasks=store.total_tasks,
        total_benchmarks=store.total_benchmarks,
    )
