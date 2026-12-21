"""API routes package."""
from backend.app.api.routes_health import router as health_router
from backend.app.api.routes_upload import router as upload_router
from backend.app.api.routes_summarize import router as summarize_router
from backend.app.api.routes_history import router as history_router
from backend.app.api.routes_export import router as export_router

__all__ = [
    "health_router",
    "upload_router",
    "summarize_router",
    "history_router",
    "export_router",
]
