# Refactoring Workflow - 5-Phase Refactoring Guide

Detailed workflow for systematically analyzing and improving existing projects.

## Overview

This workflow consists of **5 phases**:
1. **Analysis** - Understand the current state
2. **Structural Refactoring** - Reorganize files/directories
3. **SOLID Verification** - Invoke solid-principles skill
4. **Deduplication** - Extract common patterns
5. **Integration & Testing** - Final verification

**Important**: Each phase proceeds sequentially, and no phase is advanced without user approval.

---

## Phase 1: Analysis

### Goal
Fully understand the current state of the project and identify problems.

### Step 1.1: Analyze Project Structure

**Tools**: Glob, Bash (ls, find, etc.)

```bash
# Find all Python files
find . -name "*.py" -type f

# Check file sizes
find . -name "*.py" -exec wc -l {} \; | sort -rn

# Check directory structure
tree -L 3
```

**Checklist**:
- [ ] Identify location of all Python files
- [ ] Check line count of each file
- [ ] Find duplicate file names
- [ ] Check for `__init__.py` files
- [ ] Verify `requirements.txt`, `setup.py` exist
- [ ] Locate test files

**Example output**:
```
Project structure analysis results:

File count: 45
Total lines: 12,345

Directory structure:
├── analysis.py (1,200 lines) 🔴
├── utils.py (800 lines) 🔴
├── visualizer.py (650 lines) 🟡
├── pipeline/
│   ├── loader.py (400 lines)
│   └── processor.py (500 lines)
└── tests/ (scattered)

Issues:
🔴 2 files exceed 800 lines
🟡 1 file exceeds 500 lines
❌ No __init__.py files
❌ No requirements.txt
```

### Step 1.2: Analyze Code Quality

**Tools**: Read, Grep

#### File Size Analysis

```python
# Example analysis script
def analyze_file_sizes(files):
    """Analyze file sizes"""
    critical = []  # > 800 lines
    moderate = []  # > 500 lines
    good = []      # < 500 lines

    for file in files:
        lines = count_lines(file)
        if lines > 800:
            critical.append((file, lines))
        elif lines > 500:
            moderate.append((file, lines))
        else:
            good.append((file, lines))

    return critical, moderate, good
```

**Example output**:
```
File size analysis:

🔴 Critical (over 800 lines):
  - analysis.py: 1,200 lines
  - utils.py: 800 lines

🟡 Moderate (over 500 lines):
  - visualizer.py: 650 lines
  - pipeline/processor.py: 550 lines

🟢 Good (500 lines or less):
  - 41 files
```

#### Class Size Analysis

```python
def analyze_class_sizes(files):
    """Analyze class sizes"""
    for file in files:
        classes = extract_classes(file)
        for cls in classes:
            lines = count_class_lines(cls)
            if lines > 450:
                print(f"🔴 {file}:{cls.name} = {lines} lines (splitting recommended)")
            elif lines > 300:
                print(f"🟡 {file}:{cls.name} = {lines} lines (consider splitting)")
```

**Example output**:
```
Class size analysis:

🔴 Critical (over 450 lines):
  - analysis.py:DataAnalyzer = 600 lines
  - utils.py:DataProcessor = 500 lines

🟡 Moderate (over 300 lines):
  - visualizer.py:Plotter = 350 lines
```

#### Preliminary SOLID Check

**Note**: This only checks an overview. Detailed verification is performed by the solid-principles skill in Phase 3.

```python
# Simple pattern check
patterns = {
    'god_class': r'class \w+Manager:',        # Manager class
    'direct_import': r'from \w+ import \w+Database',  # concrete class import
    'isinstance': r'isinstance\(',            # type check
}
```

**Example output**:
```
Potential SOLID violations (overview):

⚠️ God class pattern:
  - utils.py: class DataManager
  - api.py: class ApplicationManager

⚠️ Direct use of concrete classes:
  - service.py: from db import MySQLDatabase

⚠️ isinstance type checks:
  - processor.py: 15 found

Note: Detailed verification performed by solid-principles skill in Phase 3.
```

