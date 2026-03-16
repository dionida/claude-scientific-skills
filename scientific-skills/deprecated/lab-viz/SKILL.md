---
name: lab-viz
description: >
  Unified lab data visualization skill (Haiku-powered for routine plots).
  Modes: general plots, HPLC chromatograms + deconvolution, kinetic progress
  curves, surface/contour plots, timecourse uncertainty bands, BO diagnostics,
  publication diagrams. Auto-selects mode from context. Okabe-Ito palette,
  Arial 8pt, despine, 300 DPI.
license: MIT license
metadata:
    skill-author: lab-internal
---

# Lab-Viz (Lab Data Visualization Skill)

## Skill Selection Criteria (Visualization Routing)

| Request type | Skill to use |
|----------|----------|
| Publication figure, journal format, multi-panel | **scientific-visualization** (meta-skill) |
| HPLC/chromatogram/kinetic/BO/MC/surface plot | **lab-viz** (this skill) |
| Fine rcParams control, custom axes manipulation | Direct matplotlib/seaborn call |

> This skill is **exclusively for routine visualization of lab-generated data**.
> Use `scientific-visualization` for publication-quality figures for paper submission.

Unified skill for lab data visualization. Low-cost processing via Haiku agent.

## Mode Detection

| Entry condition | Mode |
|----------|------|
| scatter / bar / line / trendline / general | **A: General Visualization** |
| HPLC / chromatogram / peak / retention time | **B: Chromatogram** (Haiku) |
| deconvolution / overlapping peaks / Gaussian fit | **C: Deconvolution** (Haiku) |
| progress curve / kinetic / NADH / absorbance / time series | **D: Kinetic Progress Curve** (Haiku) |
| surface plot / heatmap / concentration combinations / 2D space / contour | **E: Surface Plot** (Haiku) |
| Monte Carlo / MC bands / uncertainty / sensitivity waterfall | **F: Uncertainty Visualization** (Haiku) |
| BO / Pareto / GP / Bayesian optimization results | **G: BO Diagnostic Plot** (Haiku) |
| system diagram / flowchart / reaction network | **H: Education/Publication Diagram** (Haiku) |

> Modes B-H: **Must run as subagent via Agent tool (model: haiku)**
> Mode A: CEO processes directly

---

## Common Style Rules (Applied to All Modes)

```python
OKABE_ITO = ['#E69F00','#56B4E9','#009E73','#F0E442','#0072B2','#D55E00','#CC79A7','#000000']

import matplotlib as mpl
mpl.rcParams.update({
    'font.family': 'sans-serif',
    'font.sans-serif': ['Arial', 'Helvetica'],
    'font.size': 8, 'axes.labelsize': 9,
    'xtick.labelsize': 7, 'ytick.labelsize': 7,
    'axes.linewidth': 0.8,
})
# despine (remove top/right spines), 300 DPI, bbox_inches='tight'
# Auto-open after save with start "" "<absolute path>"
# Use absolute paths: os.path.dirname(os.path.abspath(__file__))
```

---

## Mode A: General Visualization - Auto Trendline Selection

| Data pattern | Trendline type |
|------------|-----------|
| Monotone increase/decrease | Linear regression (y = ax + b) |
| Saturation/plateau curve | Nonlinear (Michaelis-Menten etc.) |
| Optimum point exists | Quadratic polynomial |
| Exponential change | Exponential fit |
| Points < 3 or R-squared < 0.5 | No trendline |

Required output: equation, R-squared, key points (maximum/saturation/inflection point).

---

## Mode B: HPLC Chromatogram (Haiku Agent)

**Trigger**: "HPLC", "chromatogram", "peak", "retention time", "chromatogram", "peak annotation"

```
Agent(subagent_type="general-purpose", model="haiku", prompt=<below>)
```

```
Input: {data_file}  (CSV or Excel, time/intensity columns)
Output: {output_dir}
Peak file: {peaks_file} (optional, includes RT/name/height)

## Processing approach
- X axis: retention time (min), Y axis: absorbance/intensity
- Peak annotation: vertical dotted line + compound name label (fontsize=6)
- Peak area shading (if available)
- Baseline display (if available)

## Reference code
# C:\Users\Jahyun\PeakPicker\src\peakpicker\infrastructure\exporters\plot_exporter.py
# ChromatogramPlotExporter.export_chromatogram()

Output: {basename}_chromatogram.png
Report file path + 1-line summary only
```

