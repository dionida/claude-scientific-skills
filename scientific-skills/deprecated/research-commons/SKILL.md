---
name: research-commons
description: Common rules for 4 research skills (experiment-hub, research-discussion, research-assistant, manuscript-writer). Defines citation style, storage key system, skill integration, trigger branching, and common notes.
---

# Research Commons (Shared Rules)

Rules shared by the 4 skills: experiment-hub, research-discussion, research-assistant, and manuscript-writer.

---

## Parallel Processing Rules (Required)

**For research/investigation parallelization, use only `Agent` sub-agents. `TeamCreate` is strictly prohibited.**

- In-process agents created via `TeamCreate` persist as zombie agents after session end due to polling loops
- All parallel literature searches, web searches, and data collection must be handled via the `Agent` tool (with subagent_type specified)
- This rule applies to all of: experiment-hub, research-discussion, research-assistant, and manuscript-writer

---

## Citation Rules (APA 7th Edition)

### In-text Citations
- 1 author: (Kim, 2024)
- 2 authors: (Kim & Park, 2024)
- 3+ authors: (Kim et al., 2024)
- Direct mention: According to Kim et al. (2024)...

### Required
- All references must include a DOI link (https://doi.org/...)
- If DOI unavailable, provide PubMed link or URL as substitute
- For papers missing DOI, try to find via web_fetch on PubMed page (up to 5 key papers)
- When referring to literature content, always include (Author, Year) citation
- Include References list at the end of response, each entry with DOI

### Reference Format
```
References
──────────────────────────────────────────────────
Author, A. B., & Author, C. D. (Year). Article title. Journal Name, Volume(Issue), Pages. https://doi.org/xx.xxxx/xxxxxxx
```

### Copyright Compliance
- Minimize direct quotation from papers; focus on summarizing/interpreting
- Search results are web-based, so full-text access is limited

---

## Inter-Skill Data Integration

In Claude Code, data is shared via files. Key prefixes identify data source:
- `exp:` — experiment-hub (experiment data)
- `disc:` — research-discussion (discussions)
- `research:` — research-assistant (literature/fact-check)
- `ms:` — manuscript-writer (manuscript)

Main integration flow: experiment results → discussion interpretation → manuscript writing, revision → additional experiment protocol

---

## 4-Skill Integration Summary

| Direction | Trigger | Flow |
|-----------|---------|------|
| Experiment→Discussion | Result recording complete | exp:log → interpret (M1) |
| Discussion→Experiment | Action item derived | disc:action → protocol (M1) |
| Discussion→ResearchAssistant | Need numeric verification/literature comparison | fact-check/search → return verdict |
| Experiment→ResearchAssistant | Protocol writing (auto) | method search (M4) → return reference |
| Discussion→Manuscript | Discussion structuring complete | disc:conclusion → ms:draft |
| Experiment→Manuscript | Writing Results/Figure | exp:result+viz → ms:draft |
| Manuscript→Experiment | Reviewer requests additional experiments | ms:revision → exp:protocol |

---

## Trigger Branching Rules (Overlap Resolution)

"Compare" / "Interpret" triggers can overlap between SKILL-1 and SKILL-2. Branch using the following rules:

### "Interpret" Trigger Branching

| User Expression | Branch To | Rationale |
|----------------|----------|-----------|
| "Why this result?", "What's the cause?", "Interpret by variable" | SKILL-1 M6 (pattern analysis) | Quantitative analysis — trendline, statistics, pattern classification |
| "How to interpret this result?", "What does it mean?", "What's the mechanism?" | SKILL-2 M1 (result interpretation) | Qualitative analysis — mechanism, context, Interaction Matrix |
| "From interpreting results to Discussion all at once" | SKILL-2 M5 (chain) | Interpret→fact-check→compare→structure pipeline |

**Principle**: Data/statistics focused → SKILL-1; meaning/context/paper focused → SKILL-2.

### "Compare" Trigger Branching

| User Expression | Branch To | Rationale |
|----------------|----------|-----------|
| "Compare with previous experiment", "difference between experiments", "which condition is effective?" | SKILL-1 M7 (experiment comparison) | Comparison between your own experiment data |
| "Compare with the literature", "how is it different from other studies?", "is the yield high?" | SKILL-2 M2 (comparative analysis) | Your results vs. literature data |

**Principle**: "Between my experiments" = SKILL-1, "Against literature" = SKILL-2.

### "Manuscript Writing" Trigger Branching

| User Expression | Branch To | Rationale |
|----------------|----------|-----------|
| "How to write the Discussion?", "Help structure the discussion" | SKILL-2 M3 (structuring) | Logic flow design stage |
| "Write the Discussion", "write the manuscript", "draft" | manuscript-writer | Actual manuscript text generation |
| "Grammar check", "error check", "proofread" | manuscript-writer S2 | Proofreading |
| "Organize references", "convert citation format" | manuscript-writer (refs) | Journal style conversion |
| "Respond to revision", "reply to reviewers" | manuscript-writer (revision) | Point-by-point response |
| "Additional experiment needed" (during revision) | manuscript-writer → exp:protocol | Integration trigger |

**Principle**: Structure/logic design = SKILL-2, actual text generation/proofreading = manuscript-writer.

---

## Academic Figure Notation & Nomenclature

Must apply when creating Figures/graphs, proofreading manuscripts, or visualizing. Applies to all visualization/proofreading tasks including experiment-hub M5, manuscript-writer S2, etc.

### 1. Molecular Biology Nomenclature (Gene vs Protein)

| Type | Notation | Font | Example |
|------|---------|------|---------|
| **Gene** | italic | *italic* | *PsXYL1*, *lacZ*, *NOX* |
| **Protein** | roman (regular) | regular | PsXR, LacZ, NOX |
| **Plasmid/Vector** | lowercase p + roman | regular | pETDuet-1, pUC19, pACYC |
| **Species name** | italic + abbreviated | *italic* | *E. coli*, *S. stipitis*, *L. pentosus* |
| **Species name (first mention)** | italic + full name | *italic* | *Escherichia coli*, *Scheffersomyces stipitis* |

**Core principle**: DNA/RNA level = italic, protein level = roman. Gene names in construct diagrams = italic.

### 2. Protein Engineering Mutation Notation

| Notation | Format | Example | Context |
|----------|--------|---------|---------|
| **Single-letter** | [WT residue][position][mutant residue] | E223A | Figures, body text (recommended) |
| **Three-letter** | [WT residue][position][mutant residue] | Glu223Ala | Body text, clinical genetics |
| **Variant naming** | protein_name-mutation | PsXR-E223A | Figure titles |
| **Multiple mutations** | slash-separated | PsXR-E223A/K270M | Body text |
| **Codon mutation** | WT codon→mutant codon | GAA→GCA | Sanger verification figure |

**Note**: In single-letter notation, amino acid codes are always uppercase (E, A, K, M, etc.). Position numbers are based on mature protein (after removing signal peptide).

### 3. Construct Notation

| Element | Format | Example |
|---------|--------|---------|
| **Vector::gene** | vector_name::*Gene1*–*Gene2* | pETDuet-1::*PsXYL1*–*PsFDH* |
| **Resistance marker** | abbreviation + superscript R | Amp^R, Cm^R, Kan^R |
| **Origin of replication** | formal name | ColE1, p15A, pSC101 |
| **Expression elements** | P_{promoter}, T_{terminator} | P_T7, T_T7 |
| **Tag** | abbreviation + position | N-His₆, C-S-tag |
| **MCS** | numbered | MCS1, MCS2 (Duet vectors) |

### 4. Figure Technical Standards

| Item | Standard | Note |
|------|---------|------|
| **DPI** | min 300, recommended 600 | for print |
| **Font** | Arial or Helvetica | sans-serif required |
| **Min font size** | 6 pt (after reduction) | check journal guidelines |
| **Single column width** | 90 mm (3.54 in) | Nature/Elsevier/ACS common |
| **Two column width** | 180 mm (7.09 in) | varies by journal |
| **Panel labels** | uppercase bold A, B, C | placed top-left |
| **Color mode** | CMYK (print) / RGB (online) | colorblind-friendly palette recommended |
| **PDF fonttype** | Type 42 (pdf.fonttype: 42) | keep text editable |
| **File format** | PDF (vector), PNG 600 DPI (raster) | TIFF may have compatibility issues |

### 5. Genetic Construct Diagram (SBOL Visual Standard)

When drawing gene expression constructs in Figures, use SBOL Visual symbols:

| Element | Symbol | Description |
|---------|--------|-------------|
| **CDS (gene)** | Pentagon arrow | Shows transcription direction, gene name in italic |
| **Promoter** | Bent arrow | Shows transcription start direction |
| **Terminator** | T-shape | Marks transcription termination site |
| **RBS** | Semicircle | Ribosome binding site |
| **Tag** | Small rectangle | His₆, S-tag, FLAG, etc. |
| **Backbone** | Horizontal line | Vector backbone |
| **Mutation site** | Red asterisk (★) | SDM/engineering site |

**Color rule**: Consistent unique color per gene. Same gene uses same color in all constructs.

### 6. Chromatogram / Sequencing Figure Rules

| Item | Standard |
|------|---------|
| **Trace colors** | G=black, A=green, T=red, C=blue (ABI standard) |
| **Mutation codon** | Highlighted with dashed box |
| **WT vs Mutant** | Top-bottom comparison (WT on top, Mutant below) |
| **Codon notation** | 3-letter above mutation codon (GAA, GCA, etc.) |
| **Amino acid notation** | Italic above codon: Glu (E), Ala (A) |
| **Reading direction** | 5'→3' arrow shown at bottom |

### 7. Sanger Sequencing Auto-Validation Workflow

Protocol for automatically validating Sanger sequencing results for SDM (Site-Directed Mutagenesis) and other mutation verification.

#### Basic Principles
- **Complete scan**: Automatically scan all `.ab1` files in directory without missing any
- **Pattern-based detection**: Use **unique flanking sequence anchors** instead of fixed positions (position-independent)
- **Bidirectional verification**: Validate both forward and reverse primers for cross-validation
- **Quality-first selection**: Select highest Phred quality at mutation site for Figure display samples

#### Auto-detection Pattern Design
```python
import re
from Bio.Seq import Seq

# Use unique DNA sequences on both sides of mutation site as anchors
# Example: PsXYL1 E223A → ...TCTTTCGTT[GAA/GCA]TTGAACC...
E223_RE = re.compile(r'TCTTTCGTT(...)TTGAACC')

def detect_mutation(seq_str):
    """Bidirectional search: Forward + RevComp."""
    m = E223_RE.search(seq_str)
    if m:
        return m.group(1), m.start() + 10, 'fwd'  # codon, center_pos, strand
    rc = str(Seq(seq_str).reverse_complement())
    m = E223_RE.search(rc)
    if m:
        return m.group(1), None, 'rev'
    return None, None, None
```

#### Anchor Design Rules
| Item | Standard |
|------|---------|
| **Left anchor length** | 8-12 bp (invariant sequence immediately before codon) |
| **Right anchor length** | 6-10 bp (invariant sequence immediately after codon) |
| **Uniqueness** | Must match uniquely within the gene (prevent false positives) |
| **No mutation in anchor** | Do not include mutation site within the anchor itself |

#### Filename Parsing Rules
```
{Construct}_{Type}_{Clone#}_{Primer}.ab1
Example: XRF_E_1_pET-upstream.ab1
    ├── Construct: XRF
    ├── Type: E (E223A mutant), S (Standard/WT)
    ├── Clone#: 1
    └── Primer: pET-upstream
```

#### Figure Display Sample Selection
- Use only forward-strand reads (trace displayed in natural direction)
- Reverse primer reads used for validation only (trace shows complement, which is confusing)
- Among multiple clones of same condition, select highest Phred quality at mutation site

#### Validation Report Required Items
1. **Full file list**: List all scanned .ab1 files
2. **Individual results**: Per-file codon, status (WT/MUT/N/A), strand, quality
3. **Clone summary**: Per-clone overall verdict (CONFIRMED / NOT DETECTED)
4. **Final tally**: `E223A verified: n/N clones`
5. **Figure annotation**: Stamp verification results on Figure

### 8. Matplotlib Common Settings (Python)

```python
plt.rcParams.update({
    'font.family': 'Arial',
    'font.size': 7,
    'axes.linewidth': 0.5,
    'figure.dpi': 600,
    'savefig.dpi': 600,
    'pdf.fonttype': 42,      # Type 42 (TrueType)
    'ps.fonttype': 42,
    'mathtext.default': 'regular',
})
```

**LaTeX notation tips**:
- Italic gene name: `r'$\it{PsXYL1}$'`
- Superscript: `r'Amp$^R$'`
- Subscript: `r'His$_6$'`
- Unicode ᴿ, ₆, etc. have font compatibility issues → use LaTeX mathtext

---

## Common Notes

- All records/analyses do not replace official research notebooks (supplementary tools only)
- Interpretations/suggestions are for reference; final judgment is made by the researcher
- When comparing with literature, always account for differences in experimental conditions
- When verifying facts, do not rely on a single source (minimum 2 independent sources)
- Periodic external backup of persistent storage data is recommended
- Do not use shared mode for sensitive unpublished data
- Trendline extrapolation (predictions outside data range) should always be noted as low reliability
- Graph-to-number extraction (digitizing graphs) is approximate; consulting original data is recommended