#### Code Duplication Analysis

```python
def find_duplicate_code(files):
    """Find duplicate code patterns"""
    # Find similar function names
    # Find repeated logic patterns
    pass
```

**Example output**:
```
Code duplication analysis:

🔴 Duplicate patterns found:
  - load_data() function repeated in 3 files
  - validate_input() logic repeated similarly in 5 files
  - JSON parsing code repeated in multiple places
```

### Step 1.3: Generate Improvement Plan

Synthesize all analysis results to generate a **markdown report**

```markdown
# Project Refactoring Plan

## Current State Summary

- Total files: 45
- Total lines: 12,345
- Critical issues: 5
- Moderate issues: 8

## Issues Found

### 🔴 Critical Issues

1. **File size exceeded** (2 files)
   - analysis.py: 1,200 lines → needs splitting into 3 files
   - utils.py: 800 lines → needs splitting into 2 files

2. **God classes** (2 classes)
   - DataAnalyzer: 600 lines → needs splitting into multiple classes
   - DataProcessor: 500 lines → needs splitting into multiple classes

3. **No project structure**
   - No __init__.py files
   - No src/ directory
   - tests/ not organized

### 🟡 Moderate Issues

1. **File size warning** (2 files)
2. **Class size warning** (3 classes)
3. **Code duplication** (multiple)

## Proposed Directory Structure

```
src/
├── __init__.py
├── analysis/
│   ├── __init__.py
│   ├── structure_analyzer.py  (from analysis.py)
│   ├── noise_analyzer.py      (from analysis.py)
│   └── comparison_analyzer.py (from analysis.py)
├── processing/
│   ├── __init__.py
│   ├── loader.py              (from utils.py)
│   └── transformer.py         (from utils.py)
└── visualization/
    ├── __init__.py
    └── plotter.py             (from visualizer.py)
```

## Refactoring Phases

### Phase 2: Structural Refactoring
- Create directory structure
- Split and move files
- Update import paths

### Phase 3: SOLID Verification
- Invoke solid-principles skill
- Detailed SOLID verification
- Apply refactoring patterns

### Phase 4: Deduplication
- Extract common utilities
- Create base classes

### Phase 5: Integration & Testing
- Create CLI entry point
- Validate imports
- Update documentation

## Estimated Effort

- Phase 2: Medium (file splitting and moving)
- Phase 3: Medium (SOLID refactoring)
- Phase 4: Low (deduplication)
- Phase 5: Low (integration)

## Approval Request

Shall we proceed with the above plan?
```

**Wait for user approval** → proceed to Phase 2 after approval

---

## Phase 2: Structural Refactoring

### Goal
Logically reorganize files and directories while respecting size limits.

### Step 2.1: Create Directory Structure

```bash
# Create new directory structure
mkdir -p src/{analysis,processing,visualization,utils}
mkdir -p src/{analysis,processing,visualization,utils}/__init__.py
mkdir -p tests/{unit,integration}
```

### Step 2.2: Split Files

#### Example: analysis.py (1,200 lines) → split into 3 files

**Before**:
```python
# analysis.py (1,200 lines)
class StructureAnalyzer:  # 400 lines
    ...

class NoiseAnalyzer:      # 400 lines
    ...

class ComparisonAnalyzer: # 400 lines
    ...
```

**After**:
```python
# src/analysis/structure_analyzer.py (400 lines)
class StructureAnalyzer:
    ...

# src/analysis/noise_analyzer.py (400 lines)
class NoiseAnalyzer:
    ...

# src/analysis/comparison_analyzer.py (400 lines)
class ComparisonAnalyzer:
    ...

# src/analysis/__init__.py
from .structure_analyzer import StructureAnalyzer
from .noise_analyzer import NoiseAnalyzer
from .comparison_analyzer import ComparisonAnalyzer

__all__ = ['StructureAnalyzer', 'NoiseAnalyzer', 'ComparisonAnalyzer']
```