---

## Mode C: Deconvolution Visualization (Haiku Agent)

**Trigger**: "deconvolution", "overlapping peaks", "Gaussian fit", "peak separation", "R-squared"

```
Agent(subagent_type="general-purpose", model="haiku", prompt=<below>)
```

```
Input: {data_file}  (time/intensity + peak list)
Output: {output_dir}
Type: single | batch | summary

### single -- Individual peak 2-panel visualization
- Top: original + Gaussian peak overlay
- Bottom: residuals

### batch -- Full chromatogram deconvolution overlay

### summary -- 4-panel statistical summary
- Histograms: peak count, R-squared, RMSE, shoulder distribution

## Reference code
# C:\Users\Jahyun\PeakPicker\src\deconvolution_visualizer.py
# DeconvolutionVisualizer.plot_single_deconvolution()

Output: {basename}_deconvolution_{type}.png
```

---

## Mode D: Kinetic Progress Curve (Haiku Agent)

**Trigger**: "progress curve", "kinetic data visualization", "NADH graph", "per-condition graph", "fitted curve"

```
Agent(subagent_type="general-purpose", model="haiku", prompt=<below>)
```

```
Input: {input_file}  (long-format xlsx or raw Excel)
Output: {output_dir}
Mode: raw | fitted | comparison

### raw
- long-format: use condition_id / replicate columns
- raw Excel: parse substrate concentration from headers
- If not parseable: auto-assign condition_0, condition_1, ...
- Subplot per condition, color per replicate
- X: time (min), Y: NADH (mM) or absorbance

### fitted
- long-format + JSON parameter file
- ic=[A0, B0, P0, Q0] (Q0 must be included)
- sys.path.insert(0, r"C:\Users\Jahyun\Kinetic-modeling-and-optimization\KineticModeling\udh_characterization")
- from GDH_parameter_estimation import GDHKineticModel
- Data (dots) + fitted curve (lines) overlay

### comparison
- 2+ models/files (e.g., irreversible vs reversible)
- Same condition overlay, 2-row layout

## Style
COLORS = ['#E69F00','#56B4E9','#009E73','#F0E442','#0072B2','#D55E00','#CC79A7']
~2 inches per condition, max 3 columns

Output: {basename}_progress_curves.png
Report file path + 1-line summary only, auto-open with start "" "<path>"
```

---

## Mode E: Surface Plot / Heatmap (Haiku Agent)

**Trigger**: "surface plot", "heatmap", "concentration combinations", "2D optimization", "contour", "yield/titer surface"

```
Agent(subagent_type="general-purpose", model="haiku", prompt=<below>)
```

```
Input: {data_file}  (X, Y condition columns + Z result column)
Output: {output_dir}
Layout: 1x3 | 2x2 | single
Z columns: yield, titer, TTN, etc. (multiple allowed)

## Processing approach
from scipy.interpolate import griddata
# Scatter -> regular grid interpolation (30x30)
xi = np.linspace(X.min(), X.max(), 30)
yi = np.linspace(Y.min(), Y.max(), 30)
zi = griddata((X, Y), Z, (xi[None,:], yi[:,None]), method='cubic')
# contourf + colorbar (viridis/coolwarm), overlay experiment point scatter
# Layout: 1x3 (yield/ee/titer) or 2x2 (yield/ee/titer/TTN)

## Reference code
# C:\Users\Jahyun\Kinetic-modeling-and-optimization\KineticModeling\l_ribose_cascade\model_simulation\surface_plot_utils.py
# combined_surface_plots_2x2(), combined_contour_plots_2x2()

Output: {basename}_surface.png
```

---

## Mode F: Uncertainty Visualization / Monte Carlo (Haiku Agent)

**Trigger**: "Monte Carlo", "MC band", "uncertainty", "sensitivity", "waterfall", "confidence band", "Spearman"

```
Agent(subagent_type="general-purpose", model="haiku", prompt=<below>)
```

```
Input: {mc_results_file}
Output: {output_dir}
Type: timecourse_band | waterfall | distribution | spearman

### timecourse_band
- Median + 5th/95th percentile shading (ax.fill_between)
- Subplot per species (D-Galactose, Galactitol, Tagatose, Formate)

### waterfall (sensitivity)
- Horizontal bars per parameter contribution, color-coded positive/negative, descending order

### distribution
- Final result distribution histogram + KDE, vertical lines for median/5th/95th

### spearman
- Parameter-result Spearman correlation heatmap

## Reference code
# C:\Users\Jahyun\Kinetic-modeling-and-optimization\BayesianOptimization\tagatose_wholecell\utils\viz_utils.py
# C:\Users\Jahyun\biosteam-tagatose\biosteam\plots\plots.py (plot_montecarlo, plot_spearman)

Output: {basename}_uncertainty.png
```

