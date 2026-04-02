"""Fetch model parameter counts from HuggingFace API and save to src/data/model_sizes.json."""
import asyncio
import json
import logging
import os
import sys

import httpx

sys.path.insert(0, os.path.dirname(os.path.dirname(__file__)))

from src.data_loader import load_data

logging.basicConfig(level=logging.INFO, format="%(asctime)s %(levelname)s %(message)s")
logger = logging.getLogger(__name__)

HF_API = "https://huggingface.co/api/models"
CONCURRENCY = 20
OUT_PATH = os.path.join(os.path.dirname(os.path.dirname(__file__)), "src", "data", "model_sizes.json")


async def fetch_size(client: httpx.AsyncClient, sem: asyncio.Semaphore, model_name: str) -> tuple[str, int | None]:
    async with sem:
        try:
            resp = await client.get(f"{HF_API}/{model_name}", timeout=15.0)
            if resp.status_code != 200:
                return model_name, None
            data = resp.json()
            total = (data.get("safetensors") or {}).get("total")
            if total is not None:
                return model_name, int(total)
            return model_name, None
        except Exception:
            return model_name, None


async def main():
    store = await load_data()
    model_names = list(store.model_tasks.keys())
    logger.info("Fetching sizes for %d models...", len(model_names))

    existing = {}
    if os.path.isfile(OUT_PATH):
        with open(OUT_PATH) as f:
            existing = json.load(f)
        logger.info("Loaded %d existing sizes", len(existing))

    to_fetch = [n for n in model_names if n not in existing]
    logger.info("Need to fetch %d new models", len(to_fetch))

    sem = asyncio.Semaphore(CONCURRENCY)
    async with httpx.AsyncClient(follow_redirects=True) as client:
        tasks = [fetch_size(client, sem, name) for name in to_fetch]
        results = await asyncio.gather(*tasks)

    sizes = dict(existing)
    found = 0
    for name, n_params in results:
        if n_params is not None:
            sizes[name] = n_params
            found += 1
        else:
            sizes[name] = None

    with open(OUT_PATH, "w") as f:
        json.dump(sizes, f, indent=2, sort_keys=True)

    total_with_size = sum(1 for v in sizes.values() if v is not None)
    logger.info("Done: %d/%d models have parameter counts (fetched %d new)", total_with_size, len(sizes), found)


if __name__ == "__main__":
    asyncio.run(main())
