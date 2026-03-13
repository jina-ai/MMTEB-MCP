"""Compare endpoint."""

from fastapi import APIRouter, HTTPException, Query, Request

from src.data_loader import DataStore, decode_model_name
from src.models import CompareResult

router = APIRouter(tags=["compare"])


def get_store(request: Request) -> DataStore:
    return request.app.state.store


@router.get("/compare", response_model=list[CompareResult])
async def compare_models(
    request: Request,
    models: str = Query(..., description="Comma-separated model names (use __ for /)"),
    benchmark: str = Query(..., description="Benchmark name"),
):
    store = get_store(request)

    if benchmark not in store.benchmark_tasks:
        raise HTTPException(
            status_code=404, detail=f"Benchmark '{benchmark}' not found"
        )

    model_names = [decode_model_name(m.strip()) for m in models.split(",")]
    task_names = store.benchmark_tasks[benchmark]

    results = []
    for model_name in model_names:
        if model_name not in store.model_tasks:
            raise HTTPException(
                status_code=404, detail=f"Model '{model_name}' not found"
            )
        task_scores = {}
        score_values = []
        for task_name in task_names:
            score = store.task_rankings.get(task_name, {}).get(model_name)
            task_scores[task_name] = score
            if score is not None:
                score_values.append(score)
        avg = round(sum(score_values) / len(score_values), 2) if score_values else None
        results.append(
            CompareResult(
                model_name=model_name,
                tasks=task_scores,
                average_score=avg,
            )
        )
    return results
