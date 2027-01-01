# Humanitarian mapping (HOT): forecasting results

Work, hours locked. Forward folds of seven days by the task's first lock, 2018 to 2024, 500 tasks tested, each
forecast from the records ended before its week. Typical error: the median of |actual - forecast| / forecast at
r 0.5. Over: the share over the forecast at r, against 1 - r. Full output in evaluation-work.json, executors-weighted.txt,
executor-trends.txt, transfer.txt, selection.txt and unfolding-turnaround.txt in prospectingclaude/.

## Whole project, against the whole-project baseline

| | Model | Baseline |
|---|---|---|
| Typical error | 145% | 879% |
| Ratio error (over and under alike) | 177% | 1039% |
| Over at r 0.5 (nominal 0.50) | 0.84 | 0.86 |
| Over at r 0.8 (nominal 0.20) | 0.58 | 0.78 |
| Over at r 0.9 (nominal 0.10) | 0.38 | 0.78 |

On the 50 tasks both forecast. Baseline forecast, each step from its own past records alone (no descriptors or
context), accumulated along the process (descriptors-off-work.json, 500 tasks): 120%, over at r 0.5 / 0.8 / 0.9 0.65
/ 0.42 / 0.31.

## Steps, against the plain median of the step's past records

| Step | n | Model / plain | Over at r 0.5 / 0.8 |
|---|---|---|---|
| Map | 500 | 97% / 195% | 0.74 / 0.50 |
| Validate | 500 | 470% / 81% | 0.92 / 0.92 |

Validation with the descriptors fails: forecast far too short in nine tasks of ten, where without them it is 86%
against the plain median's 85% (0.25 over at r 0.8). It is the test window (window.txt): forecast leave-one-out, so
the validations not yet ended by a week are in the past, the whole task is 68% against the baseline's 67%, both
calibrated (0.19, 0.20), on all 500 tasks. A week's past holds only the validations already done, the quick ones, in
projects that run for weeks. The validation wait, forecast through the model, sits at or below zero for most tasks
forward in time (elapsed.txt).

## Context

The volunteer's day, how many tasks they had begun earlier that day, with the fallback (hot-contexts.txt, rerun):
101% against 145% on the 50 tasks both runs forecast whole, forward in time, where both fail.

The hour within each volunteer's own tasks (within-agent.txt; against shuffles within the volunteer): mapping 5.1% of
the log hours (1.3% for the shuffles; 11.7% across everyone, so partly who maps when), validation 1.2% (1.0%, within
chance).

## Executors

Work at a step one volunteer did alone (executors-weighted.txt): pooled, the volunteer's own, and the two mixed with
own's share h / (h + k), best k shown; each arm on the same cases.

| Step | Volunteer's past records | Pooled | Own | Mixed | n |
|---|---|---|---|---|---|
| Validate | 0-5 | 137% | 120% | 137% | 81 |
| Validate | 20-100 | 70% | 48% | 48% (k 5) | 5 |
| Map | 0-5 | 123% | 55% | 85% (k 5) | 18 |
| Map | 5-20 | 60% | 76% | 62% (k 50) | 16 |

With only the records ended before each week, nearly every validation has five or fewer before it.

Development and stability (executor-trends.txt, each month adjusted; each step done by one volunteer against the
model's forecast of it, 2026-12-07):

| Step | Volunteers | Per doubling of own experience (95% interval) | Getting quicker | Rank correlation, halves |
|---|---|---|---|---|
| Map | 29 | -3.0% (-22.2% to +16.5%) | 62% | too few |
| Validate | 28 | -12.3% (-23.5% to +6.3%) | 71% | 0.60 (6) |

About half the mapped tasks pass through several mappers (1,325 of 2,486), and few of the rest's mappers have enough
tasks, so 29 volunteers remain where there were 185.

## Transfer

A project forecast from the other projects' tasks, against its own (rerun 2026-11-27 with half of a small project
tested, the rest kept to train on; transfer-half.txt; steps, at 100 of its own or as many as it has).

