import logging
from contextlib import asynccontextmanager
from datetime import datetime, timezone

from fastapi import FastAPI, Request
from fastapi.exceptions import RequestValidationError
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse

from config import settings
from models.schemas import HealthResponse
from routes import demo, insights, reviews
from services.errors import ServiceError
from services.hindsight_service import hindsight_service

logging.basicConfig(
    level=getattr(logging, settings.log_level.upper(), logging.INFO),
    format="%(asctime)s %(levelname)s %(name)s %(message)s",
)
logger = logging.getLogger(__name__)


@asynccontextmanager
async def lifespan(_: FastAPI):
    logger.info("Starting %s", settings.app_name)
    yield
    hindsight_service.close()


app = FastAPI(
    title=settings.app_name,
    version="1.0.0",
    description=(
        "AI code review with persistent team memory powered by Hindsight Cloud and Groq."
    ),
    docs_url="/docs",
    redoc_url="/redoc",
    lifespan=lifespan,
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.cors_origin_list,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

app.include_router(reviews.router)
app.include_router(insights.router)
app.include_router(demo.router)


@app.exception_handler(ServiceError)
async def service_error_handler(_: Request, exc: ServiceError) -> JSONResponse:
    return JSONResponse(
        status_code=exc.status_code,
        content={"detail": exc.message, "code": exc.code},
    )


@app.exception_handler(RequestValidationError)
async def validation_error_handler(_: Request, exc: RequestValidationError) -> JSONResponse:
    errors = [
        {
            "location": list(error.get("loc", [])),
            "message": error.get("msg", "Invalid value"),
            "type": error.get("type", "validation_error"),
        }
        for error in exc.errors()
    ]
    return JSONResponse(
        status_code=422,
        content={
            "detail": "Request validation failed.",
            "code": "validation_error",
            "errors": errors,
        },
    )


@app.get("/health", response_model=HealthResponse, tags=["system"])
def health() -> HealthResponse:
    degraded = not settings.groq_api_key or not settings.hindsight_api_key
    return HealthResponse(
        status="degraded" if degraded else "ok",
        service=settings.app_name,
        version="1.0.0",
        groq_configured=bool(settings.groq_api_key),
        hindsight_configured=bool(settings.hindsight_api_key),
        hindsight_bank_id=settings.hindsight_bank_id,
        memory_mode=hindsight_service.mode,
        timestamp=datetime.now(timezone.utc),
    )


@app.get("/", tags=["system"])
def root() -> dict[str, str]:
    return {
        "name": settings.app_name,
        "tagline": "Code Review That Remembers.",
        "docs": "/docs",
        "health": "/health",
    }
