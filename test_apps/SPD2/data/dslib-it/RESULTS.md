# DSLIB IT: forecasting results

Duration, working hours. Leave-one-out: each project forecast from the other projects' records, fourteen projects
being too few to split in time (C2015-12 added 2026-11-21, see REPORT.md, The cut; rerun the same day). Typical
error: the median of |actual - forecast| / forecast at r 0.5. Over: the share over the forecast at r, against 1 - r.
Full output in recut.log and evaluation-duration.json (fourteen) and evaluation-duration-five.txt (the first five
alone) in prospectingclaude/.

## Whole project, against the whole-project baseline

No baseline: no two projects select the same nodes, so the whole-project forecast has nothing to match on; the plan
scaled by past overruns stands in for one (Planned work, below). With the planned cost and duration as descriptors
(rerun 2026-11-25, the earlier outputs kept as *-before-planned):

| | Model, fourteen (12 forecast) | Before the planned work | The first five alone, before it |
|---|---|---|---|
| Typical error | 36% | 65% | 97% (one of five forecast) |
| Over at r 0.5 (nominal 0.50) | 0.25 | 0.42 | 1.00 |
| Over at r 0.8 (nominal 0.20) | 0.17 | 0.25 | 1.00 |
| Over at r 0.9 (nominal 0.10) | 0.17 | 0.25 | 1.00 |

Baseline forecast, each step from its own past records alone (no context; the subsystem counts left out), accumulated
along the process (descriptors-off-duration.json, 13 forecast): 58%, over at r 0.5 / 0.8 / 0.9 0.38 / 0.31 / 0.23.

The first five, forecast from four projects and from twelve (before C2015-12 was added):

| Project | From the other four | From the other twelve |
|---|---|---|
| C2015-11 | none | 28% |
| C2015-15 | none | 71% |
| C2015-20 | 97% | 0% |
| C2015-21 | none | 85% |
| C2015-22 | none | none |

## Steps, against the plain median of the step's past records

Those in six or more projects.

| Step | n | Model / plain | Before the planned work | Over at r 0.8 |
|---|---|---|---|---|
| Project management | 14 | 53% / 39% | 39% | 0.17 |
| Coding | 13 | 78% / 94% | 92% | 0.27 |
| Technical design | 11 | 37% / 95% | 99% | 0.40 |
| Test execution | 10 | 72% / 56% | 89% | 0.38 |
| Bug fixing | 8 | 38% / 60% | 60% | 0.17 |
| Business analysis | 8 | 7% / 420% | 420% | 0.14 |
| Test preparation | 8 | 91% / 83% | 83% | 0.17 |
| Test coordination | 7 | 61% / 75% | 75% | 0.20 |
| Validation and support | 7 | 26% / 92% | 88% | 0.20 |
| Conceptual design | 6 | 80% / 90% | 90% | 0.00 |

Rerun 2026-11-26 with every arm scored on the same projects; the plain medians as that run gives them.

## Context

Not tested.

## Executors

Not tested: employees are lettered within each project, so no one's record carries across projects.

## Transfer

Not tested: one kind of project.

## Further tests

A job's steps added up as unrelated (jobs-duration.txt, rerun with the planned work): 25 jobs; too narrow (0.32
over at r 0.8, typical error 68%), adding them as if they ran long together a little closer (0.28, 70%), both 0.28 at
r 0.9. Employees are lettered within each project, so who did the work is missing.

When a step that waits on others is ready (converging-duration.txt, rerun with the planned work): 46 such steps; the
model, sampling each path, 54% typical error against 50% for each step at its median (the critical path of medians),
but calibrated better, later than its forecast at r 0.8 in 0.26 against the medians' 0.35. Before the planned work 79%
against 88%, 0.30. The whole-project and step figures are unchanged by the chain,
accumulation having already taken a job's steps in turn.

Actuals copied from the plan (dslib-plan.txt): in 19 of the 113 steps of a project every activity's actual duration
equals its planned one. Those are forecast no better than the rest (model 86% against 88%, plain 82% against 78%), so
the copied actuals do not flatter the results.

The steps' inputs set by how the work depends (REPORT.md, The transformation; rerun 2026-11-19, the earlier runs
kept as evaluation-duration-before-testing.json and -before-within.json): test preparation and coordination fed by the
design rather than the build, the design deliverables in parallel, bug fixing running alongside testing. On the
thirteen the typical error was unchanged (67%), over at r 0.8 0.27 against 0.18 before, on 11 projects: test
preparation runs alongside development, so the path and the duration forecasts are a little shorter. With C2015-12,
65% and 0.25 on 12 projects (3 over against 2.4 expected, well within chance).