---

## Mode G: BO Diagnostic Plot (Haiku Agent)

**Trigger**: "BO", "Bayesian optimization", "Pareto", "GP", "acquisition function", "optimization history"

```
Agent(subagent_type="general-purpose", model="haiku", prompt=<below>)
```

```
Input: {bo_results_xlsx}
Output: {output_dir}

### Pareto Front
- yield_pct vs titer_mM scatter
- in_silico (dots) vs experiment (stars) distinction, Pareto front line

### BO History
- Max yield trend per round

### GP Landscape (if available)
- GP predicted mean + uncertainty overlay (acquisition function)
- Experimental data point overlay

## Reference code
# C:\Users\Jahyun\Kinetic-modeling-and-optimization\BayesianOptimization\visualization\bo_viz.py
# C:\Users\Jahyun\Kinetic-modeling-and-optimization\BayesianOptimization\visualization\bayesian_optimization_diagram.py

Output: {basename}_bo_diagnostics.png
```

---

## Mode H: Education/Publication Diagram (Haiku Agent)

**Trigger**: "system diagram", "reaction network", "flowchart", "cascade diagram", "ODE model figure"

```
Agent(subagent_type="general-purpose", model="haiku", prompt=<below>)
```

```
Input: {description}  (description of system/flow to draw)
Output: {output_dir}

## Processing approach
- Use matplotlib patches + FancyArrowPatch
- Enzyme/reactant boxes: FancyBboxPatch (roundbox)
- Reaction arrows: solid (->), inhibition: dashed (--|)
- Colors: Okabe-Ito + gray background boxes

## Reference code
# C:\Users\Jahyun\Kinetic-modeling-and-optimization\docs\kinetic_modeling_diagram.py  (4-enzyme cascade)
# C:\Users\Jahyun\Kinetic-modeling-and-optimization\BayesianOptimization\visualization\bayesian_optimization_diagram.py  (GP update flow)

Output: {basename}_diagram.png (optional SVG save)
```

---

## Reference Files by Repo

| Purpose | Path |
|------|------|
| Chromatogram exporter | `C:\Users\Jahyun\PeakPicker\src\peakpicker\infrastructure\exporters\plot_exporter.py` |
| Deconvolution visualization | `C:\Users\Jahyun\PeakPicker\src\deconvolution_visualizer.py` |
| Korean font setup | `C:\Users\Jahyun\PeakPicker\src\solid\utils\plot_utils.py` |
| Kinetic ODE model | `C:\Users\Jahyun\Kinetic-modeling-and-optimization\KineticModeling\udh_characterization\GDH_parameter_estimation.py` |
| Surface plot utils (1190 lines) | `C:\Users\Jahyun\Kinetic-modeling-and-optimization\KineticModeling\l_ribose_cascade\model_simulation\surface_plot_utils.py` |
| MC uncertainty plot | `C:\Users\Jahyun\Kinetic-modeling-and-optimization\BayesianOptimization\tagatose_wholecell\utils\viz_utils.py` |
| BO visualization | `C:\Users\Jahyun\Kinetic-modeling-and-optimization\BayesianOptimization\visualization\bo_viz.py` |
| Biosteam plot collection | `C:\Users\Jahyun\biosteam-tagatose\biosteam\plots\plots.py` |
| Existing analysis scripts | `C:\Users\Jahyun\Kinetic-modeling-and-optimization\analyses\` |

---

## Skill Integration

- Results -> experiment-hub pattern analysis (M6)/comparison (M7)
- Results -> manuscript-writer Results/Figure
- If no kinetic raw data -> run kinetic-data-prep first
- HPLC peak quantitation -> run PeakPicker `quantify_peaks.py` first

## Notes

- ODE fitted mode: Q0 must be included in ic (setting to 0 causes fitting mismatch)
- State that trendline extrapolation has low reliability
- For Korean labels, use `Malgun Gothic` font (refer to plot_utils.setup_korean_font())

User request: $ARGUMENTS
