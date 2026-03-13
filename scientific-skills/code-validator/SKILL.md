---
name: code-validator
description: Integrated code review and debugging tool. (1) Reference reproduction testing, (2) pytest execution and output verification, (3) PyCharm debugger-based error analysis, (4) scientific assert patterns, (5) fix→retest loop (max 3 rounds). Dedicated to P3.
---

# Code Validator — Dedicated to P3

Skill for managing test execution, error analysis, fixing, and retesting in a single loop.

## Core Principle

**Reference first, my code next.** Verify the original is not broken before testing my modifications.

## Execution Method

If Step 1 (reference test) and Step 2 (pytest) are independent, call 2 Bash commands **in parallel in a single message**.

## Workflow

```
P2 output input
    ↓
Step 1 + Step 2: Bash parallel execution
    ↓
Step 3: debug loop on error (max 3 rounds)
    ↓
Step 4: record results → P4 input
```

---

## Step 1: Reference Reproduction Test

Verdict: ✅ match → Step 2 / ⚠️ minor difference → record then Step 2 / ❌ mismatch → P2 regression

---

## Step 2: Scientific Assert Patterns

```python
assert 0.0 <= conversion_rate <= 1.0       # range check
assert result == pytest.approx(expected, rel=0.05)  # approximate value
assert np.isfinite(array).all()             # no NaN/Inf
assert abs(mass_in - mass_out) / mass_in < 0.01  # mass balance
```

### Silent Failure Pattern Detection (Required)

Must detect cases where `dict.get()` or None return silently hides missing data.

```python
# Dangerous: missing key → returns 0, no error/warning → bug hidden in charts/calculations
def _unit_capex(info_dict, key):
    u = info_dict.get(key)
    if u is None:
        return 0.0  # ← silent failure

# Safe: missing key → print warning
import warnings
def _unit_capex(info_dict, key):
    u = info_dict.get(key)
    if u is None:
        warnings.warn(f"Unit key '{key}' not found in info dict — returning 0", stacklevel=2)
        return 0.0
```

Or early failure with batch validation before entering loop:

```python
missing = [k for k in unit_keys if k not in info_dict]
assert not missing, f"Missing unit keys: {missing}"
```

**Applies to**: plot scripts, TEA result extraction, cost decomposition functions — all places using `info_dict.get()`.

---

## Step 3: Debug Loop (max 3 rounds)

| Category | Description | Response |
|----------|-------------|----------|
| A. Code bug | Type error, logic mistake | Fix within P3 |
| B. Data problem | Format mismatch, missing values | Fix within P3 |
| C. Dependency issue | Version conflict, API change | Fix within P3 |
| D. Environment issue | Path, permissions, memory | Fix within P3 |
| E. Design problem | Algorithm limit, structural flaw | **P2 regression** |

If exceeding 3 rounds, log unresolved errors and pass to P5.

---

## Step 4: Record Results

```
Reference reproduction: ✅/⚠️/❌
All tests: {passed}/{total}
Debug loops: {N} rounds
```

Commit: `[P3] fix: {error description} (fix N/3)`

---

## Pre-check (Ask if uncertain)

Before starting work, if any of the following are unclear, **do not guess — ask the user**:
- Which file/module to test
- What the reference baseline value is
- Tolerance range (rel=0.05? 0.01?)
- Whether to run specific tests only or all tests

## Completion Checklist (Report when done)

When work is complete, cross-check against user's original request item by item:
```
✅ Reference reproduction test: passed
✅ Full pytest run: 70/70
✅ Error fixes: 0 (no errors)
⬜ [List any missing items here]
```

## Exit Conditions

Normal → P4: execution results + error log
Unresolved → P5: unresolved error log + "needs analysis" tag

## Skill Integrations

- code-implementer (P2): receives code + tests as input
- reference-surveyor (P1.5): uses reference_baseline as reproduction standard
- research-discussion (P4): passes execution results for interpretation and comparison
