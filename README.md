# MMTEB API

REST API for querying MTEB (Massive Text Embedding Benchmark) cached results.

## Endpoints

| Method | Path | Description |
|--------|------|-------------|
| GET | `/models` | List models. Filters: `name`, `modality`, `min_tasks` |
| GET | `/models/{name}/tasks` | All task scores for a model |
| GET | `/models/{name}/tasks/{task}` | Specific task score for a model |
| GET | `/benchmarks` | List benchmarks |
| GET | `/benchmarks/{name}/rankings` | Model rankings for a benchmark |
| GET | `/benchmarks/{name}/models/{model}` | Model scores on a benchmark |
| GET | `/compare?models=m1,m2&benchmark=X` | Compare models side by side |
| GET | `/tasks` | List tasks. Filters: `type`, `language` |
| GET | `/tasks/{name}/rankings` | Model rankings for a task |
| GET | `/health` | Health check |
| GET | `/stats` | Total models, tasks, last update |

Model names containing `/` must use `__` as separator in URL paths (e.g. `org__model-name`).

Scores are reported as percentages (0-100), rounded to 2 decimal places.

## Development

```
uv sync --group dev
uv run uvicorn src.main:app --reload
uv run pytest tests/ -v
```

## Deployment

Deployed to GCP Cloud Run via GitHub Actions on push to `main`.
