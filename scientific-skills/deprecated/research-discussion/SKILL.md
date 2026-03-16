---
name: research-discussion
description: Tool for discussing and recording research results. Used for (1) interpreting and discussing experimental results, (2) comparative analysis against literature, (3) structuring the logic of a manuscript Discussion section, (4) recording and tracking discussion history. For research meetings, lab meetings, and manuscript writing.
---

# Research Discussion

Skill for interpreting experimental results, conducting research discussions, and recording discussion history.

## Core Functions

1. **Result Interpretation** — Analyzing and interpreting the meaning of experimental data
2. **Comparative Analysis** — Comparing with literature data and discussing differences
3. **Logic Structuring** — Designing logical flow for Discussion section writing
4. **Discussion Recording** — Recording discussion content, conclusions, and follow-up tasks
5. **Chain Mode** — Pipeline that auto-chains interpretation → fact-check → comparison → structuring

## Workflow

```
Analyze user request
    ↓
Determine mode: [Interpret] / [Compare] / [Structure] / [Record] / [Chain]
    ↓
├─ Single mode: run selected mode
└─ Chain mode: Interpret → Fact-check (research-assistant) → Compare → Structure auto-chained
    ↓
When fact verification needed → auto-call research-assistant for fact-check
    ↓
Execute & save to persistent storage
    ↓
Can integrate with experiment history (experiment-manager)
```

### Auto Mode Switching Rules

During a discussion, mode switches automatically when these conditions are met:

| Current Mode | Switch Condition | Switch To |
|-------------|-----------------|----------|
| Interpret | Doubt about accuracy of a number/claim during interpretation | → Fact-check (research-assistant) |
| Interpret | After interpretation, "What does the literature say?" | → Comparative Analysis |
| Compare | Literature value discrepancy found during comparison | → Fact-check (research-assistant) |
| Compare | After comparison, "How do I write this for a paper?" | → Logic Structuring |
| Structure | Insufficient evidence found while writing Discussion | → Fact-check (research-assistant) |
| All modes | Session end | → Record (auto-save) |

---

## Mode 1: Result Interpretation (Interpret)

### Trigger
- "How should I interpret this result?" (→ mechanism/context-focused interpretation)
- "What does this data mean?"
- "Why did this result occur?" (→ Interaction Matrix-based analysis)

> **Branching criterion** (see COMMONS.md): Mechanism/context/literature-centered interpretation goes here (M1); data/trendline/statistics-centered analysis goes to SKILL-1 M6.

### Execution Procedure

1. **Verify data**: Understand the experimental results provided by the user
2. **Gather context** (required): Check checklist below → ask user about any missing items
3. **Present interpretation**: Present possible interpretations with supporting evidence
4. **Suggest further validation**: Propose additional experiments to confirm interpretation

### Required Context Checklist

**Before** interpreting, **always** verify the following. Do not assume; ask the user for any missing items.

```
[Required items]
├─ Reaction temperature: ___°C
├─ pH / buffer type and concentration: ___
├─ Reaction time: ___ h
├─ Substrate type and concentration: ___
├─ Enzyme type and concentration (per enzyme): ___
├─ Cofactors/co-substrates (ATP, NAD⁺, metal ions, AcP, etc.): ___
├─ Reaction volume/scale: ___
└─ Past history: query storage (exp:log, disc:session)

[Optional items — when applicable]
├─ Oxygen conditions (aerobic/anaerobic): ___
├─ Enzyme source (strain/recombinant): ___
├─ Purification level (crude/purified): ___
└─ Analytical method (HPLC, UV, etc.): ___
```

**Principle**: Without knowing temperature, pH, and substrate/enzyme concentrations, interpretation accuracy degrades significantly. Do not assume.

### Result Interpretation Output Format

```
═══════════════════════════════════════════════════
           Result Interpretation
═══════════════════════════════════════════════════
Experiment: [experiment title/ID]
Observed results: [observed results]

──────────────────────────────────────────────────
Interpretation 1 (most likely) ★★★
──────────────────────────────────────────────────
Explanation: [interpretation]
Evidence:
├─ [evidence 1 - data-based]
├─ [evidence 2 - literature-based]
└─ [evidence 3 - mechanism-based]
How to verify: [how to verify]

──────────────────────────────────────────────────
Interpretation 2 (alternative) ★★☆
──────────────────────────────────────────────────
Explanation: [alternative interpretation]
Evidence: [evidence]
How to verify: [how to verify]

──────────────────────────────────────────────────
Excluded possibilities
──────────────────────────────────────────────────
├─ [excluded possibility 1]: [why excluded]
└─ [excluded possibility 2]: [why excluded]

Conclusion & Recommendations:
[summary and recommended next steps]
═══════════════════════════════════════════════════
```