The team as planned (dslib-teams.txt): the schedule assigns the employees to each activity beforehand, so the team is
known in advance. Each step's hours forecast, leave-one-out, as the median hours per employee at the step times the
team, against the plain median: better where the team does the work (technical design 58% against 98%, business
analysis 138% against 259%, test preparation 63% against 84%, coding 69% against 77%, conceptual design and test
coordination a few points), worse where the work does not scale with people (project management 57% against 39%,
validation and support 91% against 46%, bug fixing 102% against 77%, test execution 57% against 47%). A stand-in
forecaster, 6 to 14 projects a step.

Against earned value at Vanhoucke's tracking periods (dslib-periods.txt), as for the houses: the final cost forecast
at each period, the model the actual cost so far plus each step's forecast times its share not yet earned, against
the workbooks' own EAC. Typical error as a share of the final cost:

| Period | Projects | Model | Model, before the planned work | PF = 1 | PF = CPI | PF = SCI(t) | 0.8 CPI + 0.2 SPI(t) | Model closer than CPI |
|---|---|---|---|---|---|---|---|---|
| 1 | 12 | 30% | 44% | 31% | 12% | 109% | 20% | 5 of 12 |
| 2 | 11 | 16% | 23% | 13% | 17% | 27% | 13% | 5 of 11 |
| 3 | 6 | 13% | 16% | 8% | 13% | 14% | 10% | 2 of 6 |

Earned value wins at the first period and the plan (PF = 1) after it: the indices read each project's own performance
so far, where the model's step forecasts come from 13 other projects. With the planned work the model is level with
CPI from the second period, over its r 0.8 in 0.17 at the first, 0.27 at the second. No project's final cost copies its plan. Duration is not
compared: the trace holds working hours a step, the EAC(t) a calendar finish, with no calendar between them.

Contracts re-issued after extension (reissue.txt, cost, rerun with the planned work): 30 of 68 jobs changed once the
selection grew (44%); the original 126% off, over at r 0.8 0.55; re-issued 70%, 0.27; closer in 10 of 22 (before the
planned work 243% and 0.52 against 89% and 0.30, closer in 12 of 23).

The master's inferred parts varied (master-sensitivity.txt and master-sensitivity-arcs.txt, rerun with the planned
work): half the reasoned arcs dropped, 36% to 40-42%; each job's steps in a random order 36-45%; each job one step 49%
(5 forecast). Dropped one at a time, no arc gains; technical design to test preparation costs 13 points, coding to
the assembly test 7, business analysis to technical design 6 (the arc that gained 5 when dropped before the planned
work), test execution to deployment 4. The selection when a job began is
read from when each node's work started, so later subsystems count as added late.

Planned work (simulation/dslib_it/planned.py, planned.txt; added 2026-11-25): the baseline schedule's planned cost and
duration of each activity, known before the work, bound as in DSLIB construction, each step's on a node of its own
beneath the root and the project's totals on the root. On the 12 projects every run forecast:

| | Typical error | Over at r 0.8 |
|---|---|---|
| The subsystem counts, as before | 53% | 0.33 |
| And the planned cost | 33% | 0.25 |
| And the planned duration too | 34% | 0.17 |
| The plan: the planned cost scaled by the other projects' ratio of actual to planned | 30% | |
| The plan: the planned duration scaled likewise | 30% | |
| The plan on a least-squares line through the others | 40-42% | |

The steps with the planned cost: business analysis 420% to 21%, conceptual design 90% to 11%, technical design 99% to
56%, test coordination 75% to 53%, project management 39% to 27%, coding 92% to 85%; test execution (64%) still
behind the plain median (56%), and the two steps in three projects much worse (UAT support 200% to 800%, interface
design 169% to 944%). The planned duration is the planner's own estimate of
the metric, so the cost run is the like-for-like test. The model now matches the plan scaled by past overruns; it does
not beat it.

## Reading

- With four projects to learn from, the model forecast one of five, and every actual ran over; with twelve it
  forecast four of five; over the fourteen, with the planned work, it is calibrated (0.17 at r 0.8).
- On the subsystem counts alone the error stays wide (65%); with each step's planned work it nearly halves (36%),
  level with the plan scaled by past overruns (30%).
- The planned work carries the design and analysis steps (business analysis 420% to 7%, technical design 99% to
  37%, validation 88% to 26%); test execution stays behind the plain median (72% against 56%), and project
  management falls behind it (53% against 39%).
- C2015-22 gets no forecast: one of its steps, ISP design or regression testing, no other project has.
- C2015-20's exact forecast (146 hours) is to be checked.
