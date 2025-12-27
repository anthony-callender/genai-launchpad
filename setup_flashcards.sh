#!/bin/bash

# Setup script for Flashcard MVP
# This script sets up the database and seeds placeholder cards

set -e

echo "🚀 Setting up Flashcard Learning Platform MVP..."

# Change to app directory
cd app

# Check if .env exists
if [ ! -f .env ]; then
    echo "⚠️  .env file not found. Please copy .env.example to .env and configure it."
    exit 1
fi

# Create migration
echo "📝 Creating database migration..."
alembic revision --autogenerate -m "Add flashcard tables"

# Run migration
echo "🗄️  Running database migrations..."
alembic upgrade head

# Seed flashcards
echo "🌱 Seeding placeholder flashcards..."
python -m core.commands.seed_flashcards

echo "✅ Setup complete!"
echo ""
echo "To start the server, run:"
echo "  cd app && uvicorn main:app --reload --host 0.0.0.0 --port 8000"
echo ""
echo "Then open http://localhost:8000 in your browser"

