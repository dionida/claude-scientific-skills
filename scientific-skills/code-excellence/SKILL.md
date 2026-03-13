---
name: code-excellence
description: Integrated skill for code excellence with SOLID principles and practical architecture. Applies SOLID principles and practical architecture when writing new code; performs systematic structure analysis and improvement when refactoring existing projects. Integrates with solid-principles skill for code quality assurance.
---

# Code Excellence - Integrated Code Quality Skill

## Overview

This skill supports two scenarios:
1. **New code writing**: Apply SOLID principles and practical architecture (proactive)
2. **Project refactoring**: Analyze and improve overall structure (retroactive)

## Core Principles

### 1. File Size Limits (Token Limit: 25000)

**Claude Code Read tool has a 25000 token limit:**

**Recommended file sizes** (for readability and maintainability):
- **Python files**: target under 500 lines, max 800 lines (~20000 tokens)
- **Config files**: max 400 lines
- **Utility modules**: target under 300 lines
- **Test files**: max 1000 lines (tests can be longer)

**Consider splitting** - review splitting into multiple files when:
- File exceeds 800 lines
- More than 5 classes in one file
- More than 20 functions in one file
- 3 or more different concerns mixed together

**Ask before writing code:**
1. ✅ Will this file be a readable size (under 500 lines)?
2. ✅ Can it be split into smaller, focused files?
3. ✅ Does each file have a clear single purpose?

### 2. Class Size Guidelines

**Recommended class sizes** (for readability and maintainability):
- **General classes**: target under 225 lines, max 450 lines
- **Data classes**: max 150 lines
- **Complex logic classes**: target under 300 lines, max 600 lines
- **Test classes**: max 750 lines (tests can be longer)

**Consider splitting** - when:
- Class exceeds 450 lines
- More than 30 public methods
- Unrelated methods are mixed together
- Class changes for multiple reasons (Single Responsibility violation)

**Ask when designing a class:**
1. ✅ Is this class a readable size (under 300 lines)?
2. ✅ If a method exceeds 100 lines, can it be broken down?
3. ✅ Does the class do only one thing?
4. ✅ Are the methods related to each other?

### 3. SOLID Principles Integration

**Follow SOLID principles when writing new code:**

#### SOLID Principles (see solid-principles skill):
- **S**ingle Responsibility Principle
- **O**pen/Closed Principle
- **L**iskov Substitution Principle
- **I**nterface Segregation Principle
- **D**ependency Inversion Principle

#### Basic design principles:
- **Single responsibility**: each class has one clear purpose
- **Practical design**: simple, working solutions over perfection
- **Avoid premature abstraction**: abstract only when truly needed
- **Protocol-first**: define interfaces first
- **Dependency injection**: depend on abstractions, not concrete classes

#### Good example: SOLID-compliant
```python
# ✅ GOOD: single responsibility, clear interface
from typing import Protocol

class AuthService(Protocol):
    def authenticate(self, username: str, password: str) -> bool:
        ...

class UserAuthentication:
    def __init__(self, auth_service: AuthService):
        self.auth_service = auth_service  # dependency injection
        self.sessions = {}

    def login(self, username, password):
        if self.auth_service.authenticate(username, password):
            # authentication logic
            pass

    def logout(self, session_id):
        pass

    def validate_session(self, session_id):
        pass
```

#### Bad example: SOLID violation
```python
# ❌ AVOID: multiple responsibilities, direct dependency
class UserManager:
    def __init__(self):
        self.db = MySQLDatabase()  # direct dependency on concrete class

    def login(self): ...           # authentication
    def save_to_db(self): ...      # database
    def send_email(self): ...      # email
    def generate_report(self): ... # report generation
    # too many responsibilities!
```

**See solid-principles skill for detailed SOLID principles**

## Two Modes of Operation

### Mode 1: New Code Writing (SOLID + Practical Architecture)

**When to use**: implementing new features, writing code, designing

**Principles**:
1. **Follow SOLID principles**
   - Define Protocol/Interface first
   - Use dependency injection
   - Prefer composition over inheritance
   - Follow Single Responsibility Principle

2. **Respect size limits**
   - File: target 500 lines, max 800 lines
   - Class: target 225 lines, max 450 lines
   - Method: consider splitting if over 100 lines

3. **Practical design**
   - Choose simple, working solutions
   - No premature abstraction
   - Clear separation of responsibilities

**Usage scenarios**:
- "Implement a new feature"
- "Build a user authentication system"
- "Design a data processing pipeline"

**Detailed guide**: See [references/compact-architecture.md](references/compact-architecture.md)

