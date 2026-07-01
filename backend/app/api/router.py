from fastapi import APIRouter
from app.api.endpoints import upload, predict, plots, history

api_router = APIRouter()

api_router.include_router(upload.router, prefix="/upload", tags=["upload"])
api_router.include_router(predict.router, prefix="/predict", tags=["predict"])
api_router.include_router(plots.router, prefix="/plots", tags=["plots"])
api_router.include_router(history.router, prefix="/history", tags=["history"])
