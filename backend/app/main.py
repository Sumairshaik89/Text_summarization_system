"""Main FastAPI application entrypoint."""

from contextlib import asynccontextmanager
from fastapi import FastAPI, Request, status
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse

from backend.app.core.config import settings
from backend.app.core.logging import logger
from backend.app.models.database import init_db
from backend.app.api.routes_health import router as health_router
from backend.app.api.routes_upload import router as upload_router
from backend.app.api.routes_summarize import router as summarize_router
from backend.app.api.routes_history import router as history_router
from backend.app.api.routes_export import router as export_router


@asynccontextmanager
async def lifespan(app: FastAPI):
    """Application lifespan context for startup and shutdown procedures."""
    logger.info("Starting Multi-Input NLP Text Summarization System Backend...")
    # Initialize SQLite Database tables
    init_db()
    logger.info("Database tables initialized successfully.")
    yield
    logger.info("Shutting down Multi-Input NLP Text Summarization Backend.")


app = FastAPI(
    title=settings.APP_NAME,
    description="Production-Grade Multi-Input NLP Text Summarization System for Academic Research.",
    version="1.0.0",
    lifespan=lifespan,
    docs_url="/docs",
    redoc_url="/redoc",
)

# CORS Middleware Configuration
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],  # Allows all origins for easy local student testing
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Global Exception Handler
@app.exception_handler(Exception)
async def global_exception_handler(request: Request, exc: Exception):
    logger.error(f"Unhandled Exception on {request.method} {request.url.path}: {str(exc)}", exc_info=True)
    return JSONResponse(
        status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
        content={
            "success": False,
            "error": "Internal Server Error",
            "message": str(exc),
            "path": request.url.path,
        },
    )


# Mount API Routers
app.include_router(health_router, prefix="/api")
app.include_router(upload_router, prefix="/api")
app.include_router(summarize_router, prefix="/api")
app.include_router(history_router, prefix="/api")
app.include_router(export_router, prefix="/api")


@app.get("/")
def root():
    """Root entry point providing project metadata and API documentation link."""
    return {
        "app": settings.APP_NAME,
        "version": "1.0.0",
        "status": "online",
        "docs_url": "/docs",
        "endpoints": {
            "health": "/api/health",
            "models": "/api/models",
            "upload_file": "/api/upload/file",
            "upload_url": "/api/upload/url",
            "summarize": "/api/summarize/text",
            "history": "/api/history",
            "export_pdf": "/api/export/pdf",
            "export_txt": "/api/export/txt",
        },
    }
