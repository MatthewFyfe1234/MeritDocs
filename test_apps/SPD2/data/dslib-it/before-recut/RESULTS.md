# DSLIB IT: forecasting results

Duration, working hours. Leave-one-out: each project forecast from the other projects' records, fourteen projects being too few to split in time. Typical error: the median of |actual - forecast| / forecast at r 0.5. Over: the share over the forecast at r, against 1 - r. Full output in evaluation-duration.json in prospectingclaude/.

## Whole project, against the whole-project baseline

No baseline: no two projects select the same nodes, so the whole-project forecast has nothing to match on; the plan scaled by past overruns stands in for one (Planned work, below). Project management and validation and support are level of effort, alongside the work rather than ahead of it, the kick-off handing over the scope and plan (REPORT.md, The transformation, rebuilt 2026-11-30), and the duration is accumulated along the master's paths. With the planned cost and duration as descriptors:

| | Model (13 of 14 forecast) |
|---|---|
| Typical error | 29% |
| Ratio error (over and under alike) | 40% |
| Over at r 0.5 (nominal 0.50) | 0.38 |
| Over at r 0.8 (nominal 0.20) | 0.23 |
| Over at r 0.9 (nominal 0.10) | 0.15 |

Baseline forecast, each step from its own past records alone (no context; the subsystem counts left out), accumulated along the process (descriptors-off-duration.json, 13 forecast): 61% against 29% with the descriptors, over at r 0.8 0.23 each.

On a target the master's paths do not touch, the total hours worked, the steps summed (attribution-dslib-hours.txt, 13 forecast): 43%, over at r 0.8 0.31, too narrow. The duration along the paths is the easier target: the paths run steps side by side, so a step forecast long beside a shorter one costs nothing.

## Steps, against the plain median of the step's past records

Those in six or more projects.

| Step | n | Model / plain | Over at r 0.8 |
|---|---|---|---|
| Project management | 14 | 47% / 39% | 0.23 |
| Coding | 13 | 63% / 86% | 0.25 |
| Technical design | 11 | 45% / 90% | 0.18 |
| Test execution | 10 | 73% / 56% | 0.33 |
| Bug fixing | 8 | 38% / 60% | 0.29 |
| Business analysis | 8 | 34% / 259% | 0.25 |
| Test preparation | 8 | 91% / 83% | 0.29 |
| Test coordination | 7 | 58% / 76% | 0.17 |
| Validation and support | 7 | 39% / 68% | 0.17 |
| Conceptual design | 6 | 80% / 90% | 0.00 |

