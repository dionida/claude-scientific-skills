---
name: agent-guardian
description: Skill for checking agent suitability. Auto-activates when writing/modifying skills. Operates with 2 agents — checker and modifier — to analyze SKILL.md files and add execution method directives.
license: Proprietary
---

# agent-guardian

Skill for checking agent suitability. Auto-activates when writing/modifying skills.
Operates with 2 agents: checker agent and modifier agent.

## Decision Criteria

### Agent Required (if any of the following apply)
- Parallel queries from multiple sources (PubMed, GitHub, DB, etc.)
- Large, long-running outputs (paper sections, comprehensive reviews)
- Context contamination concern (large intermediate results)
- Tasks requiring autonomous exploration/judgment
- Tasks involving modification of many files

### Agent Not Required (run directly)
- Interactive tasks requiring mid-process user confirmation
- Simple lookups/queries (single API call)
- Short, immediate tasks
- Tasks requiring user judgment during design

---

## Execution Method

**Must run 2 Agents sequentially:**

### Step 1 — [Checker Agent]

```
Purpose: Read all SKILL.md files and determine whether agents are needed

Tasks:
1. Collect all SKILL.md files under C:\Users\Jahyun\claude-scientific-skills\scientific-skills\
2. Read each SKILL.md (in parallel)
3. Classify by criteria:
   - needs_agent: [] (skills requiring Agent execution)
   - no_agent: []   (skills running directly)
   - already_set: [] (skills with execution method already specified)
4. Return classification results
```

### Step 2 — [Modifier Agent]

```
Purpose: Add execution method section to top of SKILL.md for needs_agent list

Content to add (at top of SKILL.md or just before first ## section):
---
## Execution Method
All tasks in this skill must be run as a subagent using the Agent tool.
Do not run directly; delegate the entire task to the Agent.
---

Do not modify no_agent list.
Do not modify already_set list.

Return list of modified files after work.
```

---

## Completion Report

```
[agent-guardian complete]
- Total skills analyzed: N
- Agent required → modified: N
  - skill-a, skill-b, ...
- Direct execution maintained: N
- Already configured: N
```