| Project | Tasks | Tested | Own tasks | Other projects pooled |
|---|---|---|---|---|
| Typhoon Ulysses (9838) | 1,547 | 200 | 71% | 91% |
| Mogadishu (10881) | 246 | 123 | 43% | 69% |
| Goma (7588) | 233 | 116 | 55% | 74% |
| Laos (4944) | 208 | 104 | 58% | no forecast above zero |
| Uganda Ebola (13893) | 197 | 98 | 54% | 82% |

Each project's own tasks are better from 10 to 30 of them. Over at r 0.8: own 0.16-0.25, the others 0.03-0.30.

The two mixed at each step, the project's own share h / (h + 20) (transfer-half-mix.txt, rerun 2026-12-30): from 30
of its own within 1 to 5 points of its own in three projects (10881 46% against 44%; 7588 63% against 58%; 13893 53%
against 54%), better in one (9838 75% against 95%), 15 points worse in Laos (4944, 72% against 57%); below the
others' in every project, 0.12-0.28 over at r 0.8. At 10 of its own Laos mixed reaches 361%, the
others' forecasts there near zero.

## Further tests

### Agents on a step

Mappers on a task (hot-teams.txt): a task is locked by one volunteer at a time, so several are handovers. Mapping a
large task: one mapper 0.07 hours locked and 0.1 elapsed, two 0.25 and 14, four or more 1.65 and 72. Each handover
adds a little work and much waiting; an association, as a task left unfinished both waits and draws the next mapper.

### Self-selection

Self-selection (testing/sources/hot/selection.py, selection.txt):

| Question | Result |
|---|---|
| Do experienced volunteers choose larger tasks? | Not testable: each project's tasks are of equal area (1.00 of the median in every band). |
| Does a mapper's experience lower invalidation? | No: first task 20%, later ones 31-32% invalidated. |
| Is the validator who chose a task faster than the others validating that day? | Yes, in 67% of 2,056 validations; their hours 0.31 of the others' (median), on their other validations. |

The fast validators are also the most active, so the third shows the fast ending up with the work, not that the
faster of those who looked at a task took it: who looked is not recorded.

Volunteers do not pick to their own advantage (advantage-work.txt, 1,500 picks): the picked task's place among those
open by the picker's own forecast work is 0.60 at mapping (0.58 to 0.63), 0.52 at validation, where 0.5 means it plays
no part. Mappers lean slightly toward tasks that are long for them. The same picks placed by the task's size as
everyone's forecast reads it and by its number: mappers take the shorter (0.44, 0.42 to 0.46) and the lower numbered
(0.44); validators by number alone (0.46). Mappers pick tasks short for everyone and work down the grid; the 0.60 is
likely that a picker's own forecast leans to their own level, so a task short for everyone reads relatively long for
them.

### The model on the same records as the baseline

The model on the same records as the baseline (finished-only.txt, rerun 2026-12-05): cut to the finished tasks'
records, the model on the 50 tasks gives 879%, the baseline's own figure, against 145% with every ended step: its forward
lead is entirely the records of tasks still open, which only the steps can use.

### The validation's outcome as a categorical metric

The validation's outcome as a categorical metric, with the step's base rate mixed in where few tasks match
(categorical.txt, rerun 2026-12-30): invalidated, Brier skill +0.08 on the 50 tasks forecast (4% invalidated; the
others' project had no earlier week); bad imagery at mapping +0.57 on 60, none of which had it, so nothing to forecast.

### Each context with and without the descriptors

Each context with and without the descriptors (coupled-work.txt): the descriptors forecast 50 of the 500 tasks; on
those, none 71%, the hour 74%, the mapper 71%; the descriptors 145%, with the hour 110%, with the mapper 145%. On all
500 without the descriptors: none 120%, the hour 96%, the mapper 113%. The mapper is tied to the project (Cramer's V
0.77), volunteers mapping one project or few.

### The editor as a tool

The editor as a tool (testing/sources/hot/editors.py, editors.txt): each task's first mapping pass matched to the editor
of its mapper's changesets for the project (OpenStreetMap's created_by tag), 1,012 tasks (iD 800, JOSM 212, 116 not
matched). No mapper used both editors on enough tasks to compare them within one mapper, so the tool's effect, apart
from who chose it, cannot be read here.

