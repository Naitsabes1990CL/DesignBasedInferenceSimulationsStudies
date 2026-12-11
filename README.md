# Design-based inference for switchback experiments

A Monte Carlo study comparing five experimental designs on a simulated
airline network. It asks which design recovers the true effect of a
network-wide change with the least bias, an honest test and the
fewest days.

The network is a Chilean-style hub and spokes: 20 routes and 100
daily flights. Treating a flight spills over strongly to the other
flights on its route and weakly to neighbouring routes, effects carry
over for m days, and outcomes are autocorrelated at lags 1 and 7. The
designs are:

- complete randomization of flights (CR)
- cluster randomization of zones of routes (CL)
- a network-wide switchback (SB-N, Bojinov et al.)
- a two-pod switchback (SB-P)
- an independent switchback per zone (SB-R)

Each design is analysed with a Horvitz–Thompson estimator, a z-test
with a conservative variance bound and a Fisher randomization test.
The comparison is on bias, Type I error, power, minimum detectable
effect and the days needed for 80 % power, in a constant-effect world
and a heterogeneous-effect world.

The full specification is `references/Study_Spec.md`; changes per
branch are in `CHANGELOG.md`.

## Quick start

```powershell
.venv\Scripts\Activate.ps1
python -m src.smoke                 # one pass through every layer (~10 s)
pytest src/tests                    # full test suite (~1 min)
python -m src.run_study --pilot     # 50 reps per cell (~2 min)
python -m src.run_study --jobs 4    # full study, 1,000 reps (~1 h)
python -m src.run_study --showcase  # replication-level rows, 5 cells
python -m src.make_figures          # figures/post (PNG), figures/paper (PDF)
python -m src.build_medium          # medium/post.html, to paste into Medium
```

The full study writes `data/results/summary_A.csv`, `summary_B.csv`
and `summary_C.csv`; the notebooks read them. `data/` is not versioned,
so run the study once before opening notebooks 3–5. Use fewer `--jobs`
on machines with little memory.

## Figures

`figures/` holds the publication figures and is versioned, so a text
that cites them points at fixed files. Each figure is drawn by one
function in `logic/viz/` and exported twice: `figures/post/*.png` for a
Medium article (takeaway title inside the image, 1,400 px wide) and
`figures/paper/*.pdf` for a LaTeX manuscript (Computer Modern, no
title). Captions and alt text are in `figures/captions.md`. Headline
numbers use the Fisher randomization test.

## Walkthrough notebooks

1. `01_dgp_and_geometry` — the network, spillover, zones, noise, carryover
2. `02_assignment_mechanisms` — the five designs, drawn and counted
3. `03_design_and_identifying_assumptions` — what each design assumes; bias
4. `04_estimators_and_standard_errors` — HT, variance bounds, z-test, FRT
5. `05_benchmark_and_takeaways` — scorecards, power, T₈₀, MDE, robustness,
   recommendations

## Structure

```
├── data/              # Study results (not versioned; run src/run_study.py)
├── logic/             # All reusable code
│   ├── dgp/           # Network, zones, noise, carryover, the two worlds
│   ├── designs/       # The five assignment mechanisms
│   ├── estimators/    # Horvitz–Thompson, variance bounds, z-test, FRT
│   ├── experiments/   # Monte Carlo engine: effect injection, grid, runner
│   ├── analysis/      # Bias, Type I error, power, required days, MDE
│   ├── viz/           # Chart style and plotting functions
│   └── data_io.py     # CSV save/load for results
├── figures/           # Publication figures: post/ PNG, paper/ PDF
├── medium/            # Medium article drafts, one file per section
├── notebooks/         # Five step-by-step walkthroughs, 01 to 05
├── references/        # Papers, study guides and the study spec
├── src/               # run_study.py, make_figures.py, smoke.py, tests/
├── CHANGELOG.md       # What each feature branch added
├── requirements.txt
└── CLAUDE.md          # Coding conventions and the full module map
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
