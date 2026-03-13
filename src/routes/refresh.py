"""Data refresh endpoint."""

import asyncio
import logging
from datetime import datetime, timezone

from fastapi import APIRouter, Request

from src.data_loader import DataStore, load_data

router = APIRouter(tags=["admin"])
logger = logging.getLogger(__name__)

_refresh_lock = asyncio.Lock()
_last_refresh: datetime | None = None


@router.post("/refresh")
async def refresh_data(request: Request):
    """Re-download cached results and atomically swap the in-memory store.

    Safe to call while serving requests - the old store stays active until
    the new one is fully loaded and validated.
    """
    global _last_refresh

    if _refresh_lock.locked():
        return {"status": "already_refreshing"}

    async with _refresh_lock:
        old_store: DataStore = request.app.state.store
        old_models = old_store.total_models

        logger.info("Refreshing data...")
        new_store = await load_data()

        # Sanity check: new data should not be drastically smaller
        if new_store.total_models < old_models * 0.5:
            logger.error(
                "New data has %d models vs old %d - refusing to swap (likely corrupt)",
                new_store.total_models,
                old_models,
            )
            return {
                "status": "error",
                "reason": f"new data too small ({new_store.total_models} vs {old_models} models)",
            }

        # Atomic swap
        request.app.state.store = new_store
        _last_refresh = datetime.now(timezone.utc)
        logger.info(
            "Data refreshed: %d models, %d tasks",
            new_store.total_models,
            new_store.total_tasks,
        )

    return {
        "status": "ok",
        "models": new_store.total_models,
        "tasks": new_store.total_tasks,
        "refreshed_at": _last_refresh.isoformat(),
    }
