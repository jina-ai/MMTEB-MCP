"""Model-related endpoints."""

from fastapi import APIRouter, HTTPException, Query

from src.models import ModelSummary, ModelTasksResponse, TaskScoreResponse

router = APIRouter(prefix="/models", tags=["models"])


def _get_store():
    from src.main import store

    return store


@router.get("", response_model=list[ModelSummary])
def list_models(
    name: str | None = Query(None, description="Filter by name (case-insensitive substring match)"),
    modality: str | None = Query(None, description="Filter by modality (e.g. text)"),
    min_tasks: int | None = Query(None, description="Minimum number of tasks with scores", ge=0),
):
    s = _get_store()
    results = []
    for model_name, model in s.models.items():
        if name and name.lower() not in model_name.lower():
            continue
        if modality and modality not in model.modalities:
            continue
        num_tasks = len(s.model_tasks.get(model_name, {}))
        if min_tasks is not None and num_tasks < min_tasks:
            continue
        results.append(
            ModelSummary(
                name=model_name,
                modalities=model.modalities,
                num_tasks=num_tasks,
            )
        )
    results.sort(key=lambda m: m.num_tasks, reverse=True)
    return results


def _decode_model_name(model_name: str) -> str:
    """Convert URL-safe model name (__ separator) back to original (/ separator)."""
    return model_name.replace("__", "/")


@router.get("/{model_name}/tasks", response_model=ModelTasksResponse)
def get_model_tasks(model_name: str):
    """Get all task scores for a model. Use __ instead of / in model name."""
    s = _get_store()
    decoded = _decode_model_name(model_name)
    if decoded not in s.models:
        raise HTTPException(status_code=404, detail=f"Model not found: {decoded}")

    tasks = []
    for task_name, scores in s.model_tasks[decoded].items():
        for ts in scores:
            tasks.append(
                TaskScoreResponse(
                    task_name=ts.task_name,
                    subset=ts.subset,
                    split=ts.split,
                    score=s.score_pct(ts.main_score),
                    languages=ts.languages,
                )
            )
    tasks.sort(key=lambda t: t.score, reverse=True)
    return ModelTasksResponse(model_name=decoded, tasks=tasks)


@router.get("/{model_name}/tasks/{task_name}", response_model=list[TaskScoreResponse])
def get_model_task_score(model_name: str, task_name: str):
    """Get a specific task score for a model. Use __ instead of / in model name."""
    s = _get_store()
    decoded = _decode_model_name(model_name)
    if decoded not in s.models:
        raise HTTPException(status_code=404, detail=f"Model not found: {decoded}")

    task_scores = s.model_tasks.get(decoded, {}).get(task_name, [])
    if not task_scores:
        raise HTTPException(
            status_code=404,
            detail=f"No scores for task {task_name} on model {decoded}",
        )

    return [
        TaskScoreResponse(
            task_name=ts.task_name,
            subset=ts.subset,
            split=ts.split,
            score=s.score_pct(ts.main_score),
            languages=ts.languages,
        )
        for ts in task_scores
    ]
