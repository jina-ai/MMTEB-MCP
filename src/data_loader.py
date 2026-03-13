"""Download and parse MTEB cached benchmark results into in-memory indices."""

import gzip
import json
import logging
import os
from collections import defaultdict
from dataclasses import dataclass, field
from datetime import datetime, timezone
from pathlib import Path

import httpx
import mteb

logger = logging.getLogger(__name__)

CACHE_PATH = Path("/tmp/mteb_cache/__cached_results.json")
CACHE_GZ_PATH = Path("/tmp/mteb_cache/__cached_results.json.gz")
DOWNLOAD_URL = (
    "https://raw.githubusercontent.com/embeddings-benchmark/results/"
    "cached-data/__cached_results.json.gz"
)


@dataclass
class TaskScore:
    task_name: str
    subset: str
    split: str
    main_score: float  # raw score from JSON (0-1 range typically)
    languages: list[str]


@dataclass
class ModelEntry:
    name: str
    revision: str | None
    modalities: list[str]
    task_scores: list[TaskScore] = field(default_factory=list)


@dataclass
class BenchmarkDef:
    name: str
    description: str
    task_names: list[str]


@dataclass
class TaskDef:
    name: str
    type: str
    languages: list[str]
    domains: list[str]
    modalities: list[str]


class DataStore:
    """In-memory store with indices for fast lookups."""

    def __init__(self) -> None:
        # model_name -> ModelEntry (keep latest revision per model)
        self.models: dict[str, ModelEntry] = {}
        # model_name -> task_name -> list[TaskScore]
        self.model_tasks: dict[str, dict[str, list[TaskScore]]] = defaultdict(
            lambda: defaultdict(list)
        )
        # task_name -> list[(model_name, TaskScore)]
        self.task_models: dict[str, list[tuple[str, TaskScore]]] = defaultdict(list)
        # benchmark definitions from mteb package
        self.benchmarks: dict[str, BenchmarkDef] = {}
        # task definitions from mteb package
        self.tasks: dict[str, TaskDef] = {}
        # benchmark_name -> set of task_names
        self.benchmark_tasks: dict[str, set[str]] = {}
        # metadata
        self.load_time: datetime | None = None
        self.total_models: int = 0
        self.total_tasks: int = 0

    def score_pct(self, raw: float) -> float:
        """Convert raw score to percentage, rounded to 2 decimals."""
        return round(raw * 100, 2)


def _download_cached_results() -> dict:
    """Download and decompress cached results JSON."""
    CACHE_GZ_PATH.parent.mkdir(parents=True, exist_ok=True)

    if CACHE_PATH.exists():
        logger.info("Loading cached results from %s", CACHE_PATH)
        with open(CACHE_PATH) as f:
            return json.load(f)

    if CACHE_GZ_PATH.exists():
        logger.info("Decompressing cached results from %s", CACHE_GZ_PATH)
        with gzip.open(CACHE_GZ_PATH, "rt") as f:
            data = json.load(f)
        with open(CACHE_PATH, "w") as f:
            json.dump(data, f)
        return data

    logger.info("Downloading cached results from %s", DOWNLOAD_URL)
    with httpx.Client(follow_redirects=True, timeout=120.0) as client:
        resp = client.get(DOWNLOAD_URL)
        resp.raise_for_status()

    CACHE_GZ_PATH.write_bytes(resp.content)
    logger.info("Downloaded %d bytes", len(resp.content))

    with gzip.open(CACHE_GZ_PATH, "rt") as f:
        data = json.load(f)

    # Cache decompressed for faster subsequent loads
    with open(CACHE_PATH, "w") as f:
        json.dump(data, f)

    return data


def _load_benchmark_defs() -> dict[str, BenchmarkDef]:
    """Load benchmark definitions from mteb package."""
    benchmarks = {}
    for b in mteb.get_benchmarks():
        task_names = [t.metadata.name for t in b.tasks] if b.tasks else []
        benchmarks[b.name] = BenchmarkDef(
            name=b.name,
            description=str(b.description or ""),
            task_names=task_names,
        )
    return benchmarks


def _load_task_defs() -> dict[str, TaskDef]:
    """Load task definitions from mteb package."""
    tasks = {}
    for t in mteb.get_tasks():
        m = t.metadata
        tasks[m.name] = TaskDef(
            name=m.name,
            type=m.type,
            languages=m.languages or [],
            domains=m.domains or [],
            modalities=m.modalities or [],
        )
    return tasks


def load_data() -> DataStore:
    """Load all data and build indices. Called once at startup."""
    store = DataStore()

    # Load benchmark and task definitions from mteb package
    logger.info("Loading benchmark definitions from mteb package...")
    store.benchmarks = _load_benchmark_defs()
    store.tasks = _load_task_defs()
    store.benchmark_tasks = {
        name: set(b.task_names) for name, b in store.benchmarks.items()
    }

    # Download and parse cached results
    logger.info("Loading cached results...")
    raw = _download_cached_results()

    model_results = raw.get("model_results", [])
    logger.info("Parsing %d model result entries...", len(model_results))

    # Track best revision per model (prefer later entries which tend to be newer)
    for entry in model_results:
        model_name = entry["model_name"]
        revision = entry.get("model_revision")
        modalities = entry.get("default_modalities") or ["text"]

        model = ModelEntry(
            name=model_name,
            revision=revision,
            modalities=modalities,
        )

        for tr in entry.get("task_results", []):
            task_name = tr["task_name"]
            scores_by_split = tr.get("scores", {})
            for split, score_list in scores_by_split.items():
                for s in score_list:
                    ts = TaskScore(
                        task_name=task_name,
                        subset=s.get("hf_subset", "default"),
                        split=split,
                        main_score=s.get("main_score", 0.0),
                        languages=s.get("languages", []),
                    )
                    model.task_scores.append(ts)

        # Keep latest entry per model (overwrite earlier entries)
        store.models[model_name] = model

    # Build indices
    for model_name, model in store.models.items():
        for ts in model.task_scores:
            store.model_tasks[model_name][ts.task_name].append(ts)
            store.task_models[ts.task_name].append((model_name, ts))

    store.total_models = len(store.models)
    store.total_tasks = len(store.task_models)
    store.load_time = datetime.now(timezone.utc)

    logger.info(
        "Loaded %d models, %d tasks, %d benchmarks",
        store.total_models,
        store.total_tasks,
        len(store.benchmarks),
    )
    return store
