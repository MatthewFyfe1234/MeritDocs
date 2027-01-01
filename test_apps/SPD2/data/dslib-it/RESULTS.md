# DSLIB IT: forecasting results

Duration, working hours. Leave-one-out: each project forecast from the other projects' records, sixteen projects being
too few to split in time (the recut of 2 December 2026: C2015-17 and C2015-26, the SAP build, added). Typical error:
the median of |actual - forecast| / forecast at r 0.5. Over: the share over the forecast at r, against 1 - r. The run
without C2015-26 (prospectingclaude/without-sap/) beside the main figures; in brackets, the 14 projects before the
recut (before-recut/). Full output in prospectingclaude/.

## Whole project, against the whole-project baseline

No baseline: no two projects select the same nodes, so the whole-project forecast has nothing to match on; the plan
scaled by past overruns stands in for one (Planned work, below). Project management and validation and support are
level of effort, the kick-off handing over the scope and plan, and the duration is accumulated along the master's
paths. With the planned cost and duration as descriptors (evaluation-duration.json):

| | Model, 16 projects (15 forecast) | Without C2015-26 (14 forecast) | Before (13 of 14) |
|---|---|---|---|
| Typical error | 31% | 38% | 29% |
| Ratio error (over and under alike) | 43% | 50% | 40% |
| Over at r 0.5 (nominal 0.50) | 0.20 | 0.43 | 0.38 |
| Over at r 0.8 (nominal 0.20) | 0.13 | 0.21 | 0.23 |
| Over at r 0.9 (nominal 0.10) | 0.13 | 0.21 | 0.15 |

Cost: 35% with C2015-26, 48% without (43% before). The SAP build swings the figures, in the model's favour: its own
forecast is far off (149% on duration, 97% on cost), being unlike the client's other projects, but its records bring
the others closer, on the 14 in both runs cost 29% against 47% and duration 39% against 41%, 9 projects closer and 5
further (not beyond chance). With it the forecasts run wide (0.13 over at r 0.8). By the rule set for the recut, the
figures swing, so both are reported.

Baseline forecast, each step from its own past records alone (no context; the subsystem counts left out), accumulated
along the process (descriptors-off-duration.json): 72% (59% without C2015-26; 61% before), against 31% with the
descriptors.

On a target the master's paths do not touch, the total hours worked, the steps summed (attribution-dslib-hours.txt, 15
forecast): 35% (43% before), over at r 0.8 0.13.

## Steps, against the plain median of the step's past records

Those in eight or more projects.

| Step | n | Model / plain | Over at r 0.8 |
|---|---|---|---|
| Project management | 16 (14) | 40% / 69% (47% / 39%) | 0.20 |
| Coding | 15 (13) | 98% / 96% (63% / 86%) | 0.29 |
| Technical design | 13 (11) | 44% / 68% (45% / 90%) | 0.38 |
| Test execution | 12 (10) | 65% / 67% (73% / 56%) | 0.36 |
| Bug fixing | 10 (8) | 80% / 133% (38% / 60%) | 0.44 |
| Business analysis | 10 (8) | 41% / 92% (34% / 259%) | 0.30 |
| Test coordination | 9 (7) | 32% / 72% (58% / 76%) | 0.25 |
| Test preparation | 9 (8) | 94% / 77% (91% / 83%) | 0.25 |
| Conceptual design | 8 (6) | 77% / 930% (80% / 90%) | 0.29 |
| Validation and support | 8 (7) | 33% / 92% (39% / 68%) | 0.29 |

The model ahead of the plain median at 8 of the 10. The gain is the plan's, the fit scaling it by how past plans turned
out. Coding, where the SAP build's ABAP and Java join the client's own, has lost its gain.

## Context

Not tested.

## Executors

Not tested: employees are lettered within each project, so no one's record carries across projects.

## Transfer

Not tested: one kind of project.

## Further tests

### The steps' inputs set by how the work depends