---

### Mode 2: Project Refactoring (Structure + SOLID)

**When to use**: improving existing project structure, cleaning up legacy code

**5-phase workflow**:

#### Phase 1: Analysis (required first step)

1. **Analyze project structure**
   - Map current file structure with Glob and Grep
   - Identify location and size of all Python files
   - Find duplicate files (same name in different locations)
   - Locate scattered test files
   - Check `__init__.py` files
   - Verify existence of `requirements.txt`, `setup.py`

2. **Analyze code quality**
   - **File size analysis**:
     - 🔴 >800 lines (~20000 tokens): splitting recommended
     - 🟡 >500 lines (~12500 tokens): consider splitting
     - 🟢 <500 lines: appropriate size
   - **Class size analysis**:
     - 🔴 >450 lines: splitting recommended
     - 🟡 >300 lines: consider splitting
     - 🟢 <225 lines: appropriate size
   - Identify large files (>50KB) and need to split
   - Find SOLID violations (overview only; detailed verification in Phase 3)
   - Detect code duplication patterns
   - Analyze import statements and dependency chains

3. **Generate improvement plan**
   - Classify current issues by severity (🔴 Critical, 🟡 Moderate, 🟢 Minor)
   - Proposed directory structure
   - Refactoring recommendations
   - Step-by-step migration plan
   - **Proceed after user approval**

#### Phase 2: Structural Refactoring (after user approval)

1. **Create target directory structure**
   ```
   src/
   ├── __init__.py
   ├── pipelines/
   │   └── __init__.py
   ├── analyzers/
   │   └── __init__.py
   ├── visualizers/
   │   └── __init__.py
   ├── reporters/
   │   └── __init__.py
   └── utils/
       └── __init__.py

   tests/
   ├── __init__.py
   ├── unit/
   │   └── __init__.py
   └── integration/
       └── __init__.py

   cli.py
   requirements.txt
   setup.py
   README.md
   ```

2. **Move and organize files**
   - Move files to appropriate directories
   - Create all required `__init__.py` files
   - Update import paths throughout codebase
   - Consolidate duplicate files

3. **Optimize file sizes**
   - Split files over 800 lines into focused modules (target <500 lines each)
   - Split classes over 450 lines into multiple files (target each class <225 lines)
   - Extract mixed concerns into separate files

4. **Create package files**
   - Generate `requirements.txt` from imports
   - Create `setup.py` with proper package configuration
   - Create/update `README.md` with new structure

#### Phase 3: SOLID Principle Verification and Application

**This phase invokes the solid-principles skill:**

Notify the user:
> "Now using the **solid-principles skill** to verify and improve code quality."

**What the solid-principles skill will do:**
- Automatically detect and analyze SOLID violations
- Suggest refactoring patterns
- Apply Protocol/Interface-first design
- Implement dependency injection patterns
- Suggest layered project structure

**Verification items:**
- Single Responsibility Principle violations
- Open/Closed Principle compliance
- Liskov Substitution Principle violations
- Interface Segregation Principle application
- Dependency Inversion Principle compliance

#### Phase 4: Remove Code Duplication

1. **Identify duplicate code**
   - Find repeated logic across files
   - Detect similar analyzer/visualizer implementations

2. **Extract common patterns**
   - Create base classes for common functionality
   - Build reusable utility functions
   - Implement template method pattern where appropriate

#### Phase 5: Integration & Testing

1. **Create CLI entry point**
   - Build unified `cli.py` for all features
   - Implement argument parsing
   - Add help documentation

2. **Validate imports**
   - Test that all import paths work correctly
   - Verify no circular dependencies
   - Validate package installation

3. **Generate documentation**
   - Update docstrings
   - Create architecture documentation
   - Document used patterns

**Usage scenarios**:
- "Refactor this project"
- "Clean up legacy code"
- "Improve project structure"

**Detailed guide**: See [references/refactoring-workflow.md](references/refactoring-workflow.md)

## Key Red Flags to Fix

### File/class size violations:
- 🔴 Files over 800 lines - splitting recommended
- 🟡 Files over 500 lines - consider splitting
- 🔴 Classes over 450 lines - splitting recommended
- 🟡 Classes over 300 lines - consider splitting
- 🔴 Methods over 100 lines - consider splitting
- 🔴 Files mixing 3+ different concerns - split

### SOLID violation signals (see solid-principles skill for details):
- ❌ Classes named "Manager", "Handler", "Utility"
- ❌ Methods with "and" in the name
- ❌ Directly instantiating concrete classes everywhere
- ❌ `isinstance()` checks for type-based behavior
- ❌ Large if/elif chains for type selection
- ❌ God classes with 30+ public methods