### Step 2.3: Update Import Paths

```python
# Before
from analysis import StructureAnalyzer

# After
from src.analysis import StructureAnalyzer
```

**Checklist**:
- [ ] All import statements updated
- [ ] Check for circular dependencies
- [ ] Verify each file can be imported independently

### Step 2.4: Optimize File Sizes

**Handling files over 800 lines**:

```python
# Before: data_processor.py (1,000 lines)

# After:
# src/processing/
# ├── loader.py       (250 lines) - data loading
# ├── validator.py    (250 lines) - data validation
# ├── transformer.py  (250 lines) - data transformation
# └── exporter.py     (250 lines) - data export
```

**Handling classes over 450 lines**:

```python
# Before: class DataProcessor (600 lines)

# After:
class DataLoader:      # 200 lines
    """Handles data loading"""
    ...

class DataValidator:   # 200 lines
    """Handles data validation"""
    ...

class DataTransformer: # 200 lines
    """Handles data transformation"""
    ...
```

### Step 2.5: Create Package Files

#### Generate requirements.txt

```python
def generate_requirements(src_dir):
    """Generate requirements.txt from import statements"""
    imports = set()
    for file in find_python_files(src_dir):
        imports.update(extract_imports(file))

    # Exclude standard library
    external = filter_external_packages(imports)

    with open('requirements.txt', 'w') as f:
        for package in sorted(external):
            f.write(f"{package}\n")
```

#### Generate setup.py

```python
from setuptools import setup, find_packages

setup(
    name='your-project',
    version='0.1.0',
    packages=find_packages(),
    install_requires=[
        # sync with requirements.txt
    ],
)
```

#### Update README.md

```markdown
# Project Name

## Project Structure

```
src/
├── analysis/      # data analysis modules
├── processing/    # data processing modules
└── visualization/ # visualization modules
```

## Installation

```bash
pip install -r requirements.txt
```

## Usage

```python
from src.analysis import StructureAnalyzer
```
```

---

## Phase 3: SOLID Principle Verification and Application

### Goal
Invoke the solid-principles skill to verify and improve code quality.

### User Notification

```
Now using the **solid-principles skill** to verify and improve code quality.

solid-principles skill will:
✅ Automatically detect SOLID violations
✅ Suggest refactoring patterns
✅ Define Protocol/Interface
✅ Apply dependency injection
✅ Suggest layered structure
```

### Invoke solid-principles skill

**Note**: This phase is handled by the solid-principles skill.
The code-excellence skill receives results and proceeds to the next phase.

**Verification items**:
1. Single Responsibility Principle (SRP)
2. Open/Closed Principle (OCP)
3. Liskov Substitution Principle (LSP)
4. Interface Segregation Principle (ISP)
5. Dependency Inversion Principle (DIP)

**Expected output**:
```
SOLID verification results:

✅ Single Responsibility Principle: mostly compliant
⚠️ Open/Closed Principle: 3 violations found
⚠️ Dependency Inversion Principle: 5 violations found

Recommended refactoring:
1. Protocol definition needed for UserService
2. Change DatabaseConnection to be injected
3. Consider introducing Factory pattern
```

---

## Phase 4: Deduplication

### Goal
Find repeated code and extract it into common patterns.

### Step 4.1: Identify Duplicate Code

```python
# Example duplicate patterns

# File 1: loader_a.py
def load_data(path):
    with open(path, 'r') as f:
        data = json.load(f)
    return data

# File 2: loader_b.py
def load_json(filepath):
    with open(filepath, 'r') as f:
        content = json.load(f)
    return content

# File 3: parser.py
def read_json(file_path):
    with open(file_path, 'r') as f:
        result = json.load(f)
    return result
```

