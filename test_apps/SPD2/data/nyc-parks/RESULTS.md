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

### The agency's projections as a rival

1,635 phases with a projected length (plan-steps.txt): typical error the projection 29%, scaled 27%, the model 41%
(construction 16% against 39%, design 30% against 46%, procurement 45% and scaled 36% against 39%). The projection
equals the actual on 19% (31% at construction), the tracker keeping the latest, so the lead is partly the record
copying the plan. The model over r 0.8 0.35. On the 1,327 phases whose record is off the projection by more than 1%:
the projection 42%, scaled 38%, the model 44% (0.37 over), construction 26% against 44%. With the copies set aside the
projection still leads.

The phases equal to their projection left out of what the model learns from (copied-left-out.txt; 877 of 4,826 within
1%): the copied run 0.26 over r 0.8 with a median log error 0.33, the rest 0.37 and 0.46. On 1,569 of the rest the
forecast without the copied is no better: 0.470 against 0.459, nearer on 254, further on 297 (p 0.07), over 0.35 both.
Unlike Cincinnati's estimates, the copies here do not mislead the model.

The projection refined by the records, in logs at the records' weight n / (n + k), n the past projects at the phase
(plan-refined.txt, 3,000 phases): the projection 34%, the records 40%, refined 39% to 40% (k 5 to 100); on the 2,436
off the projection by more than 1%, all 51%. The projection's lead is in the copies; past them, nothing to refine.

### The fiscal year's end

Every nyc-parks date is month-level, each start and end on the 1st, so any figure in days carries a month's rounding
at each end, and a span under a month cannot be read. Read by month (calendar-fiscal.txt, 3,201 phases), 10.5% end in
June, the fiscal year's last month, against 8.3% of the year; construction 14.5%. Within each phase and fiscal year
those ending in June ran 0.91 times the rest against the forecast, over r 0.8 0.06 less (270 phases). Some
construction is closed out before the year ends, and a little quicker.

### A budget line across projects

The share of the log ratio to the forecast lying between budget lines, against the projects shuffled among lines within
their borough (shared-line-days.txt): 0.45 to 0.55, design p 0.023, start 0.028, construction 0.080, procurement 0.20.
The line as a context (83 projects): 27% against 30% without, over r 0.8 0.52 against 0.54. A little, both far over.

### The rater

1,194 projects (raters.txt): the change in the share rated acceptable against the change in the inspectors' strictness
−0.27 (p below 0.001), the strictness carrying 6% of the change's variance: the outcome partly reads who inspected.
The inspectors as a context on the share acceptable after (40 projects): 5% against 7% without, 0.40 over r 0.8
against 0.41. Too few projects to read.

### The arcs

The master varied (master-sensitivity.txt, 2026-12-30, 50 projects scored on their elapsed time): 35% as built, 0.54
over at r 0.8. With one of its 3 reasoned arcs dropped, 46% to 78% (0.65 to 0.80 over); with each job's steps chained
at random, 35% to 74%; with each job one step, 36% on the 16 forecast. The forecast turns on the arcs.

### Not usable

- The evaluations of acceptable after and clean after fit a share recorded at one step poorly (40 projects at most,
  The rater); the outcome is tested in SNN.md.
- The 102 start-work records ending before they began are left out, a finding (RATIONALE.md, Left out).
