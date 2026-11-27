"""FastAPI application entry point."""
import logging
from contextlib import asynccontextmanager
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from app.core.config import settings
from app.database.database import engine
from app.database.models import Base
from app.api.projects import router as projects_router, stats_router
from app.api.documents import router as documents_router
from app.api.updates import router as updates_router
from app.api.digests import router as digests_router

logging.basicConfig(level=logging.INFO, format="%(asctime)s [%(levelname)s] %(name)s: %(message)s")
logger = logging.getLogger(__name__)


@asynccontextmanager
async def lifespan(app: FastAPI):
    # Create all database tables on startup
    Base.metadata.create_all(bind=engine)
    logger.info("Database tables initialized.")
    yield
    logger.info("Application shutting down.")


app = FastAPI(
    title="InfraPulse AI API",
    description="Automated Infrastructure Intelligence & Weekly Executive Digest Platform",
    version="1.0.0",
    lifespan=lifespan,
)

# CORS
app.add_middleware(
    CORSMiddleware,
    allow_origins=[settings.frontend_url, "http://localhost:5173", "http://localhost:3000"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Register routers
app.include_router(projects_router)
app.include_router(stats_router)
app.include_router(documents_router)
app.include_router(updates_router)
app.include_router(digests_router)


@app.get("/")
def root():
    return {"message": "InfraPulse AI API", "version": "1.0.0", "status": "running"}


@app.get("/health")
def health():
    return {"status": "healthy"}
