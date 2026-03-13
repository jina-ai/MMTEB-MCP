"""FastAPI application for MTEB benchmark results."""

import logging
from contextlib import asynccontextmanager

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from src.data_loader import DataStore, load_data

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

store: DataStore = DataStore()


@asynccontextmanager
async def lifespan(app: FastAPI):
    global store
    logger.info("Loading MTEB data...")
    store = load_data()
    logger.info("Data loaded successfully.")
    yield


app = FastAPI(
    title="MMTEB API",
    description=(
        "REST API for querying MTEB benchmark results. "
        "Model names containing / should use __ as separator in URLs."
    ),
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

from src.routes.benchmarks import router as benchmarks_router
from src.routes.compare import router as compare_router
from src.routes.meta import router as meta_router
from src.routes.models import router as models_router
from src.routes.tasks import router as tasks_router

app.include_router(models_router)
app.include_router(benchmarks_router)
app.include_router(tasks_router)
app.include_router(compare_router)
app.include_router(meta_router)
