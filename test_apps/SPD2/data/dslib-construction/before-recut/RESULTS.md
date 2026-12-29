# DSLIB construction: forecasting results

Cost, euro. Leave-one-out over the 16 projects, all built in parallel from March 2016, so none can be forecast from
houses finished before it. Typical error: the median of |actual - forecast| / forecast at r 0.5. Over: the share over
the forecast at r, against 1 - r. Full output in evaluation-cost.json and unfolding-cost-paired.txt in prospectingclaude/.

## Whole project, against the whole-project baseline

Each activity's planned cost bound on its node; the house's planned cost on the house.

| | Model | Baseline | The contractor's plan |
|---|---|---|---|
| Typical error | 5% | 6% | 0.4-5% for most, 18-19% for batch A |
| Ratio error (over and under alike) | 5% | 7% | |
| Over at r 0.5 (nominal 0.50) | 0.27 | 0.45 | |
| Over at r 0.8 (nominal 0.20) | 0.27 | 0.27 | |
| Over at r 0.9 (nominal 0.10) | 0.27 | 0.18 | |

The plan corrected for bias, the house's planned cost scaled by the other houses' median ratio of actual to planned
(plan-paired.txt, testing/forecasting/plan_paired.py): 2% against the model's 5%, the plan closer on 12 of the 16 houses (sign
test p 0.08), the model less the plan +3 to +10 points resampled over houses. The houses' costs follow their plans
closely, so one factor for the contractor's overrun beats the step-by-step forecast of the whole.

Baseline forecast, each step from its own past records alone (no descriptors or context), accumulated along the
process (16 forecast): cost 15%, over at r 0.5 / 0.8 / 0.9 0.12 / 0.06 / 0.06, too wide (descriptors-off-cost.json,
2026-11-30; the 12% before had no saved run); duration 9%, 0.44 / 0.12 / 0.06 (descriptors-off-duration.json).

## Steps, against the plain median of the step's past records

| Step | n | Model / plain |
|---|---|---|
| Shell | 5 | 10% / 38% |
| Flooring | 15 | 4% / 20% |
| Stairs | 15 | 8% / 19% |
| Plastering | 15 | 7% / 15% |
| Screed | 15 | 12% / 30% |
| Electrics, phase 1 | 15 | 13% / 19% |
| Underfloor heating | 6 | 23% / 6% |
| Roof insulation | 11 | 24% / 13% |

## Context

Not tested: the estate's activities ran in fixed five-day slots.

## Executors

Not tested: no resources are recorded.

## Transfer

Not tested: the single houses forecast partly from the estate's finishing, to do.

## Further tests

### Each trade's steps in turn

Each trade's steps in turn (2026-11-21): within a trade, each step passing its product to the next, 16 links the
schedules make through other trades added, two that jumped a step (floor insulation to flooring, past screed; plumbing
phase 1 to underfloor heating, past phase 2) left out. Cost, summed, is unchanged; duration, run along the paths, the
same within a point: 7% with descriptors against 9% without, 7% along paths against 44% for the steps' sum (28% before the rebuild of 2026-11-30, the step forecasts the
same: the actual elapsed, the longest path of the recorded durations, shortened with the links dropped). Solar
before the electrics' first phase, as the order puts it, against one house of three (order-dslib-construction.txt).
Since 2026-11-30, 19 links passing no product are dropped and the shell, foundations and house added as sources
(REPORT, the transformation).

### Against the calendar span

The actual duration is the longest path of the recorded durations, so it holds no time the process does not
order. Against each house's span on the ground, first start to last end in working hours (calendar-span.txt in
data/prospectingclaude/): the path 0.80 of the span (median; 1.00 before the links passing no product were dropped),
under 0.9 in 12 of 16 houses, and the model 21% off the span, over its r 0.8 forecast in 0.69 (9% and 0.06 before).
The enclosure restored as a product (roof to windows, windows to services preparation, judged by the rule before
the figures were read) reaches only the five single houses; the estate's schedules begin after the structure. The
dropped links ordered real work that no product carries, most likely the crews and the site, which the data does
not record.

### Product lags

