# DSLIB construction: forecasting results

Cost, euro. Leave-one-out over the 24 projects (the recut of 2 December 2026: the 16 houses and the apartment
building's eight work packages), all built in parallel from March 2016, so none can be forecast from projects finished
before it. Typical error: the median of |actual - forecast| / forecast at r 0.5. Over: the share over the forecast at
r, against 1 - r. In brackets, the 16 houses before the recut (before-recut/). Full output in prospectingclaude/.

## Whole project, against the whole-project baseline

Each activity's planned cost bound on its node; the building's planned cost on the building (evaluation-cost.json).

| | Model | Baseline | The contractor's plan |
|---|---|---|---|
| Projects forecast | 24 (16) | 15 (11) | |
| Typical error | 4.4% (5%) | 12% (6%) | 0.4-5% for most houses, 18-19% for batch A |
| Ratio error (over and under alike) | 4.6% (5%) | 14% (7%) | |
| Over at r 0.5 (nominal 0.50) | 0.33 (0.27) | 0.47 (0.45) | |
| Over at r 0.8 (nominal 0.20) | 0.33 (0.27) | 0.33 (0.27) | |
| Over at r 0.9 (nominal 0.10) | 0.33 (0.27) | 0.27 (0.18) | |

The model holds across both kinds of building; the whole-project baseline, matching on the building's nodes, doubles
its error, as a finishing package and a whole house differ in size and the steps tell them apart. Duration: 6.7% (6.2%),
the baseline 13.6%, over at r 0.8 0.20 (0.27).

The plan corrected for bias, the planned cost scaled by the other projects' median ratio of actual to planned
(plan-paired.txt): 2% against the model's 5%, the plan closer on 19 of 24 (p 0.01; 12 of 16 before), the model less
the plan +1 to +4 points resampled. The costs follow their plans closely, so one factor for the contractor's overrun
beats the step-by-step forecast of the whole.

Baseline forecast, each step from its own past records alone (no descriptors or context), accumulated along the
process (descriptors-off-*.json): cost 62% (15%), duration 30% (9%). Without the planned cost the steps cannot tell a
floor of the apartment building from a house: the descriptors carry the size.

## Steps, against the plain median of the step's past records

| Step | n | Model / plain |
|---|---|---|
| Shell | 8 (5) | 1% / 42% (10% / 38%) |
| Flooring | 19 (15) | 7% / 50% (4% / 20%) |
| Stairs | 15 | 8% / 19% |
| Plastering | 19 (15) | 4% / 23% (7% / 15%) |
| Screed | 19 (15) | 21% / 39% (12% / 30%) |
| Floor insulation | 17 | 46% / 55% |
| Electrics, phase 1 | 15 | 13% / 19% |
| Underfloor heating | 6 | 23% / 6% |
| Roof insulation | 11 | 24% / 13% |

## Context

Not tested: the estate's activities ran in fixed five-day slots.

## Executors

Not tested: no resources are recorded.

## Transfer

Houses and the apartment building, each forecast from the other (testing.forecasting.transfer, the building's kind as the
type, kept out of the forecasts; transfer-apartments.txt, transfer-houses.txt; half of each kind tested, the rest of it
and every project of the other kind trained on). Cost, typical error (over at r 0.8):

| Tested | On | Steps pooled | Steps by kind | Whole by kind | Whole pooled |
|---|---|---|---|---|---|
| Apartment packages | 2 of 4 every arm forecast | 2% (0.50), 4 forecast | 32% (1.00) | 32% (1.00) | 32% (1.00) |
| Houses | 5 of 8 every arm forecast | 7% (0.20), 6 forecast | 6% (0.20) | 2% (0.00) | 2% (0.00) |

The houses lose nothing by the apartment building's records beside them (the whole house from its quantities closer
still, 2% on 5, rerun 2026-12-05); the apartment packages gain from the houses'
shared steps, though on 2 packages scored that is suggestive only.

## Further tests

### Each trade's steps in turn

Each trade's steps in turn (2026-11-21): within a trade, each step passing its product to the next, the links the
schedules make through other trades added, those jumping a step left out. Cost, summed, is unchanged by the order;
duration, run along the paths: 7% (8% along paths against the span below). Since 2026-11-30, 19 links passing no
product are dropped and the shell, foundations and house added as sources (REPORT, the transformation). Against the
order (order-dslib-construction.txt): bridged arcs 6% of project pairs against, data 4%, reasoned 0%; most against
is floor insulation before screed (4 of 17) and the electrics' finish before the plumbing's (4 of 15).