### Step 4.2: Extract Common Utilities

```python
# src/utils/file_io.py
def load_json(path: str) -> dict:
    """Load JSON file (common utility)"""
    with open(path, 'r') as f:
        return json.load(f)

# Used from other files
from src.utils.file_io import load_json

data = load_json('data.json')
```

### Step 4.3: Create Base Classes

```python
# Duplication: multiple Analyzer classes with similar structure

# Before
class StructureAnalyzer:
    def __init__(self, data):
        self.data = data
        self.results = {}

    def analyze(self):
        # analysis logic
        pass

    def get_results(self):
        return self.results

class NoiseAnalyzer:
    def __init__(self, data):
        self.data = data
        self.results = {}

    def analyze(self):
        # analysis logic
        pass

    def get_results(self):
        return self.results

# After: extract base class
class BaseAnalyzer:
    """Base class for all Analyzers"""

    def __init__(self, data):
        self.data = data
        self.results = {}

    def analyze(self):
        """Implemented by subclass"""
        raise NotImplementedError

    def get_results(self):
        return self.results

class StructureAnalyzer(BaseAnalyzer):
    def analyze(self):
        # structure analysis logic only
        pass

class NoiseAnalyzer(BaseAnalyzer):
    def analyze(self):
        # noise analysis logic only
        pass
```

### Step 4.4: Template Method Pattern

```python
class DataProcessor:
    """Template method pattern"""

    def process(self, data):
        """Common processing flow"""
        loaded = self.load(data)
        validated = self.validate(loaded)
        transformed = self.transform(validated)
        return self.export(transformed)

    def load(self, data):
        """Implemented by subclass"""
        raise NotImplementedError

    def validate(self, data):
        """Implemented by subclass"""
        raise NotImplementedError

    def transform(self, data):
        """Implemented by subclass"""
        raise NotImplementedError

    def export(self, data):
        """Implemented by subclass"""
        raise NotImplementedError
```

---

## Phase 5: Integration & Testing

### Goal
Integrate all changes and verify correct operation.

### Step 5.1: Create CLI Entry Point

```python
# cli.py
import argparse
from src.analysis import StructureAnalyzer
from src.processing import DataLoader
from src.visualization import Plotter

def main():
    parser = argparse.ArgumentParser(description='Data Analysis Tool')
    parser.add_argument('command', choices=['analyze', 'process', 'visualize'])
    parser.add_argument('--input', required=True)
    parser.add_argument('--output')

    args = parser.parse_args()

    if args.command == 'analyze':
        analyzer = StructureAnalyzer(args.input)
        results = analyzer.analyze()
        print(results)

    elif args.command == 'process':
        loader = DataLoader()
        data = loader.load(args.input)
        # ...

    elif args.command == 'visualize':
        plotter = Plotter()
        plotter.plot(args.input)

if __name__ == '__main__':
    main()
```

### Step 5.2: Validate Imports

```python
# test_imports.py
def test_all_imports():
    """Test that all imports work"""

    # Import main modules
    from src.analysis import StructureAnalyzer
    from src.processing import DataLoader
    from src.visualization import Plotter

    # Check circular dependencies
    import sys
    import importlib

    modules = [
        'src.analysis.structure_analyzer',
        'src.analysis.noise_analyzer',
        'src.processing.loader',
        'src.processing.transformer',
    ]

    for module in modules:
        try:
            importlib.import_module(module)
            print(f"✅ {module}")
        except ImportError as e:
            print(f"❌ {module}: {e}")
```

### Step 5.3: Functional Testing

```bash
# Test that basic functionality works
python cli.py analyze --input data.csv
python -m pytest tests/
```

### Step 5.4: Update Documentation

#### Architecture Document

