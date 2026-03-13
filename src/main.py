"""FastAPI application entry point."""

import logging
from contextlib import asynccontextmanager

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from src.data_loader import load_data
from src.routes import benchmarks, compare, health, models, tasks, refresh

logging.basicConfig(level=logging.INFO, format="%(asctime)s %(levelname)s %(message)s")
logger = logging.getLogger(__name__)


@asynccontextmanager
async def lifespan(app: FastAPI):
    logger.info("Loading MTEB data...")
    app.state.store = await load_data()
    logger.info("Data loaded, server ready")
    yield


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

app.include_router(health.router)
app.include_router(models.router)
app.include_router(benchmarks.router)
app.include_router(tasks.router)
app.include_router(compare.router)
app.include_router(refresh.router)
