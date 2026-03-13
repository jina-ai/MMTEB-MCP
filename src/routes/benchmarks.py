"""Benchmark-related endpoints."""

from fastapi import APIRouter, HTTPException, Query, Request

from src.data_loader import DataStore, decode_model_name, encode_model_name
from src.models import (
    BenchmarkModelResult,
    BenchmarkSummary,
    ModelTaskSummary,
    RankingEntry,
)

router = APIRouter(tags=["benchmarks"])


def get_store(request: Request) -> DataStore:
    return request.app.state.store


@router.get("/benchmarks", response_model=list[BenchmarkSummary])
async def list_benchmarks(request: Request):
    store = get_store(request)
    results = []
    for name, meta in store.benchmark_meta.items():
        results.append(
            BenchmarkSummary(
                name=meta["name"],
                description=meta["description"],
                reference=meta["reference"],
                num_tasks=meta["num_tasks"],
            )
        )
    results.sort(key=lambda b: b.name)
    return results


@router.get(
    "/benchmarks/{benchmark_name}/rankings", response_model=list[RankingEntry]
)
async def get_benchmark_rankings(
    request: Request,
    benchmark_name: str,
    top_n: int | None = Query(None, description="Limit to top N models"),
):
    store = get_store(request)
    if benchmark_name not in store.benchmark_tasks:
        raise HTTPException(
            status_code=404, detail=f"Benchmark '{benchmark_name}' not found"
        )
    task_names = store.benchmark_tasks[benchmark_name]
    if not task_names:
        return []

    # Compute average score per model across benchmark tasks
    model_scores: dict[str, list[float]] = {}
    for task_name in task_names:
        rankings = store.task_rankings.get(task_name, {})
        for model_name, score in rankings.items():
            model_scores.setdefault(model_name, []).append(score)

    # Average and sort
    averaged = []
    for model_name, scores in model_scores.items():
        avg = round(sum(scores) / len(scores), 2)
        averaged.append((model_name, avg))
    averaged.sort(key=lambda x: x[1], reverse=True)

    if top_n is not None:
        averaged = averaged[:top_n]

    return [
        RankingEntry(
            rank=i + 1,
            model_name=name,
            encoded_model_name=encode_model_name(name),
            score=score,
        )
        for i, (name, score) in enumerate(averaged)
    ]


@router.get(
    "/benchmarks/{benchmark_name}/models/{model_name}",
    response_model=BenchmarkModelResult,
)
async def get_benchmark_model(request: Request, benchmark_name: str, model_name: str):
    store = get_store(request)
    real_name = decode_model_name(model_name)

    if benchmark_name not in store.benchmark_tasks:
        raise HTTPException(
            status_code=404, detail=f"Benchmark '{benchmark_name}' not found"
        )
    if real_name not in store.model_tasks:
        raise HTTPException(
            status_code=404, detail=f"Model '{real_name}' not found"
        )

    task_names = store.benchmark_tasks[benchmark_name]
    tasks = []
    scores = []
    for task_name in task_names:
        score = store.task_rankings.get(task_name, {}).get(real_name)
        if score is not None:
            tasks.append(ModelTaskSummary(task_name=task_name, main_score=score))
            scores.append(score)

    avg_score = round(sum(scores) / len(scores), 2) if scores else 0.0

    return BenchmarkModelResult(
        model_name=real_name,
        benchmark_name=benchmark_name,
        tasks=tasks,
        average_score=avg_score,
    )
