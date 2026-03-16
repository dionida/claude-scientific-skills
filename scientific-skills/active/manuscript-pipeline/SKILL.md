---
name: manuscript-pipeline
description: End-to-end academic manuscript pipeline — structure → write → self-review → polish. Covers IMRAD drafting, journal-specific styles (Nature/Angewandte/Elsevier/ACS), peer-review checklist, and cover letter generation. Replaces manuscript-writer, scientific-writing, peer-review.
---

# Manuscript Pipeline — Meta-Skill

Integrates: `manuscript-writer` + `scientific-writing` + `peer-review`

## Trigger

Use when:
- Drafting a new manuscript from scratch
- Writing a specific section (Introduction, Methods, Results, Discussion)
- Self-reviewing a draft before submission
- Writing a cover letter or reviewer response
- Checking grammar, abbreviations, figure/table cross-references

## Execution Method

All tasks in this skill must be run as a **subagent using the Agent tool**.
Do not run directly; delegate the full task to the Agent.

## Pipeline Phases

```
Phase 1: Structure & Outline
      ↓
Phase 2: Section Writing (IMRAD)
      ↓
Phase 3: Self-Review (peer-review checklist)
      ↓
Phase 4: Polish & Submit Prep
```

---

## Phase 1 — Structure & Outline

1. Ask: target journal, word limit, figure count
2. Read journal author guidelines
3. Generate section-by-section outline with key points (bullet form)
4. Get user approval before writing

**Key questions:**
- What is the central claim in one sentence?
- What are the 3 key figures?
- What gap does this fill?

---

## Phase 2 — Section Writing

**Rules (applies to all sections):**
- Write in **full paragraphs only** — never bullet points in the manuscript
- Active voice preferred ("We measured..." not "Measurements were...")
- Define abbreviations on first use
- Every figure/table must be cited in order (Fig. 1, Fig. 2...)
- No orphan references (every citation must appear in text)

### IMRAD Guide

**Introduction**
1. Broad context (1–2 sentences)
2. Problem / gap statement
3. Prior work and its limitations
4. This study's approach
5. Statement of findings
6. Significance

**Methods**
- Subheadings for each major procedure
- Enough detail for reproduction
- Statistical analysis described last

**Results**
- Figures first, interpretation second
- One key message per paragraph
- No discussion of implications here

**Discussion**
1. Restate central finding (no new data)
2. Compare to literature (agreements then discrepancies)
3. Mechanistic interpretation
4. Limitations
5. Future directions
6. Conclusion

---

## Phase 3 — Self-Review Checklist

### Scientific Validity
- [ ] Central claim supported by all key figures
- [ ] Controls appropriate and described
- [ ] Statistical tests correct for data type (→ `stats-workflow`)
- [ ] Effect sizes and confidence intervals reported
- [ ] N numbers consistent throughout

### Reporting Standards
- [ ] ARRIVE / CONSORT / STROBE as applicable
- [ ] All abbreviations defined on first use
- [ ] Figure/table numbers sequential and all cited
- [ ] Supplementary items referenced in main text

### Language & Format
- [ ] No bullet points in manuscript body
- [ ] Journal word limit respected
- [ ] References in journal style (check author guidelines)
- [ ] Author contributions and conflicts declared

---

## Phase 4 — Polish & Submit Prep

### Cover Letter Template
```
Dear [Editor Name],

We submit [Title] for consideration in [Journal].

[1 paragraph: what we did and the key finding]

[1 paragraph: why this is significant for the field]

[1 paragraph: why this fits the journal scope]

All authors have approved the manuscript.
No conflicts of interest to declare.

Sincerely,
[Corresponding Author]
```

### Reviewer Response Template
```
We thank Reviewer X for their constructive comments.

**Comment 1:** [quote reviewer]
**Response:** [explanation]
**Revision:** [what changed, line numbers]
```

---

## Journal Style Reference

| Journal | Style | Word limit | Figures |
|---|---|---|---|
| Nature | Author-date | 3000 (Letter) | 4 |
| Angewandte | Numbered | 5000 | 5 |
| ACS journals | Numbered | Varies | Varies |
| Elsevier | Numbered | Varies | Unlimited |

---

## Replaces

- `deprecated/manuscript-writer` — full manuscript writing with research integration
- `deprecated/scientific-writing` — scientific prose style, paragraph structure
- `deprecated/peer-review` — structured review checklist and formal review writing
