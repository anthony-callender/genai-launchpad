# FSRS Implementation Guide

## 🎯 Overview

This flashcard learning platform now uses **FSRS (Free Spaced Repetition Scheduler)**, a state-of-the-art algorithm based on memory research. FSRS provides optimal learning intervals for maximum long-term retention with minimum review time.

## 📚 What is FSRS?

FSRS is an open-source spaced repetition algorithm that models human memory using three key concepts:

### Core Concepts

1. **Stability (S)**: How long a memory lasts before forgetting
   - Increases with successful reviews
   - Decreases with failed reviews
   - Measured in days

2. **Difficulty (D)**: Inherent difficulty of each card
   - Ranges from 1 (easiest) to 10 (hardest)
   - Learned from your review history
   - Cards you struggle with have higher difficulty

3. **Retrievability (R)**: Probability of successful recall at time t
   - Formula: R(t) = e^(-t/S)
   - Decreases exponentially over time
   - FSRS schedules reviews when R reaches your desired_retention

## 🎨 4-Button Rating System

FSRS uses a 4-button interface instead of binary "Satisfied/Unsatisfied":

| Rating | Meaning | When to Use | Effect |
|--------|---------|-------------|--------|
| **1 - Again** ❌ | Forgot / Failed | Couldn't recall or completely wrong | Short interval, reset progress |
| **2 - Hard** 😓 | Difficult recall | Struggled but eventually remembered | Moderate interval increase |
| **3 - Good** ✅ | Successful recall | Recalled correctly with some effort | Standard interval increase |
| **4 - Easy** 🚀 | Very easy | Instant recall, effortless | Maximum interval increase |

### Rating Guidelines

**Theory Cards:**
- **Again (1)**: Can't explain the concept
- **Hard (2)**: Can explain but struggled with details
- **Good (3)**: Can explain clearly to someone else
- **Easy (4)**: Could teach this concept confidently

**Code Cards:**
- **Again (1)**: Can't write the code or major errors
- **Hard (2)**: Wrote code with some mistakes/hesitation
- **Good (3)**: Wrote correct code with minor lookup
- **Easy (4)**: Wrote perfect code from memory instantly

## 🔬 How FSRS Works

### Initial Review

When you see a card for the first time:
- Stability (S) starts low (~1-4 days depending on rating)
- Difficulty (D) is initialized based on your first rating
- Next review scheduled based on S and desired_retention

### Subsequent Reviews

On each review, FSRS:
1. Calculates how well you remembered (based on time since last review)
2. Updates Stability based on your rating
3. Updates Difficulty based on performance
4. Schedules next review: `interval = -S × ln(desired_retention)`

### Interval Progression Example

```
Card: "Explain Abstract Base Classes"

Review 1: Rating Good (3) → Next review in 2.5 days
Review 2: Rating Good (3) → Next review in 6.2 days
Review 3: Rating Easy (4) → Next review in 18 days
Review 4: Rating Good (3) → Next review in 30 days (capped)
```

## ⚙️ Configuration

### Current Settings

Located in `app/services/spaced_repetition.py`:

```python
# Retention target: 90% recall probability at review time
DESIRED_RETENTION = 0.90  # Range: 0.80-0.97

# Maximum interval: cap at 30 days for curriculum learning
MAX_INTERVAL_DAYS = 30  # Can go up to 365+ for lifetime learning

# Mastery threshold: consecutive Good/Easy ratings needed
MASTERY_THRESHOLD = 3
```

### Tuning Parameters

**DESIRED_RETENTION (0.80 - 0.97)**
- Higher (0.95): More reviews, better retention, slower completion
- Lower (0.85): Fewer reviews, more forgetting, faster completion
- Recommended: 0.90 for balanced learning

**MAX_INTERVAL_DAYS**
- Curriculum learning: 21-30 days
- Lifetime learning: 365+ days
- Quick review: 7-14 days

**MASTERY_THRESHOLD**
- Conservative: 5 consecutive Good/Easy
- Balanced: 3 consecutive Good/Easy (current)
- Aggressive: 2 consecutive Good/Easy

## 📊 Database Schema

### UserProgress Model

```python
{
    "id": "uuid",
    "user_id": "string",
    "flashcard_id": "uuid",
    
    # FSRS state (stored as JSONB)
    "fsrs_card": {
        "due": "2025-11-15T10:00:00Z",
        "stability": 4.5,
        "difficulty": 6.2,
        "elapsed_days": 2,
        "scheduled_days": 4,
        "reps": 3,
        "lapses": 1,
        "state": "Review",  # New, Learning, Review, Relearning
        "last_review": "2025-11-13T10:00:00Z"
    },
    
    # Cached fields for efficient queries
    "next_review": "2025-11-15T10:00:00Z",
    "stability": 4.5,
    "difficulty": 6.2,
    
    # High-level tracking
    "review_count": 3,
    "consecutive_good": 2,  # Count of consecutive Good/Easy ratings
    "mastery_status": false,  # True when consecutive_good >= 3
    "last_reviewed": "2025-11-13T10:00:00Z"
}
```

## 🚀 API Endpoints

### GET /cards/next

Returns the next card due for review.

**Priority:**
1. Due cards (past their scheduled time)
2. New cards (never seen before)
3. None (if all mastered or waiting for scheduled time)

**Response:**
```json
{
    "id": "uuid",
    "type": "theory",
    "content": "Explain Abstract Base Classes..."
}
```

