"""Benchmark-related endpoints."""

from fastapi import APIRouter, HTTPException

from src.models import (
    BenchmarkModelResponse,
    BenchmarkRankingsResponse,
    BenchmarkSummary,
    RankedModel,
    TaskScoreResponse,
)

router = APIRouter(prefix="/benchmarks", tags=["benchmarks"])


def _get_store():
    from src.main import store

    return store


def _decode_model_name(model_name: str) -> str:
    return model_name.replace("__", "/")


@router.get("", response_model=list[BenchmarkSummary])
def list_benchmarks():
    s = _get_store()
    results = []
    for name, b in s.benchmarks.items():
        results.append(
            BenchmarkSummary(
                name=name,
                description=b.description,
                num_tasks=len(b.task_names),
            )
        )
    results.sort(key=lambda b: b.name)
    return results


def _benchmark_model_avg(store, benchmark_task_names: set, model_name: str) -> tuple[float | None, list]:
    """Compute average score for a model on a benchmark's tasks.

    Returns (avg_score_pct, task_score_responses).
    """
    model_task_map = store.model_tasks.get(model_name, {})
    task_scores_out = []
    main_scores = []

    for task_name in benchmark_task_names:
        scores = model_task_map.get(task_name, [])
        for ts in scores:
            task_scores_out.append(
                TaskScoreResponse(
                    task_name=ts.task_name,
                    subset=ts.subset,
                    split=ts.split,
                    score=store.score_pct(ts.main_score),
                    languages=ts.languages,
                )
            )
            main_scores.append(ts.main_score)

    if not main_scores:
        return None, task_scores_out

    avg = store.score_pct(sum(main_scores) / len(main_scores))
    return avg, task_scores_out


@router.get("/{benchmark_name}/rankings", response_model=BenchmarkRankingsResponse)
def get_benchmark_rankings(benchmark_name: str):
    s = _get_store()
    if benchmark_name not in s.benchmarks:
        raise HTTPException(status_code=404, detail=f"Benchmark not found: {benchmark_name}")

    task_names = s.benchmark_tasks[benchmark_name]
    model_avgs = []

    for model_name in s.models:
        avg, _ = _benchmark_model_avg(s, task_names, model_name)
        if avg is not None:
            model_avgs.append((model_name, avg))

    model_avgs.sort(key=lambda x: x[1], reverse=True)
    rankings = [
        RankedModel(rank=i + 1, model_name=name, avg_score=avg)
        for i, (name, avg) in enumerate(model_avgs)
    ]

    return BenchmarkRankingsResponse(
        benchmark_name=benchmark_name,
        num_models=len(rankings),
        rankings=rankings,
    )


@router.get("/{benchmark_name}/models/{model_name}", response_model=BenchmarkModelResponse)
def get_benchmark_model(benchmark_name: str, model_name: str):
    """Get a model's scores on a benchmark. Use __ instead of / in model name."""
    s = _get_store()
    if benchmark_name not in s.benchmarks:
        raise HTTPException(status_code=404, detail=f"Benchmark not found: {benchmark_name}")

    decoded = _decode_model_name(model_name)
    if decoded not in s.models:
        raise HTTPException(status_code=404, detail=f"Model not found: {decoded}")

    task_names = s.benchmark_tasks[benchmark_name]
    avg, task_scores = _benchmark_model_avg(s, task_names, decoded)
    if avg is None:
        raise HTTPException(
            status_code=404,
            detail=f"No scores for model {decoded} on benchmark {benchmark_name}",
        )

    return BenchmarkModelResponse(
        benchmark_name=benchmark_name,
        model_name=decoded,
        avg_score=avg,
        task_scores=task_scores,
    )