The steps' inputs set by how the work depends (REPORT.md, The transformation): the test plan and then the test cases
drawn from the design rather than the build, each design document worked from the analysis, bug fixing on the defects
test execution and the assembly test find, its fixes to the regression tests. Test preparation runs alongside
development, so the paths, and the duration forecasts along them, are shorter than through a chain.

### The master's inferred parts varied

The master's inferred parts varied (master-sensitivity.txt, master-sensitivity-arcs.txt): half the reasoned arcs
dropped, 31% to 28-38%; each job's steps chained at random, 32-37%; each job one step, 60% (8 forecast). Dropped one at
a time, none moves the error by more than a point. The arcs are kept, as they are set by how the work depends, not by
the forecasts.

### Actuals copied from the plan

Actuals copied from the plan (dslib-plan.txt): in 26 of the 137 steps of a project (19 of 113 before) every activity's
actual duration equals its planned one. Those are forecast worse than the rest (model 105% against 59%, plain 93%
against 82%), so the copied actuals do not flatter the results.

### The team as planned

The team as planned (dslib-teams.txt): the schedule assigns the employees to each activity beforehand. Each step's
hours forecast, leave-one-out, as the median hours per employee at the step times the team, against the plain median:
better where the team does the work (conceptual design 152% against 515%, technical design 63% against 95%, bug fixing
66% against 115%, test preparation 73% against 86%, business analysis and test coordination a few points), worse
where the work does not scale with people (test execution 76% against 62%, validation and support 81% against 68%,
project management 59% against 55%); coding level (95% against 94%).

### Planned work

Planned work (testing/sources/dslib_it/planned.py, planned.txt): the baseline schedule's planned cost and duration of each
activity, each step's on the node that brings it and the project's totals on the root. On the 15 projects every run
forecast: the subsystem counts 58% (63% before); and the planned cost 33% (27%); and the planned duration too 31%
(29%). The plan scaled by the other projects' ratio of actual to planned (plan-paired.txt): 39% against the model's
33%, closer on 8 of 15 against the model's 7 (p 1.00; 6 and 7 before): level, project by project.

### Project management as level of effort

Project management as level of effort (dslib-level-of-effort.txt, 16 projects; its share of the hours a median 14%):
its hours follow the size of the work in rank, against the other steps' hours +0.89, the span in days +0.87, the
planned duration +0.88; but scaled in proportion to the other work (53%) or the span (48%), even knowing them at the
end, it is forecast worse than the plain median (55%). It grows with the project, less than in proportion.

### The cold start, from the plan

From each step's plan alone, before any project of its own (cold-start.txt, rerun 2026-12-07): the plan given 26%
(0.38 over at r 0.8); the model from k other projects' records 74-93%; the two mixed, the plan's share falling as the
past fills (M 5), 26% to three projects, 50% at five, 75% at ten. The plan alone is the better forecast of a step from few
projects.

### The fit's trials combined

Ten arms declared before any was run, all reported (combined.txt, testing/sources/dslib_it/combined.py), on the 15
projects every arm forecast. Ratio scaling where too few past projects fix a step's fit, with each step's plan mixed in
at h / (h + 2): 31% to 33% (29% to 20% before), ratio error 43% to 39%; closer than the model as it is on 7 of 15,
further on 8 (rerun 2026-12-17). The log fit with ratio scaling and the plan 25% (ratio error 25%, 0.07 over at r 0.8,
too wide; 39% calibrated). Calibrated on the other projects' errors, every arm 0.20 over at r 0.8, the best 27% (the planned cost
alone with ratio scaling and the plan). A second set (combined-graph.txt): ridge 30%, bagging 32%, ridge with the plan
30% (closer on 10 of 15, p 0.30). A third, the steps drawn together (combined-corr.txt): a shared factor and one past
project change nothing. The gains of the 14 projects (20%) do not hold on the 16: no arm is clearly ahead.

### Steps that wait on others

