from http import HTTPStatus
from typing import Optional

from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session

from database.session import db_session
from schemas.flashcard_schema import (
    FlashcardResponse,
    AnswerRequest,
    AnswerResponse,
    ProgressSummaryResponse,
    StatusResponse,
    ResetResponse,
)
from services.spaced_repetition import SpacedRepetitionService

"""
Flashcard API Endpoint Module

This module defines the API endpoints for the flashcard learning system.
Endpoints handle card retrieval, answer submission, and progress tracking.
"""

router = APIRouter()

# For MVP, using a simple user_id. In production, this would come from authentication
DEFAULT_USER_ID = "demo_user"


@router.get("/next", response_model=FlashcardResponse)
def get_next_card(
    user_id: str = DEFAULT_USER_ID,
    session: Session = Depends(db_session),
) -> FlashcardResponse:
    """Get the next card for the user to review using FSRS scheduling.
    
    The FSRS algorithm prioritizes:
    1. Cards due for review (past their scheduled time)
    2. New cards (never seen before)
    3. Returns None if all cards mastered or waiting for scheduled time
    
    Args:
        user_id: User identifier (defaults to 'demo_user' for MVP)
        session: Database session
        
    Returns:
        Next flashcard to review
        
    Raises:
        HTTPException: If no cards available or all cards mastered
    """
    service = SpacedRepetitionService(session)
    card = service.get_next_card(user_id)
    
    if not card:
        # Check if all cards are mastered
        summary = service.get_progress_summary(user_id)
        is_complete = summary["mastered_cards"] == summary["total_cards"] and summary["total_cards"] > 0
        
        if is_complete:
            raise HTTPException(
                status_code=HTTPStatus.OK,
                detail="All cards mastered! Training complete! 🎉"
            )
        raise HTTPException(
            status_code=HTTPStatus.NOT_FOUND,
            detail="No cards due for review. Check back later or wait for scheduled time."
        )
    
    return FlashcardResponse(
        id=card.id,
        type=card.type,
        content=card.content,
    )


@router.post("/{card_id}/answer", response_model=AnswerResponse)
def submit_answer(
    card_id: str,
    answer: AnswerRequest,
    user_id: str = DEFAULT_USER_ID,
    session: Session = Depends(db_session),
) -> AnswerResponse:
    """Submit an answer for a flashcard using FSRS ratings.
    
    Updates the FSRS algorithm state based on the rating:
    - 1 (Again): Forgot/failed - immediate review needed
    - 2 (Hard): Difficult but recalled - needs more practice
    - 3 (Good): Recalled successfully - standard progression
    - 4 (Easy): Very easy - fast progression
    
    Args:
        card_id: UUID of the flashcard
        answer: Answer data with FSRS rating (1-4)
        user_id: User identifier (defaults to 'demo_user' for MVP)
        session: Database session
        
    Returns:
        Answer response with updated FSRS state and progress information
        
    Raises:
        HTTPException: If card not found or invalid rating
    """
    try:
        service = SpacedRepetitionService(session)
        result = service.submit_answer(
            user_id=user_id,
            flashcard_id=card_id,
            rating=answer.rating,
        )
        
        return AnswerResponse(**result)
    except Exception as e:
        raise HTTPException(
            status_code=HTTPStatus.BAD_REQUEST,
            detail=f"Error processing answer: {str(e)}"
        )


@router.get("/progress", response_model=ProgressSummaryResponse)
def get_progress(
    user_id: str = DEFAULT_USER_ID,
    session: Session = Depends(db_session),
) -> ProgressSummaryResponse:
    """Get overall progress summary for the user.
    
    Args:
        user_id: User identifier (defaults to 'demo_user' for MVP)
        session: Database session
        
    Returns:
        Progress summary with statistics
    """
    service = SpacedRepetitionService(session)
    summary = service.get_progress_summary(user_id)
    
    return ProgressSummaryResponse(**summary)


@router.get("/status", response_model=StatusResponse)
def get_status(
    user_id: str = DEFAULT_USER_ID,
    session: Session = Depends(db_session),
) -> StatusResponse:
    """Get training completion status.
    
    Args:
        user_id: User identifier (defaults to 'demo_user' for MVP)
        session: Database session
        
    Returns:
        Status response indicating if training is complete
    """
    service = SpacedRepetitionService(session)
    summary = service.get_progress_summary(user_id)
    
    is_complete = summary["mastered_cards"] == summary["total_cards"] and summary["total_cards"] > 0
    
    if is_complete:
        message = "🎉 Training Complete! All cards mastered!"
    else:
        message = f"Keep going! {summary['mastered_cards']}/{summary['total_cards']} cards mastered."
    
    return StatusResponse(
        is_complete=is_complete,
        message=message,
        completion_percentage=summary["completion_percentage"],
        total_cards=summary["total_cards"],
        mastered_cards=summary["mastered_cards"],
    )


@router.post("/reset", response_model=ResetResponse)
def reset_progress(
    user_id: str = DEFAULT_USER_ID,
    session: Session = Depends(db_session),
) -> ResetResponse:
    """Reset all progress for the user.
    
    Deletes all progress records, allowing the user to start fresh.
    
    Args:
        user_id: User identifier (defaults to 'demo_user' for MVP)
        session: Database session
        
    Returns:
        Reset response with success status
    """
    service = SpacedRepetitionService(session)
    result = service.reset_progress(user_id)
    
    return ResetResponse(**result)