### A volunteer's spread by exposure

A volunteer's spread by exposure (exposure-risk.txt; exposure from their first Tasking Manager task): within each
volunteer and project, the size of each task's deviation from the volunteer's own trend, fitted on exposure. Mapping
+0.07 log units per doubling (-0.02 to +0.14, 2,002 tasks in 509 volunteer-projects), validation -0.06 (-0.23 to
+0.65); between volunteers the median deviation 1.6 to 2.5 times their own level in every band, no trend. Exposure
speeds the mapping (17.5% per doubling) without steadying it.

### The spread around the forecast

The spread around the forecast (testing/forecasting/modality.py, modality.txt; work, log errors leave-one-out on 400 tasks a
step): mapping and validation unimodal in every setting, with and without the descriptors, the hour and the mapper.

### Work and waiting apart

Work and waiting apart (elapsed.txt): validation is all waiting for a validator (median 157 hours), mapping 88% between
sessions. Forecast through the model (500 steps): the wait at or below zero for most tasks, so every such forecast a
miss (0.35 over at r 0.8; rerun 2026-12-17); the work 79% (0.20), with the agent 72%; the turnaround 90%, with the
agent 75%, as wait and work summed 99%. Too few validators in both halves of the dates (8) to test whether a wait persists, and a validator
chooses the task, so a short wait is a validator active.

### Floors on experience

Floors on experience against forecasts that know the agent (floors-known.txt, rerun): forward in time every arm fails
(400-2,600%), so not read.

### Forecasting during progress

Forecasting during progress (unfolding-turnaround-paired.txt, rerun 2026-12-07, unchanged): after mapping, validation's
turnaround, 235 tasks; model 1441%, baseline 1865%, the model closer in 158 against 77 (p < 0.001), but both over their
r 0.8 in 0.96-0.97, the window again; validation's wait for a volunteer forecasts poorly either way.
The task's own record so far (own-record.txt, 50 tasks), carried in by a share fitted on up to 100 tasks finished
before its week: 14 tasks fitted, no closer than the model; with the running steps counted (own-record-bounded.txt,
60 tasks, 25 fitted) further in 19 against 6 (p 0.01). Not read further, the forecast already failing.

### Effects across the network

