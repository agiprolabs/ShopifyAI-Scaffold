"""
Shopify App Scaffold Backend Application

FastAPI application with Shopify OAuth and CRUD operations.
"""

import time
from contextlib import asynccontextmanager
from typing import Any, Dict

import sentry_sdk
import structlog
from fastapi import FastAPI, Request
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import ORJSONResponse
from sentry_sdk.integrations.fastapi import FastApiIntegration
from sentry_sdk.integrations.redis import RedisIntegration
from sentry_sdk.integrations.sqlalchemy import SqlalchemyIntegration

from app.api import health, shopify, crud, ai_generator
from app.core.config import settings
from app.db.session import close_db, init_db

# Configure structured logging
structlog.configure(
    processors=[
        structlog.stdlib.filter_by_level,
        structlog.stdlib.add_logger_name,
        structlog.stdlib.add_log_level,
        structlog.stdlib.PositionalArgumentsFormatter(),
        structlog.processors.TimeStamper(fmt="iso"),
        structlog.processors.StackInfoRenderer(),
        structlog.processors.format_exc_info,
        structlog.processors.UnicodeDecoder(),
        structlog.processors.JSONRenderer(),
    ],
    wrapper_class=structlog.stdlib.BoundLogger,
    context_class=dict,
    logger_factory=structlog.stdlib.LoggerFactory(),
    cache_logger_on_first_use=True,
)

logger = structlog.get_logger()


# ===========================================
# Initialize Sentry
# ===========================================

if settings.sentry_dsn:
    sentry_sdk.init(
        dsn=settings.sentry_dsn,
        environment=settings.sentry_environment,
        traces_sample_rate=settings.sentry_traces_sample_rate,
        profiles_sample_rate=settings.sentry_profiles_sample_rate,
        integrations=[
            FastApiIntegration(
                transaction_style="endpoint",
            ),
            SqlalchemyIntegration(),
            RedisIntegration(),
        ],
        debug=settings.debug,
        send_default_pii=False,
    )
    logger.info(
        "Sentry initialized",
        environment=settings.sentry_environment,
        traces_sample_rate=settings.sentry_traces_sample_rate,
    )


@asynccontextmanager
async def lifespan(app: FastAPI):
    """
    Application lifespan handler.

    Initializes and cleans up resources on startup/shutdown.
    """
    logger.info(
        "Starting Shopify App Scaffold",
        environment=settings.environment,
    )

    db_connected = False
    try:
        await init_db()
        logger.info("Database connection established")
        db_connected = True
    except Exception as e:
        logger.error(
            "Failed to connect to database - service will start with degraded functionality",
            error=str(e),
            error_type=type(e).__name__,
        )
        if not settings.is_production:
            raise

    app.state.db_connected = db_connected

    yield

    logger.info("Shutting down Shopify App Scaffold")
    if db_connected:
        await close_db()


# Create FastAPI application
app = FastAPI(
    title="Shopify App Scaffold API",
    description="Template for building Shopify apps with CRUD operations",
    version="1.0.0",
    docs_url="/docs" if settings.debug else None,
    redoc_url="/redoc" if settings.debug else None,
    default_response_class=ORJSONResponse,
    lifespan=lifespan,
)

# CORS middleware
app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.cors_origins_list,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


@app.middleware("http")
async def log_requests(request: Request, call_next):
    """
    Middleware to log all requests with timing.
    """
    start_time = time.time()

    request_id = request.headers.get("X-Request-ID", str(time.time()))

    with structlog.contextvars.bound_contextvars(
        request_id=request_id,
        path=request.url.path,
        method=request.method,
    ):
        response = await call_next(request)

        duration_ms = (time.time() - start_time) * 1000

        logger.info(
            "Request completed",
            status_code=response.status_code,
            duration_ms=round(duration_ms, 2),
        )

        response.headers["X-Request-ID"] = request_id

        return response


# ===========================================
# Include API Routers
# ===========================================

app.include_router(health.router, tags=["Health"])
app.include_router(shopify.router, prefix="/api/shopify", tags=["Shopify"])
app.include_router(crud.router, prefix="/api", tags=["CRUD"])
app.include_router(ai_generator.router, prefix="/api/ai", tags=["AI Generator"])


@app.get("/")
async def root() -> Dict[str, Any]:
    """
    Root endpoint - basic API info.
    """
    return {
        "name": "Shopify App Scaffold API",
        "version": "1.0.0",
        "environment": settings.environment,
        "docs": "/docs" if settings.debug else None,
    }
