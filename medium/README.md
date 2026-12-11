# Medium post: working outline

Draft sections for a Medium article on the study. Status: all ten
sections drafted; figures N1-N2 and tables T1-T3 built. Headline numbers use the
Fisher randomization test (FRT).

**Working title.** Switchbacks on an airline network: replicating
Bojinov et al. and testing it against four rival designs

**Question.** On an airline network with constant or heterogeneous
treatment effects, which assignment design recovers the effect, gives
an honest test and needs the fewest days? How should a team choose?

**Target.** About 3,500 words (14 minutes), one image every 300 to 400
words. Medium has no tables or LaTeX, so tables and equations ship as
images from `src/make_figures.py`. Images live in `figures/post/`, and
captions and alt text in `figures/captions.md`.

## Publishing

Run `python -m src.build_medium`, open `medium/post.html` in a browser,
select all, copy and paste into a new Medium story. Images load from
the public GitHub copies in `figures/post` on `main` (pass
`--branch` for another branch). `medium/post_local.html` uses
local image paths, for checking the layout before pushing.

## Sections

| # | File | Section | Words | Figures and tables |
|---|---|---|---|---|
| 1 | `01_hook.md` | The question and the five designs | 300 (draft: 290) | none |
| 2 | `02_designs.md` | Five ways to flip the coin | 400 | F2 designs, T1 design table |
| 3 | `03_world.md` | The simulated airline | 450 (draft: 540) | F1 network graph, E1 model, T2 parameters |
| 4 | `04_estimators.md` | How Bojinov et al. estimate and test | 550 (draft: 550) | N1 (`13_carryover_window`), F8 FRT; equations inline, E1-E2 not needed |
| 5 | `05_bias.md` | Who estimates the right thing? | 400 (draft: 460) | F3 effect decomposition, F4 distributions |
| 6 | `06_days.md` | How many days? | 400 (draft: 450) | F6 power by horizon, T3 scorecard (C and H) |
| 7 | `07_carryover.md` | Carryover changes the decision | 450 (draft: 370) | N2 (`14_days_by_carryover`), F10b truncation |
| 8 | `08_worlds.md` | Constant against heterogeneous effects | 150 (draft: 150) | (row in T3) |
| 9 | `09_guidance.md` | Choosing a design | 350 (draft: 380) | F7 decision table |
| 10 | `10_limits.md` | What this does not show; code | 150 (draft: 170) | none |
| 11 | `11_acknowledgements.md` | Acknowledgements (Claude Code) | 50 (draft: 45) | none |
| 12 | `12_sources.md` | Sources: Bojinov et al.; Battey and Edgar; From Sampling to Design | 120 | none |

F = existing figure in `figures/post`; N = new figure; T = table image;
E = equation image. F9 (Type I error) and F10a (autocorrelation) are
optional; F11 and F12 stay in the paper's appendix. F5 (trade-off)
was dropped from section 1.

Naming: the text and the post figures spell designs out (complete
randomization, cluster randomization, whole-network switchback, pod
switchback, regional switchback) and call groups of routes clusters;
the codes (CR, CL, SB-N, SB-P, SB-R) stay in the code and the paper
figures.

Image files: N1 = `13_carryover_window.png`, N2 =
`14_days_by_carryover.png`, T1-T3 = `t1_designs.png`,
`t2_parameters.png`, `t3_scorecard.png`, E1 = `e1_model.png` (the
outcome model, drawn by `logic/viz/equation_figures.py`). Other maths
is written as plain text.
