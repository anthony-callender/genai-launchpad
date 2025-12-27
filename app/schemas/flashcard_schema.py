from datetime import datetime
from typing import Optional
from uuid import UUID
from enum import IntEnum

from pydantic import BaseModel, Field, field_validator

"""
Flashcard Schema Module

This module defines Pydantic schemas for flashcard-related API requests and responses.
Uses FSRS rating system: Again (1), Hard (2), Good (3), Easy (4).
"""


class FSRSRating(IntEnum):
    """FSRS rating system for card reviews."""
    AGAIN = 1  # Forgot/Failed - card needs to be reviewed again soon
    HARD = 2   # Difficult but recalled - longer interval than Again
    GOOD = 3   # Recalled successfully - standard interval increase
    EASY = 4   # Very easy - maximum interval increase


class FlashcardResponse(BaseModel):
    """Response schema for a flashcard."""
    
    id: UUID
    type: str = Field(..., description="Type of flashcard: 'code' or 'theory'")
    content: str = Field(..., description="The content of the flashcard")
    
    class Config:
        from_attributes = True


class AnswerRequest(BaseModel):
    """Request schema for submitting an answer using FSRS ratings.
    
    Rating values:
    - 1 (Again): Forgot/failed - needs immediate review
    - 2 (Hard): Difficult but recalled - needs more practice
    - 3 (Good): Recalled successfully - standard progression
    - 4 (Easy): Very easy - fast progression
    """
    
    rating: int = Field(
        ...,
        ge=1,
        le=4,
        description="FSRS rating: 1=Again, 2=Hard, 3=Good, 4=Easy"
    )
    
    @field_validator('rating')
    @classmethod
    def validate_rating(cls, v):
        if v not in [1, 2, 3, 4]:
            raise ValueError('Rating must be 1 (Again), 2 (Hard), 3 (Good), or 4 (Easy)')
        return v


class AnswerResponse(BaseModel):
    """Response schema after submitting an answer with FSRS."""
    
    success: bool
    next_review: str = Field(..., description="ISO timestamp of next review")
    stability: float = Field(..., description="FSRS stability (memory strength)")
    difficulty: float = Field(..., description="FSRS difficulty (inherent card difficulty)")
    interval_days: float = Field(..., description="Days until next review")
    review_count: int = Field(..., description="Total number of reviews for this card")
    consecutive_good: int = Field(..., description="Consecutive Good/Easy ratings")
    mastered: bool = Field(..., description="Whether the card is mastered")


class ProgressSummaryResponse(BaseModel):
    """Response schema for progress summary."""
    
    total_cards: int
    mastered_cards: int
    in_progress_cards: int
    new_cards: int
    completion_percentage: float
    is_complete: bool


class StatusResponse(BaseModel):
    """Response schema for training status."""
    
    is_complete: bool
    message: str
    completion_percentage: float
    total_cards: int
    mastered_cards: int


class ResetResponse(BaseModel):
    """Response schema for progress reset."""
    
    success: bool
    message: str
    deleted_records: int

