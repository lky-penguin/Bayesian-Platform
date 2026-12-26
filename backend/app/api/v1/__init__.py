from fastapi import APIRouter
from app.api.v1.endpoints import dataset_routes

api_router = APIRouter(prefix="/api/v1")
api_router.include_router(dataset_routes.router)
