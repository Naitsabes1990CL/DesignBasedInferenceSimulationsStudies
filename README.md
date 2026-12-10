# Design-based inference for switchback experiments

Which experimental design recovers the true effect of a network-wide
change in an airline, with an honest test and the fewest days?

The study simulates a Chilean-style hub-and-spoke domestic network
(20 routes, 100 daily flights) where treating one flight spills over to
the other flights on its route (strongly) and to neighbouring routes
(weakly), effects carry over for m days, and outcomes are
autocorrelated at lags 1 and 7. Five designs are compared:

| Code | Design |
|---|---|
| CR | complete randomization of flights |
| CL(g) | cluster randomization of zones of g routes |
| SB-N | network-wide switchback (Bojinov, Simchi-Levi & Zhao) |
| SB-P(g) | two opposite-phase pods of zones |
| SB-R(g) | an independent switchback per zone |

Each is analysed with the same Horvitz–Thompson estimator, a z-test
with Bojinov's conservative variance bound, and a Fisher randomization
test, in a constant-effect world (C) and a heterogeneous one (H). The
full specification is `references/Study_Spec.md`; changes per branch
are in `CHANGELOG.md`.

## Quick start

```powershell
.venv\Scripts\Activate.ps1
python -m src.smoke                 # one pass through every layer (~10 s)
pytest src/tests                    # full test suite (~1 min)
python -m src.run_study --pilot     # 50 reps per cell (~2 min)
python -m src.run_study --jobs 4    # full study, 1,000 reps (~1 h)
```

The full study writes `data/results/summary_A.csv`, `summary_B.csv`
and `summary_C.csv`; the notebooks read them. `data/` is not versioned,
so run the study once before opening notebooks 3–5. Use fewer `--jobs`
on machines with little memory.

## Walkthrough notebooks

1. `01_dgp_and_geometry` — the network, spillover, zones, noise, carryover
2. `02_assignment_mechanisms` — the five designs, drawn and counted
3. `03_design_and_identifying_assumptions` — what each design assumes; bias
4. `04_estimators_and_standard_errors` — HT, variance bounds, z-test, FRT
5. `05_benchmark_and_takeaways` — scorecards, power, T₈₀, MDE, robustness,
   recommendations

## Structure

```
├── data/            # Study results (not versioned; regenerate)
├── logic/           # dgp, designs, estimators, experiments, analysis, viz
├── notebooks/       # Walkthroughs (illustration only)
├── references/      # Papers, study guides, the study spec
├── src/             # run_study.py, smoke.py, tests/
├── requirements.txt
└── CLAUDE.md        # Conventions and the full module map
```

## Setup

### Virtual environment (Windows PowerShell)

```powershell
python -m venv .venv
.venv\Scripts\Activate.ps1
pip install --upgrade pip
pip install -r requirements.txt
```

### Jupyter kernel

The notebooks in `notebooks/` expect a kernel backed by this project's
`.venv`, so they see the same pinned dependencies as the rest of the project
(`jupyter>=1.1,<2.0` and `ipykernel>=7.3,<8.0` come from `requirements.txt`).

Create the kernel once, from the project root, with the virtual environment
active:

```powershell
.venv\Scripts\Activate.ps1
python -m ipykernel install --user `
    --name designbasedinference-venv `
    --display-name "Python (DesignBasedInference)"
```

Confirm it was registered:

```powershell
jupyter kernelspec list
```

### Activating the kernel

- **Jupyter Lab / Notebook** — launch with `jupyter lab` from the project
  root, open a notebook, then pick **Python (DesignBasedInference)** from the
  kernel picker (top right, or *Kernel → Change Kernel*).
- **VS Code** — open the notebook and choose **Select Kernel → Jupyter Kernel
  → Python (DesignBasedInference)**.

The notebooks add the repository root to `sys.path` themselves, so
`from logic...` imports work as long as this kernel is selected.

To remove the kernel again:

```powershell
jupyter kernelspec uninstall designbasedinference-venv
```

### Initialize Claude Code

```powershell
C:\Users\Sebastian\.local\bin\claude
```

Run this from the project root. Claude will pick up `CLAUDE.md` automatically for project context.
