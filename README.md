# MMTEB API

REST API wrapping MTEB benchmark cached results. Built with FastAPI, deployed on GCP Cloud Run.

## Setup

```
uv sync
uv run uvicorn src.main:app --reload
```

## Endpoints

Model names in URLs use `__` instead of `/` (e.g. `jinaai__jina-embeddings-v3`).

### Core

| Method | Path | Description |
|--------|------|-------------|
| GET | `/health` | Health check |
| GET | `/stats` | Total models, tasks, benchmarks |
| GET | `/models` | List models (filters: `name`, `modality`, `min_tasks`) |
| GET | `/models/{model}/tasks` | All task scores for a model |
| GET | `/models/{model}/tasks/{task}` | Detailed scores per subset/split |

### Benchmarks

| Method | Path | Description |
|--------|------|-------------|
| GET | `/benchmarks` | List available benchmarks |
| GET | `/benchmarks/{bench}/rankings` | Leaderboard (optional `top_n`) |
| GET | `/benchmarks/{bench}/models/{model}` | Model scores on benchmark |
| GET | `/benchmarks/{bench}/weaknesses/{model}` | Model's weakest tasks (percentile, gap to best) |

### Tasks

| Method | Path | Description |
|--------|------|-------------|
| GET | `/tasks` | List tasks (filters: `type`, `language`) |
| GET | `/tasks/{task}/rankings` | Model leaderboard for task |
| GET | `/tasks/{task}/info` | Task description, domains, score distribution, descriptive stats |
| GET | `/tasks/{task}/better_than/{model}` | Models scoring higher, with gap |
| GET | `/tasks/{task}/neighborhood/{model}` | Models ranked around yours (radius param) |

### Compare & Admin

| Method | Path | Description |
|--------|------|-------------|
| GET | `/compare?models=m1,m2&benchmark=X` | Side-by-side comparison |
| POST | `/refresh` | Re-download data, atomic swap (safe during serving) |

### Example: autoresearch KPI workflow

```bash
# 1. Find your model's weakest tasks on a benchmark
curl "localhost:8000/benchmarks/MTEB(eng,%20v2)/weaknesses/jinaai__jina-embeddings-v3?top_n=3"

# 2. See who beats you on a specific task and by how much
curl "localhost:8000/tasks/ArguAna/better_than/jinaai__jina-embeddings-v3?top_n=5"

# 3. See your competitive neighborhood
curl "localhost:8000/tasks/ArguAna/neighborhood/jinaai__jina-embeddings-v3?radius=3"

# 4. Get task details to understand what you're optimizing for
curl "localhost:8000/tasks/ArguAna/info"

# 5. After training, refresh data and re-check
curl -X POST "localhost:8000/refresh"
```

## Data freshness

Data comes from [embeddings-benchmark/results](https://github.com/embeddings-benchmark/results) `cached-data` branch, updated daily by GitHub Actions. Call `POST /refresh` to pull latest.

## Tests

```
uv sync --all-groups
uv run pytest tests/ -v
```