Each step reads its own plan alone (a subsystem's design, code and tests its own nodes beneath the component), every arm on the same projects, the plain medians as the run gives them. The model ahead of the plain median at 7 of the 10. The gain is the plan's, the fit scaling it by how past plans turned out; six to fourteen projects a step.

## Context

Not tested.

## Executors

Not tested: employees are lettered within each project, so no one's record carries across projects.

## Transfer

Not tested: one kind of project.

## Further tests

### The steps' inputs set by how the work depends

The steps' inputs set by how the work depends (REPORT.md, The transformation): the test plan and then the test cases drawn from the design rather than the build, each design document worked from the analysis, bug fixing on the defects test execution and the assembly test find, its fixes to the regression tests. Test preparation runs alongside development, so the paths, and the duration forecasts along them, are shorter than through a chain.

### The master's inferred parts varied

The master's inferred parts varied (master-sensitivity.txt and master-sensitivity-arcs.txt, rerun on the rebuild): half the reasoned arcs dropped, 29% to 20-30%; each job's steps in a random order 26-39%; each job one step 58% (6 forecast). Dropped one at a time, none is needed: business analysis to technical design gains 2 points, the rest within a point. On 13 projects, noisy; the arcs are kept, as they are set by how the work depends, not by the forecasts; the records' order (REPORT.md, Record quality) is the evidence on them. The selection when a job began is read from when each node's work started, so later subsystems count as added late.

### Actuals copied from the plan

Actuals copied from the plan (dslib-plan.txt): in 19 of the 113 steps of a project every activity's actual duration equals its planned one. Those are forecast no better than the rest (model 81% against 55%, plain 82% against 78%), so the copied actuals do not flatter the results.

### The team as planned

The team as planned (dslib-teams.txt): the schedule assigns the employees to each activity beforehand, so the team is known in advance. Each step's hours forecast, leave-one-out, as the median hours per employee at the step times the team, against the plain median: better where the team does the work (technical design 58% against 98%, business analysis 138% against 259%, test preparation 63% against 84%, coding 69% against 77%, conceptual design and test coordination a few points), worse where the work does not scale with people (project management 57% against 39%, validation and support 91% against 46%, bug fixing 102% against 77%, test execution 57% against 47%). A stand-in forecaster, 6 to 14 projects a step.

### Planned work

Planned work (testing/sources/dslib_it/planned.py, planned.txt): the baseline schedule's planned cost and duration of each activity, known before the work, each step's on the node that brings it and the project's totals on the root. On the 13 projects every run forecast:

| | Typical error | Over at r 0.8 |
|---|---|---|
| The subsystem counts | 63% | 0.23 |
| And the planned cost | 27% | 0.31 |
| And the planned duration too | 29% | 0.23 |
| The plan: the planned cost scaled by the other projects' ratio of actual to planned | 32% | |
| The plan: the planned duration scaled likewise | 32% | |
| The plan on a least-squares line through the others | 44-46% | |

### The steps with the planned cost

The steps with the planned cost: business analysis 420% to 21%, conceptual design 90% to 11%, technical design 99% to 56%, test coordination 75% to 53%, project management 39% to 27%, coding 92% to 85%; test execution (64%) still behind the plain median (56%), and the two steps in three projects much worse (UAT support 200% to 800%, interface design 169% to 944%). The planned duration is the planner's own estimate of
the metric, so the cost run is the like-for-like test. The model with the planned cost (27%) is a little ahead of the plan scaled by past overruns (32%), its spread too narrow (0.31 over at r 0.8). Project by project the two are level (plan-paired.txt, testing/forecasting/plan_paired.py): the model closer on 6 of the 13, the plan on 7 (sign test p 1.00), the model less the plan -26 to +21 points resampled over projects; the 4 points are noise on 13 projects.

### Project management as level of effort

Project management as level of effort (dslib-level-of-effort.txt): since the rebuild it runs alongside the work. Its hours follow the size of the work in rank, against the other steps' hours +0.83, the span in days +0.84 and the project's planned duration +0.83 (14 projects; its share of the hours a median 15%); but scaled in proportion to the other work (55%) or the span (45%), even knowing them at the end, it is forecast worse than the plain median (39%). It grows with the project, less than in proportion: a fixed part and a part that follows the work.

### The cold start, from the plan

From each step's plan alone, before any project of its own (cold-start.txt, rerun on the rebuild, the plan read from the node bringing the step; project management, brought by the root, none): the plan given 40% (0.31 over at r 0.8); the model from k other projects' records 70-89%; the two mixed, the plan's share falling as the past fills (M 5), 40% to three projects, 51% at five, 67% at ten. The plan alone is the better forecast of a step from few projects.

### The fit's trials combined

Ten arms declared before any was run, all reported (combined.txt, testing/sources/dslib_it/combined.py; IMPLEMENTATION.md
has the switches), on the 13 projects every arm forecast. Where too few past projects fix a step's fit, scaling it by
one input's ratio rather than resampling unscaled, with each step's plan mixed in at the model's share h / (h + 2):
29% to 20%, ratio error 40% to 23%, 0.15 over at r 0.8 (calibrated on the other projects' errors, 27% and 0.23);
all 14 projects forecast. Each alone: ratio scaling 27%, the plan mix 29%. Adding the robust fit, the log fit or the
planned cost alone as descriptors does no better (23-32%; rerun on the rebuild of 2026-11-30); the plan mixed in at
h / (h + 5) 21%, 17% calibrated. Project by project the gain is not clear: closer than the model as it is on 8 of 13
and further on 5, likewise against the plan scaled by the others' ratio (32%), sign test p 0.58. The median moves by
more than the projects can show. A second set, declared before it ran (combined-graph.txt): ridge 28% (ratio error
28%), bagging 20% (ratio error 20%, but 0.08 over at r 0.8 and 36% calibrated), ridge with the plan 26%; none clearly
beyond ratio scaling with the plan. A third, the steps drawn together (combined-corr.txt): a shared factor changes
nothing; each sample's deviations from one past project 29% (ratio error 40%), the overrun unchanged (0.23); with
ratio scaling and the plan, 21%, no gain.

### Steps that wait on others

When a step that waits on others is ready (converging-duration.txt, rerun on the rebuild of 2026-11-30): 50 such steps; the model, sampling each path, 46% typical error, level with each step at its median (the critical path of medians, 47%), but calibrated better, later than its forecast at r 0.8 in 0.24 against the medians' 0.42. The whole-project and step figures are unchanged by the chain, accumulation having already taken a job's steps in turn.

### A job's steps added up

A job's steps added up as unrelated (jobs-duration.txt, rerun on the rebuild of 2026-11-30): 36 jobs of two or more steps; a little narrow (0.28 over at r 0.8, 0.22 at r 0.9, typical error 46%), adding them as if they ran long together a little better at r 0.8 (0.25, 47%). Employees are lettered within each project, so who did the work is missing.

### Contracts re-issued after extension

Contracts re-issued after extension (reissue.txt, cost, rerun on the rebuild): where the job changed once the
selection grew, 27 forecast, the original contract 185% off, over at r 0.8 0.59; re-issued 49%, 0.30; closer in 14 of 27; most for testing (over at r 0.8 0.86 to 0.14).
### The project's own record

The project's own record as the indices read it (dslib-periods.txt, own record; testing/forecasting/own_record.py for the datasets step by step): the cost so far against the model's forecast of the work earned, the rest scaled by it in full, by a share fitted on the projects begun before it at the period (3 or more, else the model), or more as the periods pass; and a placebo, the share fitted on another project's record at random. Typical error:

| Period | Projects | Model | Own record in full | Fitted (share carried, projects fitted) | Growing with the periods | Placebo | CPI | Fitted closer than CPI |
|---|---|---|---|---|---|---|---|---|
| 1 | 13 | 21% | 18% | 14% (0.58, 10) | 15% | 17% | 13% | 8 of 13 |
| 2 | 12 | 18% | 20% | 19% (0.68, 9) | 21% | 18% | 15% | 5 of 12 |
| 3 | 7 | 8% | 14% | 13% (0.51, 4) | 6% | 8% | 9% | 2 of 7 |

At the first period about three fifths of the record carries; fitted, it is level with CPI (14% against 13%) and ahead of the placebo (17%), though over its r 0.8 as often as the model (0.38). At the second it is behind CPI and level with the placebo; at the third, on 4 projects fitted, worse. On 13 projects, suggestive only. Fitted on every other project, later ones included (the run before), the first period read 12%. The two periods four and five have two projects each, too few to fit. Step by step DSLIB IT has no checkpoints, every project's steps overlapping; at a time into the project (own-record.txt, dslib-it-time) 5 to 7 projects a checkpoint, too few.

### Against earned value, at the tracking periods

Against earned value at Vanhoucke's tracking periods (dslib-periods.txt), as for the houses: the final cost forecast at each period, the model the actual cost so far plus each step's forecast times its share not yet earned, against the workbooks' own EAC. Typical error as a share of the final cost:

| Period | Projects | Model | PF = 1 | PF = CPI | PF = SCI(t) | 0.8 CPI + 0.2 SPI(t) | Model closer than CPI |
|---|---|---|---|---|---|---|---|
| 1 | 13 | 21% | 36% | 13% | 138% | 24% | 4 of 13 |
| 2 | 12 | 18% | 14% | 15% | 25% | 13% | 4 of 12 |
| 3 | 7 | 8% | 7% | 9% | 12% | 9% | 1 of 7 |

Earned value wins at the first period and the plan (PF = 1) after it: the indices read each project's own performance so far, where the model's step forecasts come from 13 other projects. The model is behind CPI at the first period (21% against 13%) and level with it after; over its r 0.8 in 0.38 at the first, 0.50 at the second. No project's final cost copies its plan. Duration is not compared: the trace holds working hours a step, the EAC(t) a calendar finish, with no calendar between them.

### Pooled over the tracking periods

The same forecasts pooled over every period (dslib-periods.txt, simulation.unfolding.at_periods): 36 project-periods,
the model's typical error 17.2% / actual (as the table above), 19.0% / forecast (as the other tests), 0.50 over at r
0.8. No reference class: the whole-project forecast matches no other project, no two selecting the same nodes, as in
the whole-project rows.

### The left-out projects on the master

Whether the work recurs in DSLIB's 17 IT projects not used: each leaf activity of the baseline schedule mapped onto
the master's 19 steps, an existing step, a new step (real work the master has no step for) or not placed (the name does
not say the work). Declared before mapping (simulation/dslib_left_out.py): the 17 projects; C2015-26, the SAP build,
expected not to fit and reported apart; milestones (no duration, no cost) left out; the master unchanged. Every judgement
is in left-out-mapping.csv (a pattern row covering a project's coded names, as C2012-09's TD, Code, UTP and UTE),
expanded per activity in prospectingclaude/left-out-activities.csv (left-out-report.txt). Each cell: activities (share of
activities, share of planned cost); three projects plan no cost.

| Project | Activities | Existing step | New step | Not placed |
|---|---|---|---|---|
| C2011-05 | 21 | 4 (19%, 5%) | 14 (67%, 94%) | 3 (14%, 1%) |
| C2011-07 | 49 | 22 (45%, 25%) | 23 (47%, 74%) | 4 (8%, 1%) |
| C2011-09 | 41 | 30 (73%, 28%) | 11 (27%, 72%) | 0 |
| C2012-01 | 21 | 11 (52%, 80%) | 0 | 10 (48%, 20%) |
| C2012-09 | 265 | 265 (100%, 100%) | 0 | 0 |
| C2015-17 | 86 | 37 (43%, 64%) | 9 (10%, 9%) | 40 (47%, 27%) |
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
| The 16 pooled | 1,133 | 798 (70%, 85%) | 218 (19%, 12%) | 117 (10%, 3%) |
| C2015-26, SAP | 214 | 167 (78%, 73%) | 15 (7%, 8%) | 32 (15%, 20%) |

- The median project: 63% of activities and 64% of planned cost on an existing step.
- The pooled cost share leans on one C2012-09 activity planned at 4.7 million, its siblings at hundreds; without it,
  63% of the 16 projects' planned cost is on an existing step, 30% new, 7% not placed.
- 17 of the 19 steps are used. The new work is mostly infrastructure (64 activities), hardware installation (31),
  training (24), procurement (22) and data migration (20): installing and running systems, which the client's
  software projects did not do.
- The SAP build fits better than declared: 78% of its activities on an existing step, its build split into technical
  design, ABAP and unit tests per component.

In one line: about two thirds of the left-out IT projects' work lands on an existing step (the median project 63% of
activities and 64% of cost), the rest mostly installing and running systems.

## Reading

- With four projects to learn from, the model forecast one of five, and every actual ran over; with twelve it
  forecast four of five; over the fourteen, with the planned work, it is calibrated (0.17 at r 0.8).
- On the subsystem counts alone the error stays wide (65%); with each step's planned work it nearly halves (36%). The rebuild's 28% (29% on the master of 2026-11-30) is not a gain: it moved the target too, and on the total hours worked, which no arc touches, it is 43% against 39% before.
- The planned work carries the design and analysis steps (business analysis 420% to 62%, technical design 90% to 45%, validation 92% to 51%); test execution stays behind the plain median (73% against 56%), and project management too (47% against 39%).
- Against earned value, the model closes on CPI at the first tracking period (21% against 13%) and is level after; scaled by the project's own record so far, as the indices are, it is level with CPI at the first (14% against 13%, the placebo 17%).
- Project management follows the size of the work in rank (+0.83), less than in proportion.
- C2015-22 gets no forecast: one of its steps, ISP design or regression testing, no other project has.
- C2015-20's exact forecast (146 hours) is to be checked.
