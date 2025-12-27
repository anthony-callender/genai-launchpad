"""
Seed Curriculum Flashcards Command

This script populates the database with comprehensive flashcards covering all 17 lessons
from the GenAI Launchpad curriculum to achieve complete mastery.

Strategy:
- 5-7 cards per lesson (mix of theory and code)
- Progressive difficulty matching lesson structure
- Focus on practical application in the GenAI Launchpad
- Total: ~100 flashcards for comprehensive coverage
"""

import sys
from pathlib import Path

# Add parent directory to path for imports
sys.path.insert(0, str(Path(__file__).parent.parent.parent))

from database.flashcard import Flashcard
from database.session import SessionLocal


def seed_curriculum_flashcards():
    """Seed the database with comprehensive curriculum flashcards."""
    session = SessionLocal()
    
    try:
        # Check if cards already exist
        existing_count = session.query(Flashcard).count()
        if existing_count > 10:  # More than placeholder cards
            print(f"Curriculum flashcards already exist ({existing_count} cards). Skipping seed.")
            print("Use reset endpoint to clear and reseed.")
            return
        
        # Clear existing placeholder cards
        session.query(Flashcard).delete()
        session.commit()
        
        flashcards = []
        
        # ===================================================================
        # LESSON 1: Abstract Base Classes (ABC)
        # ===================================================================
        flashcards.extend([
            Flashcard(
                type="theory",
                content="What is an Abstract Base Class (ABC) and why can't you instantiate it directly?"
            ),
            Flashcard(
                type="theory",
                content="Explain the purpose of the @abstractmethod decorator and what happens if a subclass doesn't implement an abstract method"
            ),
            Flashcard(
                type="code",
                content="Create a Vehicle ABC with abstract methods start_engine() and stop_engine(), then implement a Car class that inherits from it"
            ),
            Flashcard(
                type="theory",
                content="In the GenAI Launchpad, why is Node defined as an ABC? What contract does it enforce?"
            ),
            Flashcard(
                type="code",
                content="Write a Payment ABC with an abstract process_payment(amount) method, then create CreditCard and PayPal implementations"
            ),
        ])
        
        # ===================================================================
        # LESSON 2: Type Hints and Generics
        # ===================================================================
        flashcards.extend([
            Flashcard(
                type="theory",
                content="Explain the difference between List[str] and list. Why are type hints helpful for developers?"
            ),
            Flashcard(
                type="theory",
                content="What does Optional[str] mean? When would you use it instead of just str?"
            ),
            Flashcard(
                type="code",
                content="Add type hints to a function: def process_users(users, age_filter): that takes a list of dictionaries and returns a filtered list"
            ),
            Flashcard(
                type="theory",
                content="Explain the difference between Type[Node] (capital T) and Node in type hints. When do you use each?"
            ),
            Flashcard(
                type="code",
                content="Create a function with type hints: fetch_config(key: str, default: Optional[int] = None) -> Dict[str, Any]"
            ),
            Flashcard(
                type="theory",
                content="What is ClassVar and how does it differ from regular type hints? Give an example from the workflow system"
            ),
        ])
        
        # ===================================================================
        # LESSON 3: Context Managers
        # ===================================================================
        flashcards.extend([
            Flashcard(
                type="theory",
                content="Explain how context managers guarantee resource cleanup even when errors occur. Why is this important?"
            ),
            Flashcard(
                type="code",
                content="Create a context manager using @contextmanager that measures and prints the execution time of code within the 'with' block"
            ),
            Flashcard(
                type="theory",
                content="What are the two magic methods needed to create a context manager class? (__enter__ and __exit__)"
            ),
            Flashcard(
                type="code",
                content="Implement a database_transaction() context manager that commits on success and rolls back on errors"
            ),
            Flashcard(
                type="theory",
                content="In the GenAI Launchpad, how does node_context() provide automatic logging? Explain the enter and exit phases"
            ),
        ])
        
        # ===================================================================
        # LESSON 4: Decorators
        # ===================================================================
        flashcards.extend([
            Flashcard(
                type="theory",
                content="What is a decorator and how does it modify function behavior? Explain @ syntax vs explicit wrapping"
            ),
            Flashcard(
                type="code",
                content="Create a @log_calls decorator that prints the function name and arguments before execution"
            ),
            Flashcard(
                type="theory",
                content="Explain how @celery_app.task transforms a regular function into a background task. What capabilities does it add?"
            ),
            Flashcard(
                type="code",
                content="Write a @retry decorator that attempts to run a function 3 times before raising an exception"
            ),
            Flashcard(
                type="theory",
                content="What's the difference between @property, @staticmethod, and @classmethod decorators?"
            ),
            Flashcard(
                type="code",
                content="Create a @validate_positive decorator that raises ValueError if any numeric argument is negative"
            ),
        ])
        
        # ===================================================================
        # LESSON 5: Async/Await Programming
        # ===================================================================
        flashcards.extend([
            Flashcard(
                type="theory",
                content="Explain the difference between synchronous (blocking) and asynchronous (non-blocking) code. Why does async matter for AI APIs?"
            ),
            Flashcard(
                type="code",
                content="Convert this synchronous function to async: def fetch_data(url): return requests.get(url).json()"
            ),
            Flashcard(
                type="theory",
                content="What does 'await' do and why can it only be used inside async functions? What happens if you forget await?"
            ),
            Flashcard(
                type="code",
                content="Use asyncio.gather() to fetch data from 3 URLs concurrently and return combined results"
            ),
            Flashcard(
                type="theory",
                content="In the GenAI Launchpad workflow, why are Node.process() methods async? What would break if they were synchronous?"
            ),
            Flashcard(
                type="code",
                content="Write an async function that processes a list of items concurrently using asyncio.gather()"
            ),
        ])
        
        # ===================================================================
        # LESSON 6: Pydantic Models
        # ===================================================================
        flashcards.extend([
            Flashcard(
                type="theory",
                content="How does Pydantic prevent runtime errors? What happens when you try to create a model with invalid data?"
            ),
            Flashcard(
                type="code",
                content="Create a User Pydantic model with required email (validated), optional age (positive integer), and auto-generated id"
            ),
            Flashcard(
                type="theory",
                content="What's the difference between model_dump() and dict()? When do you use model_dump_json()?"
            ),
            Flashcard(
                type="code",
                content="Add a Field with default_factory to create a timestamp field that auto-populates with current time"
            ),
            Flashcard(
                type="theory",
                content="In the GenAI Launchpad, how does TaskContext (Pydantic model) ensure type safety throughout the workflow?"
            ),
            Flashcard(
                type="code",
                content="Create a Config Pydantic model with custom validators using @field_validator"
            ),
        ])
        
        # ===================================================================
        # LESSON 7: SQLAlchemy ORM
        # ===================================================================
        flashcards.extend([
            Flashcard(
                type="theory",
                content="What is an ORM and why is it better than writing raw SQL? Explain with concrete benefits"
            ),
            Flashcard(
                type="code",
                content="Define a SQLAlchemy model for a Blog with columns: id (UUID primary key), title (string), content (text), created_at (datetime)"
            ),
            Flashcard(
                type="theory",
                content="Explain the difference between Column types: String vs Text, Integer vs BigInteger, DateTime vs Date"
            ),
            Flashcard(
                type="code",
                content="Create a relationship between User and Post models (one-to-many) using SQLAlchemy"
            ),
            Flashcard(
                type="theory",
                content="In the GenAI Launchpad Event model, why is the 'data' column JSON type? What flexibility does this provide?"
            ),
        ])
        
        # ===================================================================
        # LESSON 8: FastAPI Dependencies
        # ===================================================================
        flashcards.extend([
            Flashcard(
                type="theory",
                content="What is dependency injection and how does FastAPI's Depends() implement it? Why is it better than globals?"
            ),
            Flashcard(
                type="code",
                content="Create a FastAPI endpoint with Depends(db_session) that creates a new user in the database"
            ),
            Flashcard(
                type="theory",
                content="Explain the request lifecycle in FastAPI: validation → dependencies → endpoint → response. Where does Pydantic fit?"
            ),
            Flashcard(
                type="code",
                content="Write a dependency function get_current_user() that FastAPI can inject into protected endpoints"
            ),
            Flashcard(
                type="theory",
                content="In the GenAI Launchpad endpoint.py, how does session: Session = Depends(db_session) manage database connections?"
            ),
        ])
        
        # ===================================================================
        # LESSON 9: Celery Task Queues
        # ===================================================================
        flashcards.extend([
            Flashcard(
                type="theory",
                content="Why do we need background task processing? Explain the restaurant analogy (taking orders vs cooking)"
            ),
            Flashcard(
                type="code",
                content="Convert a regular function to a Celery task: @celery_app.task def process_image(image_path): ..."
            ),
            Flashcard(
                type="theory",
                content="What is a message broker (like Redis) and why is it needed for Celery? What role does it play?"
            ),
            Flashcard(
                type="code",
                content="Queue a Celery task from an API endpoint and return a 202 Accepted response with task ID"
            ),
            Flashcard(
                type="theory",
                content="In the GenAI Launchpad, how does Celery enable the 'accept and delegate' pattern for event processing?"
            ),
            Flashcard(
                type="code",
                content="Write a Celery task with retry logic: @celery_app.task(bind=True, max_retries=3)"
            ),
        ])
        
        # ===================================================================
        # LESSON 10: Chain of Responsibility Pattern
        # ===================================================================
        flashcards.extend([
            Flashcard(
                type="theory",
                content="Explain the Chain of Responsibility pattern. How does each handler modify shared state and pass control?"
            ),
            Flashcard(
                type="code",
                content="Implement a simple chain: ValidationNode → ProcessingNode → SaveNode, each modifying TaskContext"
            ),
            Flashcard(
                type="theory",
                content="In the GenAI Launchpad workflow execution loop, how does TaskContext flow through the node chain?"
            ),
            Flashcard(
                type="code",
                content="Create a content moderation chain: DetectionNode → ClassificationNode → ActionNode"
            ),
            Flashcard(
                type="theory",
                content="What are the benefits of the Chain of Responsibility pattern vs a monolithic function?"
            ),
        ])
        
        # ===================================================================
        # LESSON 11: Strategy Pattern
        # ===================================================================
        flashcards.extend([
            Flashcard(
                type="theory",
                content="Explain the Strategy pattern. How does it enable runtime algorithm selection while maintaining the same interface?"
            ),
            Flashcard(
                type="code",
                content="Create a notification system with EmailStrategy, SMSStrategy, and PushStrategy all implementing send(message)"
            ),
            Flashcard(
                type="theory",
                content="In the GenAI Launchpad, how does WorkflowRegistry use the Strategy pattern for workflow selection?"
            ),
            Flashcard(
                type="code",
                content="Implement a payment processing system where PaymentStrategy can be CreditCard, PayPal, or Crypto"
            ),
            Flashcard(
                type="theory",
                content="How does the Strategy pattern enable A/B testing and feature flags in production systems?"
            ),
        ])
        
        # ===================================================================
        # LESSON 12: Repository Pattern
        # ===================================================================
        flashcards.extend([
            Flashcard(
                type="theory",
                content="What is the Repository pattern and how does it separate business logic from data access? Why is this important?"
            ),
            Flashcard(
                type="code",
                content="Create a UserRepository with methods: create(), get(id), get_all(), update(), delete()"
            ),
            Flashcard(
                type="theory",
                content="In the GenAI Launchpad, how does GenericRepository[T] provide reusable database operations?"
            ),
            Flashcard(
                type="code",
                content="Implement an in-memory repository and a database repository with the same interface for testing"
            ),
            Flashcard(
                type="theory",
                content="How does the Repository pattern make code more testable? Explain with mock repositories"
            ),
        ])
        
        # ===================================================================
        # LESSON 13: Factory Pattern
        # ===================================================================
        flashcards.extend([
            Flashcard(
                type="theory",
                content="What is the Factory pattern and why is configuration-driven object creation better than direct instantiation?"
            ),
            Flashcard(
                type="code",
                content="Create a LoggerFactory that returns different loggers (FileLogger, ConsoleLogger, CloudLogger) based on config"
            ),
            Flashcard(
                type="theory",
                content="In the GenAI Launchpad _instantiate_node(), how does the Factory pattern enable dynamic node creation?"
            ),
            Flashcard(
                type="code",
                content="Implement a DatabaseConnectionFactory that creates different connections (PostgreSQL, MySQL, SQLite) from config"
            ),
        ])
        
        # ===================================================================
        # LESSON 14: Enums for Configuration
        # ===================================================================
        flashcards.extend([
            Flashcard(
                type="theory",
                content="Why are Enums better than magic strings or constants? Explain the problems they solve"
            ),
            Flashcard(
                type="code",
                content="Create an Environment enum (DEVELOPMENT, STAGING, PRODUCTION) and use it for config selection"
            ),
            Flashcard(
                type="theory",
                content="In the GenAI Launchpad, how does WorkflowRegistry enum provide type-safe workflow selection?"
            ),
            Flashcard(
                type="code",
                content="Create a Status enum with auto(), iterate over all values, and access by .name and .value"
            ),
            Flashcard(
                type="theory",
                content="How do Enums improve IDE autocomplete and prevent typos in large codebases?"
            ),
        ])
        
        # ===================================================================
        # LESSON 15: Property Decorators
        # ===================================================================
        flashcards.extend([
            Flashcard(
                type="theory",
                content="What's the difference between a property and a method? When should you use @property?"
            ),
            Flashcard(
                type="code",
                content="Create a Temperature class with celsius property and fahrenheit computed property that auto-converts"
            ),
            Flashcard(
                type="theory",
                content="In the GenAI Launchpad Node class, how does node_name @property automatically generate names from class names?"
            ),
            Flashcard(
                type="code",
                content="Implement a @property with getter, setter, and validation: age property that rejects negative values"
            ),
            Flashcard(
                type="theory",
                content="How do properties provide clean, Pythonic interfaces while executing code behind the scenes?"
            ),
        ])
        
        # ===================================================================
        # LESSON 16: Class Variables vs Instance Variables
        # ===================================================================
        flashcards.extend([
            Flashcard(
                type="theory",
                content="Explain the difference between class variables and instance variables. How does memory sharing work?"
            ),
            Flashcard(
                type="code",
                content="Create a BankAccount class with shared interest_rate (class var) and individual balance (instance var)"
            ),
            Flashcard(
                type="theory",
                content="In the GenAI Launchpad, why is workflow_schema a ClassVar? What would break if it was an instance variable?"
            ),
            Flashcard(
                type="code",
                content="Demonstrate a bug: Create a class with mutable class variable (list) and show how changes affect all instances"
            ),
            Flashcard(
                type="theory",
                content="How do class variables behave differently in inheritance compared to instance variables?"
            ),
        ])
        
        # ===================================================================
        # LESSON 17: Graph Algorithms (Cycle Detection)
        # ===================================================================
        flashcards.extend([
            Flashcard(
                type="theory",
                content="What is a graph cycle and why are cycles problematic in workflow systems? What would happen without cycle detection?"
            ),
            Flashcard(
                type="code",
                content="Implement cycle detection using DFS: track visited nodes and recursion stack to identify back edges"
            ),
            Flashcard(
                type="theory",
                content="In the GenAI Launchpad _has_cycle() method, explain how depth-first search detects infinite loops in workflows"
            ),
            Flashcard(
                type="code",
                content="Write a function to validate a task dependency graph: ensure no circular dependencies exist"
            ),
            Flashcard(
                type="theory",
                content="What is a Directed Acyclic Graph (DAG) and why must workflows form valid DAGs?"
            ),
        ])
        
        # ===================================================================
        # INTEGRATION & PRACTICAL APPLICATION CARDS
        # ===================================================================
        flashcards.extend([
            Flashcard(
                type="theory",
                content="Trace the entire event processing flow in GenAI Launchpad: From API endpoint → Celery task → Workflow execution → Database storage"
            ),
            Flashcard(
                type="code",
                content="Create a simple workflow: Define 3 nodes that process an event, use Chain of Responsibility to link them"
            ),
            Flashcard(
                type="theory",
                content="How do all these patterns work together? Explain the relationship between ABC, async, Pydantic, and the workflow engine"
            ),
            Flashcard(
                type="code",
                content="Implement a new node: Create a class inheriting from Node ABC, implement async process(), add to workflow schema"
            ),
            Flashcard(
                type="theory",
                content="Explain the 'accept and delegate' API pattern: Why does the endpoint return 202 immediately?"
            ),
            Flashcard(
                type="code",
                content="Add a new workflow type: Create enum entry, define workflow schema, register in WorkflowRegistry"
            ),
            Flashcard(
                type="theory",
                content="How does the GenAI Launchpad achieve scalability? Discuss: Async, Celery workers, Docker, and horizontal scaling"
            ),
            Flashcard(
                type="code",
                content="Debug a workflow: Given an error in node execution, trace through TaskContext to find where processing failed"
            ),
            Flashcard(
                type="theory",
                content="Compare the GenAI Launchpad architecture to a monolithic approach. What are the benefits of this event-driven design?"
            ),
            Flashcard(
                type="code",
                content="Extend the system: Add a new database model, create a repository, expose via FastAPI endpoint with dependencies"
            ),
        ])
        
        # Add all flashcards to session
        for card in flashcards:
            session.add(card)
        
        # Commit the transaction
        session.commit()
        print(f"✅ Successfully seeded {len(flashcards)} curriculum flashcards!")
        print(f"📚 Coverage:")
        print(f"   - 17 lessons from GenAI Launchpad curriculum")
        print(f"   - Theory cards: {sum(1 for c in flashcards if c.type == 'theory')}")
        print(f"   - Code cards: {sum(1 for c in flashcards if c.type == 'code')}")
        print(f"   - Total mastery cards: {len(flashcards)}")
        
    except Exception as e:
        session.rollback()
        print(f"❌ Error seeding flashcards: {e}")
        raise
    finally:
        session.close()


if __name__ == "__main__":
    seed_curriculum_flashcards()