When a step that waits on others is ready (converging-duration.txt, 2026-12-07, through the model's accumulation): 73
such steps (50 before); the model, sampling each path, 45% typical error, level with the critical path of medians
(44%), but calibrated better, later than its forecast at r 0.8 in 0.21 against the medians' 0.34.

### A job's steps added up

A job's steps added up as unrelated (jobs-duration.txt): 45 jobs of two or more steps (36 before); narrow (0.33 over at
r 0.8, typical error 44%), adding them as if they ran long together a little better (0.31, 48%). Employees are lettered
within each project, so who did the work is missing.

### Contracts re-issued after extension

Contracts re-issued after extension (reissue.txt, cost; rerun 2026-12-07 with the model's own test of extension,
through a job's steps, their instances, inputs or outputs): 69 of 79 jobs touched (87%), 65 forecast, the original
contract 89% off, over at r 0.8 0.51; re-issued 48%, 0.32; closer in 24 of 65; most for testing (over at r 0.8 0.80
to 0.30) and project management (0.47 to 0.27). Read from the baseline schedule (2026-12-08), where every activity
is planned before the work, no job is touched (0 of 79): the figures above are the plan's later activities counted as
added, and DSLIB IT shows nothing of re-issue.

### The project's own record

The project's own record as the indices read it (dslib-periods.txt, own record): the cost so far against the model's
forecast of the work earned, the rest scaled by it in full, by a share fitted on the projects begun before (3 or more,
else the model), or by the evidence so far; and a placebo, the share fitted on another project's record. Typical error:

| Period | Projects | Model | Own record in full | Fitted | Evidence | Placebo | CPI |
|---|---|---|---|---|---|---|---|
| 1 | 15 (13) | 28% (21%) | 25% | 28% | 19% | 28% | 13% |
| 2 | 14 (12) | 16% (18%) | 19% | 16% | 17% | 16% | 10% |
| 3 | 9 (7) | 6% (8%) | 13% | 7% | 8% | 4% | 8% |

The fitted share stays near none (0.02-0.06 at the first two periods), so the fitted record is the model; the evidence
so far, carried as the periods pass, is the closest to CPI at the first (19% against 13%). Before the recut the fitted
share carried 0.58 and reached 14%. Step by step DSLIB IT has no checkpoints, every project's steps overlapping.

### Against earned value, at the tracking periods

Against earned value at Vanhoucke's tracking periods (dslib-periods.txt): the final cost forecast at each period, the
model the actual cost so far plus each step's forecast times its share not yet earned, against the workbooks' own EAC.
Rerun 2026-12-29. Typical error as a share of the final cost, in brackets the projects whose actuals do not copy the
plan:

| Period | Projects | Model | PF = 1 | PF = CPI | PF = SCI(t) | 0.8 CPI + 0.2 SPI(t) | Model closer than CPI |
|---|---|---|---|---|---|---|---|
| 1 | 15 (14) | 22% (22%) | 27% | 13% | 138% | 24% | 3 of 15 |
| 2 | 14 (13) | 11% (9%) | 13% | 10% | 25% | 12% | 7 of 14 |
| 3 | 9 (8) | 5% (4%) | 4% | 8% | 9% | 8% | 5 of 9 |
| 4 | 4 (3) | 1% (0%) | 1% | 2% | 6% | 2% | 1 of 4 |
| 5 | 2 | 7% | 3% | 2% | 3% | 2% | 0 of 2 |

Earned value (CPI) wins at the first period and is level with the model at the second: the indices read each
project's own performance so far, where the model's step forecasts come from the other projects. The plan (PF = 1)
leads at the third period, the model at the fourth (4 projects), CPI at the fifth (2). Over its r 0.8 in 0 to 0.50 of
projects. Duration is not compared: the trace holds working hours a step,
the EAC(t) a calendar finish, with no calendar between them.

### Pooled over the tracking periods

The same forecasts pooled over every period (dslib-periods.txt, simulation.unfolding.at_periods): 44 project-periods
(40 whose actuals do not copy the plan), the model's typical error 10.5% / actual (10.0%), 11.2% / forecast (10.4%),
0.32 over at r 0.8 (0.25). No reference class: the whole-project forecast matches no other
project, no two selecting the same nodes.

### The left-out projects on the master

Whether the work recurs in DSLIB's IT projects not used: each leaf activity of the baseline schedule mapped onto the
master's steps, an existing step, a new step (real work the master has no step for) or not placed (the name does not
say the work). Declared before mapping (testing/sources/dslib_it/left_out.py): DSLIB's 17 IT projects not used; C2015-26, the
SAP build, expected not to fit and reported apart; milestones (no duration, no cost) left out; the master unchanged.
On its findings C2015-17 and C2015-26 moved into the dataset (the recut, REPORT.md); the 15 left are mapped here, the
run on all 17 in before-recut/. Every judgement is in left-out-mapping.csv (a pattern row covering a project's coded
names, as C2012-09's TD, Code, UTP and UTE), expanded per activity in prospectingclaude/left-out-activities.csv
(left-out-report.txt). Each cell: activities (share of activities, share of planned cost); three projects plan no cost.

| Project | Activities | Existing step | New step | Not placed |
|---|---|---|---|---|
| C2011-05 | 21 | 4 (19%, 5%) | 14 (67%, 94%) | 3 (14%, 1%) |
| C2011-07 | 49 | 22 (45%, 25%) | 23 (47%, 74%) | 4 (8%, 1%) |
| C2011-09 | 41 | 30 (73%, 28%) | 11 (27%, 72%) | 0 |
| C2012-01 | 21 | 11 (52%, 80%) | 0 | 10 (48%, 20%) |
| C2012-09 | 265 | 265 (100%, 100%) | 0 | 0 |
| C2015-28 | 20 | 19 (95%, 96%) | 1 (5%, 4%) | 0 |
| C2016-08 | 99 | 86 (87%, 91%) | 13 (13%, 9%) | 0 |
| C2016-09 | 113 | 96 (85%, 86%) | 16 (14%, 13%) | 1 (1%, 1%) |
| C2016-43 | 49 | 24 (49%, -) | 19 (39%, -) | 6 (12%, -) |
| C2018-01 | 22 | 13 (59%, -) | 1 (5%, -) | 8 (36%, -) |
| C2018-07 | 10 | 7 (70%, 81%) | 3 (30%, 19%) | 0 |
| C2023-02 | 55 | 28 (51%, 33%) | 21 (38%, 55%) | 6 (11%, 12%) |
| C2023-03 | 76 | 55 (72%, -) | 15 (20%, -) | 6 (8%, -) |
| C2023-05 | 63 | 4 (6%, 6%) | 37 (59%, 46%) | 22 (35%, 48%) |
| C2024-03 | 143 | 97 (68%, 49%) | 35 (24%, 46%) | 11 (8%, 5%) |
| The 15 pooled | 1,047 | 761 (73%, 85%) | 209 (20%, 12%) | 77 (7%, 2%) |

- The median project: 68% of activities and 64% of planned cost on an existing step.
- The pooled cost share leans on one C2012-09 activity planned at 4.7 million, its siblings at hundreds; without it,
  63% of the 15 projects' planned cost is on an existing step, 32% new, 5% not placed.
- The new work is mostly infrastructure (64 activities), hardware installation (31), training (24), procurement (22)
  and data migration (20): installing and running systems, which the client's software projects did not do.
- On all 17 (before-recut/), C2015-17 had 43% on an existing step by its names alone and C2015-26 78%; by their phases
  nearly all their work lands on a step, so both moved into the dataset.

In one line: about two thirds of the left-out IT projects' work lands on an existing step (the median project 68% of
activities and 64% of cost), the rest mostly installing and running systems.

