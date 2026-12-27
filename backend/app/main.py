"""FastAPI application entrypoint for AI-Powered Resume Matcher."""

from contextlib import asynccontextmanager
import logging

from fastapi import FastAPI, Request
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse

from app.config.database import init_db
from app.config.settings import settings
from app.routes import (
    auth_routes,
    experience_routes,
    job_routes,
    matching_routes,
    resume_routes,
    skill_routes,
    user_routes,
)

logging.basicConfig(level=logging.INFO if settings.DEBUG else logging.WARNING, format="%(asctime)s | %(levelname)s | %(name)s | %(message)s")
logger = logging.getLogger(__name__)


@asynccontextmanager
async def lifespan(_app: FastAPI):
    init_db()
    logger.info("%s v%s ready (threshold=%.1f%%)", settings.APP_NAME, settings.APP_VERSION, settings.MATCH_ACCEPTANCE_THRESHOLD)
    yield


app = FastAPI(title=settings.APP_NAME, version=settings.APP_VERSION, lifespan=lifespan)
app.add_middleware(CORSMiddleware, allow_origins=settings.CORS_ORIGINS, allow_credentials=True, allow_methods=["*"], allow_headers=["*"])


@app.exception_handler(Exception)
async def unhandled_exception_handler(_request: Request, exc: Exception) -> JSONResponse:
    logger.exception("Unhandled error: %s", exc)
    return JSONResponse(status_code=500, content={"detail": "Internal server error."})


@app.get("/", tags=["Health"])
def root() -> dict:
    return {"name": settings.APP_NAME, "version": settings.APP_VERSION, "status": "running", "docs": "/docs"}


@app.get("/api/health", tags=["Health"])
def health_check() -> dict:
    return {"status": "healthy", "environment": settings.ENVIRONMENT, "acceptance_threshold": settings.MATCH_ACCEPTANCE_THRESHOLD}


for r in (auth_routes, user_routes, resume_routes, skill_routes, experience_routes, job_routes, matching_routes):
    app.include_router(r.router)