### Biotechnology Experiment Interpretation Checklist

**Basic items:**
- **Enzyme reactions**: Causes of conversion change (substrate inhibition, product inhibition, pH shift, enzyme inactivation)
- **Whole-cell catalysis**: Cell viability, permeability, metabolic competition, toxicity effects
- **HPLC analysis**: Peak changes, retention time shifts, new peaks, quantitative changes
- **Protein expression**: Expression level, solubility, activity, folding

### Reaction System Substance Interaction Analysis (Interaction Matrix)

During interpretation, systematically scan **all interactions between substances** in the reaction system. Do not search for a single cause; always consider combined effects between substances.

**Analysis procedure:**
```
Step 1: List all substances in the reaction system
  ├─ substrate
  ├─ product
  ├─ enzyme(s) — each individually
  ├─ cofactors/co-substrates (ATP, NAD⁺, AcP, PEP, etc.)
  ├─ metal ions (Mg²⁺, Mn²⁺, Co²⁺, etc.)
  ├─ buffer components
  └─ other additives

Step 2: Build interaction matrix (5 categories below)

Step 3: Evaluate time dependence — as the reaction progresses,
        composition changes → interactions change
```

**Category 1: Chemical stability / degradation**
```
Is each substance stable under reaction conditions (temperature, pH, metal ions)?
├─ Spontaneous hydrolysis: AcP, sugar phosphate, ATP, etc.
│  · AcP: half-life several hours at neutral pH, accelerated by Mg²⁺ and heat
│  · Sugar phosphate: hydrolysis accelerated at acidic pH
│  · ATP: relatively stable with Mg²⁺, degrades at high temperature
├─ Isomerization/racemization: sugar epimerization, amino acid racemization
├─ Oxidation: metal-catalyzed oxidation, air-contact oxidation (DTT, thiols, etc.)
└─ Metal ion facilitation/inhibition: Mg²⁺ promotes AcP hydrolysis,
   Ca²⁺ stabilizes enzyme structure, etc.
```

**Category 2: Substance-enzyme non-enzymatic modification**
```
Do substances in the reaction system chemically modify the enzyme?
├─ Acetylation: AcP, AcCoA → non-enzymatic acetylation of Lys ε-amino group
│  · Irreversible inactivation if active site Lys is modified
│  · No deacetylase in vitro → accumulation
│  · AcP binds directly to phosphate binding site → substrate competition + acetylation
├─ Phosphorylation: AcP → His, Asp residue phosphorylation
├─ Glycation: sugar, sugar phosphate → Schiff base with Lys
├─ Oxidative modification: H₂O₂, ROS → Cys, Met oxidation
└─ Chelation: EDTA, citrate removes essential metal ions → inactivation
```

**Category 3: Substance-substance direct reaction / solubility**
```
Do substances react non-enzymatically with each other or precipitate?
├─ Metal-phosphate precipitation: Mg²⁺/Ca²⁺ + Pi → insoluble phosphate salt
│  · As Pi accumulates during reaction, metal ions sequestered → enzyme activity decreases
├─ Metal-substrate chelation: sugar phosphate + metal ions → chelation
│  · Effective substrate concentration decreases
├─ Non-enzymatic substrate-substrate reaction: sugar + amine → Maillard browning
│  · Consider in long-time, high-temperature reactions
├─ pH change induction: acetate accumulation → pH decrease
│  · Significant with weak buffer
└─ Solubility limit: high concentration substrate/product → precipitation
   · Sugar phosphate, cofactor crystallization
```