Product lags (lags.txt): the gap on each arc, the target's first start less the source's end (working hours at 8 a day,
weekends off). Nearly alike in every house: screed to flooring 18 days in 11 of 15, ventilation's first fix to finish
53. The schedule repeated, most long gaps other trades' work between; the screed's gap shorter in cold months (8.5
days, 4 houses) than warm (18). No product lag can be told apart from the plan.

### The fit's trials combined

DSLIB IT's ten arms on cost, as declared there (combined.txt, testing/sources/dslib_it/combined.py), the plan each step's
planned cost; on all 16 houses. Ratio scaling where too few houses fix a step's fit, with the plan mixed in at the
model's share h / (h + 2): 5% to 4% (0.31 over at r 0.8, unchanged), closer than the model as it is on 12 of 16
houses (sign test p 0.08); at h / (h + 5), 3%. The plan scaled by the others' ratio is still closer, on 12 of 16 (2%).
Calibrated on the other houses' errors, which corrects the forecast's bias as the plan's ratio does, the combination
reaches 2% too (0.19). A second set (combined-graph.txt): ridge 6%, bagging 6%, ridge with the plan 4%; none beyond
ratio scaling with the plan. A third, the steps drawn together (combined-corr.txt): a shared factor at the steps'
correlation (0.05) changes nothing; each sample's deviations from one past house 3%, with ratio scaling and the plan
3%, the overrun unchanged (0.31).

### A job's steps added up

A trade's activities added up as unrelated (jobs-cost.txt): 117 jobs; too narrow (0.28 over at r 0.8), adding them as
if they ran over together fitting better (0.23). The same trade in the same house runs over together, and neither
the trade nor the house is described: what is shared is missing from the data.

### Steps running long together

Steps running long together (correlated.txt, the 16 houses at the start): the steps' forecasts summed as the model
does, each drawn on its own, 5% typical error, over at r 0.5 / 0.8 / 0.9 in 0.38 / 0.31 / 0.31; summed as if every
step ran at the same quantile, 4%, 0.44 / 0.25 / 0.06. A house's trades run long together, so the independent sum is
too narrow at its upper end; the shared factor between could not be fitted on so few houses.

### Contracts re-issued after extension

Contracts re-issued after extension (reissue.txt, cost): 71 of 136 jobs changed (52%), the original 60% off and over
at r 0.8 0.89, re-issued 9% and 0.27, closer in 64. A trade's later steps count as added late where the contractor's
plan knew them, so the original is short partly by construction.

### Forecasting during progress

Forecasting during progress: the cost still to come after k activities done (unfolding-cost-paired.txt; the
dependent column from unfolding-cost-dependent.txt). Paired: of the 11 houses the baseline can forecast, those where
the model's median is the closer.

| Activities done | Model | Adjusted by the house's own record | Dependent on the cost so far | Baseline | Paired, model closer |
|---|---|---|---|---|---|
| 1 | 5% | 6% | 5% | 6% | 7 of 11 |
| 5 | 4% | 3% | 4% | 7% | 7 of 11 |
| 10 | 4% | 3% | 3% | 9% | 8 of 11 |
| 15 | 3% | 2% | 2% | 11% | 9 of 11 |
| 20 | 6% | 5% | 3% | 18% | 9 of 11 |
| 23 | 3% | 2% | 2% | 36% | 10 of 11 (p 0.01) |

The baseline varied between runs (3% or 6% for the first activities) because it was fitted to the other houses in a
set's order, which changes from run to run, and with so few houses the fit is sensitive to it; the houses are now
taken in sorted order, and the runs above reproduce. The model never varied.

### The project's own record

The house's own record so far (own-record.txt, 16 houses): fitted on the houses begun before each, it is never
fitted, fewer than 20 coming before; carried in full, within a point of the model at every checkpoint. The forecasts
are already within a few percent, too little left to correct.

### Against earned value, at the checkpoints

Against earned value management (housing-evm.txt), at the same checkpoints, the cost still to come: the model; the
plan, the planned cost still to do (BAC - EV); and earned value, that over the cost performance so far ((BAC - EV) /
CPI), with each activity's planned cost as bound on its node. Typical error, and the houses where the model is closer
than earned value:

