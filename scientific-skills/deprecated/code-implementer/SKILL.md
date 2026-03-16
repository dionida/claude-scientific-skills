---
name: code-implementer
description: Tool for implementing use cases in a Fork repo based on P1.5 mapping document. (1) Mapping document → modification work plan, (2) Python project structure standard application, (3) ruff+mypy+pytest toolchain enforcement, (4) branch/commit rule management, (5) dependency conflict verification. Specialized for PyCharm+GitHub+Python environment. Dedicated to P2.
---

# Code Implementer — Dedicated to P2

Skill for executing modification work in Fork repo based on P1.5 mapping document.

## Execution Method
All tasks in this skill must be run as a subagent using the **Agent tool**.
Do not run directly; delegate the entire task to the Agent.

## Pipeline Position

```
P1.5 (code case survey) → [P2 Code Implement] → P3 (validation)
                              ↑
                    Takes mapping document + Fork repo as input
                    Integrates with solid-principles, git-workflow
```

## Prerequisites

- P1.5 mapping document (docs/reference_mapping.md) exists
- Fork repo is cloned
- upstream remote is configured

---

## Step 2-1: Environment Setup

### Python Project Structure Standard

```
project/
├── src/{package_name}/
│   ├── core/              # core logic (modification target)
│   ├── utils/             # utilities
│   └── analysis/          # analysis modules
├── tests/
│   ├── test_reference.py  # reference reproduction test
│   └── conftest.py
├── data/raw/ & processed/
├── results/reference/ & current/
├── docs/reference_mapping.md & logs/
├── pyproject.toml
└── requirements.txt
```

### pyproject.toml standard configuration

```toml
[tool.ruff]
line-length = 120
target-version = "py311"
select = ["E", "F", "W", "I", "N", "UP"]

[tool.mypy]
python_version = "3.11"
warn_return_any = true

[tool.pytest.ini_options]
testpaths = ["tests"]
addopts = "-v --tb=short"
```

---

## Step 2-2: Branch Creation & Work Plan

```
main → dev → exp/{name} → fix/{issue}
```

Decompose "modification required" items from mapping document into work units in dependency order.

---

## Step 2-3: Code Modification Principles

1. Preserve the working structure of the reference code → no unnecessary refactoring
2. Minimize changes → work on only one modification item at a time
3. Apply SOLID principles → only to newly written code
4. Add type hints → required for newly written/modified functions

### Modification Workflow

```
code modification → ruff check → mypy → pytest → commit
```

---

## Step 2-4: Commit Rules

```
[P2] feat: change substrate from xylose to ribose
[P2] test: add ribose conversion unit test
[P2] fix: resolve numpy version compatibility issue
```

---

## Step 2-5: Quality Gate

Run ruff, mypy, pytest with **3 Bash calls in parallel in a single message**:
```bash
# Bash 1        # Bash 2          # Bash 3
ruff check src/  mypy src/         pytest tests/
```

```
[Required]
✓ ruff check src/ → 0 errors
✓ mypy src/ → 0 errors
✓ pytest tests/ → basic tests pass
✓ All "modification required" items in mapping document checked (✓)
```

---

## Pre-check (Ask if uncertain)

Before starting work, if any of the following are unclear, **do not guess — ask the user**:
- Mapping document location and modification item scope
- Branch strategy (use existing branch vs. create new)
- Dependency version constraints (whether specific library versions are pinned)
- Test scope (all vs. only modification-related)

## Completion Checklist (Report when done)

When work is complete, cross-check mapping document "modification required" items one by one:
```
✅ Item 1: [modification content] — committed
✅ Item 2: [modification content] — committed
⬜ Item 3: [reason for incomplete]
Quality gate: ruff ✅ / mypy ✅ / pytest ✅
```

## Exit Conditions

Deliverables: modified code + passing quality gate + commit log → full run test in P3

## Skill Integrations

- Input: P1.5 (reference-surveyor), solid-principles, git-workflow-manager
- Output: → P3 (code-validator), → P5 (improvement-analyzer)