### Against the calendar span

The actual duration is the longest path of the recorded durations. Against each project's span on the ground, first
start to last end in working hours (calendar-span.txt in data/prospectingclaude/): the path 0.92 of the span (median;
1.00 before), under 0.9 in 46% of projects (0%), and the model 25% off the span (9%), over its r 0.8 forecast in 0.46
(0.06); against the path, 8% (9%). The apartment building's packages leave time between their activities the process
does not order (blocks and floors waiting on each other), which the data does not record.

### Product lags

Product lags (lags.txt): the gap on each arc, the target's first start less the source's end, in calendar days, over
24 projects (span median 137 days). The estate's gaps repeat (ventilation's second fix to its finish 53 days in 11, the
electrics' fixes 50 and 39); plastering to painting 54 days in 6, the drying time. No product lag can be told apart from
the plan.

### The fit's trials combined

DSLIB IT's ten arms on cost, as declared there (combined.txt, testing/sources/dslib_it/combined.py), on all 24 projects:
ratio scaling where too few projects fix a step's fit, with the plan mixed in at the model's share h / (h + 2): 5% to
3% (0.33 over at r 0.8), closer than the model as it is on 17 of 24 (p 0.06; 12 of 16 before); at h / (h + 5), 2%. The
plan scaled by the others' ratio is still closer, on 18 of 24 (2%). Calibrated on the other projects' errors, every arm
reaches 0.21 over at r 0.8. A second set (combined-graph.txt): ridge 7%, bagging 4% (0.21 over), neither beyond ratio
scaling with the plan. A third, the steps drawn together (combined-corr.txt): a shared factor changes nothing; each
sample's deviations from one past project 3%, with ratio scaling and the plan 2%.

### A job's steps added up

A trade's activities added up as unrelated (jobs-cost.txt): 123 jobs (117); too narrow (0.28 over at r 0.8), adding
them as if they ran over together fitting (0.20). The same trade in the same project runs over together, and neither
the trade nor the project is described: what is shared is missing from the data.

### Steps running long together

Steps running long together (correlated.txt, 22 projects at the start): the steps' forecasts summed each on its own,
5% typical error, over at r 0.5 / 0.8 / 0.9 in 0.36 / 0.36 / 0.32; summed as if every step ran at the same quantile,
5%, 0.36 / 0.14 / 0.09. A project's trades run long together, so the independent sum is too narrow at its upper end;
the correlation fitted between them is 0.00, too few projects to fit it (rerun 2026-12-16, unchanged).

### Contracts re-issued after extension

