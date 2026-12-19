# New York parks capital projects: forecasting results

Days. Forward folds of twelve months, 2013 to 2022, 500 projects tested, each forecast from the records ended before
its year. Typical error: the median of |actual - forecast| / forecast at r 0.5. Over: the share over the forecast at
r, against 1 - r. Every project has the same four phases, so the parks test forecasting fixed phases from the
descriptors and the kinds of work, not a process derived from the selection (RATIONALE.md). Runs 2026-12-18, on the
build with the summaries' kinds of work, the park's subtype and waterfront and the buildings' age; outputs in
prospectingclaude/. The tests for the SNN paper are in SNN.md.

## Whole project

The model forecasts few projects whole: 83 of 500, as every descriptor must match a past project's
(evaluation_nyc-parks_days_300.log). On the 73 both forecast:

| | Typical error | Over at r 0.8 (nominal 0.20) |
|---|---|---|
| Model | 33% | 0.53 |
| Baseline | 30% | 0.62 |

Both run far over: the forecasts are too narrow. On proper scores (proper_scores_nyc-parks.log) the two are level on
the log error (0.30 against 0.31) and the pinball loss (0.19 against 0.21, -0.058 to +0.002), the model over less
often (-0.164 to -0.014). Calibrating on the earlier folds (conformal.log) changes nothing, too few projects whole. Contexts change nothing (the nocontext run is the same), as every
project has the same process.

### The steps

On all 500, the model against the step's own past alone (plain):

| Step | Model | Plain | Over at r 0.8 |
|---|---|---|---|
| Design | 58% | 70% | 0.40 |
| Procure | 72% | 73% | 0.69 |
| Start work | 100% | 51% | 0.46 |
| Construct | 47% | 40% | 0.25 |

Start work, a median 61 days, is 0 days on 11% of its records, the tracker dating by the month, and the model's
matches often forecast it 0. Procure runs over on 69%.

### The descriptors

With every descriptor off the model forecasts 446 whole projects, 44% against the baseline's 53% on 380, over at r 0.8
0.46 (descriptors_nyc-parks.log). On the 83 both forecast, on 30% and off 28%. The numerical descriptors alone forecast
336, 33% against the baseline's 41% on 292. So the descriptors cost the model its coverage and buy little accuracy.

### Changes to the model tried

- Falling back to fewer descriptors where none match (model_trials, fallback): 336 forecast, the 83 unchanged; on the
  209 it adds, 43% against the baseline's 45%, closer on 101, further on 78, p 0.10.
- Without funding: worse, 34% against 30%, closer on 14, further on 32, p 0.011; procurement most (72% to 87%). Funding
  helps, so whether it carries the outcome (the tracker keeps only the latest) stays open.
- Without funders: no clear change, 28% against 30% on the 83, p 0.37.
- The fit on the logarithms: 31% against 30%; design better (58% to 48%), procurement worse (72% to 85%).

### The length of the past

- Running steps counted as at least as long as they had run: the model 22% against the baseline's 31% on the 73, but
  closer on only 26, further on 29, p 0.79 (baseline-bound.txt).
- Finished projects only in the past: 30%, against 33% with every ended step.
- From the root alone, at the start: on 35, the model 39%, the baseline 41%.
- Learning curve and window: too few projects whole to read; on the projects not forward, the model 25% and the
  baseline 24% (window_nyc-parks.log).
- Drift: none, the year against the forecast's ratio rank-correlated -0.007 (-0.048 to +0.040).

### The kinds of work and the steps together

- The parts: adding any of them as a node moves no step's error (node_presence_nyc-parks.log).
- The steps' errors are independent within a project (intraclass correlation -0.01). With half the steps done, a step
  over its r 0.8 raises a warning on 81% of projects, catching 98% of overruns, so it warns of nearly everything.

### Not usable

- The evaluations of acceptable after and clean after tested no project, the main evaluation not fitting a share
  recorded at one step; the outcome is tested in SNN.md.
- The 102 start-work records ending before they began are left out, a finding (RATIONALE.md, Left out).
