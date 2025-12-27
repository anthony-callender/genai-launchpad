"""
Spaced Repetition Service using FSRS Algorithm

This service implements the FSRS (Free Spaced Repetition Scheduler) algorithm
for optimal learning intervals based on scientific research.

FSRS models:
- Stability (S): How long a memory lasts before forgetting
- Difficulty (D): Inherent difficulty of each card
- Retrievability (R): Probability of successful recall at time t

Key features:
- Workload balancing (prevents review explosions)
- Personalized learning curves per card
- Configurable retention target (desired_retention)
- Fuzzing to spread reviews naturally
"""

import random
from datetime import datetime, timezone
from typing import Optional, Dict, Any
from sqlalchemy.orm import Session

from fsrs import Scheduler, Card as FSRSCard, Rating, ReviewLog
from database.flashcard import Flashcard, UserProgress
from database.repository import GenericRepository


class SpacedRepetitionService:
    """Service for managing flashcard reviews with FSRS algorithm."""
    
    # Mastery threshold: consecutive Good/Easy ratings needed
    MASTERY_THRESHOLD = 3
    
    # FSRS Configuration
    # desired_retention: Target recall probability (0.8-0.95)
    # Higher = more reviews but better retention
    # Lower = fewer reviews but more forgetting
    DESIRED_RETENTION = 0.90  # 90% recall probability at review time
    
    # For 21-day completion goal, we can optionally use shorter intervals
    # by adjusting the maximum interval
    # Default FSRS can go to years - we'll cap it for curriculum learning
    MAX_INTERVAL_DAYS = 30  # Cap at 30 days for focused learning
    
    def __init__(self, session: Session):
        """Initialize the service with database session and FSRS scheduler.
        
        Args:
            session: SQLAlchemy database session
        """
        self.session = session
        self.progress_repo = GenericRepository(session, UserProgress)
        self.flashcard_repo = GenericRepository(session, Flashcard)
        
        # Initialize FSRS scheduler with custom parameters
        self.scheduler = Scheduler(
            desired_retention=self.DESIRED_RETENTION,
            maximum_interval=self.MAX_INTERVAL_DAYS,
            enable_fuzzing=True,  # Spread reviews to avoid spikes
        )
    
    def get_next_card(self, user_id: str) -> Optional[Flashcard]:
        """Get the next card due for review using FSRS scheduling.
        
        Priority order:
        1. Due cards (past their next_review time)
        2. New cards (never seen before)
        3. None (if nothing is due and all cards are scheduled)
        
        Args:
            user_id: User identifier
            
        Returns:
            Flashcard to review, or None if nothing is due
        """
        now = datetime.now(timezone.utc)
        all_flashcards = self.flashcard_repo.get_all()
        
        if not all_flashcards:
            return None
        
        # Get all progress records for this user
        user_progress = self.session.query(UserProgress).filter(
            UserProgress.user_id == user_id
        ).all()
        
        progress_map = {str(p.flashcard_id): p for p in user_progress}
        
        # Categorize cards
        due_cards = []
        new_cards = []
        mastered_cards = []
        
        for card in all_flashcards:
            card_id_str = str(card.id)
            progress = progress_map.get(card_id_str)
            
            if not progress:
                # New card - never seen before
                new_cards.append(card)
            elif progress.mastery_status:
                # Already mastered - skip
                mastered_cards.append(card)
            elif progress.next_review and progress.next_review <= now:
                # Due for review
                due_cards.append(card)
            # else: scheduled for future, not due yet
        
        # Priority: due cards first, then new cards
        if due_cards:
            return random.choice(due_cards)
        elif new_cards:
            return random.choice(new_cards)
        
        # Nothing due - either all mastered or waiting for scheduled time
        return None
    
    def submit_answer(
        self,
        user_id: str,
        flashcard_id: str,
        rating: int
    ) -> Dict[str, Any]:
        """Submit a review for a flashcard and update FSRS state.
        
        Args:
            user_id: User identifier
            flashcard_id: ID of the flashcard being reviewed
            rating: Rating from 1-4 (1=Again, 2=Hard, 3=Good, 4=Easy)
            
        Returns:
            Dictionary with updated progress information
        """
        # Get or create progress record
        progress = self.session.query(UserProgress).filter(
            UserProgress.user_id == user_id,
            UserProgress.flashcard_id == flashcard_id
        ).first()
        
        if not progress:
            # New card - create progress with initial FSRS state
            fsrs_card = FSRSCard()
            progress = UserProgress(
                user_id=user_id,
                flashcard_id=flashcard_id,
                fsrs_card=fsrs_card.to_dict(),
                review_count=0,
                consecutive_good=0,
                mastery_status=False,
            )
            self.session.add(progress)
        
        # Load FSRS card state from JSON
        fsrs_card = FSRSCard.from_dict(progress.fsrs_card)
        
        # Convert integer rating to FSRS Rating enum
        fsrs_rating = Rating(rating)
        
        # Review the card with FSRS - returns updated card and review log
        now = datetime.now(timezone.utc)
        fsrs_card, review_log = self.scheduler.review_card(
            card=fsrs_card,
            rating=fsrs_rating,
            review_datetime=now
        )
        
        # Update consecutive good count and mastery status
        if rating >= 3:  # Good or Easy
            progress.consecutive_good += 1
        else:  # Again or Hard
            progress.consecutive_good = 0
        
        # Check for mastery (3+ consecutive Good/Easy)
        if progress.consecutive_good >= self.MASTERY_THRESHOLD:
            progress.mastery_status = True
        
        # Update progress record with new FSRS state
        progress.fsrs_card = fsrs_card.to_dict()
        progress.next_review = fsrs_card.due
        progress.stability = fsrs_card.stability
        progress.difficulty = fsrs_card.difficulty
        progress.review_count += 1
        progress.last_reviewed = now
        
        self.session.commit()
        
        return {
            "success": True,
            "next_review": fsrs_card.due.isoformat(),
            "stability": fsrs_card.stability,
            "difficulty": fsrs_card.difficulty,
            "review_count": progress.review_count,
            "consecutive_good": progress.consecutive_good,
            "mastered": progress.mastery_status,
            "interval_days": (fsrs_card.due - now).total_seconds() / 86400,
        }
    
    def get_progress_summary(self, user_id: str) -> Dict[str, Any]:
        """Get overall progress summary for a user.
        
        Args:
            user_id: User identifier
            
        Returns:
            Dictionary with progress statistics
        """
        all_flashcards = self.flashcard_repo.get_all()
        total_cards = len(all_flashcards)
        
        if total_cards == 0:
            return {
                "total_cards": 0,
                "mastered_cards": 0,
                "in_progress_cards": 0,
                "new_cards": 0,
                "completion_percentage": 0.0,
            }
        
        user_progress = self.session.query(UserProgress).filter(
            UserProgress.user_id == user_id
        ).all()
        
        # Count card states
        mastered_count = sum(1 for p in user_progress if p.mastery_status)
        in_progress_count = len(user_progress) - mastered_count
        new_count = total_cards - len(user_progress)
        
        # Calculate completion percentage
        # Formula: (mastered + in_progress * 0.3) / total * 100
        # Gives partial credit for cards in progress
        completion = ((mastered_count + in_progress_count * 0.3) / total_cards) * 100
        
        return {
            "total_cards": total_cards,
            "mastered_cards": mastered_count,
            "in_progress_cards": in_progress_count,
            "new_cards": new_count,
            "completion_percentage": round(completion, 1),
        }
    
    def reset_progress(self, user_id: str) -> Dict[str, Any]:
        """Reset all progress for a user.
        
        Deletes all progress records, allowing the user to start fresh.
        
        Args:
            user_id: User identifier
            
        Returns:
            Dictionary with reset status
        """
        deleted_count = self.session.query(UserProgress).filter(
            UserProgress.user_id == user_id
        ).delete()
        
        self.session.commit()
        
        return {
            "success": True,
            "message": f"Reset complete. Deleted {deleted_count} progress records.",
            "deleted_records": deleted_count,
        }
    
    def get_card_scheduling_info(self, user_id: str, flashcard_id: str) -> Optional[Dict[str, Any]]:
        """Get detailed FSRS scheduling information for a specific card.
        
        Useful for debugging and understanding the algorithm.
        
        Args:
            user_id: User identifier
            flashcard_id: ID of the flashcard
            
        Returns:
            Dictionary with FSRS state information, or None if card not started
        """
        progress = self.session.query(UserProgress).filter(
            UserProgress.user_id == user_id,
            UserProgress.flashcard_id == flashcard_id
        ).first()
        
        if not progress:
            return None
        
        fsrs_card = FSRSCard.from_dict(progress.fsrs_card)
        now = datetime.now(timezone.utc)
        
        # Calculate days since last review
        days_since_review = (now - fsrs_card.last_review).total_seconds() / 86400 if fsrs_card.last_review else 0
        
        # State enum to string (State.New=1, State.Learning=2, State.Review=3, State.Relearning=4)
        state_names = {1: "New", 2: "Learning", 3: "Review", 4: "Relearning"}
        
        return {
            "card_id": flashcard_id,
            "state": state_names.get(fsrs_card.state, "Unknown"),
            "step": fsrs_card.step,
            "stability": fsrs_card.stability,
            "difficulty": fsrs_card.difficulty,
            "last_review": fsrs_card.last_review.isoformat() if fsrs_card.last_review else None,
            "due": fsrs_card.due.isoformat(),
            "is_due": fsrs_card.due <= now,
            "days_until_due": (fsrs_card.due - now).total_seconds() / 86400,
            "days_since_review": days_since_review,
            "review_count": progress.review_count,
            "consecutive_good": progress.consecutive_good,
            "mastered": progress.mastery_status,
        }