Contracts re-issued after extension (reissue.txt, cost; rerun 2026-12-07 with the model's own test of extension,
through a job's steps, their instances, inputs or outputs): 132 of 155 jobs touched (85%), the original 52% off and
over at r 0.8 0.79, re-issued 8% and 0.29, closer in 92; four trades keep their contract (KI, UT, EJ, RO). A trade's later steps count as added late where the
contractor's plan knew them, so the original is short partly by construction. Read from the baseline schedule
(2026-12-08), where every activity is planned before the work, no job is touched (0 of 155): the short original is
wholly that construction, and the houses show nothing of re-issue.

### Forecasting during progress

Forecasting during progress: the cost still to come after k activities done (unfolding-cost-paired.txt; the dependent
column from unfolding-cost-dependent.txt; rerun 2026-12-07). Paired: of the projects the baseline can forecast, those
where the model's median is the closer.

| Activities done | Model | Adjusted by the project's own record | Dependent on the cost so far | Baseline | Paired, model closer |
|---|---|---|---|---|---|
| 1 | 5% | 5% | 5% | 12% | 8 of 13 |
| 5 | 4% | 4% | 4% | 13% | 9 of 13 |
| 10 | 4% | 3% | 3% | 9% | 8 of 11 |
| 15 | 3% | 2% | 3% | 11% | 9 of 11 |
| 20 | 6% | 5% | 2% | 18% | 9 of 11 |
| 23 | 3% | 3% | 2% | 36% | 10 of 11 (p 0.01) |

The baseline scores only the 11 to 13 projects it forecasts; the apartment packages, each few activities, leave the
later checkpoints to the houses.

### The project's own record

The project's own record so far (own-record.txt, 24 projects): fitted on the projects finished before each began
(rerun 2026-12-16), it is never fitted, fewer than 20 coming before; carried in full, within a point or two of the model at every checkpoint. The
forecasts are already within a few percent, too little left to correct.

### Against earned value, at the checkpoints

Against earned value management (housing-evm.txt), at the same checkpoints, the cost still to come: the model; the
plan, the planned cost still to do (BAC - EV); and earned value, that over the cost performance so far ((BAC - EV) /
CPI), with each activity's planned cost as bound on its node. Typical error, and the projects where the model is closer
than earned value:

| Activities done | Model | Plan | Earned value | Model closer / earned value closer |
|---|---|---|---|---|
| 1 | 5% | 4% | 5% | 12 / 10 |
| 2-6 | 5-6% | 2-4% | 3-6% | 4-10 / 9-15 |
| 7-15 | 3-6% | 3-6% | 7-10% | 9-12 / 3-6 |
| 16-23 | 3-7% | 3-8% | 3-7% | 6-9 / 6-8 |

The plan is best early, priced from what the dataset lacks; earned value's performance index carries early overruns
onto the rest and doubles its error mid-build, where the model holds; late, level.

### Against earned value, at the tracking periods

At Vanhoucke's own tracking periods (housing-periods.txt), the final cost: the model the actual cost so far plus each
step's forecast times its share of planned cost not yet earned; earned value's forecasts as each workbook gives them.
Typical error as a share of the final cost:

| Period | Projects | Model | EAC, PF = 1 | EAC, PF = CPI | EAC, PF = SCI(t) | Model closer / CPI closer |
|---|---|---|---|---|---|---|
| 1 | 24 (16) | 3.5% (3.8%) | 2.5% | 3.8% | 6.4% | 13 / 11 |
| 2 | 24 (16) | 1.7% (2.4%) | 3.0% | 4.0% | 5.3% | 16 / 8 |
| 3 | 23 (16) | 1.7% (1.9%) | 1.3% | 1.3% | 1.4% | 12 / 11 |
| 4 | 4 | 4.0% (4.9%) | 0.0% | 0.9% | 0.8% | 0 / 4 |

The model leads at the second period, mid-build, and is level at the first and third; the plan for the rest (PF = 1)
is close throughout. The model runs over its forecast more than it should (0.25-0.48 at r 0.8).

### Pooled over the tracking periods

The same forecasts pooled over every period (housing-periods.txt, simulation.unfolding.at_periods), beside the
reference class: the whole project from the other projects' final costs, leave-one-out, at or beyond the cost so far.

| | Project-periods | Typical error / actual | / forecast | Over at r 0.8 |
|---|---|---|---|---|
| Model | 75 (52) | 1.8% (2.5%) | 1.8% (2.5%) | 0.44 (0.33) |
| Model, where the reference class forecasts | 45 (33) | 1.7% (2.4%) | 1.7% (2.4%) | 0.40 (0.30) |
| Reference class | 45 (33) | 12.3% (6.7%) | 12.3% (6.3%) | 0.33 (0.27) |

The model closer in 37 of the 45, the reference class in 8 (p < 0.001; 25 and 8 before). The reference class, unable
to tell a package from a house, falls further behind.

### Against earned schedule, at the tracking periods

At the same periods (housing-earned-schedule.txt), the final duration in working days: the model the days elapsed plus the
longest path of each step's forecast times its share of baseline duration not yet completed; earned schedule's
EAC(t) as each workbook gives it. Typical error as a share of the final duration:

| Period | Projects | Model | EAC(t), PF = 1 | PF = SPI(t) | PF = SCI(t) | Model closer than PF = 1 | Over at r 0.8 |
|---|---|---|---|---|---|---|---|
| 1 | 24 | 13.4% | 1.1% | 1.1% | 5.0% | 1 | 0.38 |
| 2 | 24 | 6.1% | 1.1% | 1.1% | 3.0% | 5 | 0.50 |
| 3 | 23 | 5.4% | 1.1% | 1.1% | 1.0% | 4 | 0.39 |
| 4 | 4 | 7.6% | 0.3% | 0.3% | 0.5% | 0 | 0.75 |

Earned schedule wins throughout. The projects ran close to their plans' dates, which earned schedule extends and the
model does not hold; the model forecasts the time left from the other projects' records alone, and runs over it.

With the plan (housing-earned-schedule-planned.txt): each step's planned duration informing its forecast, as its planned cost
does (37 descriptors, kept out of dataset.json's uses).

| Period | Projects | Model | Model with the plan | EAC(t), PF = 1 | With the plan closer than PF = 1 | Over at r 0.8 |
|---|---|---|---|---|---|---|
| 1 | 24 | 13.4% | 11.1% | 1.1% | 2 | 0.54 |
| 2 | 24 | 6.1% | 10.9% | 1.1% | 2 | 0.62 |
| 3 | 23 | 5.4% | 3.3% | 1.1% | 14 | 0.22 |
| 4 | 4 | 7.6% | 4.1% | 0.3% | 0 | 0.50 |

The plan helps late and hurts mid-build; earned schedule still leads. A step's planned duration is its activities'
hours summed, and the model's path runs over the steps alone, where earned schedule extends the project's own dated
plan, its waits and calendar included.

With the project's own record so far (housing-earned-schedule.txt, rerun 2026-12-05): what is left scaled by the median ratio
of the finished steps' actual hours to their forecasts, as PF = SPI(t) scales by the pace so far: 15.6%, 8.6%, 5.4%
and 9.4% by period, no better than the model alone (13.4%, 6.1%, 5.4%, 7.6%), and over at r 0.8 more often (0.43 to
0.75). The gap to earned schedule is not the project's record; it is the dated plan.

With the plan inside the model (housing-earned-schedule.txt, rerun 2026-12-05): the same dated plan earned schedule uses, its
working days from the earned schedule to the planned finish (what PF = 1 adds), times the remaining work's ratio of
actual to planned duration, each step's ratio drawn from the other projects and weighted by its planned hours not
yet done.

| Period | Projects | Plan inside the model | EAC(t), PF = 1 | Closer / further than PF = 1 | Over at r 0.8: model / PF = 1's date / PF = 1 with the model's spread |
|---|---|---|---|---|---|
| 1 | 24 | 1.1% | 1.1% | 20 / 4 | 0.21 / 0.96 / 0.29 |
| 2 | 24 | 0.4% | 1.1% | 21 / 3 | 0.29 / 0.96 / 0.25 |
| 3 | 23 | 0.4% | 1.1% | 21 / 2 | 0.35 / 0.96 / 0.74 |
| 4 | 4 | 1.2% | 0.3% | 1 / 3 | 0.25 / 0.75 / 0.50 |

Given the plan earned schedule reads, the model is closer on nearly every project at the first three periods and
calibrated near nominal, where earned schedule's single date is overrun almost always. Paired with the model's
spread, earned schedule's date runs over 0.25-0.29 at the first two periods, 0.74 at the third.

Step by step or one ratio (2026-12-05): the same plan scaled by one ratio drawn from every step's pooled is as close
or closer (0.2-0.3% against 0.4-1.0% step by step; the step-by-step forecast closer in 11 of 24, 10 of 17, 10 of 12
by period) but too narrow (0.46-0.48 over at r 0.8, against 0.21-0.35). Here most of the gain is scaling the dated
plan by the contractor's past overrun; the steps add calibration, not accuracy. (The step-by-step figures move by up
to 0.3 points from the earlier run, the random draws now shared with the pooled arm.)

### The master's inferred parts varied

Duration along the paths with the master varied (master-sensitivity.txt): as built 8% (0.12 over at r 0.8); half the
reasoned arcs dropped, 8% to 10%; each job one step, 23%; the steps' order within a job chained at random, no chain
kept the process acyclic. The steps carry the forecast; the reasoned arcs change little.

### The left-out projects on the master

Whether the work recurs in DSLIB's construction projects not used: each leaf activity of the baseline schedule mapped
onto the master's 36 steps, an existing step, a new step (real work the master has no step for) or not placed (the name
does not say the work). Declared before mapping (testing/sources/dslib_it/left_out.py): every residential project outside the
sixteen, the contractor's apartment building (C2016-27 to 34) included, never having been mapped; the first five by code of
each other subtype; milestones left out; the master unchanged. On its findings the apartment building moved into the
dataset (the recut, REPORT.md); the 30 residential projects left and the 20 of other subtypes are mapped here, the run
with the apartment building in before-recut/. Every judgement is in left-out-mapping.csv (the trades'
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
| Residential | 30 | 1,345 | 1,100 (82%, 56%) | 196 (15%, 8%) | 49 (4%, 36%) | 78% / 89% |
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
- The apartment building's eight packages (before-recut/) had 94% to 100% of their activities on an existing step;
  they moved into the dataset.

In one line: the buildings' work lands on an existing step (the median residential and institutional project about
80% of activities and of cost); the civil and industrial projects' mostly does not (about 20%).

