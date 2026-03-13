First read the ~/.claude/commands/research-commons.md file and familiarize yourself with the common rules (citation style, Storage key system, skill integration, trigger branching), then execute the skill below.

---
name: manuscript-writer
description: Academic manuscript writing, proofreading, and research support tool. Use when (1) analyzing manuscript structure and logic flow, (2) checking grammar, terminology, abbreviations, figure/table references, formatting errors, (3) searching literature and managing references, (4) writing cover letters, highlights, or reviewer responses, (5) checking equations and cross-section connectivity. Supports journal-specific styles (Nature, Angewandte, Elsevier, ACS). Integrates with experiment-hub, research-discussion, research-assistant via commons.
---

# Manuscript Writer

Academic manuscript research, writing, and proofreading skill.

> Common citation rules, Storage key system, and integration flow: see **COMMONS.md**.

## Execution Method
All tasks in this skill must be run as a subagent using the **Agent tool**.
Do not run directly; delegate the entire task to the Agent.

## Workflow

```
Step 1: Initial Analysis & Structure
    ↓
Step 2: Section-by-Section Error Check
    ↓
Step 3: Cross-Section Connectivity Check
```

## Step 1: Initial Setup & Analysis

### 1.1 Ask Target Journal
Before analysis, ask user for target journal to load appropriate style guide.

### 1.2 Analyze Manuscript Structure
Read provided file/text and generate structure report:

```
═══════════════════════════════════════════════════
           MANUSCRIPT STRUCTURE ANALYSIS
═══════════════════════════════════════════════════

1. BASIC INFO
   ├─ Title: [title]
   ├─ Target Journal: [journal]
   └─ Manuscript Type: [Research Article / Review / Letter]

2. ABSTRACT SUMMARY
   ├─ Background: [1-2 sentences]
   ├─ Objective: [research aim]
   ├─ Methods: [key methods]
   ├─ Results: [main findings]
   └─ Conclusion: [conclusion]

3. LOGIC FLOW
   Problem/Gap → Hypothesis → Approach → Findings → Impact

4. SECTION BREAKDOWN
   ├─ Introduction: [gap, objective]
   ├─ Methods: [key techniques]
   ├─ Results: [findings with figures]
   └─ Discussion: [interpretation, comparison]

5. KEY CLAIMS & EVIDENCE
   [Claim] ↔ [Supporting Figure/Table]

6. FIGURES & TABLES OVERVIEW
   [List all with brief description]

7. NOVELTY STATEMENT
   [One sentence summary of contribution]
═══════════════════════════════════════════════════
```

## Step 2: Section-by-Section Error Check

Analyze each section separately. Report errors by category:

### Error Categories

**[GRAMMAR]**
- Subject-verb agreement
- Tense consistency (Methods: past, Results: past, Discussion: present/past)
- Articles (a/an/the)
- Prepositions
- Parallel structure
- **Avoid nominalizations** (use strong verbs)
  - ❌ Estimate → Estimation | ✅ "We estimated" not "Estimation was performed"
  - ❌ Decide → Decision | ✅ "We decided" not "Decision was made"
  - ❌ Confirm → Confirmation | ✅ "We confirmed" not "Confirmation was carried out"
  - ❌ Correlate → Correlation | ✅ "The data correlated" not "Correlation was observed"

**[TERMINOLOGY & ABBREVIATION]**
- First use: full name (abbreviation) format
  - Example: D-glyceraldehyde 3-phosphate (D-GAP)
- Define separately in Abstract and main text
- Consistent abbreviation (D-GAP, not GAP or d-GAP)
- Enzyme: regular for protein, italic for gene
- Species: E. coli after first full mention