**Category 4: Inhibition**
```
Does a substance directly inhibit an enzyme?
├─ Substrate inhibition: high substrate concentration paradoxically decreases activity
├─ Product inhibition: product binds to active site
├─ Cofactor byproduct inhibition: ADP competes with ATP binding site,
│  NAD⁺/NADH ratio change
├─ Non-competitive/uncompetitive inhibition: allosteric site binding
│  · ATP, PEP, OAA, etc. may have allosteric effects
├─ Reverse reaction equilibrium: product accumulation in reversible reactions → equilibrium reversal
│  · XylA (xylose ⇌ xylulose), AckA (AcP+ADP ⇌ ATP+acetate)
└─ Dead-end inhibition: substrate analogue occupies active site
```

**Category 5: Time-dependent changes**
```
How does the interaction pattern change as the reaction progresses?
├─ Early (0-30 min): substrate sufficient, cofactor stable → normal reaction
├─ Mid (30 min-2 h): AcP hydrolysis begins, acetylation accumulates,
│  acetate accumulates, pH change begins
├─ Late (2 h+): cofactor depletion, enzyme modification saturated,
│  equilibrium reached, precipitate may form
└─ Key questions per time point:
   · "Which substance is depleted/degraded first?"
   · "Which byproduct accumulates fastest?"
   · "What new interactions arise over time?"
```

### Interaction Matrix Example

```
        │ XylA  │ XylB  │ AckA  │Xylose │ Xu5P  │ AcP   │ ATP   │ Mg²⁺  │Acetate
────────┼───────┼───────┼───────┼───────┼───────┼───────┼───────┼───────┼────────
XylA    │   —   │       │       │substr │       │acetyl-│       │cofac- │
        │       │       │       │       │       │ation  │       │tor req│
XylB    │       │   —   │       │       │product│acetyl-│substr │cofac- │
        │       │       │       │       │       │ation  │       │tor req│
AckA    │       │       │   —   │       │       │substr │product│       │product
        │       │       │       │       │       │       │       │       │rev.rxn
AcP     │acetyl.│acetyl.│substr │       │       │spont. │       │degrad │
        │       │       │       │       │       │hydrol.│       │accel. │
Mg²⁺   │req.   │req.   │       │       │chelate│degrad │stabil.│   —   │
        │       │       │       │       │poss.  │accel. │       │       │
```

### Application Rules

1. **Always apply**: All in vitro experiments with 3+ substances in the reaction system
2. **Simplified**: Single-enzyme reactions — check Categories 2 and 4 only
3. **Full application**: Multi-enzyme cascades, reactions with ATP regeneration systems
4. **Time axis required**: If reaction arrest or velocity change is the problem, always do Category 5
5. **Search keywords**: If interaction suspected: `{substanceA} {substanceB} inhibition OR inactivation OR stability OR interaction`

---

## Mode 2: Comparative Analysis (Compare)

### Trigger
- "Compare with the literature" (→ my results vs. literature data)
- "How is it different from other studies?"
- "Is this yield high?"

> **Branching criterion** (see COMMONS.md): Comparison against literature goes here (M2); comparison between your own experiments goes to SKILL-1 M7.

### Execution Procedure

1. **Set comparison targets**: User results + literature data
2. **Literature search**: Find reported results for similar systems (web_search)
   - Basic search: {enzyme name} + {reaction/substrate} + {condition keywords}
   - **Interaction search** (when risks identified in Interaction Matrix):
     `{substanceA} {substanceB} inhibition OR inactivation OR stability OR interaction`
     e.g. "acetyl phosphate xylulokinase inactivation"
     e.g. "magnesium phosphate precipitation enzyme cascade"
3. **Generate comparison table**: Systematic comparison by condition and outcome
4. **Analyze differences**: Discuss causes of differences (including chemical interactions)

### Comparative Analysis Output Format

```
═══════════════════════════════════════════════════
           Comparative Analysis
═══════════════════════════════════════════════════
Comparison item: [what is being compared]

Comparison table:
──────────────────────────────────────────────────
              | This study  | (Author1, Year) | (Author2, Year)
──────────────────────────────────────────────────
Enzyme        | [enzyme]    | [enzyme]        | [enzyme]
Substrate     | [sub]       | [sub]           | [sub]
Temperature   | [temp]      | [temp]          | [temp]
pH            | [pH]        | [pH]            | [pH]
Time          | [time]      | [time]          | [time]
Conversion    | [conv]      | [conv]          | [conv]
Yield         | [yield]     | [yield]         | [yield]
──────────────────────────────────────────────────

Difference analysis:
├─ Advantages: [what's better and why]
├─ Disadvantages: [what's worse and why]
└─ Causes of difference: [possible reasons]

Significance:
[academic/practical significance of these results]

Improvement potential:
[how better results could be obtained]
═══════════════════════════════════════════════════
```