### Well-formedness, project by project

Each project's derived process (wellformed-projects.txt): all 24 well formed, every step with a source. The houses
once found with vent-1 and floor insulation unfed were on an earlier build; vent-1 now takes its product from outside.

### Deviations read at the project

With half a project's steps done, duration (claims.txt, rerun on the recut; 22 projects, 27% overrunning their r 0.8
forecast; rerun 2026-12-17): any step over its r 0.8 raised on 64%, followed by an overrun 36% of the time, catching
83% of overruns; the steps' sum over raised on 14%, followed by an overrun 33%, catching 17%. Neither flag much above
the 27% base: deviations at half-way say little here.

### Contracts over the eligible agents

Not testable: no agents recorded (contracts-eligible.txt).

### Less history needed, with every categorical descriptor

Not testable forward (learning-curve-bounded-cap-categorical.txt, 2026-12-09): no project had finished before the
latest third was filed.

### The calendar as a qualification of time

Holiday weeks from 25 DSLIB agendas: weeks 1, 29 to 31, 52 and 53 (holidays.txt). The 42 of 396 house steps spanning 3
or more holiday weekdays run 1.23 times their forecast, 0.51 over r 0.8, against 1.00 and 0.20; within bands of the
span (2 of 4 with 5 or more of each, 41 crossing) 1.12 times, 11.8 points more over. Among those crossing, more holiday
weekdays do not run longer (−0.15); the holidays' hours a median 38% of the step. With the holidays' hours taken out
(26): 0.89 times, 0.25 over. The holidays account for the excess.

