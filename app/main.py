from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from fastapi.staticfiles import StaticFiles
from fastapi.responses import FileResponse
from contextlib import asynccontextmanager
import logging
import os

from app.api.routes import analysis, watchlist, history
from app.core.config import settings
from app.db.database import init_db

logging.basicConfig(level=settings.LOG_LEVEL)
logger = logging.getLogger(__name__)

@asynccontextmanager
async def lifespan(app: FastAPI):
    logger.info("Starting SentinelAI...")
    await init_db()
    yield
    logger.info("Shutting down SentinelAI...")

app = FastAPI(
    title="SentinelAI",
    description="Real-Time Due-Diligence Intelligence Agent",
    version=settings.API_VERSION,
    lifespan=lifespan
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Mount static files
if os.path.exists("frontend"):
    app.mount("/static", StaticFiles(directory="frontend"), name="static")

app.include_router(analysis.router, prefix=f"/api/{settings.API_VERSION}", tags=["Analysis"])
app.include_router(watchlist.router, prefix=f"/api/{settings.API_VERSION}", tags=["Watchlist"])
app.include_router(history.router, prefix=f"/api/{settings.API_VERSION}", tags=["History"])

@app.get("/")
async def root():
    """Serve the frontend"""
    if os.path.exists("frontend/index.html"):
        return FileResponse("frontend/index.html")
    return {"message": "SentinelAI API is running. Visit /docs for API documentation."}

@app.get("/health")
async def health_check():
    return {"status": "healthy", "service": "SentinelAI"}
