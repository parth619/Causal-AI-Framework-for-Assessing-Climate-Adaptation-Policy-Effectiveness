"""
CAFE-MH API v1 Router Aggregator
"""

from fastapi import APIRouter
from backend.app.api.v1.endpoints import (
    auth, districts, datasets, policies, causal, counterfactual, recommendations, reports
)

api_router = APIRouter()

api_router.include_router(auth.router)
api_router.include_router(districts.router)
api_router.include_router(datasets.router)
api_router.include_router(policies.router)
api_router.include_router(causal.router)
api_router.include_router(counterfactual.router)
api_router.include_router(recommendations.router)
api_router.include_router(reports.router)