| Activities done | Model | Plan | Earned value | Model closer / earned value closer |
|---|---|---|---|---|
| 1 | 5% | 3% | 7% | 10 / 6 |
| 2-4 | 5-6% | 3-4% | 3-6% | 3-5 / 11-12 |
| 7-17 | 3-5% | 3-8% | 6-10% | 9-12 / 3-6 |
| 18-23 | 5-7% | 3-7% | 3-7% | 5-9 / 6-9 |

The plan is best early, priced from what the dataset lacks; earned value's performance index carries early overruns
onto the rest and doubles its error mid-build, where the model holds; late, level. Sixteen houses of one contractor.

### Against earned value, at the tracking periods

At Vanhoucke's own tracking periods (housing-periods.txt), the final cost: the model the actual cost so far plus each
step's forecast times its share of planned cost not yet earned; earned value's forecasts as each workbook gives them.
Typical error as a share of the final cost:

| Period | Houses | Model | EAC, PF = 1 | EAC, PF = CPI | EAC, PF = SCI(t) | Model closer / CPI closer |
|---|---|---|---|---|---|---|
| 1 | 16 | 3.8% | 1.3% | 2.4% | 6.0% | 6 / 10 |
| 2 | 16 | 2.4% | 3.6% | 5.4% | 5.2% | 13 / 3 |
| 3 | 16 | 1.9% | 0.7% | 1.4% | 1.4% | 10 / 6 |
| 4 | 4 | 4.9% | 0.0% | 0.9% | 0.8% | 0 / 4 |

The model leads at the second period, mid-build, and is closer than CPI on more houses at the third, though CPI's
typical error is lower there; the plan for the rest (PF = 1) is the best overall. The model runs over its forecast
more than it should (0.25-0.38 at r 0.8).

### Pooled over the tracking periods

The same forecasts pooled over every period (housing-periods.txt, simulation.unfolding.at_periods), beside the
reference class: the whole house from the other houses' final costs, leave-one-out, at or beyond the cost so far, as
in the steps completed rows. Typical error / actual lines up with the table above, / forecast with the other tests:

| | Project-periods | Typical error / actual | / forecast | Over at r 0.8 |
|---|---|---|---|---|
| Model | 52 | 2.5% | 2.5% | 0.33 |
| Model, where the reference class forecasts | 33 | 2.4% | 2.4% | 0.30 |
| Reference class | 33 | 6.7% | 6.3% | 0.27 |

The model closer in 25 of the 33, the reference class in 8 (p 0.005). The reference class matches no other house in
19 project-periods.

### The left-out projects on the master

Whether the work recurs in DSLIB's construction projects not used: each leaf activity of the baseline schedule mapped
onto the master's 36 steps, an existing step, a new step (real work the master has no step for) or not placed (the name
does not say the work). Declared before mapping (simulation/dslib_left_out.py): every residential project outside the
sixteen, the contractor's care centre (C2016-27 to 34) included, never having been mapped; the first five by code of
each other subtype; milestones left out; the master unchanged. Every judgement is in left-out-mapping.csv (the trades'
words as pattern rows across projects, project rows first), expanded per activity in
prospectingclaude/left-out-activities.csv (left-out-report.txt). Each cell: activities (share of activities, share of
planned cost); a dash, no cost planned.

