---
name: kinetic-bo-pipeline
description: |
  Integrated meta-pipeline skill for enzyme cascade Kinetic Fitting -> Global Parameter Optimization -> Bayesian Optimization.
  Consolidates and replaces 3 sub-skills: kinetic-data-prep (Step 0), kinetic-global-fit (Step 4), bo-mpsp-optimize (Step 5).
  Orchestrates the full workflow: individual enzyme fitting (progress-curve-fitting) + whole-cell ODE calibration +
  BO MPSP optimization.

  Use this skill when:
  - Running the full workflow from individual enzyme kinetics fitting to whole-cell ODE integration
  - Iterating Global Parameter Optimization (including parameter fix/release decisions)
  - Connecting new rate equation addition to ODE model through BO execution
  - Comparing multiple fitting versions (v4a, v4b, ...) + physical plausibility validation
  - Full reporting flow including BO result comment updates in Asana tasks
  - Raw data preprocessing for kinetic experiments (formerly kinetic-data-prep)
  - Global parameter fitting and identifiability analysis (formerly kinetic-global-fit)
  - Bayesian optimization of MPSP (formerly bo-mpsp-optimize)

  For individual enzyme fitting only: use progress-curve-fitting skill
license: MIT license
metadata:
    skill-author: lab-internal
---

# Kinetic Fitting -> Global Optimization -> Bayesian Optimization Pipeline

Full enzyme cascade workflow: individual enzyme kinetics -> whole-cell ODE -> BO MPSP optimization.
Designed based on the actual case of RoGDH reversible model + v4e fitting + BO Phase 1 on 2026-03-11.

## Target System

- **Enzyme cascade**: RoGDH (galactitol -> D-tagatose), NOX, Formate dehydrogenase
- **ODE model**: `CalibratedCascade` (`calibrated_model.py`)
- **Optimization objective**: Minimize D-tagatose MPSP ($/kg), yield >= 80% constraint

## Full Workflow

```
[Step 1] Individual enzyme kinetics fitting (progress-curve-fitting skill)
   -> [Step 2] Update kinetic_params.py
   -> [Step 3] Add/modify rate equations in ODE model (calibrated_model.py)
   -> [Step 4] Global Parameter Optimization (iterative)
         +-- Parameter fix/release decision (decision point 1)
         +-- Convergence assessment + physical plausibility validation (decision point 2)
   -> [Step 5] BO execution (bo-mpsp-optimize skill)
   -> [Step 6] Results comparison + Asana reporting
```

## Key File Locations

### Model Files

| Role | File Path |
|------|---------|
| Rate equation library | `C:\Users\Jahyun\Kinetic-modeling-and-optimization\KineticModeling\l_ribose_cascade\parameter_estimation\rate_equations\RateEquationOrderedBiBi.py` |
| Whole-cell parameters | `C:\Users\Jahyun\Kinetic-modeling-and-optimization\BayesianOptimization\tagatose_wholecell\models\kinetic_params.py` |
| ODE model | `C:\Users\Jahyun\Kinetic-modeling-and-optimization\BayesianOptimization\tagatose_wholecell\models\calibrated_model.py` |
| Individual enzyme fitting results | `C:\Users\Jahyun\Kinetic-modeling-and-optimization\analyses\RoGDH_fitting\results\RoGDH_model_reversible_fit.json` |

### Fitting Script Naming Convention

```
C:\Users\Jahyun\Kinetic-modeling-and-optimization\KineticModeling\l_ribose_cascade\cascade_fitting\fit_cascade_{YYMMDD}_{version}.py
Example: fit_cascade_260308_v4e.py
```

### BO Scripts and Results

```
C:\Users\Jahyun\Kinetic-modeling-and-optimization\BayesianOptimization\scripts\bo_phase1_flask_{version}.py
C:\Users\Jahyun\Kinetic-modeling-and-optimization\outputs\bo_phase1_flask_{version}\bo_flask_{version}_e8_final.csv
```

## Step 2: Update kinetic_params.py

Add individual enzyme fitting JSON results to `kinetic_params.py`:

```python
# Example: Adding RoGDH reversible model parameters
ROGDH_PARAMS_REV = {
    "kcat_gdh":   33.12,   # s-1  forward kcat
    "km_a_gdh":   0.093,   # mM   Km NAD+
    "km_b_gdh":   0.100,   # mM   Km galactitol
    "ki_a_gdh":   0.391,   # mM   Ki NAD+
    "ki_q_gdh":   0.00248, # mM   Ki NADH
    "kcat_r_gdh": 1.251,   # s-1  reverse kcat
    "km_p_gdh":   0.0498,  # mM   Km D-tagatose
    "km_q_gdh":   0.00248, # mM   Km NADH (reverse)
    "ki_p_gdh":   0.0183,  # mM   Ki D-tagatose
    "keq_gdh":    0.0425,  # -    equilibrium constant
}
```

## Step 4: Global Parameter Optimization Iteration Pattern

### Version-by-version parameter configurations (v4 series actual cases)

| Version | Free params | km_b_gdh | futile | kLa | Physical plausibility |
|------|----------------|----------|--------|-----|------------|
| v4 | 6 | free (->0.009mM, non-physical) | fixed=0 | fixed | Caution |
| v4a | 5 | fixed=0.100 | fixed=0 | fixed | Failed (alpha runaway) |
| v4b | 6 | fixed=0.100 | fixed=0 | free (->0.0001) | Failed |
| v4c | 6 | fixed=0.100 | free | fixed | Caution |
| v4d | 7 | fixed=0.100 | free | free | OK |
| v4e | 8 | free (->0.0154) | free | free | Best |

### Generalized iteration pattern

```
1. Run base version fitting
2. Non-physical parameter detected
   |
   +-- Fix that parameter -> Does another parameter run away?
   |   +-- YES -> Identify missing mechanism -> Add new free parameter
   |   +-- NO  -> Keep fixed value and proceed
   |
   +-- Add degrees of freedom (sequentially)
       +-- Refit with warm-start -> Confirm convergence
```

## Decision Points: Physical Plausibility Criteria

| Parameter | Physical range | Non-physical signal |
|---------|-----------|------------|
| km_b_gdh (mM) | 0.01 ~ 10 | < 0.01 or > 50 |
| alpha_pntab | 1 ~ 5 | > 10 |
| qo2_basal (mmol O2/gDCW/h) | 0.05 ~ 0.30 | > 1.0 |
| effectiveness_factor | 0.15 ~ 1.0 | > 1.0 or < 0.1 |
| kLa_0rpm (h-1) | 0.005 ~ 0.5 | Boundary value (0.0001 or upper limit) |
| vmax_futile_nadph (mM/s) | 0 ~ 0.01 | > 0.05 |

### Key Patterns

| Pattern | Description | Solution |
|------|------|--------|
| Compensation effect | When parameter A is fixed, B compensates non-physically | Add new mechanism parameter within B range |
| Boundary convergence | Parameter converges to upper/lower bound | Reset search range or release parameter |
| Warm-start | Use previous version parameters as initial values | Stable convergence, required when adding new DOF |
| Futile cycle | NADPH oxidase pathway required to explain aerobic conditions | Set vmax_futile_nadph as free |

## Step 5: BO Search Space (5D, Phase 1 Flask)

```python
SEARCH_SPACE = {
    "cell_conc_gL":     (5, 50),    # g DCW/L
    "dgal_mM":          (50, 200),  # mM
    "reaction_time_h":  (6, 72),    # h
    "formate_mM":       (200, 600), # mM
    "rpm":              (0, 250),   # rpm
}
```

**Algorithm**: Sobol initialization 60 points -> Top 20 points TEA -> GP-LCB 30 additional iterations (total 50)

**Constraint**: Feasible yield >= 80%, objective function minimizes MPSP

## Input/Output Specification

### Input