---

## Mode 3: Logic Structuring (Structure)

### Trigger
- "How should I write the Discussion?"
- "Help me structure the discussion"
- "Organize the results so I can put them in a paper"

### Discussion Logic Structure

```
═══════════════════════════════════════════════════
           Discussion Logic Structure
═══════════════════════════════════════════════════

1. Key Finding Summary (Opening Statement)
   "In this study, [main finding] was demonstrated."

2. Result Interpretation
   ├─ Significance of main result 1
   │   ├─ Data evidence
   │   └─ Mechanistic explanation
   ├─ Significance of main result 2
   └─ Connections between results

3. Comparison with Literature
   ├─ Consistent reports: (Author, Year) — DOI link
   ├─ Inconsistent reports: (Author, Year) → cause of difference — DOI link
   └─ Distinguishing features of this study

4. Contribution & Significance
   ├─ Academic contribution: [contribution]
   ├─ Practical significance: [practical impact]
   └─ Extension of existing knowledge: [how this extends knowledge]

5. Limitations
   ├─ Experimental limitations: [limitations]
   └─ Interpretive limitations: [caveats]

6. Future Directions
   ├─ Short-term tasks: [immediate next steps]
   └─ Long-term goals: [long-term goals]

7. Concluding Statement
   [1-2 sentence key message]

──────────────────────────────────────────────────
Logic flow check:
├─ Do paragraphs connect naturally? [Y/N]
├─ Are all main results discussed? [Y/N]
├─ No over-interpretation? [Y/N]
└─ Is the conclusion supported by data? [Y/N]
═══════════════════════════════════════════════════
```

---

## Mode 4: Discussion Recording (Record)

### Trigger
- "Record today's discussion"
- "Show me the discussion history"
- "What did we discuss last time?"

### Persistent Storage Structure

**Key structure:**
- `disc:session:{date}:{id}` — discussion session record
- `disc:conclusion:{topic}` — conclusions by topic
- `disc:action:{date}` — action items
- `disc:index` — full discussion index

### Discussion Session Record Format

```json
{
  "id": "DISC-2026-001",
  "date": "2026-02-14",
  "topic": "Analysis of reduced L-ribose conversion efficiency",
  "participants": "lab meeting",
  "related_experiments": ["EXP-2026-001", "EXP-2026-002"],
  "discussion_points": [
    {
      "point": "pH shift is the primary cause of conversion decrease",
      "evidence": "pH 7.5→6.8 shift observed",
      "consensus": "agreed",
      "action": "Test increasing buffer concentration 50→100 mM"
    },
    {
      "point": "Possible enzyme stability issue",
      "evidence": "60% activity decrease after 24 hours",
      "consensus": "needs further confirmation",
      "action": "Plan thermostability measurement experiment"
    }
  ],
  "conclusions": [
    "pH maintenance is the top priority issue",
    "Enzyme stability judged as a secondary factor"
  ],
  "action_items": [
    {
      "task": "Buffer concentration increase experiment",
      "assignee": "self",
      "deadline": "2026-02-18",
      "status": "pending"
    }
  ],
  "next_meeting": "2026-02-21"
}
```

### Discussion History Query

**Query types:**
- **Full list**: Chronological list of discussion sessions
- **By topic**: All discussions related to a specific topic
- **Action items**: List of incomplete action items
- **Experiment link**: All discussions related to a specific experiment

### Discussion History Summary

```
═══════════════════════════════════════════════════
           Discussion History Summary
═══════════════════════════════════════════════════
Period: [start] ~ [end]
Total sessions: [N]

Key conclusion evolution:
├─ [date]: [conclusion 1]
├─ [date]: [conclusion 2 - revised]
└─ [date]: [conclusion 3 - final]

Incomplete action items:
├─ [task 1] — deadline: [deadline] — status: [status]
└─ [task 2] — deadline: [deadline] — status: [status]

Key decision records:
├─ [decision 1]: [rationale]
└─ [decision 2]: [rationale]
═══════════════════════════════════════════════════
```

