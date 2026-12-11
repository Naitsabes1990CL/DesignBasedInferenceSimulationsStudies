# CLAUDE.md

## Project Overview
A design-based Monte Carlo study (spec: `references/Study_Spec.md`):
five assignment designs on a Chilean-style hub-and-spoke airline
network, with within-route and neighbour spillover, carryover and
AR(1,7) noise, analysed with one Horvitz-Thompson estimator, a
conservative z-test and a Fisher randomization test. Outputs: bias,
Type I error, power, days to 80 % power and MDE per design and world.

## Architecture

```
├── data/                  # Flat files; only .gitkeep is versioned
│   └── results/           # Study output: summary_<block>.csv
├── logic/                 # All Python modules and classes
│   ├── data_io.py         # CSV save/load under data/results
│   ├── preprocessing.py   # Stub (unused by the study)
│   ├── dgp/               # The world (Study_Spec §1-3)
│   │   ├── specs.py       # NetworkSpec, NoiseSpec, EffectSpec, WorldSpec
│   │   ├── network.py     # Hub-and-spoke geometry, group_sums
│   │   ├── partitions.py  # Zones of g routes, crossing share x(P_g)
│   │   ├── noise.py       # AR(1,7) series and their ACF
│   │   ├── effects.py     # Carryover weights, heterogeneity draws
│   │   ├── builder.py     # Population (frozen baseline) and its seeds
│   │   ├── outcomes.py    # Exposure, spillover, global effect tau
│   │   └── worlds.py      # Worlds C (constant) and H (heterogeneous)
│   ├── designs/           # The five assignment mechanisms (§4)
│   │   ├── base.py        # Design: blocks, draws, window probabilities
│   │   ├── cross_sectional.py  # CR and CL(g)
│   │   ├── switchback.py  # Bojinov points, SB-R(g), SB-N
│   │   └── pods.py        # SB-P(g)
│   ├── estimators/        # Horvitz-Thompson and inference (§5)
│   │   ├── ht.py          # Window indicators, HT weights and estimate
│   │   ├── variance.py    # Bojinov bound, Neyman and pod bounds
│   │   └── inference.py   # z-test, FRT p-value and CI by inversion
│   ├── experiments/       # Monte Carlo engine (§6)
│   │   ├── injection.py   # Linear effect injection (common numbers)
│   │   ├── oracle.py      # tau and the closed-form bias
│   │   ├── grid.py        # Cells and blocks A-C
│   │   └── runner.py      # run_cell / run_grid (joblib)
│   ├── analysis/          # From replications to answers (§7)
│   │   ├── metrics.py     # summarize: bias, SE ratio, rejection, coverage
│   │   ├── power.py       # Type I error, power curves
│   │   ├── sample_size.py # Required horizon T80, MDE
│   │   ├── scorecard.py   # Per-design scorecard and ranking
│   │   ├── decomposition.py  # Parts of tau captured / lost per design
│   │   ├── post_tables.py # Article tables T1-T3, days by carryover
│   │   └── showcase.py    # One experiment with both tests, kept whole
│   └── viz/               # Charts only; computes nothing
│       ├── style.py       # Palette, design hues, rcParams
│       ├── dgp_plots.py   # Network, ACF, series, carryover
│       ├── design_plots.py     # Assignment grids
│       ├── benchmark_plots.py  # Power, bias, size, T80, MDE
│       ├── profiles.py    # Post / paper output profiles, titles
│       ├── export.py      # save_figure -> figures/post|paper
│       ├── story_figures.py     # Figures 1-4: network to bias
│       ├── result_figures.py    # Figures 5-7: trade-off, power, table
│       ├── carryover_figures.py # N1-N2: estimator window, days vs m
│       ├── table_figures.py     # fig_table: tables drawn as images
│       ├── network_figure.py    # Figure 1: the network as a networkx graph
│       ├── equation_figures.py  # E1: the outcome model as an image
│       └── technical_figures.py # Figures 8-12: tests and checks
├── notebooks/             # Step-by-step walkthroughs (illustration only)
│   ├── 01_dgp_and_geometry.ipynb
│   ├── 02_assignment_mechanisms.ipynb
│   ├── 03_design_and_identifying_assumptions.ipynb
│   ├── 04_estimators_and_standard_errors.ipynb
│   └── 05_benchmark_and_takeaways.ipynb
├── figures/               # Publication figures (versioned)
│   ├── post/              # PNG for the Medium article
│   ├── paper/             # PDF, Computer Modern, for the manuscript
│   └── captions.md        # Captions and alt text, generated
├── medium/                # Medium article: outline, section drafts
├── references/            # Papers, study guides, Study_Spec.md
├── src/                   # Scripts and entrypoints
│   ├── run_study.py       # python -m src.run_study [--pilot|--showcase]
│   ├── make_figures.py    # python -m src.make_figures [--only 03 05]
│   ├── build_medium.py    # python -m src.build_medium -> medium/post.html
│   ├── smoke.py           # python -m src.smoke (one pass per layer)
│   └── tests/             # Pytest suite (run: pytest src/tests)
├── conftest.py            # Puts the repo root on sys.path for tests
├── pytest.ini             # Test paths and the `slow` marker
├── CHANGELOG.md           # One section per feature branch
├── requirements.txt
├── CLAUDE.md
└── .gitignore
```

