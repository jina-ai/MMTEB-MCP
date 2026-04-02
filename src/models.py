"""Pydantic response models for the API."""

from pydantic import BaseModel


class ModelSummary(BaseModel):
    name: str
    encoded_name: str  # URL-safe name with __ instead of /
    modalities: list[str]
    num_tasks: int
    n_parameters: int | None = None


class TaskScore(BaseModel):
    hf_subset: str
    main_score: float  # percentage
    languages: list[str]


class TaskDetail(BaseModel):
    task_name: str
    dataset_revision: str | None = None
    mteb_version: str | None = None
    scores: dict[str, list[TaskScore]]
    evaluation_time: float | None = None


class ModelTaskSummary(BaseModel):
    task_name: str
    main_score: float  # percentage


class BenchmarkSummary(BaseModel):
    name: str
    description: str
    reference: str
    num_tasks: int


class RankingEntry(BaseModel):
    rank: int
    model_name: str
    encoded_model_name: str
    score: float  # per-type-mean percentage
    raw_score: float | None = None  # simple mean percentage (backward compat)
    n_parameters: int | None = None


class BenchmarkModelResult(BaseModel):
    model_name: str
    benchmark_name: str
    tasks: list[ModelTaskSummary]
    average_score: float  # percentage


class CompareResult(BaseModel):
    model_name: str
    tasks: dict[str, float | None]  # task_name -> score percentage or None
    average_score: float | None


class TaskMeta(BaseModel):
    name: str
    type: str
    main_score: str
    languages: list[str]
    description: str = ""
    reference: str = ""
    domains: list[str] = []


class StatsResponse(BaseModel):
    total_models: int
    total_tasks: int
    total_benchmarks: int


class TaskInfo(BaseModel):
    """Detailed task information for autoresearch KPI assessment."""
    name: str
    type: str
    main_score: str
    languages: list[str]
    description: str = ""
    reference: str = ""
    domains: list[str] = []
    num_models_evaluated: int = 0
    score_distribution: dict | None = None  # min/max/mean/median/p25/p75
    descriptive_stats: dict | None = None  # from mteb task metadata


class GapEntry(BaseModel):
    """A model that beats the reference model, with the gap."""
    rank: int
    model_name: str
    encoded_model_name: str
    score: float
    gap: float  # score - reference_score
    reference_model: str
    reference_score: float