### Deviations read at the project

With half a project's steps done, duration (claims.txt, rerun on the recut; 15 projects, 13% overrunning their r 0.8
forecast): a flag where any step exceeds its r 0.8 value is raised on 80% and followed by an overrun 17% of the time,
catching every overrun; a flag where the steps' sum exceeds its r 0.8 raised on 33%, followed by an overrun 20%,
catching half. Too few overruns (2) to tell the two apart.

### Continuity

A step after the same employee's own step, against after another's (handover.txt; each step against the model's
forecast of it, 2026-12-07): no employee with 3 or more of each, too few.

### Contracts over the eligible agents

Each job's contract forecast from the pooled records of the agents eligible for it, against everyone's
(contracts-eligible.txt): every past record names an agent eligible for its job, the employees' qualifications
covering every project, so the two are the same records and the same forecasts. Scored forward in time, no job is
forecast either way: the first half's eight projects leave some step of every job unrecorded.

### Against earned schedule, at the tracking periods

The final duration in working days at each period (dslib-earned-schedule.txt, rerun 2026-12-29; through the houses'
test, the days elapsed and the root's actual duration bridging working hours to the EAC(t)'s finish): the model 50%,
39%, 21%, 8% and 7% by period, over at r 0.8 0.73, 0.79, 0.56, 0.50, 0.50; earned schedule at PF = 1 16%, 10%, 7%, 9%,
8% (SPI(t) 328% and 27% at the first two, far off). Earned schedule at PF = 1 leads for the first three periods, the
model level or ahead at the last two (4 and 2 projects); adjusted by the project's own record the model reads 51%, 35%,
17%, 3%, 4%. C2015-22 not scored: a step with no forecast.

