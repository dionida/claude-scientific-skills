# Compact Architecture - Practical Architecture Guide

Detailed guide for practical, maintainable architecture when writing new code.

## Core Philosophy

**Practicality first**: simple, working solutions over perfect design
**Incremental improvement**: add complexity only when needed
**Clarity first**: understandable code over clever code

## File Size Guidelines

### Recommended sizes

```python
# Python files: target 500 lines, max 800 lines
# Example: appropriately sized file

# data_processor.py (~450 lines)
"""
Data processing module with multiple related functions.
Each function is focused and clear.
"""

class DataLoader:           # 150 lines
    """Handles data loading"""
    pass

class DataValidator:        # 150 lines
    """Handles data validation"""
    pass

class DataTransformer:      # 150 lines
    """Handles data transformation"""
    pass

# Total 450 lines: 3 related classes, one concern (data processing)
```

### Split signals

**Consider splitting when:**
- File exceeds 800 lines
- 5 or more classes
- 20 or more functions
- 3 or more different concerns

```python
# ❌ BAD: too many concerns mixed
# application.py (1200 lines)

class UserAuthentication: ...  # authentication
class DatabaseConnection: ...  # database
class EmailService: ...        # email
class ReportGenerator: ...     # reporting
class PaymentProcessor: ...    # payments
# too many unrelated things!

# ✅ GOOD: split by concern
# auth/authentication.py (300 lines)
class UserAuthentication: ...

# db/connection.py (250 lines)
class DatabaseConnection: ...

# notifications/email.py (200 lines)
class EmailService: ...

# reports/generator.py (400 lines)
class ReportGenerator: ...

# payments/processor.py (350 lines)
class PaymentProcessor: ...
```

## Class Size Guidelines

### Recommended sizes

**General classes**: target 225 lines, max 450 lines
**Data classes**: max 150 lines
**Complex logic classes**: target 300 lines, max 600 lines

### Good example

```python
# ✅ GOOD: appropriately sized class (~200 lines)
class ImageProcessor:
    """Image processing class - single responsibility"""

    def __init__(self, config: Config):
        self.config = config
        self.filters = {}

    def load_image(self, path: str) -> Image:
        """Load image (10 lines)"""
        ...

    def resize(self, image: Image, width: int, height: int) -> Image:
        """Resize (15 lines)"""
        ...

    def crop(self, image: Image, box: tuple) -> Image:
        """Crop image (12 lines)"""
        ...

    def rotate(self, image: Image, angle: float) -> Image:
        """Rotate image (10 lines)"""
        ...

    def adjust_brightness(self, image: Image, factor: float) -> Image:
        """Adjust brightness (15 lines)"""
        ...

    def adjust_contrast(self, image: Image, factor: float) -> Image:
        """Adjust contrast (15 lines)"""
        ...

    def apply_filter(self, image: Image, filter_name: str) -> Image:
        """Apply filter (20 lines)"""
        ...

    def save_image(self, image: Image, path: str) -> None:
        """Save image (12 lines)"""
        ...

    # Total ~200 lines
    # Single responsibility: image processing
    # High cohesion: all methods related to images
    # Easy to understand: each method is clear
```

### Bad example

```python
# ❌ BAD: God class (600 lines)
class Application:
    """Too many responsibilities"""

    def __init__(self):
        self.db = Database()
        self.auth = Auth()
        self.email = Email()
        self.cache = Cache()
        # ... more dependencies

    def handle_http_request(self): ...     # 100 lines
    def manage_database(self): ...          # 80 lines
    def send_notifications(self): ...       # 70 lines
    def generate_reports(self): ...         # 90 lines
    def process_payments(self): ...         # 85 lines
    def manage_users(self): ...             # 75 lines
    def handle_webhooks(self): ...          # 100 lines

    # Total 600 lines
    # Problems: multiple responsibilities, low cohesion, hard to understand
```

## Method Size Guidelines

### Basic principle

**When a method exceeds 100 lines**, review whether it can be broken down further.

### Good example

```python
# ✅ GOOD: split complex logic into small methods
class DataAnalyzer:

    def analyze_dataset(self, data: pd.DataFrame) -> dict:
        """Full analysis process (15 lines)"""
        cleaned_data = self._clean_data(data)
        validated_data = self._validate_data(cleaned_data)
        results = self._compute_statistics(validated_data)
        insights = self._generate_insights(results)

        return {
            'results': results,
            'insights': insights,
            'metadata': self._get_metadata(data)
        }

    def _clean_data(self, data: pd.DataFrame) -> pd.DataFrame:
        """Clean data (25 lines)"""
        ...

    def _validate_data(self, data: pd.DataFrame) -> pd.DataFrame:
        """Validate data (30 lines)"""
        ...

    def _compute_statistics(self, data: pd.DataFrame) -> dict:
        """Compute statistics (40 lines)"""
        ...

    def _generate_insights(self, results: dict) -> list:
        """Generate insights (35 lines)"""
        ...

    def _get_metadata(self, data: pd.DataFrame) -> dict:
        """Extract metadata (20 lines)"""
        ...

    # Each method is under 50 lines, clear and understandable
```

