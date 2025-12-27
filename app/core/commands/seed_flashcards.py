"""
Seed Flashcards Command

This script seeds the database with 10 placeholder flashcards for MVP testing.
Run this after database migrations are complete.
"""

import sys
from pathlib import Path

# Add parent directory to path for imports
sys.path.insert(0, str(Path(__file__).parent.parent.parent))

from database.flashcard import Flashcard
from database.session import SessionLocal


def seed_flashcards():
    """Seed the database with placeholder flashcards."""
    session = SessionLocal()
    
    try:
        # Check if cards already exist
        existing_count = session.query(Flashcard).count()
        if existing_count > 0:
            print(f"Flashcards already exist ({existing_count} cards). Skipping seed.")
            return
        
        # Create 10 placeholder cards (5 code, 5 theory)
        placeholder_cards = [
            # Code cards
            Flashcard(
                type="code",
                content="Create a Python virtual environment using venv"
            ),
            Flashcard(
                type="code",
                content="Write a function that takes two numbers and returns their sum"
            ),
            Flashcard(
                type="code",
                content="Create a class with an __init__ method that initializes a name attribute"
            ),
            Flashcard(
                type="code",
                content="Write a for loop that iterates over a list and prints each item"
            ),
            Flashcard(
                type="code",
                content="Create a dictionary with three key-value pairs"
            ),
            # Theory cards
            Flashcard(
                type="theory",
                content="What is the difference between a list and a tuple in Python?"
            ),
            Flashcard(
                type="theory",
                content="Explain what a decorator is in Python"
            ),
            Flashcard(
                type="theory",
                content="What is the purpose of the __init__ method in a class?"
            ),
            Flashcard(
                type="theory",
                content="What is the difference between == and is in Python?"
            ),
            Flashcard(
                type="theory",
                content="Explain what a context manager is and when you would use one"
            ),
        ]
        
        # Add all cards to session
        for card in placeholder_cards:
            session.add(card)
        
        # Commit the transaction
        session.commit()
        print(f"Successfully seeded {len(placeholder_cards)} placeholder flashcards!")
        
    except Exception as e:
        session.rollback()
        print(f"Error seeding flashcards: {e}")
        raise
    finally:
        session.close()


if __name__ == "__main__":
    seed_flashcards()