With the plan inside the model (as for the houses, the dated plan's working days from the earned schedule to the
planned finish times the remaining work's ratio of actual to planned, drawn step by step from the other projects):
10.1%, 4.3%, 6.4%, 4.3% and 4.3% by period against PF = 1's 15.5%, 10.1%, 7.1%, 8.8% and 8.0%; closer in 11 of 15, 11
of 14, 8 of 9, 3 of 4 and 2 of 2; over at r 0.8 0.13, 0.21, 0.11, 0.25, 0.00. Given the plan earned schedule reads, the
model leads at every period, its forecasts a little wide.

Step by step or one ratio (rerun 2026-12-29): one ratio drawn from every step's pooled stays near earned schedule's
own figures (14.5%, 6.7%, 5.1%, 5.7%, 6.3%), and the step-by-step forecast is closer in 10 of 15, 10 of 14, 4 of 9, 3
of 4 and 2 of 2. Except at the third period, the gain is the steps': which work remains, each scaled by its own record,
not the plan scaled as a whole.

### Less history needed, with every categorical descriptor

Not testable forward (learning-curve-bounded-cap-categorical.txt, 2026-12-09): one project had finished before the
latest third was filed.

### Schedule risk analysis

The Risk Analysis sheets give every activity ProTrack's 80 / 100 / 120 profile. On 115 steps forecast both ways
(schedule-risk.txt): the plan drawn through the profiles 28% typical error, 0.20 over r 0.8, width 1.07; the model 58%,
0.25, 1.26, closer on 45. Where the actuals differ from the plan (96): 36% against 54%.

### Actuals copied from the plan

26 of 137 project steps have every activity's actual equal to its plan (dslib-plan.txt). The plan scaled by the other
projects' median actual over planned at the step: 20% typical error on those, 43% on the rest, against the model's 105%
and 59% and the plain baseline's 93% and 82%.

## Reading

- Over the sixteen, with the planned work, the model's whole-project error is 31% (29% on the fourteen before), its
  forecasts too wide (0.13 over at r 0.8); without the SAP build, 38% and calibrated (0.21). The SAP build is forecast
  badly itself but its records help the others.
- On the subsystem counts alone the error stays wide (58%); with each step's planned work it nearly halves (33%).
- The planned work carries the design and analysis steps (business analysis 92% to 41%, conceptual design 930% to 77%,
  validation 92% to 33%); test preparation stays behind the plain median, and coding has lost its gain.
- Against earned value, CPI leads at the first two tracking periods; the model is ahead at the third.
- Project management follows the size of the work in rank (+0.89), less than in proportion.
- The combined fit's gains on the fourteen (20%) do not hold on the sixteen; no arm is clearly ahead.
- C2015-22 gets no forecast: one of its steps, ISP design or regression testing, no other project has.
- C2015-20's exact forecast (146 hours) is to be checked.
