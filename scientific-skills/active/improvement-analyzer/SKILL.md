---
name: improvement-analyzer
description: Tool for deriving improvements at cycle end. (1) Error/regression pattern analysis for P1-P4, (2) bottleneck identification, (3) upstream change verification, (4) cycle log generation (docs/logs/cycle-N.md), (5) next cycle optimization suggestions. Dedicated to P5.
---

# Improvement Analyzer — Dedicated to P5

Skill for analyzing error patterns at cycle end and improving the next cycle.

## Execution Method

Steps 1-3 involve file reading + analysis, so handle directly without agents.
Only upstream verification runs via Bash: `git fetch upstream && git log upstream/main..HEAD --oneline`.

## Workflow

```
Input data from all P1-P4 phases
    ↓
Step 1 + Step 2 + Step 3: run sequentially, directly
    ↓
Step 4: generate cycle log (docs/logs/cycle-N.md)
Step 5: improvement suggestions for next cycle
    ↓
Incorporate into next cycle P1 input
```

---

## Step 1: Error/Regression Pattern Analysis

Collect: P3 error logs, P4 verdict results, regression history, debug loop count.
Analyze: recurring error types, regression cause ratio (code vs. requirements), error-concentrated modules.

## Step 2: Bottleneck Identification

Compare each Phase's iteration count against expectations. Bottleneck if P3 debug >= 3 times or P4 regression >= 1 time.

## Step 3: Upstream Change Verification

```bash
git fetch upstream
git log upstream/main..HEAD --oneline
```

## Step 4: Generate Cycle Log

Record in `docs/logs/cycle-{N}.md`: full P1-P4 summary, unresolved errors, improvement notes.

## Step 5: Next Cycle Improvement Suggestions

Present specific improvements in Problem → Cause → Suggestion → Applicable Phase format.

---

## Pre-check (Ask if uncertain)

Before starting work, if any of the following are unclear, **do not guess — ask the user**:
- Scope of cycles to analyze (current cycle only? all?)
- Error log location
- Upstream repo URL/branch

## Completion Checklist (Report when done)

```
✅ Error/regression pattern analysis complete
✅ Bottleneck identification complete
✅ Upstream change verification complete
✅ Cycle log docs/logs/cycle-N.md generated
✅ N improvement suggestions derived
⬜ [List any missing items here]
```

## Exit Conditions

Save cycle log, write unresolved list, update requirements.txt, commit `[P5] log: cycle N complete`.

## Skill Integrations

- session-continuity (context preservation)
- research-discussion Record (discussion recording)
- git-workflow-manager (upstream tracking, file cleanup)
