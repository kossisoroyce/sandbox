from fastapi import FastAPI, Request
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse
import logging
import time

from .core.config import get_settings
from .db.database import init_db
from .api import sandboxes_router, runs_router, agents_router, health_router
from shared.utils import SBaaSException

settings = get_settings()

logging.basicConfig(
    level=getattr(logging, settings.log_level),
    format="%(asctime)s - %(name)s - %(levelname)s - %(message)s"
)
logger = logging.getLogger(__name__)


def create_app() -> FastAPI:
    app = FastAPI(
        title=settings.app_name,
        version=settings.app_version,
        description="Agentic AI Sandbox-as-a-Service Control Plane API",
        docs_url="/docs",
        redoc_url="/redoc",
    )
    
    app.add_middleware(
        CORSMiddleware,
        allow_origins=["*"],
        allow_credentials=True,
        allow_methods=["*"],
        allow_headers=["*"],
    )
    
    @app.middleware("http")
    async def add_timing_header(request: Request, call_next):
        start_time = time.time()
        response = await call_next(request)
        process_time = time.time() - start_time
        response.headers["X-Process-Time"] = str(process_time)
        return response
    
    @app.exception_handler(SBaaSException)
    async def sbaas_exception_handler(request: Request, exc: SBaaSException):
        return JSONResponse(
            status_code=400,
            content=exc.to_dict(),
        )
    
    @app.on_event("startup")
    async def startup_event():
        logger.info("Starting Control Plane...")
        init_db()
        logger.info("Database initialized")
    
    @app.on_event("shutdown")
    async def shutdown_event():
        logger.info("Shutting down Control Plane...")
    
    app.include_router(health_router)
    app.include_router(sandboxes_router, prefix="/api/v1")
    app.include_router(runs_router, prefix="/api/v1")
    app.include_router(agents_router, prefix="/api/v1")
    
    return app


app = create_app()