### Bad example

```python
# ❌ BAD: one giant method (250 lines)
class DataProcessor:

    def process(self, data):
        """Everything at once (250 lines)"""
        # Data cleaning (50 lines)
        for row in data:
            if row['value'] is None:
                row['value'] = 0
            # ... more cleaning logic

        # Data validation (50 lines)
        errors = []
        for row in data:
            if row['value'] < 0:
                errors.append(row)
            # ... more validation logic

        # Statistics computation (70 lines)
        total = 0
        count = 0
        for row in data:
            total += row['value']
            count += 1
            # ... more computation logic

        # Insight generation (50 lines)
        insights = []
        if total > 1000:
            insights.append("High total")
            # ... more insight logic

        # Result formatting (30 lines)
        result = {
            'data': data,
            'stats': {'total': total, 'count': count},
            'insights': insights
        }
        # ... more formatting logic

        return result

        # Problems: too long, does multiple things, hard to understand
```

## Class Design Principles

### 1. Single Responsibility Principle

**A class should have only one reason to change.**

```python
# ✅ GOOD: single responsibility
class UserRepository:
    """Responsible only for user data persistence"""

    def save(self, user: User) -> None:
        """Save user"""
        ...

    def find_by_id(self, user_id: int) -> Optional[User]:
        """Find user by ID"""
        ...

    def delete(self, user_id: int) -> None:
        """Delete user"""
        ...

# ❌ BAD: multiple responsibilities
class UserManager:
    """Too many responsibilities"""

    def save_to_database(self, user): ...      # database
    def send_welcome_email(self, user): ...    # email
    def validate_user_data(self, user): ...    # validation
    def generate_user_report(self, user): ...  # reporting
    # can change for 4 different reasons!
```

### 2. Dependency Injection

**Depend on abstractions, not concrete classes.**

```python
# ✅ GOOD: Protocol and dependency injection
from typing import Protocol

class Database(Protocol):
    def save(self, data: dict) -> None: ...
    def load(self, id: int) -> dict: ...

class UserService:
    def __init__(self, db: Database):
        self.db = db  # depends on abstraction

    def create_user(self, user_data: dict) -> None:
        self.db.save(user_data)

# Easy to swap for testing or different implementations
class MySQLDatabase:
    def save(self, data: dict) -> None: ...
    def load(self, id: int) -> dict: ...

class PostgreSQLDatabase:
    def save(self, data: dict) -> None: ...
    def load(self, id: int) -> dict: ...

# ❌ BAD: direct dependency on concrete class
class UserService:
    def __init__(self):
        self.db = MySQLDatabase()  # direct dependency on concrete class
        # hard to test or change
```

### 3. Composition over Inheritance

```python
# ✅ GOOD: composition
class Engine:
    def start(self): ...
    def stop(self): ...

class Wheels:
    def rotate(self): ...

class Car:
    def __init__(self):
        self.engine = Engine()  # composition
        self.wheels = Wheels()  # composition

    def drive(self):
        self.engine.start()
        self.wheels.rotate()

# ❌ AVOID: deep inheritance hierarchy
class Vehicle: ...
class LandVehicle(Vehicle): ...
class MotorizedVehicle(LandVehicle): ...
class Car(MotorizedVehicle): ...
# too deep and complex
```

## Project Structure Example

### Good project structure

