---
name: publication-figures
description: Unified figure/visualization router for all scientific output. Covers AI-generated schematics (Nano Banana 2 + Gemini review), lab routine plots (HPLC/kinetic/BO), publication multi-panel figures with significance annotations, and low-level matplotlib customization. Replaces scientific-schematics, scientific-visualization, matplotlib, lab-viz.
---

# Publication Figures — Meta-Skill

Integrates: `scientific-schematics` + `scientific-visualization` + `matplotlib` + `lab-viz`

## Trigger

Use when:
- Creating any figure for a manuscript, poster, or presentation
- Generating scientific diagrams or pathway schematics
- Plotting lab data (HPLC, kinetic, BO results)
- Customizing plot aesthetics for journal submission

## Routing

```
Figure request
 ├── Pathway / mechanism diagram → [Schematics] Nano Banana 2 AI generation
 ├── HPLC / kinetic / BO data → [Lab Viz] domain-specific plots
 ├── Multi-panel stats figure → [Scientific Viz] publication layout
 └── Fine-grained control → [Matplotlib] low-level customization
```

---

## Route 1 — Scientific Schematics (AI-Generated)

For: experimental setups, metabolic pathways, protein mechanisms, workflow diagrams

1. Generate with **Nano Banana 2** image model
2. Auto-review with **Gemini** for scientific accuracy
3. Iterate if quality score < threshold (max 3 rounds)
4. Output: PNG at 300 DPI

**Prompt template:**
```
Scientific schematic of [topic]. Publication quality, white background,
labeled components, clear arrows indicating [process flow].
Style: clean vector-like illustration.
```

---

## Route 2 — Lab Routine Plots

### HPLC Chromatogram
```python
fig, ax = plt.subplots(figsize=(8, 4))
ax.plot(time, absorbance, 'k-', linewidth=1)
ax.fill_between(time, absorbance, alpha=0.1)
# Peak annotation with retention times
```

### Kinetic Progress Curves
```python
# Multi-condition overlay with SEM shading
for condition, df in data.items():
    ax.plot(df['time'], df['mean'], label=condition)
    ax.fill_between(df['time'], df['mean']-df['sem'], df['mean']+df['sem'], alpha=0.2)
```

### Bayesian Optimization Results
- Objective function surface (contour/3D)
- Acquisition function overlay
- Observed points with best highlighted

---

## Route 3 — Publication Multi-Panel Figures

Standards:
- Colorblind-safe palette (default: `tab10` or custom)
- Font: Arial or Helvetica, min 8pt axis labels
- Resolution: 300 DPI (raster) or SVG (vector)
- Panel labels: bold uppercase A, B, C...
- Significance bars: `*p<0.05`, `**p<0.01`, `***p<0.001`

```python
fig, axes = plt.subplots(2, 2, figsize=(7.2, 6))  # Nature: 7.2" wide
# Panel A: raw data
# Panel B: statistics
# Panel C: model fit
# Panel D: summary
fig.savefig('figure1.pdf', dpi=300, bbox_inches='tight')
```

---

## Route 4 — Matplotlib Fine Control

Use when exact positioning, custom tick formatters, inset axes, or twin axes are needed.

Key patterns:
```python
# Twin axis
ax2 = ax.twinx()

# Inset
from mpl_toolkits.axes_grid1.inset_locator import inset_axes
axins = inset_axes(ax, width="40%", height="40%", loc='upper right')

# Custom formatter
ax.xaxis.set_major_formatter(ticker.FuncFormatter(lambda x, _: f'{x:.1f} min'))
```

---

## Journal Size Reference

| Journal | Max width | Format |
|---|---|---|
| Nature / Science | 89 mm (1-col), 183 mm (2-col) | PDF/EPS |
| ACS | 3.25" (1-col), 7" (2-col) | TIFF 300 DPI |
| Elsevier | 90 mm, 190 mm | EPS/PDF |
| Angewandte | 8.3 cm, 17.5 cm | PDF |

---

## Replaces

- `deprecated/scientific-schematics` — AI schematic generation with iterative review
- `deprecated/scientific-visualization` — publication multi-panel, significance annotations
- `deprecated/matplotlib` — low-level customization
- `deprecated/lab-viz` — HPLC, kinetic, BO routine plots
