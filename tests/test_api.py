"""Tests for the MMTEB API."""

import pytest
from collections import defaultdict
from httpx import ASGITransport, AsyncClient

from src.data_loader import DataStore, _build_benchmark_rankings, encode_model_name
from src.main import app


def _make_store() -> DataStore:
    """Create a small test DataStore with known data."""
    store = DataStore()

    # Add two models with tasks
    store.model_modalities["org/model-a"] = ["text"]
    store.model_modalities["org/model-b"] = ["text", "image"]

    store.model_tasks["org/model-a"] = {
        "STS12": {
            "task_name": "STS12",
            "dataset_revision": "rev1",
            "mteb_version": "2.0.0",
            "scores": {
                "test": [
                    {
                        "hf_subset": "default",
                        "main_score": 0.85,
                        "languages": ["eng-Latn"],
                    }
                ]
            },
            "evaluation_time": 10.0,
        },
        "ArguAna": {
            "task_name": "ArguAna",
            "dataset_revision": "rev2",
            "mteb_version": "2.0.0",
            "scores": {
                "test": [
                    {
                        "hf_subset": "default",
                        "main_score": 0.60,
                        "languages": ["eng-Latn"],
                    }
                ]
            },
            "evaluation_time": 5.0,
        },
    }

    store.model_tasks["org/model-b"] = {
        "STS12": {
            "task_name": "STS12",
            "dataset_revision": "rev1",
            "mteb_version": "2.0.0",
            "scores": {
                "test": [
                    {
                        "hf_subset": "default",
                        "main_score": 0.90,
                        "languages": ["eng-Latn"],
                    }
                ]
            },
            "evaluation_time": 8.0,
        },
        "ArguAna": {
            "task_name": "ArguAna",
            "dataset_revision": "rev2",
            "mteb_version": "2.0.0",
            "scores": {
                "test": [
                    {
                        "hf_subset": "default",
                        "main_score": 0.70,
                        "languages": ["eng-Latn"],
                    }
                ]
            },
            "evaluation_time": 6.0,
        },
    }

    # Build task rankings (percentages)
    store.task_rankings = defaultdict(dict)
    store.task_rankings["STS12"]["org/model-a"] = 85.0
    store.task_rankings["STS12"]["org/model-b"] = 90.0
    store.task_rankings["ArguAna"]["org/model-a"] = 60.0
    store.task_rankings["ArguAna"]["org/model-b"] = 70.0

    store.all_task_names = {"STS12", "ArguAna"}

    # Task metadata
    store.task_meta = {
        "STS12": {
            "name": "STS12",
            "type": "STS",
            "main_score": "cosine_spearman",
            "languages": ["eng-Latn"],
            "description": "STS benchmark",
            "reference": "https://example.com",
            "domains": [],
        },
        "ArguAna": {
            "name": "ArguAna",
            "type": "Retrieval",
            "main_score": "ndcg_at_10",
            "languages": ["eng-Latn"],
            "description": "Argument retrieval",
            "reference": "https://example.com",
            "domains": [],
        },
    }

    # Benchmark definitions
    store.benchmark_tasks = {
        "TestBench": ["STS12", "ArguAna"],
    }
    store.benchmark_meta = {
        "TestBench": {
            "name": "TestBench",
            "description": "A test benchmark",
            "reference": "https://example.com",
            "num_tasks": 2,
            "display_on_leaderboard": True,
        },
    }

    store.task_type_map = {
        "STS12": "STS",
        "ArguAna": "Retrieval",
    }

    store.total_models = 2
    store.total_tasks = 2
    store.total_benchmarks = 1

    # Build pre-computed benchmark rankings (per-type-mean with coverage filter)
    _build_benchmark_rankings(store)

    return store


@pytest.fixture
def test_store():
    return _make_store()


@pytest.fixture
async def client(test_store):
    app.state.store = test_store
    app.state.loading = False
    transport = ASGITransport(app=app)
    async with AsyncClient(transport=transport, base_url="http://test") as c:
        yield c


@pytest.mark.asyncio
async def test_health(client):
    resp = await client.get("/health")
    assert resp.status_code == 200
    data = resp.json()
    assert data["status"] == "ok"
    assert "models" in data


@pytest.mark.asyncio
async def test_stats(client):
    resp = await client.get("/stats")
    assert resp.status_code == 200
    data = resp.json()
    assert data["total_models"] == 2
    assert data["total_tasks"] == 2
    assert data["total_benchmarks"] == 1


@pytest.mark.asyncio
async def test_list_models(client):
    resp = await client.get("/models")
    assert resp.status_code == 200
    data = resp.json()
    assert len(data) == 2
    names = {m["name"] for m in data}
    assert "org/model-a" in names
    assert "org/model-b" in names


@pytest.mark.asyncio
async def test_list_models_filter_name(client):
    resp = await client.get("/models", params={"name": "model-a"})
    assert resp.status_code == 200
    data = resp.json()
    assert len(data) == 1
    assert data[0]["name"] == "org/model-a"


@pytest.mark.asyncio
async def test_list_models_filter_modality(client):
    resp = await client.get("/models", params={"modality": "image"})
    assert resp.status_code == 200
    data = resp.json()
    assert len(data) == 1
    assert data[0]["name"] == "org/model-b"


