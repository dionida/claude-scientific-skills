---
name: lab-eda
description: >
  Lab-specific EDA skill (Haiku-powered). Complements the global
  exploratory-data-analysis skill with domain-specific analysis for
  Jahyun's data types: kinetic time-series, HPLC chromatography,
  protein sequence/clustering, and general tabular lab data.
  Generates structured markdown reports + quick summary figures.
license: MIT license
metadata:
    skill-author: lab-internal
---

# Lab-EDA (Lab-Specific Exploratory Data Analysis)

## lab-eda vs exploratory-data-analysis Decision Criteria

> **Key question**: Was the data directly generated in Jahyun's laboratory?

| Criterion | Skill to Use | Examples |
|----------|----------|------|
| Lab-generated data (kinetic/HPLC/cluster/gel/sensitivity analysis) | **lab-eda** (this skill) | kinetic xlsx, HPLC csv, SDS-PAGE images, Sobol analysis |
| General experiment Excel/CSV (condition-result tables) | **lab-eda** (this skill) | Experiment result Excel, batch comparison CSV |
| Non-standard scientific formats (200+ extensions) | **exploratory-data-analysis** (global) | .pdb, .fasta, .fastq, .mzML, .nd2, .czi, .hdf5, .sdf |
| EDA results requiring visualization | **lab-viz** integration | After EDA, graph request |

**Simple rule**: If the file is `.xlsx`, `.csv`, `.tsv`, or image (gel) and is lab data -> **lab-eda**.
If the file extension is a domain-specific scientific format -> **exploratory-data-analysis**.

Quick EDA by lab data type. Low-cost processing via Haiku agent.

## Mode Detection

| Entry condition | Mode |
|----------|------|
| kinetic / NADH / progress curve / xlsx long-format | **A: Kinetic Data EDA** (Haiku) |
| HPLC / chromatogram / peak / Chemstation / Agilent | **B: HPLC Data EDA** (Haiku) |
| sequence / clustering / PDB / foldseek / cluster | **C: Sequence/Cluster EDA** (Haiku) |
| General Excel/CSV / experiment result table | **D: General Table EDA** (Haiku) |
| Multiple files / batch comparison | **E: Batch Comparison EDA** (Haiku) |
| Gel image / SDS-PAGE / western / band | **F: Gel Image Quantification EDA** (Haiku) |
| Sensitivity analysis / Sobol / parameter influence | **G: Sensitivity Analysis EDA** (Haiku) |

---

## Common Output Format

Default output for all modes:
```
{output_dir}/{basename}_eda_report.md   <- Structured markdown report
{output_dir}/{basename}_eda_summary.png <- Key summary figure (optional)
```
Report to CEO: file path + 3-line summary only.

---

## Mode A: Kinetic Data EDA (Haiku Agent)

**Trigger**: "check kinetic data", "data quality check", "noise analysis", "replicate variability"

```
Agent(subagent_type="general-purpose", model="haiku", prompt=<below>)
```

```
Input: {input_file}  (long-format xlsx or raw Excel)
Output: {output_dir}

## Analysis items

### 1. Structure identification
- Sheet names, column list, shape
- Number of conditions (unique condition_id) / number of replicates / number of time points
- Substrate concentration combination table (A0, B0, Q0 distribution)

### 2. Data quality
- Missing value (NaN) ratio
- Whether negative values (NADH < 0) occur and where
- Verify time axis is monotonically increasing
- Whether t=0 correction was applied (if Q0 != 0 then uncorrected data)

### 3. Replicate variability
- Calculate std / mean (CV%) between replicates per condition
- Flag conditions with CV > 20%
- Detect outlier replicates (z-score > 2.5)

### 4. Reaction characteristics
- Maximum NADH per condition (plateau estimate)
- Whether plateau is reached (std of last 5 points < 0.01 mM)
- Initial reaction rate (slope from t=0~5min)

### 5. Visualization (quick overview)
- Mean +/- std time series per condition (1 figure, all conditions overlaid)
- Condition x metric heatmap (CV%, plateau %)

Output:
- {basename}_eda_report.md
- {basename}_eda_overview.png
Report file path + 3-line summary only

## Reference
# C:\Users\Jahyun\Kinetic-modeling-and-optimization\KineticModeling\gdh_characterization\analysis\GDH_noise_analysis.py (noise analysis pattern)
# C:\Users\Jahyun\Kinetic-modeling-and-optimization\KineticModeling\gdh_characterization\analysis\rogdh_input_prep_and_fit.py (structure identification)
```

