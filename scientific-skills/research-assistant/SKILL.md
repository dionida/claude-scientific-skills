First read the ~/.claude/commands/research-commons.md file and familiarize yourself with the common rules (citation style, Storage key system, skill integration, trigger branching), then execute the skill below.

---
name: research-assistant
description: Tool for searching research papers, automating literature reviews, verifying facts, and searching method references. Used for (1) keyword-based paper search and summarization, (2) systematic literature reviews, (3) verifying facts/experimental data/claims, (4) searching method references from papers/manufacturer protocols/datasheets, (5) research trend analysis. Optimized for biotechnology research in enzyme engineering, bioconversion, and rare sugar production.
---

# Research Assistant

Research support skill for paper search, literature review, fact verification, and method reference search.

## Execution Method
All tasks in this skill must be run as a subagent using the **Agent tool**.
Do not run directly; delegate the entire task to the Agent.

## Core Functions

1. **Paper Search & Summarization** — Keyword-based paper discovery, summarization of key content
2. **Systematic Literature Review** — Topic-based paper classification, trend/gap analysis
3. **Fact Verification** — Literature-based validation of claims/numbers/conditions
4. **Method Reference Search** — Searching experimental methods, analytical conditions, manufacturer protocols/datasheets

## Mode 1: Paper Search (Search)

### Multi-source Search Strategy

**Run 2 required searches + applicable optional searches in parallel within a single response (no sequential execution).**

**Required searches (2):**
```
Query A: {core keywords} site:pubmed.ncbi.nlm.nih.gov
Query B: {core keywords} {additional keywords/synonyms} review OR recent
```

**Optional searches (when applicable, run simultaneously with required searches):**
```
Query C: {keywords} site:biorxiv.org
Query D: {keywords} site:nature.com OR site:sciencedirect.com
Query E: {EC number or substrate name} enzyme characterization
Query F: {keywords} site:openalex.org  (open-access metadata, citation networks)
```

> Execution: Bundle 2-5 WebSearch tool calls in a single response to run simultaneously.
> Wait for all results, then aggregate and analyze.

### Parallel Search Pattern Example (4-DB simultaneous search)

```
# Call these 4 WebSearches simultaneously in a single response:
WebSearch("{keywords} site:pubmed.ncbi.nlm.nih.gov")
WebSearch("{keywords} review recent site:nature.com OR site:sciencedirect.com")
WebSearch("{keywords} site:biorxiv.org")
WebSearch("{keywords} site:openalex.org")
# → Receive 4 results, then aggregate analysis
```

### bgpt-paper-search Skill Integration

When integrating with the `bgpt-paper-search` skill (upstream):
- **Trigger**: When full paper text access, PDF download, or author/institution-based search is needed
- **Integration flow**:
  ```
  research-assistant M1 (WebSearch-based discovery)
      ↓ Obtain key paper DOI/PMID
  bgpt-paper-search (full text extraction)
      ↓ Extract M&M section, result figures from full text
  research-assistant M4 (organize method references)
  ```
- **Application condition**: When WebSearch results only show abstract → pass DOI to bgpt-paper-search for full text

### OpenAlex / bioRxiv Integration Flow

```
OpenAlex (openalex.org)
  - Open-access paper metadata, citation graphs, author networks
  - Query: https://api.openalex.org/works?search={keywords}&filter=is_oa:true

bioRxiv (biorxiv.org)
  - Latest preprint results (including pre-peer-review data)
  - Check first when searching for latest research not yet in PubMed

Integration strategy:
  1. PubMed (established literature) + bioRxiv (latest preprints) parallel search
  2. Expand to related papers via OpenAlex citation network
  3. Key paper DOI → get full text via bgpt-paper-search
```

### DOI supplementation: Use WebFetch to extract DOI from PubMed page only for key papers missing DOI in search results (only when needed, do not run unconditionally)

### Citation rules: APA 7th Edition, DOI required

---

## Mode 2: Systematic Literature Review (Review)

Minimum 3 searches, target 10+ papers. Classification → trend analysis → gap analysis.

---

## Mode 3: Fact Verification (Fact-Check)

### Verdict Criteria
- ✅ Confirmed: verified by 2+ independent sources
- ⚠️ Partially confirmed: numbers confirmed but conditions differ
- ❌ Inconsistent: clearly different from literature data
- ❓ Unverifiable: no relevant literature found

---

## Mode 4: Method Reference Search (Method Search)

### 3-Category Parallel Search

**[A] Paper methods**: Extract reaction/analytical conditions from Materials & Methods
**[B] Analytical/kit protocols**: HPLC/GC column manufacturer protocols, analytical kit protocols
**[C] Manufacturer datasheets**: Enzyme/reagent optimal conditions, storage, stability

### experiment-hub Integration (auto-invoked)

When writing protocols (experiment-hub M1), automatically performs method search to establish evidence for conditions.

---

## Skill Integrations

> See **COMMONS.md** for detailed integration flowcharts, key mappings, and trigger branching rules.

### Integration points for this skill
- During research-discussion interpretation/comparison → fact-check (M3) invoked
- research-discussion chain mode (M5) Step 2 → fact-check auto-inserted
- When experiment-hub is writing protocols → method search (M4) invoked
- When experiment-hub proposes experiments → paper search (M1) invoked
- Collected references (research:references) → provided to manuscript-writer References section in journal format
- When manuscript-writer detects insufficient references → additional paper search (M1) triggered

---

## Storage Keys
- `research:search:{timestamp}` — search results
- `research:review:{topic}` — review report
- `research:factcheck:{timestamp}` — fact-check results
- `research:references:{id}` — collected references database
- `research:method:{timestamp}` — method search results
- `research:method:protocol:{protocol_id}` — method references linked to protocol

### manuscript-writer Integration

**Reference DB → References conversion:**
```
research:references (APA 7th)
    ↓
manuscript-writer queries as ms:refs
    ↓
Converts to journal style (Nature/ACS/Elsevier/Angewandte)
    ↓
Also converts in-text citation markers: (Author, Year) → [1] etc.
```

**Additional search trigger:**
```
manuscript-writer detects insufficient References during writing
  → "Literature supporting this claim is insufficient"
  → auto-invokes research-assistant M1 (search)
  → adds results to research:references
  → updates ms:refs
```

## Notes

- Search results are web-based, so full paper text access is limited
- During fact-check, analyze not just numbers but also differences in experimental conditions
- Run at least 2 searches to avoid single-source dependency