**[SOFTWARE PACKAGE NAME]** ← Check when writing Software Availability / Methods section
- Official notation standard (PyPI/official documentation takes priority):
  | Package | Official notation | Note |
  |---------|-----------------|------|
  | SciPy | `SciPy` | uppercase S, P |
  | LMFIT | `LMFIT` | all caps (lmfit ❌) |
  | SALib | `SALib` | SA uppercase, Lib lowercase |
  | NumPy | `NumPy` | uppercase N, P |
  | pandas | `pandas` | all lowercase (even at start of sentence!) |
  | Matplotlib | `Matplotlib` | only M uppercase (matplotlib ❌) |
  | statsmodels | `statsmodels` | all lowercase |
  | openpyxl | `openpyxl` | all lowercase |
  | XlsxWriter | `XlsxWriter` | X, W uppercase |
- Eponymous methods: `Sobol method` (OK) / `Sobol' method` (includes Russian palatalization mark, precise) / `Sobol's method` (informal, not recommended)
- Cross-check software names for consistency between Main and SI

**[REFERENCE]**
- Space before reference: "reported [1]." or "reported [1],"
- No duplicate references
- All claims need supporting references
- Check journal format: [1] or (1) or superscript

**[FIGURE/TABLE/SCHEME]**
- Sequential numbering (Figure 1 → 2 → 3)
- Mention order = number order
- All figures mentioned in text
- Lowercase subpanel: Figure 1a, Figure 1b
- SI format: Figure S1
- Caption bold pattern (ACS/JACS): **"Figure X."** number only bold, remaining caption text is plain
  - ❌ Entire caption bold, mixed bold for number and caption are both errors
  - No leading space before caption

**[BOLD CONSISTENCY]** ← Additional check for ACS/JACS docx
- Reference year bold (e.g., **2024**) → ACS style normal, no correction needed
- Spaces in body text that appear as double spaces → likely equation variable field object gap, not a real error
- Inline section reference bold (e.g., "as described in the **Analytical methods** section") → informal JACS allowance but italic recommended; check consistency
- Author contributions initials bold (e.g., **J.H.L.**) → JACS normal
- Accidentally bold sentences in body text → possible tracked changes remnant, needs verification

**[FORMATTING]**
- Number + unit spacing: 10 mM, 50 °C, 100 rpm
- Percentage: 50% (no space)
- Range: en-dash 10–20 (not hyphen 10-20)
- Temperature: 25 °C
- pH: pH 7.0
- Time: 24 h, 30 min, 60 s
- Decimal: 0.1 (not .1)

**[EQUATION]**
- Sequential numbering: Eq. 1, Eq. 2
- All equations referenced in text
- All variables defined at first use
- Unit consistency

**[COMPLEXITY]**
- Sentence length (break if >40 words)
- Remove unnecessary modifiers
- One paragraph = one topic

### Section Error Report Format

```
═══════════════════════════════════════════════════
         SECTION ERROR REPORT: [SECTION NAME]
═══════════════════════════════════════════════════

[GRAMMAR]
├─ Line X: [error] → [correction]
└─ Line Y: [error] → [correction]

[TERMINOLOGY & ABBREVIATION]
├─ Line X: [error] → [correction]
└─ Line Y: [error] → [correction]

[REFERENCE]
...

[FIGURE/TABLE/SCHEME]
...

[FORMATTING]
...

[EQUATION]
...

[COMPLEXITY]
...

───────────────────────────────────────────────────
Summary: X errors found
  Grammar: X | Terminology: X | Reference: X
  Figure: X | Formatting: X | Equation: X | Complexity: X
═══════════════════════════════════════════════════
```

Analyze in order:
1. Abstract
2. Introduction
3. Methods
4. Results
5. Discussion
6. Conclusion
7. Supplementary Information

## Step 3: Cross-Section Connectivity Check

After all sections analyzed, check connectivity:

```
═══════════════════════════════════════════════════
           CROSS-SECTION CONNECTIVITY CHECK
═══════════════════════════════════════════════════

[LOGIC FLOW]
├─ Introduction gap → Methods approach connection
├─ Methods technique → Results data presence
└─ Results findings → Discussion interpretation

[TERMINOLOGY CONSISTENCY]
├─ Same abbreviations across all sections
└─ Enzyme/compound names consistent

[FIGURE/TABLE CROSS-CHECK]
├─ All figures referenced in appropriate sections
├─ SI figures referenced in main text
└─ No orphan figures/tables

[CLAIM-EVIDENCE ALIGNMENT]
├─ All claims have supporting data
└─ No unsupported conclusions

[ABSTRACT ↔ MAIN TEXT]
├─ Numbers match (yield, conversion, etc.)
└─ Conclusions align

[SI ↔ MAIN TEXT]
├─ Data consistency
└─ All SI items referenced

───────────────────────────────────────────────────
Connectivity Score: X/Y passed
Critical Issues: X
═══════════════════════════════════════════════════
```

## Additional Features

### Cover Letter
Journal-specific cover letter generation.

### Highlights (Elsevier)
- 3-5 bullet points
- Max 85 characters each

### Revision Support
- Point-by-point response format
- Track changes guidance

### Literature Search
- Keyword-based search (5-100 papers)
- Filter: recent + high-citation + preprint
- Gap analysis support

## Journal Style References

Supported journal styles:
- Nature
- Angewandte Chemie
- Elsevier journals
- ACS journals

---

## Skill Integrations

> See **COMMONS.md** for detailed integration flowcharts, key mappings, and trigger branching rules.

### Input integrations (other skills → manuscript-writer)

| Source | Target | Purpose |
|--------|--------|---------|
| `disc:conclusion` | Discussion section draft | Convert structured discussion into manuscript Discussion |
| `research:references` | References section | Convert collected references to journal format |
| `exp:result` | Results section description | Accurately describe experimental data/conditions |
| `exp:viz` | Figure/Table list | Link visualization data to Figure legends |
| `disc:chain` | Integrated analysis use | Apply chain mode results (interpret→fact-check→compare→structure) to manuscript |

### Output integrations (manuscript-writer → other skills)

| Source | Target | Trigger |
|--------|--------|---------|
| `ms:revision` | `exp:protocol` | Auto-generate protocol when reviewer requests additional experiments |
| `ms:errlog` | `disc:action` | Generate action items when logic error found in cross-check (S3) |
| `ms:refs` (insufficient) | `research:search` | Trigger additional search from research-assistant when References are insufficient |

### Section-level auto integrations

- **Writing Discussion**: disc:conclusion (7-step structure) + fact-check results + literature comparison integrated → generate draft. If no data: "Run research-discussion M3 first."
- **Writing Results**: exp:result (conditions/results) + exp:viz (graphs) → Figure mapping → journal-style description.
- **Reference conversion**: APA 7th default → auto-convert to journal style (Nature/ACS/Elsevier/Angewandte).

### Revision auto-detection

| Reviewer pattern | Integration action |
|-----------------|-------------------|
| "Additional experiments needed" | → experiment-hub M1 protocol generation |
| "Insufficient statistical analysis" | → experiment-hub M6 re-analysis |
| "Insufficient literature comparison" | → research-assistant M1 additional search |
| "Logic gap" | → research-discussion M4 action items |

---

## Notes

- Manuscript draft is a supplementary tool; final text requires researcher review/revision
- Manual verification needed after journal style conversion

## Word Comment Insertion (docx comment)

When using the `add_comments.py` pattern, all 3 of the following must be handled for Word to recognize comments:

### Required checklist
1. **`word/comments.xml`** — defines comment content
2. **`word/_rels/document.xml.rels`** — registers comments Relationship
3. **`[Content_Types].xml`** — registers `/word/comments.xml` Override ← **frequently missed item**

```xml
<!-- Must add to [Content_Types].xml -->
<Override PartName="/word/comments.xml"
  ContentType="application/vnd.openxmlformats-officedocument.wordprocessingml.comments+xml"/>
```

### Reusable script
`C:\Users\Jahyun\OneDrive - 호서대학교\논문\LRib\LRib Manuscripts\투고 이전\JACS\add_comments.py`
→ Complete version handling all 3 items above. Copy this file for new docx comment work.

User request: $ARGUMENTS