### POST /cards/{card_id}/answer

Submit a review with FSRS rating.

**Request:**
```json
{
    "rating": 3  // 1=Again, 2=Hard, 3=Good, 4=Easy
}
```

**Response:**
```json
{
    "success": true,
    "next_review": "2025-11-17T14:30:00Z",
    "stability": 5.2,
    "difficulty": 5.8,
    "interval_days": 4.5,
    "review_count": 4,
    "consecutive_good": 3,
    "mastered": true
}
```

### GET /cards/progress

Get overall progress summary.

**Response:**
```json
{
    "total_cards": 99,
    "mastered_cards": 15,
    "in_progress_cards": 30,
    "new_cards": 54,
    "completion_percentage": 24.2
}
```

## 📈 Expected Timeline for 99 Cards

### Normal Mode (MAX_INTERVAL = 30 days)

```
Week 1:
- Day 1: Review all 99 cards (2-3 hours)
- Day 2-3: Review ~40 due cards (1 hour/day)
- Day 4-7: Review ~20 due cards (30 mins/day)

Week 2-3:
- Daily: 15-25 cards due (20-30 mins/day)
- Cards spreading out to 10-20 day intervals

Week 4-6:
- Daily: 10-15 cards due (15-20 mins/day)
- Many cards at 30-day intervals
- Mastery increasing steadily

Total: 6-8 weeks to master all cards
Daily commitment: 15-30 minutes (after week 1)
Total time: 12-15 hours spread over 6-8 weeks
```

### Fast Mode (MAX_INTERVAL = 7 days)

```
Week 1:
- Day 1: All 99 cards
- Day 2-7: High review volume

Week 2-3:
- Daily: 30-40 cards due
- Rapid mastery progression

Total: 3-4 weeks to master all cards
Daily commitment: 30-45 minutes
Total time: 10-12 hours spread over 3-4 weeks
```

## 🧠 Benefits Over Simple SM-2

### What We Had Before (SM-2+)
- Fixed ease factor (2.5)
- Simple interval multipliers
- No personalization per card
- Could cause review explosions
- Demo mode = 6 second intervals (not realistic)

### What FSRS Provides
- ✅ Personalized difficulty per card
- ✅ Scientifically optimized intervals
- ✅ Workload balancing (prevents backlog)
- ✅ Better long-term retention (90%+ at 6 months)
- ✅ Efficient learning (fewer reviews for same retention)
- ✅ Natural spacing (fuzzing prevents spikes)

### Research-Backed Performance

From FSRS studies:
- **15-30% fewer reviews** for same retention vs SM-2
- **5-10% better retention** with same review count
- **Workload stability**: max daily variance < 20%
- **Retention accuracy**: within 2% of target

## 🎓 Learning Strategies

### For 21-Day Goal

1. **Week 1 - Exposure**
   - Review all 99 cards
   - Don't worry about mastery
   - Focus on understanding
   - Expected: 2-3 hours total

2. **Week 2 - Consolidation**
   - Daily reviews (15-30 mins)
   - Be honest with ratings
   - Use Again/Hard liberally
   - Let FSRS guide you

3. **Week 3 - Mastery**
   - Daily reviews (15-20 mins)
   - Most cards at Good/Easy
   - Some cards reach mastery
   - Apply knowledge in projects

### Rating Honestly

**Be strict with yourself:**
- Good = You could explain it right now
- Easy = You could teach it confidently
- Again = You need to review this more

**Don't:**
- Click Easy just to finish faster
- Click Good if you guessed
- Feel bad about Again/Hard (it helps you learn!)

## 🔧 Advanced: Custom FSRS Weights

FSRS can be optimized with your personal review data.

### Using fsrs-optimizer

```python
# After collecting review logs
from fsrs_optimizer import Optimizer

# Load your review history
optimizer = Optimizer()
optimizer.load_data("review_logs.csv")

# Train optimal weights
optimal_weights = optimizer.train()

# Update SpacedRepetitionService
self.scheduler = FSRS(
    w=optimal_weights,  # Your personalized weights
    request_retention=0.90
)
```

This can improve retention by 2-5% based on your learning patterns.

## 📚 Further Reading

- [FSRS Algorithm Wiki](https://github.com/open-spaced-repetition/fsrs4anki/wiki/The-Algorithm)
- [ABC of FSRS](https://github.com/open-spaced-repetition/fsrs4anki/wiki/ABC-of-FSRS)
- [py-fsrs Documentation](https://github.com/open-spaced-repetition/py-fsrs)
- [Memory Research Paper](https://www.supermemo.com/en/blog/two-component-model-of-memory)

## 🐛 Troubleshooting

### No cards available but not all mastered?

Cards might be scheduled for future review. FSRS enforces intervals - wait for scheduled time or adjust MAX_INTERVAL_DAYS.

### Too many reviews per day?

Increase DESIRED_RETENTION (more forgetting allowed, fewer reviews).

### Not enough reviews per day?

Decrease MAX_INTERVAL_DAYS or DESIRED_RETENTION.

### Cards always showing as "Hard"?

That's okay! FSRS will adapt. Keep being honest, and intervals will adjust.

### Want to complete faster?

Lower MAX_INTERVAL_DAYS to 7-14 days for more frequent reviews.

---

**The key to FSRS: Be honest with your ratings, trust the algorithm, and let science optimize your learning!** 🚀