---

## Mode 5: Chain Mode (Chain)

### Trigger
- "Do everything from interpreting results to Discussion all at once"
- "Full analysis for the paper"
- "Comprehensive analysis of this data"
- When "chain" or "pipeline" is explicitly mentioned

### Execution Procedure (Automated Pipeline)

```
[Step 1] Result Interpretation (Interpret)
    │  User data → present interpretation
    │
    ▼ Auto-trigger when numbers/claims found during interpretation
[Step 2] Fact Verification (Fact-Check → integrate with research-assistant)
    │  Cross-validate numbers/conditions mentioned in interpretation against literature
    │  Call research-assistant's fact-check mode
    │  Result: ✅ Confirmed / ⚠️ Partially confirmed / ❌ Inconsistent
    │
    ▼ With verified data
[Step 3] Comparative Analysis (Compare)
    │  Create comparison table from literature gathered in fact-check + additional searches
    │
    ▼ Based on comparison results
[Step 4] Logic Structuring (Structure)
    │  Generate 7-step Discussion structure
    │  Execute logic flow checklist
    │
    ▼ Automatic
[Step 5] Recording (Record)
    │  Save full chain results to persistent storage
    └→ Save with key disc:chain:{date}:{id}
```

### Chain Mode Output Format

```
═══════════════════════════════════════════════════
           Comprehensive Analysis Report (Chain Mode)
═══════════════════════════════════════════════════
Experiment: [experiment title/ID]
Analysis date: [date]
Pipeline: Interpret → Fact-check → Compare → Structure

──────────────────────────────────────────────────
STEP 1. Result Interpretation
──────────────────────────────────────────────────
[Interpretation results — follow Mode 1 format]

──────────────────────────────────────────────────
STEP 2. Fact Verification
──────────────────────────────────────────────────
Item 1: [claim/value]
  Verdict: ✅/⚠️/❌
  Evidence: (Author, Year) — DOI link
Item 2: [claim/value]
  Verdict: ✅/⚠️/❌
  Evidence: (Author, Year) — DOI link

──────────────────────────────────────────────────
STEP 3. Comparative Analysis
──────────────────────────────────────────────────
[Comparison table + difference analysis — follow Mode 2 format]

──────────────────────────────────────────────────
STEP 4. Discussion Structure
──────────────────────────────────────────────────
[7-step logic structure — follow Mode 3 format]

──────────────────────────────────────────────────
Overall Conclusion
──────────────────────────────────────────────────
[Key conclusions derived from full pipeline]
[Incorporating confirmed/corrected items from fact-check]

References
──────────────────────────────────────────────────
[APA 7th, DOI required]
═══════════════════════════════════════════════════
```

### Fact-check Auto-invoke Rules

In Chain Mode, research-assistant's fact-check mode is auto-invoked when:

1. **Numeric verification**: When specific numbers (conversion rate, Km, kcat, temperature, pH, etc.) are mentioned during interpretation
2. **Condition verification**: When claims like "enzyme X is optimal under condition Y" appear
3. **Mechanism verification**: Checking whether a proposed mechanistic explanation has literature support
4. **Comparative data verification**: Confirming accuracy of literature values used in comparative analysis

**Fact-check invocation process:**
```
Detect item needing verification during interpretation/comparison
    ↓
Call research-assistant fact-check mode
    ├─ web_search: "{keyword} site:pubmed.ncbi.nlm.nih.gov"
    ├─ Cross-validate with at least 2 independent sources
    └─ Verdict: ✅ Confirmed / ⚠️ Partially confirmed / ❌ Inconsistent
    ↓
Feed verdict back to current mode
    ├─ ✅ → continue as-is
    ├─ ⚠️ → note condition differences and continue
    └─ ❌ → revise interpretation/comparison and continue
```

### Persistent Storage (Chain Mode only)

**Key structure:**
- `disc:chain:{date}:{id}` — full chain mode results
- `disc:chain:factcheck:{date}:{id}` — fact-check results within chain

