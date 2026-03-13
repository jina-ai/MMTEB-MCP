"""Task-related endpoints."""

from fastapi import APIRouter, HTTPException, Query, Request

from src.data_loader import DataStore, decode_model_name, encode_model_name
from src.models import RankingEntry, TaskMeta, TaskInfo, GapEntry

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


@router.get("/tasks/{task_name}/info", response_model=TaskInfo)
async def get_task_info(request: Request, task_name: str):
    """Get detailed task info including description, type, metrics, languages,
    domains, and descriptive stats (number of samples, text lengths, etc.)."""
    store = get_store(request)
    meta = store.task_meta.get(task_name)
    if not meta:
        raise HTTPException(status_code=404, detail=f"Task '{task_name}' not found")

    # Try to get descriptive stats from mteb
    descriptive_stats = None
    try:
        import mteb
        task_obj = mteb.get_task(task_name)
        if hasattr(task_obj.metadata, "descriptive_stats") and task_obj.metadata.descriptive_stats:
            descriptive_stats = task_obj.metadata.descriptive_stats
    except Exception:
        pass

    num_models = len(store.task_rankings.get(task_name, {}))
    scores = list(store.task_rankings.get(task_name, {}).values())
    score_stats = None
    if scores:
        scores_sorted = sorted(scores)
        n = len(scores_sorted)
        score_stats = {
            "min": scores_sorted[0],
            "max": scores_sorted[-1],
            "mean": round(sum(scores_sorted) / n, 2),
            "median": round(scores_sorted[n // 2], 2),
            "p25": round(scores_sorted[n // 4], 2),
            "p75": round(scores_sorted[3 * n // 4], 2),
        }

    return TaskInfo(
        name=meta["name"],
        type=meta["type"],
        main_score=meta["main_score"],
        languages=meta["languages"],
        description=meta.get("description", ""),
        reference=meta.get("reference", ""),
        domains=meta.get("domains", []),
        num_models_evaluated=num_models,
        score_distribution=score_stats,
        descriptive_stats=descriptive_stats,
    )


@router.get("/tasks/{task_name}/better_than/{model_name}", response_model=list[GapEntry])
async def get_models_better_than(
    request: Request,
    task_name: str,
    model_name: str,
    top_n: int | None = Query(None, description="Limit results"),
):
    """Return models that score higher than the given model on a task,
    sorted by score descending. Includes the gap (delta) from the reference model."""
    store = get_store(request)
    real_name = decode_model_name(model_name)

    rankings = store.task_rankings.get(task_name)
    if not rankings:
        raise HTTPException(status_code=404, detail=f"Task '{task_name}' not found")

    ref_score = rankings.get(real_name)
    if ref_score is None:
        raise HTTPException(
            status_code=404,
            detail=f"Model '{real_name}' has no score on task '{task_name}'",
        )

    better = [
        (name, score, round(score - ref_score, 2))
        for name, score in rankings.items()
        if score > ref_score
    ]
    better.sort(key=lambda x: x[1], reverse=True)

    if top_n is not None:
        better = better[:top_n]

    return [
        GapEntry(
            rank=i + 1,
            model_name=name,
            encoded_model_name=encode_model_name(name),
            score=score,
            gap=gap,
            reference_model=real_name,
            reference_score=ref_score,
        )
        for i, (name, score, gap) in enumerate(better)
    ]


@router.get("/tasks/{task_name}/neighborhood/{model_name}", response_model=dict)
async def get_model_neighborhood(
    request: Request,
    task_name: str,
    model_name: str,
    radius: int = Query(5, description="Number of models above and below"),
):
    """Return models ranked around the given model on a task.
    Shows 'radius' models above and below, plus the model itself.
    Useful for autoresearch to understand competitive landscape."""
    store = get_store(request)
    real_name = decode_model_name(model_name)

    rankings = store.task_rankings.get(task_name)
    if not rankings:
        raise HTTPException(status_code=404, detail=f"Task '{task_name}' not found")

    ref_score = rankings.get(real_name)
    if ref_score is None:
        raise HTTPException(
            status_code=404,
            detail=f"Model '{real_name}' has no score on task '{task_name}'",
        )

    sorted_models = sorted(rankings.items(), key=lambda x: x[1], reverse=True)
    ref_idx = next(i for i, (n, _) in enumerate(sorted_models) if n == real_name)

    start = max(0, ref_idx - radius)
    end = min(len(sorted_models), ref_idx + radius + 1)

    entries = []
    for i in range(start, end):
        name, score = sorted_models[i]
        entries.append({
            "rank": i + 1,
            "model_name": name,
            "encoded_model_name": encode_model_name(name),
            "score": score,
            "gap": round(score - ref_score, 2),
            "is_reference": name == real_name,
        })

    return {
        "task_name": task_name,
        "reference_model": real_name,
        "reference_rank": ref_idx + 1,
        "total_models": len(sorted_models),
        "percentile": round((1 - ref_idx / len(sorted_models)) * 100, 1),
        "neighborhood": entries,
    }