---

## Mode B: HPLC Data EDA (Haiku Agent)

**Trigger**: "check HPLC data", "peak quality", "chromatogram exploration", "batch HPLC summary"

```
Agent(subagent_type="general-purpose", model="haiku", prompt=<below>)
```

```
Input: {data_dir_or_file}  (Chemstation export CSV or directory)
Output: {output_dir}

## Analysis items

### 1. File structure identification
- Number of samples, detector channels, analysis time range
- Retention time range and peak count distribution

### 2. Chromatogram quality
- Baseline stability (std of initial/final signal)
- S/N ratio estimate (peak height / baseline noise)
- Peak symmetry (asymmetry factor = 1.0 reference)

### 3. Peak summary statistics
- RT distribution per compound (mean +/- std)
- Area/height CV% (inter-batch reproducibility)
- Missing peaks (number of undetected samples)

### 4. Outlier detection
- Flag area z-score > 3.0
- Flag samples with RT shift > 0.1 min
- Flag peaks with low S/N (< 3)

### 5. Quantitation summary
- Concentration distribution per compound (histogram)
- Mean +/- SD table per condition

Output:
- {basename}_hplc_eda_report.md
- {basename}_hplc_eda_summary.png
Report file path + 3-line summary only

## Reference
# C:\Users\Jahyun\PeakPicker\scripts\hplc_analyzer_enhanced.py
# C:\Users\Jahyun\PeakPicker\src\peakpicker\ (peak detection module)
```

---

## Mode C: Sequence/Cluster EDA (Haiku Agent)

**Trigger**: "check cluster analysis", "sequence distribution", "noise structures", "cluster quality"

```
Agent(subagent_type="general-purpose", model="haiku", prompt=<below>)
```

```
Input: {result_file}  (clustering result CSV/Excel or PDB directory)
Output: {output_dir}

## Analysis items

### 1. Cluster distribution
- Total structure count / cluster count
- Cluster size distribution (histogram)
- Noise ratio (label=-1 or separate noise column)
- Singleton cluster count

### 2. Sequence length distribution (if available)
- mean +/- std, Q1-Q3
- Outliers (top/bottom 5% by length)

### 3. Cluster quality metrics
- Mean intra-cluster distance (if available)
- Variance relative to representative sequence

### 4. Anomalous structure detection
- List of noise structures
- List of clusters with size = 1

Output:
- {basename}_cluster_eda_report.md
Report file path + 3-line summary only

## Reference
# C:\Users\Jahyun\UDH_Clustering\analyze_noise_detailed.py
# C:\Users\Jahyun\UDH_Clustering\plot_cluster_analysis.py
```

---

## Mode D: General Table EDA (Haiku Agent)

**Trigger**: "check this data", "explore excel", "CSV EDA", "column distribution"

```
Agent(subagent_type="general-purpose", model="haiku", prompt=<below>)
```

```
Input: {file}  (CSV, Excel, TSV)
Output: {output_dir}

## Analysis items
1. Basic structure: shape, dtypes, column names
2. Missing values: null count / ratio per column
3. Summary statistics: describe() (numeric), value_counts() (categorical)
4. Correlation: numeric column corr() heatmap
5. Outliers: outlier count per column using IQR method
6. Duplicate rows: complete duplicates / key column duplicates

Output:
- {basename}_eda_report.md (markdown table format)
- {basename}_eda_corr.png (correlation heatmap, when 5+ columns)
Report file path + 3-line summary only
```

---

## Mode E: Batch Comparison EDA (Haiku Agent)

**Trigger**: "compare multiple files", "inter-batch comparison", "experiment consistency", "batch summary"

```
Agent(subagent_type="general-purpose", model="haiku", prompt=<below>)
```

```
Input: {file_list}  (multiple files of same format)
Output: {output_dir}

## Analysis items
1. Per-file basic statistics summary table (row/column counts, key metric mean/std)
2. CV% of key metrics across batches
3. Flag anomalous batches (batches outside overall mean +/- 2 sigma)
4. Check common columns (structural consistency across files)

Output:
- {basename}_batch_comparison.md
- {basename}_batch_comparison.png
Report file path + 3-line summary only
```

