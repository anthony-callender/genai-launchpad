import uuid
from datetime import datetime
from enum import Enum

from sqlalchemy import Column, DateTime, String, Text, Float, Integer, Boolean, JSON
from sqlalchemy.dialects.postgresql import UUID, JSONB

from database.session import Base

"""
Flashcard Database Model Module

This module defines the SQLAlchemy models for flashcards and user progress tracking.
Uses FSRS (Free Spaced Repetition Scheduler) algorithm for optimal learning intervals.
"""


class FlashcardType(str, Enum):
    """Enumeration for flashcard types."""
    CODE = "code"
    THEORY = "theory"


class Flashcard(Base):
    """SQLAlchemy model for storing flashcards.
    
    Flashcards represent learning content that users need to master.
    They can be either CODE (tasks to complete) or THEORY (concepts to understand).
    """
    
    __tablename__ = "flashcards"
    
    id = Column(
        UUID(as_uuid=True),
        primary_key=True,
        default=uuid.uuid4,
        doc="Unique identifier for the flashcard",
    )
    type = Column(
        String(20),
        nullable=False,
        doc="Type of flashcard: 'code' or 'theory'",
    )
    content = Column(
        Text,
        nullable=False,
        doc="The content of the flashcard (question or task description)",
    )
    created_at = Column(
        DateTime,
        default=datetime.utcnow,
        doc="Timestamp when the flashcard was created",
    )


class UserProgress(Base):
    """SQLAlchemy model for tracking user progress on flashcards with FSRS algorithm.
    
    FSRS (Free Spaced Repetition Scheduler) provides optimal learning intervals based on:
    - Stability (S): How long a memory lasts
    - Difficulty (D): Inherent difficulty of the card
    - Retrievability (R): Probability of recall at time t
    
    The fsrs_card column stores the complete FSRS state as JSON.
    Additional columns provide quick access for queries without parsing JSON.
    """
    
    __tablename__ = "user_progress"
    
    id = Column(
        UUID(as_uuid=True),
        primary_key=True,
        default=uuid.uuid4,
        doc="Unique identifier for the progress record",
    )
    user_id = Column(
        String(100),
        nullable=False,
        index=True,
        doc="User identifier (for MVP, using simple string)",
    )
    flashcard_id = Column(
        UUID(as_uuid=True),
        nullable=False,
        index=True,
        doc="Reference to the flashcard",
    )
    
    # FSRS algorithm state (stored as JSON)
    fsrs_card = Column(
        JSONB,
        nullable=False,
        doc="FSRS Card state as JSON (stability, difficulty, due date, etc.)",
    )
    
    # Denormalized fields for efficient queries (derived from fsrs_card)
    next_review = Column(
        DateTime,
        nullable=True,
        index=True,
        doc="When this card should be reviewed next (cached from fsrs_card.due)",
    )
    stability = Column(
        Float,
        nullable=True,
        doc="FSRS stability value - how long the memory lasts (cached)",
    )
    difficulty = Column(
        Float,
        nullable=True,
        doc="FSRS difficulty value - inherent difficulty of the card (cached)",
    )
    
    # High-level tracking fields
    review_count = Column(
        Integer,
        default=0,
        nullable=False,
        doc="Number of times this card has been reviewed",
    )
    consecutive_good = Column(
        Integer,
        default=0,
        nullable=False,
        doc="Number of consecutive 'Good' or 'Easy' ratings",
    )
    mastery_status = Column(
        Boolean,
        default=False,
        nullable=False,
        doc="Whether the card is mastered (3+ consecutive Good/Easy)",
    )
    last_reviewed = Column(
        DateTime,
        nullable=True,
        doc="Timestamp of last review",
    )
    
    created_at = Column(
        DateTime,
        default=datetime.utcnow,
        doc="Timestamp when progress tracking started",
    )
    updated_at = Column(
        DateTime,
        default=datetime.utcnow,
        onupdate=datetime.utcnow,
        doc="Timestamp when progress was last updated",
    )


