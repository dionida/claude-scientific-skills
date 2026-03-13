name: pptx-reviewer
description: Skill for automatically adding academic feedback comments (callout bubbles) to PowerPoint files. Reads PPTX files, analyzes slide content and notes, and inserts feedback as native PowerPoint Comment format based on academic rigor standards. Used for lab meeting PPT review and conference presentation draft review.

---

# PPTX Reviewer — Automatic Academic Comments in PowerPoint

## Overview

Reads a PPTX file, analyzes the content and presenter notes of each slide, and inserts academic feedback as native PowerPoint Comments (comment callouts).

## Trigger

- "add comments to the PPT"
- "give PPT feedback" / "review the slides"
- "give academic feedback"
- "find typos in PPT" / "fix typos"

## Execution Procedure

### Step 1. Read file (markitdown — for content/notes analysis)

```python
from markitdown import MarkItDown
md = MarkItDown()
result = md.convert(pptx_path)
with open("C:/Users/Jahyun/tmp_ppt.txt", 'w', encoding='utf-8', errors='replace') as f:
    f.write(result.text_content)
```

### Step 1.5. Load academic notation rules + precise text extraction (python-pptx)

**First read the rules file using the Read tool:**
```
Read: C:/Users/Jahyun/.claude/commands/academic-term-rules.md
```
This file defines organism/gene/enzyme/unit/statistics/figure caption/dash rules and TYPO_PATTERNS.
Internalize the rules, then apply them to the text extracted by python-pptx below.

markitdown may be truncated by unicode special characters, so use python-pptx for separate extraction for typo detection.

```python
import sys, io
sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8', errors='replace')
from pptx import Presentation

prs = Presentation(pptx_path)
for i, slide in enumerate(prs.slides, 1):
    print(f'\n=== Slide {i} ===')
    for shape in slide.shapes:
        if shape.has_text_frame:
            for para in shape.text_frame.paragraphs:
                text = para.text.strip()
                if text:
                    print(repr(text))
```

**Important note on typo correction — run splitting:**
- In PPTX, text is stored split by run units, so a visible typo in `shape.text` may not exist within a single run
- If a typo spans a run boundary: check by printing individual runs, then correct only the relevant run

```python
# check run splitting
for para in shape.text_frame.paragraphs:
    runs = [r.text for r in para.runs]
    if any('typo_word' in r for r in runs):
        print('runs:', runs)

# typo exists in single run — use replace
for run in para.runs:
    if 'typo' in run.text:
        run.text = run.text.replace('typo', 'correction')

# typo is split across runs — edit the specific run directly
for run in para.runs:
    if run.text == 'dependen':   # case where 'PQQ ' and this are split
        run.text = 'dependent'
```

After correcting typos, save with `prs.save(out_path)`.

### Step 2. Per-slide analysis

Check each slide (both body and notes):

**Content completeness**
- "add later", "revise later" type placeholder text → flag as must-fix
- Slide has no body content but only notes → visualization needed

**Academic rigor checklist** (includes MANUAL_REVIEW items from academic-term-rules.md)
- [ ] Statistics: n count, error bar (SD/SEM/CI specified), p-value present
- [ ] Methodology: experimental condition assumptions cited
- [ ] Literature: citations for hypotheses/conclusions
- [ ] Enzyme kinetics: [S] range includes Km region (0.2×Km ~ 10×Km)
- [ ] Analytical reliability: detection limit, S/N ratio considered
- [ ] Data correction: correction methodology assumptions stated
- [ ] Conclusion validity: data→conclusion logic checked
- [ ] Species names in italics (Genus species)
- [ ] Gene names in italics/lowercase (xylA, gldA, etc.)
- [ ] Protein/enzyme abbreviation full name on first mention (BsGDH, PsFDH, etc.)
- [ ] Figure numbers present ("Figure." → "Figure 1.")
- [ ] Caption includes full experimental conditions (temperature, pH, time, substrate conc.)
- [ ] Relative amount normalization basis stated
- [ ] Unit notation: µL (not ul), µM (not uM), h (not hr), °C (not ℃), space between number and unit
- [ ] Range notation: en dash (–) used (not hyphen (-)) — pH 3–5, 25–45 °C
- [ ] NAD⁺/NADP⁺ superscript applied

### Step 3. Insert comments — PowerPoint COM API (recommended)

**win32com approach (works correctly in latest PowerPoint 365)**:

```python
import win32com.client, shutil, time

shutil.copy2(src_path, dest_path)

ppt = win32com.client.Dispatch("PowerPoint.Application")
ppt.Visible = True  # False not allowed (PowerPoint COM restriction)

try:
    pres = ppt.Presentations.Open(dest_path, ReadOnly=False, Untitled=False, WithWindow=False)
    time.sleep(1)

    # COMMENTS: [(slide_1based, left_pt, top_pt, text), ...]
    for slide_num, left, top, text in COMMENTS:
        slide = pres.Slides(slide_num)
        slide.Comments.Add(
            Left=left, Top=top,
            Author="AcademicReview",
            AuthorInitials="AR",
            Text=text
        )
    pres.Save()
    pres.Close()
finally:
    ppt.Quit()
```

**Notes**:
- `Width`, `Height` are not supported in `Add()` — use only Left/Top/Author/AuthorInitials/Text
- `ppt.Visible = False` not allowed — PowerPoint briefly appears on screen
- Save path: `{original_filename}_reviewed.pptx` (never overwrite original)
- Python runtime: `C:/Users/Jahyun/anaconda3/python.exe`
- Save script to `C:/Users/Jahyun/` before running (Korean path /tmp/ not accessible)

### Step 4. Output

- Save path: `{original_filename}_reviewed.pptx`
- Open in PowerPoint and check under **Review > Comments** panel

## Comment Position Guide

```
Default position: Left=10, Top=10 (in points)
Right side of slide: Left=600, Top=10
Bottom of slide: Left=10, Top=450
```

## Academic Feedback Templates

```
[Academic Feedback] {topic}:
- {issue 1}: {suggested fix}
- {issue 2}: {suggested fix}
```

```
[Academic Feedback — Must Fix] {issue}:
- {action required}
```

```
[Review Required] {item}:
- After deciding → choose A or B
```
