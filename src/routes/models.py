"""Model-related endpoints."""

from fastapi import APIRouter, HTTPException, Query, Request

from src.data_loader import DataStore, decode_model_name, encode_model_name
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
    return TaskDetail(
        task_name=task_data["task_name"],
        dataset_revision=task_data.get("dataset_revision"),
        mteb_version=task_data.get("mteb_version"),
        scores=converted_scores,
        evaluation_time=task_data.get("evaluation_time"),
    )