@pytest.mark.asyncio
async def test_list_models_filter_min_tasks(client):
    resp = await client.get("/models", params={"min_tasks": 2})
    assert resp.status_code == 200
    data = resp.json()
    assert len(data) == 2  # both models have 2 tasks


@pytest.mark.asyncio
async def test_get_model_tasks(client):
    encoded = encode_model_name("org/model-a")
    resp = await client.get(f"/models/{encoded}/tasks")
    assert resp.status_code == 200
    data = resp.json()
    assert len(data) == 2
    # Sorted by score desc
    assert data[0]["main_score"] >= data[1]["main_score"]


@pytest.mark.asyncio
async def test_get_model_tasks_not_found(client):
    resp = await client.get("/models/nonexistent/tasks")
    assert resp.status_code == 404


@pytest.mark.asyncio
async def test_get_model_task_detail(client):
    encoded = encode_model_name("org/model-a")
    resp = await client.get(f"/models/{encoded}/tasks/STS12")
    assert resp.status_code == 200
    data = resp.json()
    assert data["task_name"] == "STS12"
    assert data["scores"]["test"][0]["main_score"] == 85.0


@pytest.mark.asyncio
async def test_list_benchmarks(client):
    resp = await client.get("/benchmarks")
    assert resp.status_code == 200
    data = resp.json()
    assert len(data) == 1
    assert data[0]["name"] == "TestBench"


@pytest.mark.asyncio
async def test_benchmark_rankings(client):
    resp = await client.get("/benchmarks/TestBench/rankings")
    assert resp.status_code == 200
    data = resp.json()
    assert len(data) == 2
    # Per-type-mean: model-b (STS=90, Retrieval=70) -> 80.0, model-a (STS=85, Retrieval=60) -> 72.5
    assert data[0]["rank"] == 1
    assert data[0]["model_name"] == "org/model-b"
    assert data[0]["score"] == 80.0
    assert data[1]["rank"] == 2
    assert data[1]["model_name"] == "org/model-a"
    assert data[1]["score"] == 72.5
    # raw_score (simple mean) is also available
    assert data[0]["raw_score"] == 80.0  # (90+70)/2
    assert data[1]["raw_score"] == 72.5  # (85+60)/2


@pytest.mark.asyncio
async def test_benchmark_rankings_not_found(client):
    resp = await client.get("/benchmarks/NonExistent/rankings")
    assert resp.status_code == 404


@pytest.mark.asyncio
async def test_benchmark_model(client):
    encoded = encode_model_name("org/model-a")
    resp = await client.get(f"/benchmarks/TestBench/models/{encoded}")
    assert resp.status_code == 200
    data = resp.json()
    assert data["model_name"] == "org/model-a"
    assert data["benchmark_name"] == "TestBench"
    assert len(data["tasks"]) == 2


@pytest.mark.asyncio
async def test_list_tasks(client):
    resp = await client.get("/tasks")
    assert resp.status_code == 200
    data = resp.json()
    assert len(data) == 2


@pytest.mark.asyncio
async def test_list_tasks_filter_type(client):
    resp = await client.get("/tasks", params={"type": "STS"})
    assert resp.status_code == 200
    data = resp.json()
    assert len(data) == 1
    assert data[0]["name"] == "STS12"


@pytest.mark.asyncio
async def test_list_tasks_filter_language(client):
    resp = await client.get("/tasks", params={"language": "eng-Latn"})
    assert resp.status_code == 200
    data = resp.json()
    assert len(data) == 2


@pytest.mark.asyncio
async def test_task_rankings(client):
    resp = await client.get("/tasks/STS12/rankings")
    assert resp.status_code == 200
    data = resp.json()
    assert len(data) == 2
    assert data[0]["rank"] == 1
    assert data[0]["model_name"] == "org/model-b"
    assert data[0]["score"] == 90.0


@pytest.mark.asyncio
async def test_task_rankings_top_n(client):
    resp = await client.get("/tasks/STS12/rankings", params={"top_n": 1})
    assert resp.status_code == 200
    data = resp.json()
    assert len(data) == 1


@pytest.mark.asyncio
async def test_compare(client):
    m1 = encode_model_name("org/model-a")
    m2 = encode_model_name("org/model-b")
    resp = await client.get(
        "/compare", params={"models": f"{m1},{m2}", "benchmark": "TestBench"}
    )
    assert resp.status_code == 200
    data = resp.json()
    assert len(data) == 2
    assert data[0]["model_name"] == "org/model-a"
    assert data[1]["model_name"] == "org/model-b"
    # Both models have both tasks
    assert data[0]["tasks"]["STS12"] == 85.0
    assert data[0]["tasks"]["ArguAna"] == 60.0
    assert data[1]["tasks"]["STS12"] == 90.0
    assert data[1]["tasks"]["ArguAna"] == 70.0


@pytest.mark.asyncio
async def test_compare_benchmark_not_found(client):
    resp = await client.get(
        "/compare",
        params={"models": "org__model-a", "benchmark": "NonExistent"},
    )
    assert resp.status_code == 404


@pytest.mark.asyncio
async def test_compare_model_not_found(client):
    resp = await client.get(
        "/compare",
        params={"models": "nonexistent", "benchmark": "TestBench"},
    )
    assert resp.status_code == 404
