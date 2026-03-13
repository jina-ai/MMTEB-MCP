"""Pydantic response models."""

from pydantic import BaseModel


class ModelSummary(BaseModel):
    name: str
    modalities: list[str]
    num_tasks: int


class TaskScoreResponse(BaseModel):
    task_name: str
    subset: str
    split: str
    score: float  # percentage
    languages: list[str]


class ModelTasksResponse(BaseModel):
    model_name: str
    tasks: list[TaskScoreResponse]


class BenchmarkSummary(BaseModel):
    name: str
    description: str
    num_tasks: int


class RankedModel(BaseModel):
    rank: int
    model_name: str
    avg_score: float  # percentage


class BenchmarkRankingsResponse(BaseModel):
    benchmark_name: str
    num_models: int
    rankings: list[RankedModel]


class BenchmarkModelResponse(BaseModel):
    benchmark_name: str
    model_name: str
    avg_score: float
    task_scores: list[TaskScoreResponse]


class TaskSummary(BaseModel):
    name: str
    type: str
    languages: list[str]
    domains: list[str]


class TaskRankedModel(BaseModel):
    rank: int
    model_name: str
    score: float  # percentage (avg across subsets)


class TaskRankingsResponse(BaseModel):
    task_name: str
    num_models: int
    rankings: list[TaskRankedModel]


class CompareModelScores(BaseModel):
    model_name: str
    avg_score: float | None
    task_scores: list[TaskScoreResponse]


class CompareResponse(BaseModel):
    benchmark_name: str
    models: list[CompareModelScores]


class HealthResponse(BaseModel):
    status: str


class StatsResponse(BaseModel):
    total_models: int
    total_tasks: int
    total_benchmarks: int
    last_update: str | None
