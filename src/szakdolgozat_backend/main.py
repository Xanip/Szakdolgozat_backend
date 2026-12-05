import logging
from fastapi import FastAPI
from contextlib import asynccontextmanager

logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s %(levelname)s %(name)s: %(message)s",
)

from szakdolgozat_backend.api.health import router as health_router
from szakdolgozat_backend.api.pagesData import router as exchange_rates_router

from szakdolgozat_backend.snapshots.loader import load_snapshot

@asynccontextmanager
async def lifespan(app: FastAPI):
    snapshot = load_snapshot()
    app.state.snapshot = snapshot

    yield


app = FastAPI(lifespan=lifespan)

app.include_router(health_router)
app.include_router(exchange_rates_router)