"""Tests for the MMTEB API endpoints."""

import pytest
from fastapi.testclient import TestClient

from src.data_loader import DataStore, ModelEntry, TaskScore, BenchmarkDef, TaskDef
from src.main import app


def _make_test_store() -> DataStore:
    store = DataStore()

    # Add benchmark defs
    store.benchmarks["TestBench"] = BenchmarkDef(
        name="TestBench",
        description="A test benchmark",
        task_names=["TaskA", "TaskB"],
    )
    store.benchmark_tasks["TestBench"] = {"TaskA", "TaskB"}

    # Add task defs
    store.tasks["TaskA"] = TaskDef(
        name="TaskA", type="Retrieval", languages=["eng"], domains=["Web"], modalities=["text"]
    )
    store.tasks["TaskB"] = TaskDef(
        name="TaskB", type="Classification", languages=["eng", "fra"], domains=["Academic"], modalities=["text"]
    )
    store.tasks["TaskC"] = TaskDef(
        name="TaskC", type="Retrieval", languages=["cmn"], domains=["Web"], modalities=["text"]
    )

    # Add models with scores
    ts1 = TaskScore(task_name="TaskA", subset="default", split="test", main_score=0.85, languages=["eng"])
    ts2 = TaskScore(task_name="TaskB", subset="default", split="test", main_score=0.72, languages=["eng"])
    ts3 = TaskScore(task_name="TaskA", subset="default", split="test", main_score=0.90, languages=["eng"])
    ts4 = TaskScore(task_name="TaskC", subset="default", split="test", main_score=0.60, languages=["cmn"])

    m1 = ModelEntry(name="org/model-a", revision="1", modalities=["text"], task_scores=[ts1, ts2])
    m2 = ModelEntry(name="org/model-b", revision="1", modalities=["text"], task_scores=[ts3, ts4])

    store.models["org/model-a"] = m1
    store.models["org/model-b"] = m2

    # Build indices
    from collections import defaultdict
    store.model_tasks = defaultdict(lambda: defaultdict(list))
    store.task_models = defaultdict(list)

    for model_name, model in store.models.items():
        for ts in model.task_scores:
            store.model_tasks[model_name][ts.task_name].append(ts)
            store.task_models[ts.task_name].append((model_name, ts))

    store.total_models = len(store.models)
    store.total_tasks = len(store.task_models)

    from datetime import datetime, timezone
    store.load_time = datetime(2025, 1, 1, tzinfo=timezone.utc)

    return store


@pytest.fixture(autouse=True)
def setup_store():
    import src.main
    src.main.store = _make_test_store()
    yield


@pytest.fixture
def client():
    return TestClient(app, raise_server_exceptions=False)


class TestHealth:
    def test_health(self, client):
        resp = client.get("/health")
        assert resp.status_code == 200
        assert resp.json()["status"] == "ok"


class TestStats:
    def test_stats(self, client):
        resp = client.get("/stats")
        assert resp.status_code == 200
        data = resp.json()
        assert data["total_models"] == 2
        assert data["total_tasks"] == 3
        assert data["total_benchmarks"] == 1


class TestModels:
    def test_list_all(self, client):
        resp = client.get("/models")
        assert resp.status_code == 200
        data = resp.json()
        assert len(data) == 2

    def test_filter_by_name(self, client):
        resp = client.get("/models", params={"name": "model-a"})
        assert resp.status_code == 200
        data = resp.json()
        assert len(data) == 1
        assert data[0]["name"] == "org/model-a"

    def test_filter_by_min_tasks(self, client):
        resp = client.get("/models", params={"min_tasks": 2})
        assert resp.status_code == 200
        data = resp.json()
        assert all(m["num_tasks"] >= 2 for m in data)

    def test_model_tasks(self, client):
        resp = client.get("/models/org__model-a/tasks")
        assert resp.status_code == 200
        data = resp.json()
        assert data["model_name"] == "org/model-a"
        assert len(data["tasks"]) == 2
        # Scores should be percentages
        assert data["tasks"][0]["score"] == 85.0

    def test_model_task_specific(self, client):
        resp = client.get("/models/org__model-a/tasks/TaskA")
        assert resp.status_code == 200
        data = resp.json()
        assert len(data) == 1
        assert data[0]["score"] == 85.0

    def test_model_not_found(self, client):
        resp = client.get("/models/nonexistent/tasks")
        assert resp.status_code == 404

    def test_model_task_not_found(self, client):
        resp = client.get("/models/org__model-a/tasks/NonexistentTask")
        assert resp.status_code == 404


class TestBenchmarks:
    def test_list(self, client):
        resp = client.get("/benchmarks")
        assert resp.status_code == 200
        data = resp.json()
        assert len(data) == 1
        assert data[0]["name"] == "TestBench"

    def test_rankings(self, client):
        resp = client.get("/benchmarks/TestBench/rankings")
        assert resp.status_code == 200
        data = resp.json()
        assert data["benchmark_name"] == "TestBench"
        assert len(data["rankings"]) == 2
        # model-b should rank first (0.90 on TaskA only) vs model-a (avg 0.785)
        assert data["rankings"][0]["rank"] == 1

    def test_benchmark_model(self, client):
        resp = client.get("/benchmarks/TestBench/models/org__model-a")
        assert resp.status_code == 200
        data = resp.json()
        assert data["model_name"] == "org/model-a"
        assert data["avg_score"] == 78.5

    def test_benchmark_not_found(self, client):
        resp = client.get("/benchmarks/Nonexistent/rankings")
        assert resp.status_code == 404


class TestTasks:
    def test_list_all(self, client):
        resp = client.get("/tasks")
        assert resp.status_code == 200
        data = resp.json()
        assert len(data) == 3

    def test_filter_by_type(self, client):
        resp = client.get("/tasks", params={"type": "Retrieval"})
        assert resp.status_code == 200
        data = resp.json()
        assert all(t["type"] == "Retrieval" for t in data)

    def test_filter_by_language(self, client):
        resp = client.get("/tasks", params={"language": "cmn"})
        assert resp.status_code == 200
        data = resp.json()
        assert len(data) == 1
        assert data[0]["name"] == "TaskC"

    def test_task_rankings(self, client):
        resp = client.get("/tasks/TaskA/rankings")
        assert resp.status_code == 200
        data = resp.json()
        assert data["task_name"] == "TaskA"
        assert len(data["rankings"]) == 2
        assert data["rankings"][0]["model_name"] == "org/model-b"
        assert data["rankings"][0]["score"] == 90.0

    def test_task_not_found(self, client):
        resp = client.get("/tasks/NonexistentTask/rankings")
        assert resp.status_code == 404


class TestCompare:
    def test_compare(self, client):
        resp = client.get("/compare", params={
            "models": "org__model-a,org__model-b",
            "benchmark": "TestBench",
        })
        assert resp.status_code == 200
        data = resp.json()
        assert data["benchmark_name"] == "TestBench"
        assert len(data["models"]) == 2

    def test_compare_model_not_found(self, client):
        resp = client.get("/compare", params={
            "models": "org__model-a,nonexistent__model",
            "benchmark": "TestBench",
        })
        assert resp.status_code == 404

    def test_compare_benchmark_not_found(self, client):
        resp = client.get("/compare", params={
            "models": "org__model-a,org__model-b",
            "benchmark": "Nonexistent",
        })
        assert resp.status_code == 404

    def test_compare_too_few_models(self, client):
        resp = client.get("/compare", params={
            "models": "org__model-a",
            "benchmark": "TestBench",
        })
        assert resp.status_code == 400
