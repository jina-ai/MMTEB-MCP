"""Download and parse MTEB cached benchmark results into in-memory structures."""

import gzip
import json
import logging
import os
from collections import defaultdict
from pathlib import Path

import httpx

logger = logging.getLogger(__name__)

CACHED_RESULTS_URL = (
    "https://raw.githubusercontent.com/"
    "embeddings-benchmark/results/cached-data/__cached_results.json.gz"
)

# Static metadata exported from mteb package (no runtime dependency needed)
_DATA_DIR = Path(__file__).parent / "data"


class DataStore:
    """In-memory store for parsed MTEB benchmark results."""

    def __init__(self):
        self.model_tasks: dict[str, dict[str, dict]] = {}
        self.model_modalities: dict[str, list[str]] = {}
        self.task_rankings: dict[str, dict[str, float]] = defaultdict(dict)
        self.benchmark_tasks: dict[str, list[str]] = {}
        self.benchmark_meta: dict[str, dict] = {}
        self.task_meta: dict[str, dict] = {}
        self.all_task_names: set[str] = set()
        self.task_type_map: dict[str, str] = {}
        self.total_models: int = 0
        self.total_tasks: int = 0
        self.total_benchmarks: int = 0


def encode_model_name(name: str) -> str:
    return name.replace("/", "__")


def decode_model_name(encoded: str) -> str:
    return encoded.replace("__", "/")


def load_data_sync() -> DataStore:
    """Synchronous version of load_data for running in executor thread."""
    import asyncio
    loop = asyncio.new_event_loop()
    try:
        return loop.run_until_complete(load_data())
    finally:
        loop.close()


async def load_data() -> DataStore:
    """Load pre-built pickle if available, otherwise parse from JSON."""
    # Fast path: pre-built pickle from Docker build
    pickle_path = Path("/tmp/mteb_cache/datastore.pkl")
    if pickle_path.is_file():
        import pickle
        logger.info("Loading pre-built DataStore from pickle...")
        with open(pickle_path, "rb") as f:
            store = pickle.load(f)
        logger.info(
            "Loaded %d models, %d tasks, %d benchmarks from pickle",
            store.total_models, store.total_tasks, store.total_benchmarks,
        )
        return store

    # Slow path: parse from JSON
    store = DataStore()

    # Try local cache first, then download
    env_cache = os.environ.get("MTEB_LOCAL_CACHE", "")
    local_cache = None
    if env_cache:
        p = Path(env_cache)
        if p.is_file():
            local_cache = p
    if local_cache is None:
        for p in [
            Path("/Users/hanxiao/.cache/mteb/leaderboard/__cached_results.json"),
            Path("/tmp/mteb_cache/__cached_results.json"),
        ]:
            if p.is_file():
                local_cache = p
                break

    if local_cache is not None:
        logger.info("Loading from local cache: %s", local_cache)
        with open(local_cache) as f:
            data = json.load(f)
        logger.info("Loaded from local cache")
    else:
        logger.info("Downloading cached results from %s", CACHED_RESULTS_URL)
        lfs_url = CACHED_RESULTS_URL.replace(
            "raw.githubusercontent.com",
            "media.githubusercontent.com/media",
        )
        async with httpx.AsyncClient(timeout=300.0, follow_redirects=True) as client:
            resp = await client.get(CACHED_RESULTS_URL)
            if resp.status_code != 200 or b"git-lfs" in resp.content[:100]:
                logger.info("Trying LFS media URL...")
                resp = await client.get(lfs_url)
            resp.raise_for_status()

        raw = gzip.decompress(resp.content)
        data = json.loads(raw)
        logger.info("Cached results downloaded and decompressed")

        cache_dir = Path("/tmp/mteb_cache")
        cache_dir.mkdir(exist_ok=True)
        with open(cache_dir / "__cached_results.json", "w") as f:
            json.dump(data, f)
        logger.info("Cached to %s", cache_dir)

    # Parse model results
    for model_result in data.get("model_results", []):
        model_name = model_result["model_name"]
        modalities = model_result.get("default_modalities") or ["text"]
        store.model_modalities[model_name] = modalities
        store.model_tasks[model_name] = {}

        for task_result in model_result.get("task_results", []):
            task_name = task_result["task_name"]
            store.all_task_names.add(task_name)
            store.model_tasks[model_name][task_name] = {
                "task_name": task_name,
                "dataset_revision": task_result.get("dataset_revision"),
                "mteb_version": task_result.get("mteb_version"),
                "scores": task_result.get("scores", {}),
                "evaluation_time": task_result.get("evaluation_time"),
            }
            main_score = _compute_main_score(task_result.get("scores", {}))
            if main_score is not None:
                store.task_rankings[task_name][model_name] = round(
                    main_score * 100, 2
                )

    store.total_models = len(store.model_tasks)
    logger.info("Loaded %d models", store.total_models)

    # Load static metadata from bundled JSON files
    _load_task_metadata(store)
    _load_benchmark_metadata(store)

    store.total_tasks = len(store.task_meta)
    store.total_benchmarks = len(store.benchmark_tasks)
    logger.info(
        "Loaded %d tasks, %d benchmarks", store.total_tasks, store.total_benchmarks
    )

    return store


def _compute_main_score(scores: dict) -> float | None:
    values = []
    for split, subsets in scores.items():
        for subset in subsets:
            if subset.get("main_score") is not None:
                values.append(subset["main_score"])
    if not values:
        return None
    return sum(values) / len(values)


def _load_task_metadata(store: DataStore):
    """Load task metadata from bundled JSON."""
    try:
        with open(_DATA_DIR / "tasks.json") as f:
            tasks = json.load(f)
        for name, meta in tasks.items():
            store.task_meta[name] = meta
            store.task_type_map[name] = meta.get("type", "")
    except Exception:
        logger.exception("Failed to load task metadata")


def _load_benchmark_metadata(store: DataStore):
    """Load benchmark definitions from bundled JSON."""
    try:
        with open(_DATA_DIR / "benchmarks.json") as f:
            benchmarks = json.load(f)
        for name, meta in benchmarks.items():
            store.benchmark_tasks[name] = meta.get("tasks", [])
            store.benchmark_meta[name] = {
                "name": meta["name"],
                "description": meta.get("description", ""),
                "reference": meta.get("reference", ""),
                "num_tasks": meta.get("num_tasks", 0),
            }
    except Exception:
        logger.exception("Failed to load benchmark metadata")
