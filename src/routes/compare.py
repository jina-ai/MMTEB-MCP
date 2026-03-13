"""Compare endpoint."""

from fastapi import APIRouter, HTTPException, Query

from src.models import CompareModelScores, CompareResponse, TaskScoreResponse

router = APIRouter(tags=["compare"])


def _get_store():
    from src.main import store

    return store


def _decode_model_name(model_name: str) -> str:
    return model_name.replace("__", "/")


@router.get("/compare", response_model=CompareResponse)
def compare_models(
    models: str = Query(..., description="Comma-separated model names (use __ instead of /)"),
    benchmark: str = Query(..., description="Benchmark name"),
):
    s = _get_store()
    if benchmark not in s.benchmarks:
        raise HTTPException(status_code=404, detail=f"Benchmark not found: {benchmark}")

    model_names_raw = [m.strip() for m in models.split(",") if m.strip()]
    if len(model_names_raw) < 2:
        raise HTTPException(status_code=400, detail="Provide at least 2 models to compare")

    task_names = s.benchmark_tasks[benchmark]
    results = []

    for raw_name in model_names_raw:
        decoded = _decode_model_name(raw_name)
        if decoded not in s.models:
            raise HTTPException(status_code=404, detail=f"Model not found: {decoded}")

        model_task_map = s.model_tasks.get(decoded, {})
        task_scores = []
        main_scores = []

        for task_name in task_names:
            scores = model_task_map.get(task_name, [])
            for ts in scores:
                task_scores.append(
                    TaskScoreResponse(
                        task_name=ts.task_name,
                        subset=ts.subset,
                        split=ts.split,
                        score=s.score_pct(ts.main_score),
                        languages=ts.languages,
                    )
                )
                main_scores.append(ts.main_score)

        avg = s.score_pct(sum(main_scores) / len(main_scores)) if main_scores else None
        results.append(
            CompareModelScores(
                model_name=decoded,
                avg_score=avg,
                task_scores=task_scores,
            )
        )

    return CompareResponse(benchmark_name=benchmark, models=results)