```markdown
# Architecture.md

## Project Structure

```
src/
├── analysis/      # data analysis modules
│   ├── structure_analyzer.py  # structure analysis
│   ├── noise_analyzer.py      # noise analysis
│   └── comparison_analyzer.py # comparison analysis
├── processing/    # data processing modules
│   ├── loader.py      # data loading
│   └── transformer.py # data transformation
└── visualization/ # visualization modules
    └── plotter.py     # plotting
```

## Design Patterns Used

- **Repository Pattern**: data access layer
- **Factory Pattern**: object creation
- **Strategy Pattern**: algorithm selection

## SOLID Principles

All modules follow SOLID principles:
- Single Responsibility: Each class has one clear purpose
- Dependency Inversion: Depends on abstractions (Protocols)
```

#### Update Docstrings

```python
class StructureAnalyzer:
    """
    Class for performing structural analysis.

    This class analyzes structural patterns in data,
    providing statistical information and insights.

    Attributes:
        data: Data to analyze
        results: Analysis results

    Example:
        >>> analyzer = StructureAnalyzer(data)
        >>> results = analyzer.analyze()
    """
    ...
```

---

## Checklist: Verify Entire Refactoring Complete

### Phase 1: Analysis
- [ ] Project structure mapped
- [ ] File/class size analysis complete
- [ ] Preliminary SOLID check complete
- [ ] Code duplication analysis complete
- [ ] Improvement plan generated and user approved

### Phase 2: Structural Refactoring
- [ ] Directory structure created
- [ ] Files over 800 lines split
- [ ] Classes over 450 lines split
- [ ] All import paths updated
- [ ] `__init__.py` files created
- [ ] requirements.txt generated
- [ ] setup.py generated

### Phase 3: SOLID Verification
- [ ] solid-principles skill invoked
- [ ] SOLID violations fixed
- [ ] Protocol/Interface defined
- [ ] Dependency injection applied

### Phase 4: Deduplication
- [ ] Duplicate code identified
- [ ] Common utilities extracted
- [ ] Base classes created

### Phase 5: Integration & Testing
- [ ] CLI entry point created
- [ ] All import tests pass
- [ ] No circular dependencies
- [ ] Functional tests pass
- [ ] Documentation updated

### Final Verification
- [ ] All files < 800 lines
- [ ] All classes < 450 lines
- [ ] SOLID principles followed
- [ ] Duplicate code removed
- [ ] Tests pass
- [ ] Documentation complete

---

## Common Pitfalls

### 1. Missing import path updates
```python
# ❌ import not updated
from analysis import StructureAnalyzer

# ✅ updated import
from src.analysis import StructureAnalyzer
```

### 2. Circular dependencies
```python
# ❌ circular dependency
# a.py
from b import ClassB

# b.py
from a import ClassA

# ✅ solution: use common interface
# protocols.py
class InterfaceA(Protocol): ...

# a.py
from protocols import InterfaceA

# b.py
from protocols import InterfaceA
```

### 3. Missing __init__.py
```python
# ✅ __init__.py required in all packages
src/
├── __init__.py          # required!
├── analysis/
│   └── __init__.py      # required!
└── processing/
    └── __init__.py      # required!
```

### 4. Breaking existing functionality
```python
# ⚠️ Write tests before refactoring
def test_existing_functionality():
    """Verify existing functionality is preserved"""
    # Before and after refactoring should produce identical results
    pass
```

---

## Success Criteria

Verify successful completion of refactoring:

✅ **Structure**
- Logical directory structure
- All packages have `__init__.py`
- Clear module separation

✅ **Size**
- All files < 800 lines
- All classes < 450 lines
- Under 25000 tokens when read

✅ **Quality**
- SOLID principles followed
- Duplicate code removed
- Protocol/Interface defined

✅ **Functionality**
- All imports work
- No circular dependencies
- Existing functionality preserved

✅ **Documentation**
- README updated
- Architecture document
- Docstrings complete

Refactoring complete!
