"""Model-related endpoints."""

from fastapi import APIRouter, HTTPException, Query, Request

from src.data_loader import (
    DataStore,
    compute_benchmark_score,
    decode_model_name,
    encode_model_name,
)
from src.models import ModelSummary, ModelTaskSummary, TaskDetail, TaskScore

router = APIRouter(tags=["models"])


def get_store(request: Request) -> DataStore:
    return request.app.state.store


@router.get("/models", response_model=list[ModelSummary])
async def list_models(
    request: Request,
    name: str | None = Query(None, description="Filter by model name (substring match)"),
    modality: str | None = Query(None, description="Filter by modality"),
    min_tasks: int | None = Query(None, description="Minimum number of evaluated tasks"),
):
    store = get_store(request)
    results = []
    for model_name, tasks in store.model_tasks.items():
        if name and name.lower() not in model_name.lower():
            continue
        modalities = store.model_modalities.get(model_name, ["text"])
        if modality and modality.lower() not in [m.lower() for m in modalities]:
            continue
        num_tasks = len(tasks)
        if min_tasks is not None and num_tasks < min_tasks:
            continue
        results.append(
            ModelSummary(
                name=model_name,
                encoded_name=encode_model_name(model_name),
                modalities=modalities,
                num_tasks=num_tasks,
                n_parameters=store.model_n_parameters.get(model_name),
            )
        )
    results.sort(key=lambda m: m.num_tasks, reverse=True)
    return results


@router.get("/models/{model_name}/tasks", response_model=list[ModelTaskSummary])
async def get_model_tasks(request: Request, model_name: str):
    store = get_store(request)
    real_name = decode_model_name(model_name)
    if real_name not in store.model_tasks:
        raise HTTPException(status_code=404, detail=f"Model '{real_name}' not found")
    tasks = store.model_tasks[real_name]
    results = []
    for task_name, task_data in tasks.items():
        score = store.task_rankings.get(task_name, {}).get(real_name)
        if score is not None:
            results.append(ModelTaskSummary(task_name=task_name, main_score=score))
    results.sort(key=lambda t: t.main_score, reverse=True)
    return results


@router.get("/models/{model_name}/rank")
async def get_model_rank(request: Request, model_name: str):
    """Get a model's rank and percentile on all benchmarks it has results for.

    Uses pre-computed per-type-mean rankings with 80% task coverage filter.
    """
    store = get_store(request)
    real_name = decode_model_name(model_name)
    if real_name not in store.model_tasks:
        raise HTTPException(status_code=404, detail=f"Model '{real_name}' not found")

    benchmark_ranks = []
    for bench_name, task_names in store.benchmark_tasks.items():
        if not task_names:
            continue

        ranked = store.benchmark_rankings.get(bench_name, [])
        # Find model in pre-computed rankings
        rank = None
        my_score = None
        for i, (mn, sc) in enumerate(ranked):
            if mn == real_name:
                rank = i + 1
                my_score = sc
                break

        if rank is None:
            # Model not in rankings (filtered out by coverage or no scores)
            # Still show it but without rank
            score = compute_benchmark_score(store, real_name, bench_name)
            if score is None:
                continue
            # Count tasks evaluated
            tasks_evaluated = sum(
                1 for t in task_names
                if store.task_rankings.get(t, {}).get(real_name) is not None
            )
            benchmark_ranks.append({
                "benchmark": bench_name,
                "rank": None,
                "total_models": len(ranked),
                "percentile": None,
                "average_score": score,
                "tasks_evaluated": tasks_evaluated,
                "tasks_total": len(task_names),
            })
            continue

        total = len(ranked)
        tasks_evaluated = sum(
            1 for t in task_names
            if store.task_rankings.get(t, {}).get(real_name) is not None
        )

        benchmark_ranks.append({
            "benchmark": bench_name,
            "rank": rank,
            "total_models": total,
            "percentile": round((1 - (rank - 1) / total) * 100, 1),
            "average_score": my_score,
            "tasks_evaluated": tasks_evaluated,
            "tasks_total": len(task_names),
        })

    benchmark_ranks.sort(key=lambda x: (x["percentile"] is not None, x["percentile"] or 0), reverse=True)

    return {
        "model_name": real_name,
        "n_parameters": store.model_n_parameters.get(real_name),
        "benchmarks": benchmark_ranks,
    }


@router.get("/models/{model_name}/tasks/{task_name}", response_model=TaskDetail)
async def get_model_task_detail(request: Request, model_name: str, task_name: str):
    store = get_store(request)
    real_name = decode_model_name(model_name)
    if real_name not in store.model_tasks:
        raise HTTPException(status_code=404, detail=f"Model '{real_name}' not found")
    if task_name not in store.model_tasks[real_name]:
        raise HTTPException(
            status_code=404,
            detail=f"Task '{task_name}' not found for model '{real_name}'",
        )
    task_data = store.model_tasks[real_name][task_name]
    # Convert scores to percentage
    converted_scores = {}
    for split, subsets in task_data["scores"].items():
        converted_scores[split] = [
            TaskScore(
                hf_subset=s.get("hf_subset", "default"),
                main_score=round(s.get("main_score", 0) * 100, 2),
                languages=s.get("languages", []),
            )
            for s in subsets
        ]
    # Get rank on this task
    rankings = store.task_rankings.get(task_name, {})
    sorted_scores = sorted(rankings.values(), reverse=True)
    ref_score_raw = rankings.get(real_name)
    rank = sorted_scores.index(ref_score_raw) + 1 if ref_score_raw is not None else None
    total = len(sorted_scores)

    return TaskDetail(
        task_name=task_data["task_name"],
        dataset_revision=task_data.get("dataset_revision"),
        mteb_version=task_data.get("mteb_version"),
        scores=converted_scores,
        evaluation_time=task_data.get("evaluation_time"),
    )
