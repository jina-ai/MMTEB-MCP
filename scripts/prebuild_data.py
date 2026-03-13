"""Pre-build DataStore at Docker build time, serialize as pickle for instant cold start."""
import asyncio
import os
import pickle
import sys

# Must be run from project root so src is importable
sys.path.insert(0, os.path.dirname(os.path.dirname(__file__)))

from src.data_loader import load_data

async def main():
    store = await load_data()
    out = "/tmp/mteb_cache/datastore.pkl"
    with open(out, "wb") as f:
        pickle.dump(store, f, protocol=5)
    size_mb = os.path.getsize(out) / 1024 / 1024
    print(f"DataStore serialized: {size_mb:.1f}MB, {store.total_models} models, {store.total_tasks} tasks")

if __name__ == "__main__":
    asyncio.run(main())
