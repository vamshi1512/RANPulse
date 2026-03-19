from __future__ import annotations

from fastapi import APIRouter

from app.api.routes import admin, auth, dashboard, incidents, nodes, policies, scenarios, system


api_router = APIRouter()
api_router.include_router(system.router, tags=["system"])
api_router.include_router(auth.router, prefix="/auth", tags=["auth"])
api_router.include_router(dashboard.router, prefix="/dashboard", tags=["dashboard"])
api_router.include_router(nodes.router, prefix="/nodes", tags=["nodes"])
api_router.include_router(incidents.router, prefix="/incidents", tags=["incidents"])
api_router.include_router(policies.router, prefix="/policies", tags=["policies"])
api_router.include_router(scenarios.router, prefix="/scenarios", tags=["scenarios"])
api_router.include_router(admin.router, prefix="/admin", tags=["admin"])