### Schedule risk analysis

Against the project's span, 24 projects (risk-analysis.txt): the baseline durations 0% typical error, so most recorded
spans equal the baselines; ProTrack's profiles through the links 2% (over r 0.5, 0.8, 0.9: 0.46, 0.42, 0.42); the model 25%
(0.46, 0.46, 0.42), and 8% against its own actual along paths (0.38, 0.12, 0.04).

How closely the records follow the plan (as-planned.txt, 661 activities at the last tracking period): 70% of durations
as planned (within 1%), half of starts on the baseline's day. 11 houses (C2016-11, 13, 15, 27 to 34) span 1.03 to 1.15
times their baseline. On those 11, risk analysis misses by 9% and the plan by 11%, both under the span every time
(over r 0.8 0.91 and 1.00); the model 42%, never over. Where the houses depart from the plan, the method forecasts
little better than the plan, and the model overshoots. The apartment building's eight (C2016-27 to 34) all start on 21
March 2016 and run 1.09 to 1.15 times their baseline, one block slipping together, not eight misses; the records name
no agents to tell more.

The activities equal to their planned duration left out of what the model learns from (copied-left-out.txt; 308 of
400 within 1%): the rest (91) run 0.37 over r 0.8 against the copied's 0.19. Forecast without the copied, the rest's
median log error is 0.232 against 0.238 (nearer on 40, further on 38, p 0.91) and the over falls to 0.32 from 0.37. Too
few to read beyond a slight gain in the limits.

The plan refined by the records, in logs at the records' weight n / (n + k), n the past projects at the activity
(plan-refined.txt): on the 92 off the plan by more than 1%, the plan 17%, the records 28%, refined 19% (k 5 and 20)
and 15% (k 100). Leaning mostly on the plan beats both, on few activities.

### Planned lags

450 house-arcs linked, 10 with a planned lag (lags-planned.txt): the planned lag misses by a median 25 working days,
assuming none 12.5, the other houses' median 14.5; the plan closest on 2.

## Reading

- At the start the model forecasts the 24 projects within 4% (5% on the 16 houses before), houses and apartment
  packages alike; the whole-project baseline falls to 12%, unable to tell a package from a house. The contractor's
  plan, scaled by its shared overrun, is better still (2%), priced from the bill of quantities and quotes the dataset
  lacks.
- The model corrects a plan's shared bias (batch A, 18% over plan in every house) but does not beat an accurate plan.
- During progress the whole-project forecast of the cost still to come degrades (12% to 36%), knowing only the
  amount spent; the step model holds at 3-6%, knowing which activities are left, closer in most projects throughout,
  only the last checkpoint beyond chance.
- The apartment building's packages leave waiting time between their activities that the process does not order, so
  against the calendar span the model is 25% off (9% on the houses).