## Directory Rules

- **`logic/`** — All Python modules and classes live here. One responsibility per file. This is the only place where reusable code should be written or imported from.
- **`data/`** — All data sources and flat files (CSV, JSON, parquet, Excel, etc.). Never version-control raw data files; only `.gitkeep` is committed.
- **`notebooks/`** — Illustration and exploratory notebooks only. Notebooks must not define reusable logic — import from `logic/` instead.
- **`src/`** — Top-level scripts and entrypoints that orchestrate logic modules. Tests live in `src/tests/` and run with `pytest src/tests` from the repo root.

## Setup
```bash
python -m venv .venv
.venv\Scripts\Activate.ps1
pip install --upgrade pip
pip install -r requirements.txt
```

## Key Conventions
- All reusable code (classes, functions, utilities) belongs in `logic/`
- Notebooks are for illustration only; no business logic defined inside them
- All data files go in `data/`, never scattered across the project root
- Keep raw data out of version control

---

## Python Coding Standards

### PEP 8
Follow the [PEP 8](https://peps.python.org/pep-0008/) style guide:

- **Indentation:** 4 spaces per level. No tabs.
- **Line length:** Max 79 characters for code; 72 for docstrings/comments.
- **Blank lines:** Two blank lines between top-level functions/classes; one between methods inside a class; sparingly within functions.
- **Type hints:** Use PEP 484 type hints with built-in types (`dict`, `list`, `tuple`) instead of `typing.Dict`, `typing.List`, etc.

### File and Function Limits
- Files: max **500 lines**. Refactor into modules if approaching the limit.
- Functions: max **50 lines**, single clear responsibility.
- Classes: max **100 lines**, single concept or entity.
- Organize code into modules grouped by feature or responsibility.

---

## Style & Conventions

### Naming
| Construct | Convention |
|---|---|
| Variables & functions | `snake_case` |
| Classes | `PascalCase` |
| Constants | `UPPER_SNAKE_CASE` |
| Private attributes/methods | `_leading_underscore` |
| Type aliases | `PascalCase` |
| Enum values | `UPPER_SNAKE_CASE` |

### Docstrings
Use **Google-style docstrings** for all public functions, classes, and modules:

```python
def calculate_discount(
    price: Decimal,
    discount_percent: float,
    min_amount: Decimal = Decimal("0.01")
) -> Decimal:
    """
    Calculate the discounted price for a product.

    Args:
        price: Original price of the product
        discount_percent: Discount percentage (0-100)
        min_amount: Minimum allowed final price

    Returns:
        Final price after applying discount

    Raises:
        ValueError: If discount_percent is not between 0 and 100
        ValueError: If final price would be below min_amount

    Example:
        >>> calculate_discount(Decimal("100"), 20)
        Decimal('80.00')
    """
```

---

## Error Handling
- Always use specific exception handling. Never use bare `except:` or `except Exception:` unless re-raising.

---

## Documentation Standards
- Every module must have a docstring explaining its purpose.
- All public functions must have complete Google-style docstrings.
- Complex logic should use inline comments with a `# Reason:` prefix.
- Keep `README.md` updated with setup instructions and examples.

---

## Modelling Approach

Always prefer using an existing module from `logic/` before reaching for an
off-the-shelf implementation. When building any statistical or machine learning
model:

1. **Check `logic/` first** — if a module already implements the needed
   functionality, use or extend it.
2. **Extend before you replace** — if an existing module is close but not
   quite right, extend it rather than writing a parallel implementation.
3. **Only add a new module** when no existing logic covers the need.
4. **Library use** — always use libraries from `requirements.txt` directly.
   Only wrap them in a `logic/` module when there is a clear reason to do so
   (e.g. shared configuration, repeated boilerplate, or hiding complexity used
   in multiple places).