**Stored data:**
```json
{
  "id": "CHAIN-2026-001",
  "date": "2026-02-14",
  "experiment_id": "EXP-2026-001",
  "pipeline": ["interpret", "factcheck", "compare", "structure"],
  "interpret_result": { ... },
  "factcheck_result": {
    "items_checked": 3,
    "confirmed": 2,
    "partial": 1,
    "rejected": 0,
    "details": [ ... ]
  },
  "compare_result": { ... },
  "structure_result": { ... },
  "conclusion": "...",
  "references": [ ... ]
}
```

---

## Skill Integrations

> See **COMMONS.md** for detailed integration flowcharts, key mappings, and trigger branching rules.

### Integration points for this skill
- experiment-hub experiment results (exp:log) → interpretation (M1) input
- Numbers/claims in interpretation/comparison → auto-call research-assistant fact-check
- Chain Mode (M5) Step 2 inserts fact-check automatically
- Action items (disc:action) → experiment-hub protocol generation
- Discussion conclusions → research-assistant additional literature search
- Discussion structuring (M3) results (disc:conclusion) → pass to manuscript-writer Discussion draft
- When logic error found in manuscript-writer error check (ms:errlog) → create action item in disc:action

### Asana Integration (team-dashboard integration)

**Auto briefing at discussion start:**
```
Discussion starts → detect "team member to discuss today" (name/project mention)
    ↓
Call team-dashboard M1 → summary of that member's status
    ├─ Overdue tasks (🔴)
    ├─ Due this week (🟡)
    └─ In-progress task list
    ↓
Include in discussion context
```

**Auto reference during Interpretation (M1):**
```
Team member name/project mentioned during interpretation
    → auto-call team-dashboard M3 (cross-reference)
    → search related tasks in Asana + extract experiment conditions/results from notes
    → reference related protocols from Methods & maintenance
```

**Action items → auto-create Asana task:**
```
disc:action derived
    → team-dashboard M5 (deadline recommendation) → determine complexity + check member workload
    → after user confirmation: asana_create_task(project_id, name, assignee, due_on, notes)
```

**Asana task output rules (required):**
- When mentioning task/subtask names, **always** output as `[task_name](permalink_url)` markdown link
- Do not use GID alone or quoted text only
- If permalink_url not available: use `https://app.asana.com/0/0/{gid}/f` format
- Always include `permalink_url` in opt_fields

**Asana team management project integration:**
```
Workspace: Ribose team (GID: 1202946172929462)
Team management project: GID 1213473127047670
    → Manage per-member status tracking tasks
    → Auto-record discussion action items
```

**Additional key connections:**
```
disc:action → asana_task:{task_gid}     (action → Asana task link)
disc:session → team-dashboard:briefing  (session start → briefing data)
```

### manuscript-writer Integration Details

**Structuring (M3) → pass to manuscript Discussion:**
```
M3 complete → 7-step structure saved in disc:conclusion:
├─ Key finding summary
├─ Result interpretation + evidence
├─ Literature comparison
├─ Contribution & significance
├─ Limitations
├─ Future directions
└─ Conclusion
    ↓
manuscript-writer queries this and generates Discussion draft in journal style
```

**Error feedback loop:**
```
manuscript-writer S3 (cross-validation)
  → Claim-Evidence inconsistency found
  → recorded in ms:errlog
  → passed to disc:action
  → research-discussion re-discusses that Claim
```

---

## Discussion Guidelines

### Question Framework
When interpreting results, consider these questions in order:

1. **What**: What was observed?
2. **Why**: Why did this result occur?
3. **So what**: Why does this matter?
4. **What if**: What if conditions had been different?
5. **What next**: What should be done next?

### Critical Thinking Checklist
- Have we mistaken correlation for causation?
- Is the comparison with controls appropriate?
- Is reproducibility ensured?
- Have alternative explanations been sufficiently considered?
- Does the data adequately support the conclusions?

---

## Citation Rules

> See **COMMONS.md** for detailed citation style (APA 7th).

**Discussion-specific citation examples:**
- Result interpretation: "A similar decrease in conversion has been reported due to substrate inhibition (Kim et al., 2023)."
- Comparative analysis: "Park & Lee (2024) reported 92% conversion at pH 8.0 with the same enzyme."

---

## Notes

> See **COMMONS.md** for common notes.

- In Chain Mode, limit fact-checking to at most 5 key items (tool call efficiency)
- Apply the Interaction Matrix to all in vitro experiments with 3+ substances in the reaction system