Effects across the network (downstream.txt, against the model's forecast of the validation, 2026-12-07): who mapped
a task and its validation, done by another volunteer: 20.8% of the validator's work's variation lies between mappers,
30.6% of validation's turnaround (no shuffle of 200 as high); not persistent or forecastable (85% either way), few
mappers active in both halves of the dates. Measured fairly, each validator's own tendency taken out and only mappers
whose tasks reached 3+ validators compared: 16.9% of the validator's work between mappers (no shuffle as high).

### Criteria on performance, newcomers set aside and placebos

Floors set at the cut, everything read through the model (floors.txt, 2026-12-07; work, 2 steps, 1,552 second-half
steps done by one volunteer, against the model's forecast, which already reads the task, so floors-like.txt is the
same): the floors pick the wrong volunteers. The level floor admits mappers 12.4 times the forecast and 0.92 over its
r 0.8, against the excluded's 2.08 and 0.46; the r 0.8 floor 8.2 and 0.85 against 2.3 and 0.50; experience 4.3 and
0.70 against 3.3 and 0.58. Volunteers who looked quick at the cut ran slow after it; the forecast itself runs far
short here (everyone 0.62 over its r 0.8).

### Deviations, the certain overruns set aside

With half a task's steps done (claims.txt; 50 tasks, 58% overrunning): a flag followed by an overrun 96% of the time;
leaving out the 24 already past the whole task's r 0.8 (26 tasks, 19% overrunning), raised on 4% and never followed by
an overrun. The warning is the certain overruns.

### Allocation from the trace, read back

The top pick by the model's forecast in each eligible volunteer's context (5 or more executions, the model's count)
did none of the 254 jobs scored; a random pick 13 (allocation.txt, 2026-12-07).

### Contracts over the eligible agents

Identical either way (contracts-eligible.txt; 358 jobs). With a floor of five earlier records at the job, the
eligible agents' forecast further on 251 jobs, closer on 107 (contracts-eligible-floor5.txt).

### Attribution within the week and like tasks

Each step done by one volunteer, as a ratio to the model's forecast of it, against its cell's median, the same ISO
week and kind of task (within-week.txt, 2026-12-07; 200 shuffles within cells): the validators 22% of the variation
between them, beyond every shuffle, their order not shown to hold across the halves (+0.30 on 5, shuffled -0.07); the
mappers 45% between them, beyond every shuffle, too few with records in both halves.

### Contention under self-selection

A task locked for mapping by two or more mappers before it was mapped, one letting it go and another taking it, against
one mapper (testing.sources.hot.prospecting.contention; 2,486 tasks, 1,325 with 2 or more): 1.57 times their like tasks'
hours against 0.60, invalidated 46% against 10%; within like tasks (same project, area within a doubling; 24 cells)
3.15 times, slower in 22 (p < 0.001), invalidated 6 points more. A lock let go may be a mapper stopping and another
finishing rather than a contest, and a hard task may be let go because it is hard.

Whether the task was hard before the contest (2026-12-05): the first mapper's hours before letting it go, against a
single mapper's whole job on like tasks: 0.10 hours against 0.07 overall, within like tasks 0.55 times (shorter in 15
of 24 cells, longer in 9, p 0.31). The first mapper let go well short of a whole job, so the task had not yet proved
long when it changed hands; here the slowness comes with the handover, not before it. Whether the let-go marks a hard
task the first mapper saw at a glance is not recorded.

### Checks on chance (2026-12-05)

- Deviations, clean (claims.txt): 50 tasks, 92% running over in their later step: nothing to read.
- Criteria (floors.txt, 2026-12-07): the level and r 0.8 floors -0.45 and -0.35 in overruns, the admitted worse,
  -0.79 to -0.29 and -0.75 to -0.02 resampling (8 and 4, 7 and 5 volunteers); the experience floor -0.11 (39 draws of
  50 as high), none. Against the agent's own forecast (2026-12-08): the level and r 0.8 floors -0.75 and -0.69, worse
  still; the experience floor +0.01 (19 draws), none.
- Persistence within the week (within-week.txt, 2026-12-07): validators +0.30 on 5, 49 of 200 shuffles as high, not
  shown (+0.77 on 6 before, 13 of 200).

### Working time against elapsed time

A control: each step's turnaround read as working time, Monday to Friday 09:00-17:00 (testing/forecasting/working_time.py,
working-time.txt, 2026-12-08; 1,000 steps with one record, 62% starting outside the calendar, volunteers working
when they choose): a little worse, 82% to 85% (mapping 83% to 91%, validation level).

### Running steps as at least this long

Not applicable (running-bound.txt, 2026-12-08): the tasks are forecast in work hours, and a step still running at a
week's start bounds only its elapsed time, so the forecast is unchanged (135%, 0.58 over at r 0.8). No job has two
or more steps (jobs-work-bounded.txt).

Turnaround is elapsed, so there the bound applies: during progress (unfolding-turnaround-paired-bounded.txt) after one
step 1441% to 94% (on the same 235 tasks; rerun 2026-12-17). On the 50 tasks both forecast (testing/forecasting/bound_paired.py, bound-paired-turnaround.txt): 1322% to 93%,
but 0.96 to 0.00 over at r 0.8 and the bounded median further from the actual in 42 against 8 (p < 0.001). The
typical error divides by the forecast, so a forecast far too high scores well: as is the forecast runs far short, with
the bound far long. With weekly folds and tasks left open for months, up to 1,045 running tasks join a fold's past,
and the bound overshoots. Floors (floors-bounded.txt): none, as before.

