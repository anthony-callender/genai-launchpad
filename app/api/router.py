from fastapi import APIRouter

from api import endpoint
from api import flashcard_endpoint

"""
API Router Module

This module sets up the API router and includes all defined endpoints.
It uses FastAPI's APIRouter to group related endpoints and provide a prefix.
"""

router = APIRouter()

router.include_router(endpoint.router, prefix="/events", tags=["events"])
router.include_router(flashcard_endpoint.router, prefix="/cards", tags=["flashcards"])
