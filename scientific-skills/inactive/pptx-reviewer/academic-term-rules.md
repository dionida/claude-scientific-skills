# Academic Term Rules — Biotechnology/Biochemistry Academic Notation Standards

> Shared reference for academic review skills such as pptx-reviewer and peer-review.
> Each rule is classified as [auto-detectable] or [manual review required].

---

## 1. Organism/Strain Name Notation

**Rules**
- Genus and species (*Genus species*): **italic**, genus capitalized, species lowercase
  - First mention: *Escherichia coli*, subsequent: *E. coli*
  - Non-italic in PPT → flag with comment
- Strain codes: italics **not required** — BL21(DE3), K-12, ATCC 13032
- Species name alone prohibited: "cerinus" → "*Gluconobacter cerinus*"

**Common Errors**
| Incorrect | Correct |
|---|---|
| E.coli (no space) | *E. coli* |
| Bacillus subtilis (non-italic) | *Bacillus subtilis* |
| G. cerinus (first mention) | *Gluconobacter cerinus* |
| gluconobacter cerinus | *Gluconobacter cerinus* |

---

## 2. Gene and Protein/Enzyme Notation

**Gene names**
- Prokaryotes: **italic, lowercase** — *xylA*, *gldA*, *ptsG*
- Mutant/allele: *xylA*⁺, *xylA*⁻ (superscript)
- Locus tag: non-italic — BSU12345

**Protein/enzyme names**
- Italics **not required**, capitalize first letter or use uppercase abbreviation
  - XylA (protein), GDH (glucose dehydrogenase), FDH (formate dehydrogenase)
- Origin species prefix (abbreviation):

| Prefix | Organism |
|---|---|
| Bs | *Bacillus subtilis* |
| Ec | *Escherichia coli* |
| Ps / Pf | *Pseudomonas* sp. |
| Gc | *Gluconobacter cerinus* |
| Ao | *Aspergillus oryzae* |

- Example: BsGDH, PsFDH, EcXylA — full name required on first mention
  - "BsGDH (glucose dehydrogenase from *B. subtilis*)"

**Enzyme name notation**
- Common name: lowercase — glucose dehydrogenase, formate dehydrogenase
- Abbreviation: uppercase — GDH, FDH, XylA, PNP
- EC number: EC 1.1.1.47 format

---

## 3. Coenzyme and Chemical Notation

**Cofactors — always uppercase**
- NAD⁺, NADH, NADP⁺, NADPH (superscript + required)
- ATP, ADP, AMP
- FAD, FADH₂
- PQQ (pyrroloquinoline quinone)
- CoA, Acetyl-CoA

**Common Errors**
| Incorrect | Correct |
|---|---|
| NAD+, NADP+ (regular +) | NAD⁺, NADP⁺ (superscript) |
| nadph | NADPH |
| AcP (informal) | acetyl phosphate (AcP) — full name on first mention |

**Chemical formula subscripts**
- CO₂, H₂O, H₂O₂, O₂ — subscripts required (flag in PPT if missing)
- Ions: Mg²⁺, Ca²⁺, Fe³⁺, NH₄⁺, Pi (inorganic phosphate)

**Substrate/reagent abbreviations** — full name + parenthetical abbreviation on first mention
- D-xylose (D-Xyl), triazole carboxamide (TCA), acetyl phosphate (AcP)
- 5-fluorouracil (5-FU), dihydroxyacetone (DHA)

---

## 4. Unit Notation [auto-detectable]

**Volume**
| Incorrect | Correct |
|---|---|
| ul, uL | µL |
| ml | mL |
| l | L |

**Concentration**
| Incorrect | Correct |
|---|---|
| uM, UM | µM |
| nM (no space before unit) | nM (space after number: "50 nM") |

**Temperature**
| Incorrect | Correct |
|---|---|
| ℃ (Unicode symbol) | °C (degree + C combination) |
| 30°C (no space) | 30 °C |
| C (alone) | °C |

**Time/speed**
| Incorrect | Correct |
|---|---|
| hr, hrs | h |
| min. | min |
| RPM | rpm |

**Number-unit spacing rule**: always include a space between number and unit
- "50mM" → "50 mM", "30℃" → "30 °C", "6h" → "6 h"

---

## 5. Enzyme Kinetics Notation

