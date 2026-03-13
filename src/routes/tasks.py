"""Task-related endpoints."""

from fastapi import APIRouter, HTTPException, Query

from src.models import TaskRankedModel, TaskRankingsResponse, TaskSummary

router = APIRouter(prefix="/tasks", tags=["tasks"])


def _get_store():
    from src.main import store

    return store


@router.get("", response_model=list[TaskSummary])
def list_tasks(
    type: str | None = Query(None, description="Filter by task type (e.g. Retrieval, Classification)"),
    language: str | None = Query(None, description="Filter by language code (e.g. eng)"),
):
    s = _get_store()
    results = []
    for name, t in s.tasks.items():
        if type and t.type != type:
            continue
        if language and language not in t.languages:
            continue
        results.append(
            TaskSummary(
                name=t.name,
                type=t.type,
                languages=t.languages,
                domains=t.domains,
            )
        )
    results.sort(key=lambda t: t.name)
    return results


@router.get("/{task_name}/rankings", response_model=TaskRankingsResponse)
def get_task_rankings(task_name: str):
    s = _get_store()
    entries = s.task_models.get(task_name, [])
    if not entries:
        raise HTTPException(status_code=404, detail=f"Task not found or no results: {task_name}")

    # Average score per model across subsets
    model_scores: dict[str, list[float]] = {}
    for model_name, ts in entries:
        model_scores.setdefault(model_name, []).append(ts.main_score)

    model_avgs = [
        (name, s.score_pct(sum(scores) / len(scores)))
        for name, scores in model_scores.items()
    ]
    model_avgs.sort(key=lambda x: x[1], reverse=True)

    rankings = [
        TaskRankedModel(rank=i + 1, model_name=name, score=avg)
        for i, (name, avg) in enumerate(model_avgs)
    ]

    return TaskRankingsResponse(
        task_name=task_name,
        num_models=len(rankings),
        rankings=rankings,
    )