| Project | Subtype | Activities | Existing step | New step | Not placed |
|---|---|---|---|---|---|
| C2011-02 | residential | 113 | 92 (81%, 89%) | 21 (19%, 11%) | 0 |
| C2011-10 | residential | 32 | 30 (94%, 91%) | 1 (3%, 1%) | 1 (3%, 8%) |
| C2012-17 | residential | 33 | 26 (79%, 96%) | 7 (21%, 4%) | 0 |
| C2013-07 | residential | 46 | 37 (80%, 91%) | 6 (13%, 8%) | 3 (7%, 1%) |
| C2013-08 | residential | 41 | 30 (73%, 83%) | 8 (20%, 0%) | 3 (7%, 17%) |
| C2014-01 | residential | 41 | 13 (32%, 28%) | 3 (7%, 10%) | 25 (61%, 62%) |
| C2014-05 | residential | 25 | 19 (76%, 84%) | 5 (20%, 14%) | 1 (4%, 2%) |
| C2014-06 | residential | 29 | 22 (76%, 94%) | 5 (17%, 4%) | 2 (7%, 3%) |
| C2014-07 | residential | 25 | 19 (76%, 87%) | 5 (20%, 10%) | 1 (4%, 2%) |
| C2014-08 | residential | 39 | 31 (79%, 86%) | 6 (15%, 5%) | 2 (5%, 9%) |
| C2015-04 | residential | 56 | 56 (100%, 100%) | 0 | 0 |
| C2015-05 | residential | 64 | 64 (100%, 100%) | 0 | 0 |
| C2015-06 | residential | 184 | 184 (100%, 100%) | 0 | 0 |
| C2015-30 | residential | 40 | 32 (80%, 78%) | 6 (15%, 12%) | 2 (5%, 9%) |
| C2015-31 | residential | 29 | 24 (83%, 79%) | 4 (14%, 15%) | 1 (3%, 7%) |
| C2015-32 | residential | 52 | 38 (73%, 93%) | 14 (27%, 7%) | 0 |
| C2015-35 | residential | 10 | 7 (70%, 70%) | 2 (20%, 3%) | 1 (10%, 27%) |
| C2016-27 | residential | 16 | 15 (94%, 90%) | 1 (6%, 10%) | 0 |
| C2016-28 | residential | 19 | 16 (84%, 92%) | 3 (16%, 8%) | 0 |
| C2016-29 | residential | 19 | 19 (100%, 100%) | 0 | 0 |
| C2016-30 | residential | 23 | 23 (100%, 100%) | 0 | 0 |
| C2016-31 | residential | 23 | 23 (100%, 100%) | 0 | 0 |
| C2016-32 | residential | 22 | 22 (100%, 100%) | 0 | 0 |
| C2016-33 | residential | 23 | 23 (100%, 100%) | 0 | 0 |
| C2016-34 | residential | 23 | 22 (96%, 100%) | 1 (4%, 0%) | 0 |
| C2016-36 | residential | 18 | 14 (78%, -) | 4 (22%, -) | 0 |
| C2016-38 | residential | 29 | 27 (93%, 98%) | 2 (7%, 2%) | 0 |
| C2016-39 | residential | 29 | 27 (93%, 99%) | 2 (7%, 1%) | 0 |
| C2019-01 | residential | 86 | 67 (78%, 69%) | 19 (22%, 31%) | 0 |
| C2019-02 | residential | 18 | 14 (78%, 88%) | 2 (11%, 4%) | 2 (11%, 8%) |
| C2019-10 | residential | 47 | 35 (74%, 91%) | 8 (17%, 8%) | 4 (9%, 1%) |
| C2019-12 | residential | 52 | 35 (67%, -) | 16 (31%, -) | 1 (2%, -) |
| C2019-19 | residential | 25 | 20 (80%, 94%) | 5 (20%, 6%) | 0 |
| C2023-01 | residential | 30 | 21 (70%, 76%) | 9 (30%, 24%) | 0 |
| C2023-04 | residential | 30 | 19 (63%, 85%) | 11 (37%, 15%) | 0 |
| C2023-07 | residential | 41 | 33 (80%, 79%) | 8 (20%, 21%) | 0 |
| C2023-08 | residential | 47 | 40 (85%, 90%) | 7 (15%, 10%) | 0 |
| C2023-14 | residential | 34 | 24 (71%, -) | 10 (29%, -) | 0 |
| C2011-01 | commercial | 153 | 130 (85%, 94%) | 19 (12%, 6%) | 4 (3%, 0%) |
| C2011-12 | commercial | 49 | 40 (82%, 78%) | 7 (14%, 22%) | 2 (4%, 0%) |
| C2011-14 | commercial | 367 | 34 (9%, -) | 44 (12%, -) | 289 (79%, -) |
| C2012-06 | commercial | 46 | 26 (57%, -) | 18 (39%, -) | 2 (4%, -) |
| C2012-10 | commercial | 18 | 7 (39%, 69%) | 10 (56%, 27%) | 1 (6%, 4%) |
| C2011-04 | civil | 18 | 7 (39%, 60%) | 10 (56%, 39%) | 1 (6%, 1%) |
| C2011-08 | civil | 26 | 18 (69%, 80%) | 8 (31%, 20%) | 0 |
| C2012-04 | civil | 67 | 11 (16%, 6%) | 56 (84%, 94%) | 0 |
| C2012-05 | civil | 19 | 4 (21%, 19%) | 15 (79%, 81%) | 0 |
| C2012-11 | civil | 22 | 0 | 21 (95%, 98%) | 1 (5%, 2%) |
| C2011-13 | industrial | 107 | 25 (23%, 13%) | 40 (37%, 39%) | 42 (39%, 48%) |
| C2012-02 | industrial | 47 | 28 (60%, 35%) | 17 (36%, 49%) | 2 (4%, 16%) |
| C2012-07 | industrial | 163 | 37 (23%, -) | 107 (66%, -) | 19 (12%, -) |
| C2012-08 | industrial | 437 | 151 (35%, 15%) | 286 (65%, 85%) | 0 |
| C2012-16 | industrial | 86 | 10 (12%, -) | 71 (83%, -) | 5 (6%, -) |
| C2012-03 | institutional | 24 | 22 (92%, -) | 2 (8%, -) | 0 |
| C2013-03 | institutional | 55 | 16 (29%, 20%) | 10 (18%, 23%) | 29 (53%, 57%) |
| C2013-04 | institutional | 252 | 241 (96%, 88%) | 10 (4%, 6%) | 1 (0%, 6%) |
| C2013-06 | institutional | 275 | 217 (79%, 72%) | 37 (13%, 21%) | 21 (8%, 8%) |
| C2013-12 | institutional | 27 | 22 (81%, 89%) | 5 (19%, 11%) | 0 |