**Parameter notation** (italic in papers; italic recommended in PPT)
| Symbol | Correct Notation | Note |
|---|---|---|
| Michaelis constant | *K*m or Km | KM, km, kM all non-standard |
| turnover number | *k*cat or kcat | Kcat is wrong |
| maximum velocity | *V*max or Vmax | vmax, VMAX are wrong |
| catalytic efficiency | *k*cat/*K*m | kcat/Km |
| Hill coefficient | *n*H | nH |

**[S] range checklist**
- Km determination experiments: confirm [S] range includes 0.2×Km ~ 10×Km
- [S] range < Km → risk of Km overestimation; comment required

---

## 6. Statistics Notation [auto-detectable]

**Descriptive statistics**
| Incorrect | Correct |
|---|---|
| mean ± standard deviation | mean ± SD |
| n=3 (no spaces) | n = 3 |
| n=3 (replication type not specified) | n = 3 independent experiments |
| ± std | ± SD |

**Inferential statistics**
- p-value: p < 0.05 (italic p recommended, spaces around inequality sign)
  - "p<0.05" → "p < 0.05"
- Specify test method: "Student's t-test", "one-way ANOVA + Tukey's HSD"
- Error bar identity must be stated: specify SD, SEM, or 95% CI

**Figure checklist**
- [ ] Error bars present?
- [ ] n count present?
- [ ] Statistical significance symbols (*p < 0.05, **p < 0.01, ***p < 0.001) present?
- [ ] Statistical test method in caption or Methods?

---

## 7. Figure Caption Rules

**Required elements**
1. **Number**: "Figure 1." or "Fig. 1." — unnumbered "Figure." not allowed
2. **Title**: Bold, sentence case (only first word capitalized)
3. **Panel labels**: (a), (b) or (A), (B) — consistent case
4. **Experimental conditions**: substrate concentration, temperature, pH, time, rpm (self-contained)
5. **Normalization basis**: when "Relative amount" is used, specify reference value
   - Wrong: "Relative amount of product"
   - Correct: "Relative yield normalized to maximum (pH 7.0 = 1.0)"
6. **n and error**: "Data are mean ± SD (n = 3 independent experiments)"
7. **Abbreviations**: full name on first mention within caption

**Pattern errors**
| Incorrect | Correct |
|---|---|
| Figure. (no number) | Figure 1. |
| pH 3-5 (hyphen) | pH 3–5 (en dash) |
| 25-45 °C | 25–45 °C |
| mean ± standard deviation | mean ± SD |

---

## 8. Punctuation — Dash Distinction [auto-detectable]

| Symbol | Use | Example |
|---|---|---|
| `-` hyphen | compound word connector | cell-free, sucrose-based, dose-dependent |
| `–` en dash | range indicator | pH 3–5, 25–45 °C, 2020–2025 |
| `—` em dash | parenthetical, emphasis | The result—surprisingly—showed... |

**Common error**: using hyphen (-) for ranges → replace with en dash (–)

---

## 9. Plasmid and Molecular Biology Notation

**Plasmid names**: italics recommended
- pET-28a, pUC19, pBAD/His

**Restriction enzyme names**: first letter uppercase, rest lowercase (genus italic not required)
- EcoRI, BamHI, NdeI, XhoI — *Eco*RI format also acceptable

**PCR-related**
- primer (lowercase), PCR (uppercase)
- Tm (melting temperature) — italic T, subscript m

---

## 10. Reaction Condition Notation Standard (Methods/Caption)

**Standard order**: substrate → buffer → temperature → time → agitation speed
```
Reactions were performed with [substrate] ([conc.] mM) and [co-substrate] ([conc.] mM)
in [buffer name] ([conc.] mM, pH [X.X]) at [temp.] °C for [time] h with shaking at [rpm] rpm.
```

**Buffer names**: lowercase (except proper nouns)
- sodium phosphate buffer, citrate buffer, Tris-HCl buffer
- "Tris": uppercase (trade name)

---

## 11. Auto-detectable Patterns for pptx-reviewer

Detect the following patterns by regex on python-pptx extracted text:

```python
import re

TYPO_PATTERNS = [
    # unit errors
    (r'\bul\b',           'µL'),
    (r'\buL\b',           'µL'),
    (r'\buM\b',           'µM'),
    (r'\bml\b',           'mL'),
    (r'\bhr\b',           'h'),
    (r'\bhrs\b',          'h'),
    (r'\bRPM\b',          'rpm'),
    # temperature
    (r'℃',               '°C'),
    (r'(\d)°C',          r'\1 °C'),   # no space
    (r'(\d)mM',          r'\1 mM'),   # no space
    # statistics
    (r'n=(\d)',          r'n = \1'),  # no space
    (r'mean ± standard deviation', 'mean ± SD'),
    # dash
    (r'pH (\d)-(\d)',    r'pH \1–\2'),  # hyphen → en dash (range)
    (r'(\d+)-(\d+) °C', r'\1–\2 °C'),
    # biochemistry
    (r'\bNAD\+\b',       'NAD⁺'),
    (r'\bNADP\+\b',      'NADP⁺'),
    (r'supertanant',     'supernatant'),
    (r'seperati',        'separati'),
    (r'recombinant\b',   'recombinant'),  # for verification
]

MANUAL_REVIEW = [
    "Check organism name italics",
    "Check gene name italics and lowercase (xylA, gldA, etc.)",
    "Check protein/enzyme abbreviation full name on first mention",
    "Check Figure number present",
    "Check caption has complete experimental conditions (temperature, pH, time, substrate conc.)",
    "Check Relative amount normalization basis stated",
    "Check error bar definition stated (SD/SEM/CI)",
    "Check n = 3 independent experiments notation",
    "Check [S] range appropriateness for Km determination experiment",
]
```
