"""Download and parse MTEB cached benchmark results into in-memory structures."""

import gzip
import json
import logging
from collections import defaultdict

import httpx
import mteb

logger = logging.getLogger(__name__)

CACHED_RESULTS_URL = (
    "https://raw.githubusercontent.com/"
    "embeddings-benchmark/results/cached-data/__cached_results.json.gz"
)


class DataStore:
    """In-memory store for parsed MTEB benchmark results."""

    def __init__(self):
        # model_name -> {task_name -> task_result_dict}
        self.model_tasks: dict[str, dict[str, dict]] = {}
        # model_name -> list of modalities
        self.model_modalities: dict[str, list[str]] = {}
        # task_name -> {model_name -> main_score (percentage)}
        self.task_rankings: dict[str, dict[str, float]] = defaultdict(dict)
        # benchmark_name -> list of task names
        self.benchmark_tasks: dict[str, list[str]] = {}
        # benchmark_name -> benchmark metadata
        self.benchmark_meta: dict[str, dict] = {}
        # task_name -> task metadata (type, languages, main_score metric)
        self.task_meta: dict[str, dict] = {}
        # all known task names from results
        self.all_task_names: set[str] = set()
        # stats
        self.total_models: int = 0
        self.total_tasks: int = 0
        self.total_benchmarks: int = 0


def encode_model_name(name: str) -> str:
    """Convert model name with / to URL-safe format using __."""
    return name.replace("/", "__")


def decode_model_name(encoded: str) -> str:
    """Convert URL-safe model name back to original format."""
    return encoded.replace("__", "/")


async def load_data() -> DataStore:
    """Download cached results and build the in-memory data store."""
    store = DataStore()

    logger.info("Downloading cached results from %s", CACHED_RESULTS_URL)
    async with httpx.AsyncClient(timeout=120.0, follow_redirects=True) as client:
        resp = await client.get(CACHED_RESULTS_URL)
        resp.raise_for_status()

    raw = gzip.decompress(resp.content)
    data = json.loads(raw)
    logger.info("Cached results downloaded and decompressed")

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
            # Compute main score for rankings
            main_score = _compute_main_score(task_result.get("scores", {}))
            if main_score is not None:
                store.task_rankings[task_name][model_name] = round(
                    main_score * 100, 2
                )

    store.total_models = len(store.model_tasks)
    logger.info("Loaded %d models", store.total_models)

    # Load task metadata from mteb package
    _load_task_metadata(store)

    # Load benchmark definitions from mteb package
    _load_benchmark_metadata(store)

    store.total_tasks = len(store.task_meta)
    store.total_benchmarks = len(store.benchmark_tasks)
    logger.info(
        "Loaded %d tasks, %d benchmarks", store.total_tasks, store.total_benchmarks
    )

    return store


def _compute_main_score(scores: dict) -> float | None:
    """Compute average main_score across all splits/subsets."""
    values = []
    for split, subsets in scores.items():
        for subset in subsets:
            if subset.get("main_score") is not None:
                values.append(subset["main_score"])
    if not values:
        return None
    return sum(values) / len(values)


def _load_task_metadata(store: DataStore):
    """Load task metadata from the mteb package."""
    try:
        all_tasks = mteb.get_tasks()
        for task in all_tasks:
            m = task.metadata
            store.task_meta[m.name] = {
                "name": m.name,
                "type": m.type,
                "main_score": m.main_score,
                "languages": list(m.eval_langs) if m.eval_langs else [],
                "description": m.description or "",
                "reference": m.reference or "",
                "domains": list(m.domains) if m.domains else [],
            }
    except Exception:
        logger.exception("Failed to load task metadata from mteb")


def _load_benchmark_metadata(store: DataStore):
    """Load benchmark definitions from the mteb package."""
    try:
        benchmarks = mteb.get_benchmarks()
        for b in benchmarks:
            task_names = [t.metadata.name for t in b.tasks] if b.tasks else []
            store.benchmark_tasks[b.name] = task_names
            store.benchmark_meta[b.name] = {
                "name": b.name,
                "description": b.description or "",
                "reference": b.reference or "",
                "num_tasks": len(task_names),
                "display_on_leaderboard": getattr(b, "display_on_leaderboard", True),
            }
    except Exception:
        logger.exception("Failed to load benchmark metadata from mteb")