| Input | Format | Description |
|------|------|------|
| Individual enzyme fitting results | JSON | Includes kcat, Km, Ki, keq |
| Existing calibrated parameters | JSON | Base version for warm-start |
| Experimental data | CSV/dict | Time-series per RPM (concentration mM vs time h) |
| BO search space definition | dict | 5D bounds |
| Asana task GID | str | For result comment update (optional) |

### Output

| Output | Format | Description |
|------|------|------|
| Optimal fitting parameters | JSON | `calibrated_v5_{date}_{version}_params.json` |
| BO results | CSV | `bo_flask_{version}_e8_final.csv` |
| Feasible optimal conditions | Text/Table | Minimum MPSP conditions with yield >= 80% |
| Report | Markdown | `{version}_result.md` |
| Asana comment | Asana API | BO result summary + experimental condition comparison |

## Usage Examples

### Full pipeline (team orchestrator)

```python
mcp__team-orchestrator__start_project(
    description="""
    RoGDH reversible model integration + Global Fit v4e + BO Phase 1
    - Step 1: Estimate RoGDH reversible model parameters with progress-curve-fitting skill
    - Step 2-3: Update kinetic_params.py + calibrated_model.py
    - Step 4: Iterate global fit (v4d -> v4e warm-start)
    - Step 5: Run BO with bo-mpsp-optimize skill
    - Step 6: Comment results on Asana task {GID}
    """
)
```

### Quick script execution for Global Fit

```bash
# Run new version fitting (warm-start from v4d)
python C:\Users\Jahyun\Kinetic-modeling-and-optimization\KineticModeling\l_ribose_cascade\cascade_fitting\fit_cascade_260308_v4e.py

# Run BO (based on v4e parameters)
python C:\Users\Jahyun\Kinetic-modeling-and-optimization\BayesianOptimization\scripts\bo_phase1_flask_v4e.py --n-initial 20 --n-calls 50 --ecoli-price 8
```

## Physical Plausibility Checklist (Required After Fitting)

- [ ] All parameters converged within physical range (refer to criteria table above)
- [ ] If km_b_gdh < 0.01 mM -> Consider experimental re-measurement or fixing
- [ ] If alpha_pntab > 5 -> Add futile NADPH cycle or new mechanism
- [ ] If kLa_0rpm is at boundary -> Obtain DO data or fix
- [ ] If qo2_basal > 1.0 mmol/gDCW/h -> Biologically unreasonable

## Integrated Skill Chain

| Stage | Skill Used |
|------|---------|
| Step 0: Raw data preprocessing | kinetic-data-prep |
| Step 1: Individual enzyme fitting | progress-curve-fitting |
| Step 5: BO execution | bo-mpsp-optimize |
| Visualization | lab-viz (mode G: BO diagnostics) |
| Report writing | experiment-hub (mode 6: pattern analysis) |

## Notes

- **Parameter fix/release decisions require human judgment** - biological interpretation needed
- Always run `sanity_check_ode()` after adding ODE rate equations (extreme conditions: RPM=0/200)
- Risk of non-convergence when fitting 8 params without warm-start -> always start from lower-param version
- Verify experimental feasibility before adopting BO results (confirm BO optimal conditions are experimentally achievable)
- Use `html_text` parameter for Asana comments (html_notes prohibited)
- If fit_loss improvement is less than 5%, recommend proceeding to BO instead of adding more versions

## Actual Results (2026-03-11, v4e)

| Parameter | v4e value | Physical plausibility |
|---------|-------|------------|
| km_b_gdh | 0.0154 mM | Acceptable (near lower bound, validation recommended) |
| alpha_pntab | 1.70 | OK |
| effectiveness_factor | 0.494 | OK |
| qo2_basal | 0.200 mmol O2/gDCW/h | OK |
| vmax_futile_nadph | 0.00197 mM/s | OK |
| fit_loss | 0.00492 | Lowest among 4 versions |

**BO Optimal Conditions (Feasible, lowest MPSP)**:
```
cell_conc_gL=46.5, dgal_mM=130, reaction_time_h=48, formate_mM=493, rpm=35
MPSP=$41.78/kg, yield=83.6%, titer=108 mM D-tagatose
```
