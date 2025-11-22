__all__ = ["api_router"]

from fastapi import APIRouter

from fastapi_app.api import analyze, metrics

api_router = APIRouter()
api_router.include_router(analyze.router)
api_router.include_router(metrics.router)
