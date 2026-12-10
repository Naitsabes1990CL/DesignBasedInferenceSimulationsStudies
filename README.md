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
├── notebooks/         # Five step-by-step walkthroughs, 01 to 05
├── references/        # Papers, study guides and the study spec
├── src/               # run_study.py, smoke.py and tests/
├── CHANGELOG.md       # What each feature branch added
├── requirements.txt
└── CLAUDE.md          # Coding conventions and the full module map

## Setup

### Virtual environment (Windows PowerShell)

```powershell
python -m venv .venv
.venv\Scripts\Activate.ps1
pip install --upgrade pip
pip install -r requirements.txt
```

### Initialize Claude Code

```powershell
C:\Users\Sebastian\.local\bin\claude
```

Run this from the project root. Claude will pick up `CLAUDE.md` automatically for project context.
