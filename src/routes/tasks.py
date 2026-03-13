"""Task-related endpoints."""

from fastapi import APIRouter, HTTPException, Query, Request

from src.data_loader import DataStore, encode_model_name
from src.models import RankingEntry, TaskMeta

router = APIRouter(tags=["tasks"])


def get_store(request: Request) -> DataStore:
    return request.app.state.store


@router.get("/tasks", response_model=list[TaskMeta])
async def list_tasks(
    request: Request,
    type: str | None = Query(None, description="Filter by task type"),
    language: str | None = Query(None, description="Filter by language"),
):
    store = get_store(request)
    results = []
    for name, meta in store.task_meta.items():
        if type and meta["type"].lower() != type.lower():
            continue
        if language:
            langs = [lang.lower() for lang in meta["languages"]]
            if language.lower() not in langs:
                continue
        results.append(TaskMeta(**meta))
    results.sort(key=lambda t: t.name)
    return results


@router.get("/tasks/{task_name}/rankings", response_model=list[RankingEntry])
async def get_task_rankings(
    request: Request,
    task_name: str,
    top_n: int | None = Query(None, description="Limit to top N models"),
):
    store = get_store(request)
    if task_name not in store.task_rankings:
        raise HTTPException(
            status_code=404, detail=f"Task '{task_name}' not found"
        )
    rankings = store.task_rankings[task_name]
    sorted_rankings = sorted(rankings.items(), key=lambda x: x[1], reverse=True)

    if top_n is not None:
        sorted_rankings = sorted_rankings[:top_n]

    return [
        RankingEntry(
            rank=i + 1,
            model_name=name,
            encoded_model_name=encode_model_name(name),
            score=score,
        )
        for i, (name, score) in enumerate(sorted_rankings)
    ]
