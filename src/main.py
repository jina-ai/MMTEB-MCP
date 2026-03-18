"""FastAPI application entry point."""

import asyncio
import logging
from contextlib import asynccontextmanager

from fastapi import FastAPI, Request, Response
from fastapi.middleware.cors import CORSMiddleware

from src.data_loader import load_data, load_data_sync, DataStore
from src.routes import benchmarks, compare, health, models, tasks, refresh

logging.basicConfig(level=logging.INFO, format="%(asctime)s %(levelname)s %(message)s")
logger = logging.getLogger(__name__)


@asynccontextmanager
async def lifespan(app: FastAPI):
    # Load data in a thread so the server can start listening immediately
    app.state.store = None
    app.state.loading = True

    async def _load():
        try:
            logger.info("Loading MTEB data in background...")
            store = await asyncio.get_event_loop().run_in_executor(
                None, load_data_sync
            )
            app.state.store = store
            logger.info("Data loaded, server ready")
        except Exception:
            logger.exception("Failed to load data")
        finally:
            app.state.loading = False

    task = asyncio.create_task(_load())
    yield
    if not task.done():
        task.cancel()


app = FastAPI(
    title="MMTEB API",
    description="REST API wrapping MTEB benchmark cached results",
    version="0.1.0",
    lifespan=lifespan,
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

@app.middleware("http")
async def check_ready(request: Request, call_next):
    """Return 503 if data is still loading, except for /health."""
    if request.url.path not in ("/health", "/") and (
        getattr(request.app.state, "loading", True)
        or request.app.state.store is None
    ):
        return Response(
            content='{"detail":"Data still loading, please retry in a few seconds"}',
            status_code=503,
            media_type="application/json",
        )
    return await call_next(request)


@app.get("/", include_in_schema=False)
async def root():
    return {
        "name": "MMTEB API",
        "description": "REST API for Massive Multitask Embedding Benchmark results",
        "source": "https://github.com/jina-ai/mmteb-mcp",
        "mcp": {
            "url": "https://mmteb-api.jina.ai/mcp",
            "description": "MCP server for AI assistants to query benchmark data",
        },
        "endpoints": {
            "health": "/health",
            "stats": "/stats",
            "models": "/models",
            "benchmarks": "/benchmarks",
            "tasks": "/tasks",
            "compare": "/compare?models=m1,m2&benchmark=X",
            "refresh": "POST /refresh",
        },
        "docs": "/docs",
    }

app.include_router(health.router)
app.include_router(models.router)
app.include_router(benchmarks.router)
app.include_router(tasks.router)
app.include_router(compare.router)
app.include_router(refresh.router)