By subtype, pooled, and the median project's share on an existing step:

| Subtype | Projects | Activities | Existing step | New step | Not placed | Median project, activities / cost |
|---|---|---|---|---|---|---|
| Residential | 38 | 1,513 | 1,263 (83%, 59%) | 201 (13%, 8%) | 49 (3%, 34%) | 80% / 91% |
| Commercial | 5 | 633 | 237 (37%, 88%) | 98 (15%, 12%) | 298 (47%, 0%) | 57% / 78% |
| Civil | 5 | 152 | 40 (26%, 19%) | 110 (72%, 81%) | 2 (1%, 0%) | 21% / 19% |
| Industrial | 5 | 840 | 251 (30%, 15%) | 521 (62%, 79%) | 68 (8%, 6%) | 23% / 15% |
| Institutional | 5 | 633 | 518 (82%, 52%) | 64 (10%, 21%) | 51 (8%, 28%) | 81% / 80% |

- The pooled shares lean on single projects: C2014-01's floors, named by level (Etage +5) at half a million each, hold
  most of residential's not-placed cost; C2011-14, a hotel scheduled room by room with no costs, most of commercial's
  not-placed activities.
- 33 of the 36 steps are used. Buildings' new work is mostly design and permits, procurement, sewerage, demolition,
  scaffolding, facades, sills and lifts; the civil and industrial projects' is their own trades (road works, cable
  laying, turbine assembly, process plant, transport, commissioning).
- Where a structural phase is broken down (concrete, rebar, formwork), each is taken as the shell, as the houses'
  structural phases are; an unnamed fix of a trade is taken at its first.

In one line: the buildings' work lands on an existing step (the median residential and institutional project about
80% of activities and of cost); the civil and industrial projects' mostly does not (about 20%).

## Reading

- At the start the model and the whole house by its planned cost are level (5% against 6%); the contractor's plan is
  better still for most houses, priced from the bill of quantities and quotes the dataset lacks.
- The model corrects a plan's shared bias (batch A, 18% over plan in every house: 13-15% off) but does not beat an
  accurate plan.
- During progress the whole-house forecast of the cost still to come degrades (6% to 36%), knowing only the
  amount spent; the step model holds at 3-6%, knowing which activities are left, closer in most houses throughout,
  though with 11 houses only the last checkpoint is beyond chance.
  Depending on the cost so far adds little here (2% against 5% at the end), cost not building up as time does.
