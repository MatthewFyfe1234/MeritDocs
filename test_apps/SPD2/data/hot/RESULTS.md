# Humanitarian mapping (HOT): forecasting results

Work, hours locked. Forward folds of seven days by the task's first lock, 2018 to 2024, 500 tasks tested, each
forecast from the records ended before its week. Typical error: the median of |actual - forecast| / forecast at
r 0.5. Over: the share over the forecast at r, against 1 - r. Full output in evaluation-work.json, executors-weighted.txt,
executor-trends.txt, transfer.txt, selection.txt and unfolding-turnaround.txt in prospectingclaude/.

## Whole project, against the whole-project baseline

| | Model | Baseline |
|---|---|---|
| Typical error | 147% | 1034% |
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
| Map | 500 | 99% / 196% | 0.74 / 0.50 |
| Validate | 500 | 477% / 81% | 0.92 / 0.92 |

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

Development and stability (executor-trends.txt, each month adjusted):

| Step | Volunteers | Per doubling of own experience (95% interval) | Getting quicker | Rank correlation, halves |
|---|---|---|---|---|
| Map | 185 | +1.8% (-4.3% to +8.8%) | 44% | 0.54 |
| Validate | 30 | +3.7% (-5.4% to +15.2%) | 60% | 0.89 |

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

The two mixed at each step, the project's own share h / (h + 20) (transfer-half-mix.txt): from 30 of its own within 1
to 6 points of its own (9838 76% against 95% own at 30, better; 10881 45%; 7588 63%; 4944 73%; 13893 54%), below the
others' in every project, 0.11-0.28 over at r 0.8. At 10 of its own Laos (4944) mixed reaches 347%, the others'
forecasts there near zero.

## Further tests

### Agents on a step

Mappers on a task (hot-teams.txt): a task is locked by one volunteer at a time, so several are handovers. Mapping a
large task: one mapper 0.07 hours locked and 0.1 elapsed, two 0.25 and 14, four or more 1.65 and 72. Each handover
adds a little work and much waiting; an association, as a task left unfinished both waits and draws the next mapper.

### Self-selection

Self-selection (simulation/hot/selection.py, selection.txt):

| Question | Result |
|---|---|
| Do experienced volunteers choose larger tasks? | Not testable: each project's tasks are of equal area (1.00 of the median in every band). |
| Does a mapper's experience lower invalidation? | No: first task 20%, later ones 31-32% invalidated. |
| Is the validator who chose a task faster than the others validating that day? | Yes, in 67% of 2,056 validations; their hours 0.31 of the others' (median), on their other validations. |

The fast validators are also the most active, so the third shows the fast ending up with the work, not that the
faster of those who looked at a task took it: who looked is not recorded.

### The model on the same records as the baseline

The model on the same records as the baseline (finished-only.txt, 2026-11-28): cut to the finished tasks' records,
the model on the 50 tasks gives 1,034%, the baseline's own figure, against 147% with every ended step: its forward
lead is entirely the records of tasks still open, which only the steps can use.

### The validation's outcome as a categorical metric

The validation's outcome as a categorical metric, with the step's base rate mixed in where few tasks match
(categorical.txt, rerun 2026-11-26): invalidated, Brier skill +0.08 on the 50 tasks forecast (4% invalidated; the
others' project had no earlier week); bad imagery at mapping +0.57 on 60, none of which had it, so nothing to forecast.

### Each context with and without the descriptors

Each context with and without the descriptors (coupled-work.txt): the descriptors forecast 50 of the 500 tasks; on
those, none 71%, the hour 74%, the mapper 71%; the descriptors 145%, with the hour 110%, with the mapper 145%. On all
500 without the descriptors: none 120%, the hour 96%, the mapper 113%. The mapper is tied to the project (Cramer's V
0.77), volunteers mapping one project or few.

### The editor as a tool

The editor as a tool (simulation/hot/editors.py, editors.txt): each task's first mapping pass matched to the editor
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

The spread around the forecast (simulation/modality.py, modality.txt; work, log errors leave-one-out on 400 tasks a
step): mapping and validation unimodal in every setting, with and without the descriptors, the hour and the mapper.

### Work and waiting apart

Work and waiting apart (elapsed.txt): validation is all waiting for a validator (median 157 hours), mapping 88% between
sessions. Forecast through the model (500 steps): the wait at or below zero for most tasks, so every such forecast a
miss (0.37 over at r 0.8); the work 76% (0.22), with the agent 72%; the turnaround 89%, with the agent 78%, as wait and
work summed 99%. Too few validators in both halves of the dates (8) to test whether a wait persists, and a validator
chooses the task, so a short wait is a validator active.

### Floors on experience

Floors on experience against forecasts that know the agent (floors-known.txt, rerun): forward in time every arm fails
(400-2,600%), so not read.

### Forecasting during progress

Forecasting during progress (unfolding-turnaround-paired.txt, rerun): after mapping, validation's turnaround, 40
tasks; model 1117%, baseline 1025%, both over their r 0.8 in 0.95, the window again; validation's wait for a volunteer forecasts poorly either way.
The task's own record so far (own-record.txt, 50 tasks): the model 1322%, the record worse fitted on the tasks before
(1395%) and in full (2529%); not read, the forecast already failing.

### Effects across the network

Effects across the network (downstream.txt): who mapped a task and its validation, done by another volunteer: 16.8%
of the validator's work's variation lies between mappers, 29.9% of validation's turnaround (no shuffle of 200 as
high); not persistent or forecastable, few mappers active in both halves of the dates (4). Measured fairly, each
validator's own tendency taken out and only mappers whose tasks reached 3+ validators compared: 11.9% of the
validator's work between mappers (no shuffle as high).

## Reading

- With each week's past only the records ended before it, the whole task fails with the descriptors (147% on the
  50 tasks they forecast), validation's descriptor fit forecasting far too short; without them 120%, level with the
  baseline. It is the test window: leave-one-out 68% against 67%, calibrated.
- Mapping is forecast far better than the plain median, from the task's project and area (99% against 196%), but
  runs over its forecast too often: a project's first week has none of its own past.
- Too few validations come before each week to say whether a validator's own records cut validation's error.
  Validators keep their places (0.89).
- Volunteers choose: the quick validators take most of the work.
- Projects do not transfer: each maps different things, so a project's own tasks forecast it better than the others'.
