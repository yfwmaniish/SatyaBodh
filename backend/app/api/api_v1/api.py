"""
API Version 1 Router

This module combines all API endpoint routers for version 1 of the SatyaBodh API.
"""

from fastapi import APIRouter

from app.api.api_v1.endpoints import (
    auth,
    users,
    content_analysis,
    community,
    learning,
    voice,
    admin
)

# Create main API router
api_router = APIRouter()

# Include endpoint routers
api_router.include_router(
    auth.router, 
    prefix="/auth", 
    tags=["authentication"]
)

api_router.include_router(
    users.router, 
    prefix="/users", 
    tags=["users"]
)

api_router.include_router(
    content_analysis.router, 
    prefix="/analysis", 
    tags=["content-analysis"]
)

api_router.include_router(
    community.router, 
    prefix="/community", 
    tags=["community-moderation"]
)

api_router.include_router(
    learning.router, 
    prefix="/learning", 
    tags=["learning-mode"]
)

api_router.include_router(
    voice.router, 
    prefix="/voice", 
    tags=["voice-interface"]
)

api_router.include_router(
    admin.router, 
    prefix="/admin", 
    tags=["admin"]
)
