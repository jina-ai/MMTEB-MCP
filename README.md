# MMTEB API

REST API wrapping MTEB benchmark cached results. Built with FastAPI, deployed on GCP Cloud Run.

## Setup

```
uv sync
uv run uvicorn src.main:app --reload
```

## Endpoints

- `GET /health` - health check
- `GET /stats` - dataset statistics
- `GET /models` - list models (filters: name, modality, min_tasks)
- `GET /models/{model_name}/tasks` - model task scores
- `GET /models/{model_name}/tasks/{task_name}` - detailed task result
- `GET /benchmarks` - list benchmarks
- `GET /benchmarks/{benchmark_name}/rankings` - benchmark leaderboard
- `GET /benchmarks/{benchmark_name}/models/{model_name}` - model on benchmark
- `GET /compare?models=m1,m2&benchmark=X` - compare models
- `GET /tasks` - list tasks (filters: type, language)
- `GET /tasks/{task_name}/rankings` - task leaderboard

Model names in URLs use `__` instead of `/` (e.g. `sentence-transformers__all-MiniLM-L6-v2`).

## Tests

```
uv sync --all-groups
uv run pytest tests/ -v
```

## Data source

Pre-computed results from [embeddings-benchmark/results](https://github.com/embeddings-benchmark/results) (cached-data branch), loaded on startup.