Capped, a running step counted only while it has run no longer than its step's 90th percentile, the rest left out as
backlog (bound-paired-turnaround-cap.txt): on the 50 tasks, 388% and 0.62 over at r 0.8, the bounded median closer
than as is in 25 against 9 (p 0.009). Both arms given the running tasks (testing/forecasting/baseline_bound.py,
baseline-bound-turnaround[-cap].txt, 112 tasks): uncapped, both overshoot (the model 93%, the baseline 92%, each
0.01 over at r 0.8), each further than as is (85 against 27, 84 against 28) and the model behind the baseline (further
in 71 against 41, p 0.006); capped, the model 98% (ratio error 220%, 0.52 over) against the baseline's 1097% (1244%,
0.65), closer in 93 against 19, and both closer than as is (the model 55 against 22, the baseline 26 against 12).
Proper scores capped (proper-scores-both.txt): the model ahead on log error (1.16 against 2.60), pinball loss (1.00
against 1.47) and calibration, the intervals clear of zero. The cap stops the overshoot; the turnaround still runs
far over at r 0.8. The cap file's header counts the running tasks before the cap.

The capped bound is the one rule (2026-12-09; see EVIDENCE). The Kaplan-Meier fill, uncapped (-km): the same
overshoot (0.01 over at r 0.8, further than as is in 87 against 25). The past settled (settled[-turnaround].txt, 79
tasks): the turnaround unchanged; the work hours worse (173% against 147%, further than as is in 40 against 4), the
recent tasks the ones like those tested.

### Drift and the year

The turnaround by year (drift.txt): 1.4 times usual in 2020 to 3.1 in 2023 (rank correlation +0.23), 2018 and 2019
erratic. Split: the work itself (metric=work) about three times usual in 2021 and 2022, back in 2023; the waiting
before a volunteer takes a task up (turnaround less work) level to 2021, then 1.8 and 2.9 times usual in 2022 and
2023; most tasks in 2020, a few hundred a year after. Against the model's forecast with the descriptors (drift.txt
"forecast", 3,689 tasks) the trend goes, -0.03: the later tasks are of kinds that take longer. The filing year as a
numerical input to the fit of the work hours (fit-year.txt, the 50 tasks every arm forecast): 145% to 85%, 0.58 to
0.54 over at r 0.8; its placebo, the years shuffled, 157% and 0.58. The model forecasts only these 50 of the 500
tested (fit-year-models.txt, scored without the baseline: the same 50), so it cannot be read on more. A lead, not a
finding.

### Less history needed, with every categorical descriptor

The project is read already (learning-curve-bounded-cap-categorical.txt, 2026-12-09): as before. From 10, both
forecast 160 of 400, neither usable (the typical error unbounded, 0.99 over at r 0.8); from all, both 80 of 200,
1340% (0.84) against 1358% (0.85).

### Extension by splitting

Mapping against its forecast (splits-work.txt, 2,482 tasks): parts split before any mapping (152) 0.48 times, over r
0.8 0.13; split during the first mapping (298) 0.88, 0.36; split after an invalidation (499) 1.28, 0.42, rework; never
split (1,533) 1.20, 0.15. Within 3 projects, parts (rework left out) 15.7 points more over than tasks never split.
Parts split during the work, less the hours locked before the split (218): 0.23 times, 0.08 over. Counted from the
split, a part runs short of the whole task's forecast; its excess over r 0.8 is the hours before it.

### The validator's level

50 tasks with the validator's level (validator-level.txt): skill against the base rate +0.08 from everyone, +0.03 by
level. Too few to read. The mapper's level, on the same 50 (mapper-level.txt): +0.08 from everyone, +0.02 by level.

### The arcs

The master varied (master-sensitivity.txt, 2026-12-30): mapping then validation, no reasoned arc and no job of more
than one step, so there is nothing to vary.

## Reading

- With each week's past only the records ended before it, the whole task fails with the descriptors (145% on the
  50 tasks they forecast), validation's descriptor fit forecasting far too short; without them 120%, level with the
  baseline. It is the test window: leave-one-out 68% against 67%, calibrated.
- Mapping is forecast far better than the plain median, from the task's project and area (99% against 196%), but
  runs over its forecast too often: a project's first week has none of its own past.
- Too few validations come before each week to say whether a validator's own records cut validation's error.
  Validators keep their places (0.89).
- Volunteers choose: the quick validators take most of the work.
- Projects do not transfer: each maps different things, so a project's own tasks forecast it better than the others'.