---

---

## Mode F: Gel Image Quantification EDA (Haiku Agent)

**Trigger**: "gel image", "SDS-PAGE", "western blot", "band quantification", "expression level"

```
Agent(subagent_type="general-purpose", model="haiku", prompt=<below>)
```

```
Input: {image_file}  (PNG, TIFF, JPG -- gel image)
Output: {output_dir}

## Processing approach (ImageJ style)
from PIL import Image; import numpy as np; from scipy.signal import find_peaks

1. Lane detection: vertical intensity profile -> peak positions = lane centers
2. Intensity profile: horizontal sum per lane (or ROI average)
3. Band detection: find_peaks(profile, prominence=threshold)
4. Integration: np.trapz(band_region)
5. Relative expression = band_intensity / total_intensity (or loading control)

## Output
- Lane count, band count summary
- Band relative intensity table (Excel)
- Lane intensity profile overlay figure

## Reference
# C:\Users\Jahyun\Kinetic-modeling-and-optimization\GelAnalysis\gel_analysis.py
```

---

## Mode G: Sensitivity Analysis EDA (Haiku Agent)

**Trigger**: "sensitivity analysis", "Sobol", "parameter influence", "sensitivity", "tornado plot"

```
Agent(subagent_type="general-purpose", model="haiku", prompt=<below>)
```

```
Input: {params_file}  (parameter definition + ODE model or result matrix)
Output: {output_dir}

## Processing approach
from SALib.sample import saltelli
from SALib.analyze import sobol

1. Define parameter space (bounds, names)
2. Saltelli sampling (N x (2D+2) points)
3. Model evaluation (ODE or surrogate model)
4. Sobol index calculation: S1 (first-order), ST (total effect)
5. Tornado plot: sorted by S1, with error bars

## Output
- S1/ST table per parameter
- Tornado plot figure
- Interpretation summary for top 3 parameters

## Reference
# C:\Users\Jahyun\Kinetic-modeling-and-optimization\BayesianOptimization\tagatose_wholecell\analysis\sensitivity_analysis.py
```

---

## Reference Files by Repo

| Purpose | Path |
|------|------|
| Kinetic noise analysis | `C:\Users\Jahyun\Kinetic-modeling-and-optimization\KineticModeling\gdh_characterization\analysis\GDH_noise_analysis.py` |
| Kinetic data structure | `C:\Users\Jahyun\Kinetic-modeling-and-optimization\KineticModeling\gdh_characterization\analysis\rogdh_input_prep_and_fit.py` |
| HPLC analysis pipeline | `C:\Users\Jahyun\PeakPicker\scripts\hplc_analyzer_enhanced.py` |
| Cluster noise analysis | `C:\Users\Jahyun\UDH_Clustering\analyze_noise_detailed.py` |
| Cluster plot | `C:\Users\Jahyun\UDH_Clustering\plot_cluster_analysis.py` |
| Gel image quantification | `C:\Users\Jahyun\Kinetic-modeling-and-optimization\GelAnalysis\gel_analysis.py` |
| Sensitivity analysis (Sobol) | `C:\Users\Jahyun\Kinetic-modeling-and-optimization\BayesianOptimization\tagatose_wholecell\analysis\sensitivity_analysis.py` |
| GP time-series uncertainty | `C:\Users\Jahyun\Kinetic-modeling-and-optimization\BayesianOptimization\tagatose_wholecell\analysis\260226_ipa_freeze_gp_analysis.py` |

---

## Skill Integration

```
lab-eda  --> lab-viz      (EDA results -> visualization)
         --> experiment-hub (outlier/pattern discovery -> pattern analysis M6)
         --> kinetic-data-prep (if raw data -> preprocess first)
         --> exploratory-data-analysis (if non-standard format -> global skill)
```

## Notes

- Large files (>10MB xlsx): use openpyxl read_only mode
- HPLC CSV: Chemstation export format (variable header row structure)
- Result save path: `analyses/` folder of the relevant repo or same directory as data (see MEMORY.md analysis script save location rules)

User request: $ARGUMENTS