```
project/
├── src/
│   ├── __init__.py
│   ├── domain/              # business logic (no dependencies)
│   │   ├── __init__.py
│   │   ├── entities/        # entity classes
│   │   │   ├── user.py      (150 lines)
│   │   │   └── order.py     (200 lines)
│   │   └── protocols/       # interface definitions
│   │       ├── repository.py (100 lines)
│   │       └── service.py    (80 lines)
│   │
│   ├── application/         # use cases (depends on domain)
│   │   ├── __init__.py
│   │   ├── user_service.py  (300 lines)
│   │   └── order_service.py (350 lines)
│   │
│   ├── infrastructure/      # implementation details (depends on domain)
│   │   ├── __init__.py
│   │   ├── database/
│   │   │   ├── __init__.py
│   │   │   ├── connection.py (200 lines)
│   │   │   └── repositories.py (400 lines)
│   │   └── external/
│   │       ├── email_client.py (150 lines)
│   │       └── payment_client.py (250 lines)
│   │
│   └── utils/              # utility functions
│       ├── __init__.py
│       ├── validators.py   (200 lines)
│       └── formatters.py   (150 lines)
│
├── tests/
│   ├── unit/               # unit tests
│   │   ├── test_user.py    (400 lines)
│   │   └── test_order.py   (450 lines)
│   └── integration/        # integration tests
│       └── test_api.py     (600 lines)
│
├── cli.py                  # CLI entry point (200 lines)
├── requirements.txt
├── setup.py
└── README.md
```

## When to Split Files/Classes

### When to split files

```python
# Scenario 1: file exceeds 800 lines
# analysis.py (1200 lines) → split

# After:
# analysis/
# ├── __init__.py
# ├── structure_analyzer.py  (400 lines)
# ├── noise_analyzer.py      (400 lines)
# └── comparison_analyzer.py (400 lines)

# Scenario 2: unrelated classes
# utilities.py (600 lines)
# class EmailSender: ...
# class DataValidator: ...
# class FileParser: ...

# After:
# utils/
# ├── email.py      (200 lines)
# ├── validators.py (200 lines)
# └── parsers.py    (200 lines)
```

### When to split classes

```python
# Scenario 1: class exceeds 450 lines
class DataProcessor:  # 600 lines
    def load(self): ...
    def validate(self): ...
    def transform(self): ...
    def analyze(self): ...
    def export(self): ...

# After:
class DataLoader:      # 150 lines
    def load(self): ...

class DataValidator:   # 150 lines
    def validate(self): ...

class DataTransformer: # 150 lines
    def transform(self): ...

class DataAnalyzer:    # 150 lines
    def analyze(self): ...

# Scenario 2: class with multiple responsibilities
class UserManager:  # 400 lines
    def authenticate(self): ...  # authentication
    def save_to_db(self): ...    # storage
    def send_email(self): ...    # notification

# After:
class AuthService:     # 150 lines
    def authenticate(self): ...

class UserRepository:  # 150 lines
    def save_to_db(self): ...

class NotificationService: # 100 lines
    def send_email(self): ...
```

## Common Patterns

### 1. Factory Pattern

```python
class UserFactory:
    """Responsible for creating user objects"""

    @staticmethod
    def create_regular_user(email: str, name: str) -> User:
        return User(email=email, name=name, role='user')

    @staticmethod
    def create_admin_user(email: str, name: str) -> User:
        return User(email=email, name=name, role='admin')
```

### 2. Strategy Pattern

```python
class PaymentProcessor(Protocol):
    def process(self, amount: float) -> bool: ...

class CreditCardProcessor:
    def process(self, amount: float) -> bool: ...

class PayPalProcessor:
    def process(self, amount: float) -> bool: ...

class PaymentService:
    def __init__(self, processor: PaymentProcessor):
        self.processor = processor

    def make_payment(self, amount: float) -> bool:
        return self.processor.process(amount)
```

### 3. Repository Pattern

```python
class UserRepository(Protocol):
    def find_by_id(self, id: int) -> Optional[User]: ...
    def save(self, user: User) -> None: ...
    def delete(self, id: int) -> None: ...

class SQLUserRepository:
    def __init__(self, db: Database):
        self.db = db

    def find_by_id(self, id: int) -> Optional[User]:
        # SQL implementation
        ...

    def save(self, user: User) -> None:
        # SQL implementation
        ...
```

## Best Practices Summary

### DO ✅

- Define Protocol/Interface first
- Use dependency injection
- Write small, focused classes (target 225 lines)
- Write small, clear methods (recommended under 100 lines)
- Follow Single Responsibility Principle
- Prefer composition over inheritance
- Remove code duplication

### DON'T ❌

- Create God classes
- Depend directly on concrete classes
- Deep inheritance hierarchies
- Giant methods (over 100 lines)
- Classes with multiple responsibilities
- Premature optimization
- Unnecessary abstraction

## Checklist

When writing new code, verify:

- [ ] Is the file under 800 lines?
- [ ] Is each class under 450 lines?
- [ ] Is each method under 100 lines? (consider splitting if exceeded)
- [ ] Does each class have a single responsibility?
- [ ] Is a Protocol/Interface defined?
- [ ] Is dependency injection used?
- [ ] Is the code easy to understand?
- [ ] Is it easy to test?