## File Splitting Strategy

### Split strategy by file type:

```python
# Pipeline files: split by processing stage
src/pipeline/
├── loader.py          (200-400 lines)
├── preprocessor.py    (300-500 lines)
├── analyzer.py        (400-600 lines)
└── exporter.py        (200-400 lines)

# Analysis files: split by analysis type
src/analysis/
├── base.py            (150-200 lines - base class)
├── structure.py       (400-600 lines)
├── noise.py           (400-600 lines)
└── comparison.py      (300-500 lines)

# Visualization files: split by plot type
src/visualization/
├── base_plotter.py    (200-300 lines)
├── heatmaps.py        (400-600 lines)
├── scatter_plots.py   (300-500 lines)
└── styles.py          (100-200 lines)
```

## Design Patterns

### Protocol Pattern (interface definition)
```python
from typing import Protocol, runtime_checkable

@runtime_checkable
class Analyzer(Protocol):
    def analyze(self, data: pd.DataFrame) -> dict:
        ...

    def get_results(self) -> dict:
        ...
```

### Factory Pattern (object creation)
```python
class AnalyzerFactory:
    _analyzers = {}

    @classmethod
    def register(cls, name: str):
        def decorator(analyzer_class):
            cls._analyzers[name] = analyzer_class
            return analyzer_class
        return decorator

    @classmethod
    def create(cls, name: str, **kwargs):
        analyzer_class = cls._analyzers.get(name)
        if not analyzer_class:
            raise ValueError(f"Unknown analyzer: {name}")
        return analyzer_class(**kwargs)
```

### Import Organization
```python
# Standard library
import os
import sys

# Third-party
import numpy as np
import pandas as pd

# Local
from src.analyzers.base import BaseAnalyzer
from src.utils.helpers import load_data
```

## Integration with Other Skills

### Integration with solid-principles skill

This skill **works together with the solid-principles skill**:
- **code-excellence**: handles project structure, file organization, overall architecture
- **solid-principles**: handles detailed SOLID verification and application

**Usage pattern**:
```
1. Activate code-excellence skill → analyze project structure (Phase 1-2)
2. In Phase 3, invoke solid-principles skill → verify and apply SOLID principles
3. Return to code-excellence skill → remove duplication and integrate (Phase 4-5)
```

## Resources

### references/

- **[compact-architecture.md](references/compact-architecture.md)**: Detailed principles and examples of practical architecture
- **[refactoring-workflow.md](references/refactoring-workflow.md)**: Detailed guide for 5-phase refactoring workflow

**When to read**:
- When writing new code: read `compact-architecture.md`
- When refactoring a project: read `refactoring-workflow.md`

### scripts/

- **project_analyzer.py**: Template for project analysis implementation

## Communication Style

- Present analysis results clearly using severity indicators
- Show before/after structure comparison
- Explain why each principle matters for the specific code
- Use visual separators for readability
- Always get user approval before major refactoring
- Clearly notify when invoking solid-principles skill

## Important Notes

- Never skip Phase 1 analysis
- Always present a plan before executing changes
- Preserve existing functionality during refactoring
- Test imports after all structural changes
- Preserve git history where possible (use git mv)
- Update all affected import statements immediately
- Create backups for large-scale refactoring work
- **Always invoke solid-principles skill in Phase 3**

## Success Criteria

✅ All files organized into logical directory structure
✅ All packages have `__init__.py` files
✅ No duplicate code or files
✅ **All files <800 lines, classes <450 lines (readability guaranteed)**
✅ **No files exceeding 25000 token limit when read**
✅ SOLID principles followed throughout (verified with solid-principles skill)
✅ Proper dependency management (`requirements.txt`, `setup.py`)
✅ Clear entry point (`cli.py`)
✅ All imports work correctly
✅ Code is more maintainable and extensible
✅ **Each file and class has a single, clear responsibility**

## Usage Examples

### New code writing:
```
User: "Build a user authentication system"
→ Mode 1 activated
→ Design following SOLID principles
→ Define Protocol first, use dependency injection
→ Keep classes under 225 lines
```

### Project refactoring:
```
User: "Refactor this project"
→ Mode 2 activated
→ Phase 1: Analyze overall structure (file/class sizes, duplication)
→ Phase 2: Reorganize directories, split files over 800 lines
→ Phase 3: Invoke solid-principles skill to verify SOLID principles
→ Phase 4: Remove duplication
→ Phase 5: Integration & testing
```
