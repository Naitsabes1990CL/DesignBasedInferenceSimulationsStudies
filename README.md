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
- cluster randomization of clusters of routes (CL)
- a network-wide switchback (SB-N, Bojinov et al.)
- a two-pod switchback (SB-P)
- an independent switchback per cluster (SB-R)

Each design is analysed with a Horvitz–Thompson estimator, a z-test
with a conservative variance bound and a Fisher randomization test.
The comparison is on bias, Type I error, power, minimum detectable
effect and the days needed for 80 % power, in a constant-effect world
and a heterogeneous-effect world.

The full specification is `references/Study_Spec.md`; changes per
branch are in `CHANGELOG.md`.

## Quick start

Set up the environment first (see [Setup](#setup)). Then, from the
repository root with the virtual environment active:

```bash
python -m src.smoke                 # one pass through every layer (~10 s)
pytest src/tests                    # full test suite (~1 min)
python -m src.run_study --pilot     # 50 reps per cell (~2 min)
python -m src.run_study --jobs 4    # full study, 1,000 reps (~1 h)
python -m src.run_study --showcase  # replication-level rows, 5 cells
python -m src.make_figures          # figures/post (PNG), figures/paper (PDF)
python -m src.build_medium          # medium/post.html, to paste into Medium
```

The commands are the same on Windows, macOS and Linux. The full-study
time is for 4 parallel workers.

The full study writes `data/results/summary_A.csv`, `summary_B.csv`
and `summary_C.csv`; the notebooks and figures read them. `data/` is
not versioned, so run the study (and `--showcase`) once after cloning,
before opening notebooks 3 to 5 or running `make_figures`. Use fewer
`--jobs` on machines with little memory (each worker holds one cell).

`build_medium` points the post's images at the GitHub repository of
your `origin` remote, which must be public for Medium to load them.
Pass `--repo owner/name` to use another one.

## Figures

`figures/` holds the publication figures and is versioned, so a text
that cites them points at fixed files. Each figure is drawn by one
function in `logic/viz/` and exported twice: `figures/post/*.png` for a
Medium article (takeaway title inside the image, 1,400 px wide) and
`figures/paper/*.pdf` for a LaTeX manuscript (Computer Modern, no
title). Captions and alt text are in `figures/captions.md`. Headline
numbers use the Fisher randomization test.

## Walkthrough notebooks

1. `01_dgp_and_geometry` — the network, spillover, clusters, noise, carryover
2. `02_assignment_mechanisms` — the five designs, drawn and counted
3. `03_design_and_identifying_assumptions` — what each design assumes; bias
4. `04_estimators_and_standard_errors` — HT, variance bounds, z-test, FRT
5. `05_benchmark_and_takeaways` — scorecards, power, T₈₀, MDE, robustness,
   recommendations

## Structure

```
├── data/              # Study results (not versioned; run src/run_study.py)
├── logic/             # All reusable code
│   ├── dgp/           # Network, clusters, noise, carryover, the two worlds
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
├── src/               # run_study, make_figures, build_medium, smoke, tests/
├── CHANGELOG.md       # What each feature branch added
├── requirements.txt
└── CLAUDE.md          # Coding conventions and the full module map
```

## Setup

Requires git and Python 3.13, the version the study was built and
tested with.

### Get the code

```bash
git clone https://github.com/<owner>/DesignBasedInferenceSimulationsStudies.git
cd DesignBasedInferenceSimulationsStudies
```

Replace `<owner>` with the account you clone from, or your fork.

### Virtual environment

Windows (PowerShell):

```powershell
python -m venv .venv
.venv\Scripts\Activate.ps1
python -m pip install --upgrade pip
pip install -r requirements.txt
```

macOS and Linux:

```bash
python3 -m venv .venv
source .venv/bin/activate
python -m pip install --upgrade pip
pip install -r requirements.txt
```

If PowerShell refuses to run the activation script, allow local
scripts for your user once with
`Set-ExecutionPolicy -Scope CurrentUser RemoteSigned`.

### Jupyter kernel

The notebooks in `notebooks/` expect a kernel backed by this project's
`.venv`, so they see the same pinned dependencies as the rest of the
project (`jupyter` and `ipykernel` come from `requirements.txt`).
Create it once, from the repository root, with the virtual
environment active:

```bash
python -m ipykernel install --user --name designbasedinference-venv --display-name "Python (DesignBasedInference)"
jupyter kernelspec list             # confirm it is registered
```

Then select it:

- **Jupyter Lab or Notebook:** run `jupyter lab` from the repository
  root, open a notebook and pick **Python (DesignBasedInference)** in
  the kernel picker (top right, or *Kernel → Change Kernel*).
- **VS Code:** open the notebook and choose **Select Kernel → Jupyter
  Kernel → Python (DesignBasedInference)**.

The notebooks add the repository root to `sys.path` themselves, so
`from logic...` imports work once this kernel is selected. To remove
the kernel: `jupyter kernelspec uninstall designbasedinference-venv`.

### Claude Code (optional)

The repository was built with [Claude Code](https://docs.claude.com/en/docs/claude-code/overview),
and `CLAUDE.md` holds the coding conventions and module map it reads
for project context. To use it, install Claude Code by following the
[setup guide](https://docs.claude.com/en/docs/claude-code/setup), then
start it from the repository root:

```bash
claude
```

Claude Code loads `CLAUDE.md` automatically. Nothing in the study
depends on it: every result can be reproduced with the commands above.
