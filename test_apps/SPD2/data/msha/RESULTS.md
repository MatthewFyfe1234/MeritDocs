# Mine inspections (MSHA): forecasting results

Days and inspection hours. Forward folds of three months by the inspection's start, 2017 to 2018, 500 inspections
tested in all, each forecast from the records ended before its quarter. Typical error: the
median of |actual - forecast| / forecast at r 0.5. Over: the share over the forecast at r, against 1 - r. Full output
in evaluation-days.json, evaluation-hours.json, executors-weighted.txt, executor-trends.txt and transfer.txt in prospectingclaude/.

## Whole project, against the whole-project baseline

| | Days: model | Days: baseline | Hours: model | Hours: baseline |
|---|---|---|---|---|
| Typical error | 14% | 17% | 33% | 32% |
| Ratio error (over and under alike) | 16% | 19% | 41% | 39% |
| Over at r 0.5 (nominal 0.50) | 0.50 | 0.53 | 0.54 | 0.50 |
| Over at r 0.8 (nominal 0.20) | 0.23 | 0.29 | 0.23 | 0.24 |
| Over at r 0.9 (nominal 0.10) | 0.14 | 0.21 | 0.12 | 0.14 |

Run 2026-12-16 on the master of six steps, the contest apart from the final order, with the hours worked and parts
worked at the mine and the miles from the office read. This table, the steps, A job's steps added up and Forecasting
during progress, forward in time are from that run; the rest is from the master before unless dated 2026-12-16. Days
on the 493 inspections both forecast, hours on all 500.

Against the master before, on the 493 inspections the model forecasts on both: days 14% against 16%, 0.23 over at
r 0.8 against 0.21, closer in 265 against 228 (p 0.1), so within chance. The hours are not comparable: only 13 of the
500 inspections tested are the same.

Baseline forecast, each step from its own past records alone (no descriptors or context), accumulated along the
process (descriptors-off-days.json, 495 forecast): days 15%, over at r 0.5 / 0.8 / 0.9 0.50 / 0.21 / 0.12, so the
descriptors take one point off the days.

What each violation records of what must be put right, added to the specification 2026-11-27 (new-descriptors.txt;
leave-one-out on 500 inspections, days, dataset.json's uses pinned to the descriptors read before): against 17%
(0.16 over at r 0.8), the standard cited 18%, likelihood 16%, injury 18%, negligence 17%, the citation's type 17%,
all five 19% (0.23); the baseline 14-17%. Read back from the citations, an upper bound for the steps after the
inspection, and still nothing gained: the count of violations already carries what the citations tell of the days.

## Steps, against the plain median of the step's past records

| Step | n | Model / plain | Over at r 0.5 / 0.8 |
|---|---|---|---|
| Inspect, days | 500 | 45% / 50% | 0.53 / 0.25 |
| Inspect, hours | 500 | 33% / 46% | 0.54 / 0.23 |
| Abate | 366 | 100% / no forecast: most abatements done during the inspection, forecast at zero | |
| Assess | 366 | 20% / 19% | 0.56 / 0.23 |
| Request hearing | 38 | 52% / 45% | 0.52 / 0.32 |
| Contest | 38 | 40% / 39% | 0.50 / 0.35 |
| Final order | 366 | 17% / 18% | 0.38 / 0.20 |

Final order is easy to forecast by construction: a set period, about 30 days from the penalty's receipt (RATIONALE.md),
not work. With the contests apart it is calibrated (0.20 over at r 0.8, 0.27 before).

## Context

Load (how many other inspections were open at the step then) and the last 90 days only, with the fallback, on the
same inspections (msha-contexts.txt, rerun 2026-12-07): load 15%, the last 90 days 17% (over at r 0.8 0.26 and
0.23), against 16% (0.21): load a point sharper, at a cost in calibration.

The abatement deadline the inspector set, as a descriptor (msha-deadline.txt): most fall on the inspection day itself
(median 0 days, the quartiles too). Read by the abatement alone (rerun 2026-12-16, 359 abatements): 1.6 days typical
error against 1.7 without, 0.21 over at r 0.8 against 0.18; where the abatement ran past the inspection (84), 91% of
the actual against 93%. The deadline adds nothing: set on the inspection day almost always, it separates no work.

The inspecting office with and without the descriptors (coupled-days.txt, coupled-hours.txt, 500 inspections): days,
none 16%, the office 14%, the descriptors 16%, both 15%; inspection hours, 49%, 49%, 41%, 38%. The office is tied to
the mine's commodity (Cramer's V 0.57-0.60; employees 0.28-0.31), offices and commodities both regional. For days it
partly stands in for them; for hours it adds only beside them, 41% to 38%: the office's own pace within a commodity
and size. Days 0.21-0.24 over at r 0.8, hours 0.05-0.08.

The month within each office's own inspections (within-agent.txt, days): 1.0% of the log days at inspection (0.0%
for shuffles within the office), against 4.3% across everyone and 52% for the office itself; abatement within chance.

The ladder of gains, leave-one-out (ladder.txt, 500 inspections, days, 2026-12-07): the whole inspection 21%, its
steps 17%, with the descriptors 14%, the month 17%, the office mixed in 16%, and only where it has five or more
executions 16%; the whole inspection with the descriptors 15%; 0.14-0.22 over at r 0.8. With a 95% interval on each
rung's gain, the inspections resampled (2026-12-08): the steps a gain (-11 to -2 points), the month a small cost (+0.4
to +4); the descriptors (-5 to +0.2) and the office within chance.

## Executors

An office's own past inspections against all offices' (hours; executors-weighted.txt), and the two mixed with own's
share h / (h + k), best k shown; each arm on the same inspections.

| Office's past records | Pooled | Own | Mixed | n |
|---|---|---|---|---|
| 0-5 | 59% | 41% | 38% (k 5) | 26 |
| 5-20 | 33% | 30% | 30% (k 5) | 118 |
| 20-100 | 35% | 33% | 31% (k 5) | 363 |
| 100+ | 36% | 32% | 31% (k 50) | 539 |

Development and stability (executor-trends.txt, each month adjusted; against the model's forecast, 2026-12-07): 89
offices; per doubling of their own experience +0.2% (95% interval -0.5% to +0.9%), 51% getting quicker; rank
correlation between halves 0.89 (rerun 2026-12-17).

## Transfer

A commodity forecast from the other commodities' inspections, against its own (hours; k of its own, 200 tested;
transfer.txt, rerun 2026-12-17, steps).

| Commodity | Inspections | k | Other commodities | Its own |
|---|---|---|---|---|
| Metal | 1,115 | 10 / 30 / 100 / 400 | 45% / 44% / 42% / 39% | 81% / 55% / 47% / 45% |
| Nonmetal | 2,853 | 10 / 30 / 100 / 400 | 43% / 43% / 43% / 43% | 56% / 60% / 47% / 34% |
| Coal | 5,244 | 10 / 30 / 100 / 400 | 65% / 52% / 49% / 47% | 71% / 60% / 45% / 39% |

Metal is forecast better from the others at every count; coal is better on its own by 100, nonmetal by 400. Over at
r 0.8: for metal the others 0.10-0.12, its own 0.19-0.34; for nonmetal 0.20 and 0.26-0.65; for coal the others'
forecasts fall short (0.48-0.59), its own 0.21-0.41. Coal's
days (transfer-coal.txt) are forecast better from its own records from 10 on: 32% against 42%, level by 400 (34%
against 35%), though the others' still fall short (0.51-0.54 over at r 0.8 against its own 0.19-0.34).

## Further tests

### Running steps as at least this long

Each step running at a quarter's start entered the model's past at least as long as it had run, and each inspection
still open the baseline's alike (simulation/running_bound.py, simulation/baseline_bound.py, baseline-bound.txt), on
all 500 inspections, days: the model 16% to 17% (ratio error 18% to 20%), calibration better (0.21 to 0.17 over at r
0.8); the baseline 15% to 17% (17% to 20%, 0.30 to 0.27); bounded, level, the model closer in 257 inspections against
243 (p 0.56). Rerun 2026-12-08 on the model as aligned (running-bound.txt): the model 14% to 16%, 0.25 to 0.21 over
at r 0.8, the baseline 15% and 0.30; the bound brings the mines near nominal at two points of typical error.

Both arms bounded on the model as aligned (baseline-bound.txt, 2026-12-08): the model 16% (ratio error 18%, 0.21
over at r 0.8) against the baseline's 17% (20%, 0.27), the model closer in 265 against 218 (p 0.04). Each against
itself: the model's bounded median level with as is (224 against 242, p 0.43), the baseline's further (263 against
204, p 0.007). During progress (simulation/bound_paired.py, bound-paired-days.txt, 324 inspections): 13% either way
after one and two steps, 0.23 to 0.17 over at r 0.8, but after three the bounded median further in 183 against 141
(p 0.02). Proper scores with both bounded (proper-scores-both.txt): the model ahead on pinball loss (0.14 against
0.15) and calibration (0.21 against 0.28), the intervals clear of zero. The bound buys calibration, not closeness.

Under the one rule, capped (baseline-bound-cap.txt, 2026-12-09; see EVIDENCE): the model 14% (0.23 over at r 0.8)
against the baseline's 17% (0.30), closer in 263 against 220 (p 0.06), pinball 0.14 against 0.16 (the interval
clear); level with as is, and during progress level at every checkpoint: the cap takes away the harm after three
steps. The past settled (settled.txt): 14% and 0.22 against 15% and 0.29, level (215 against 182, p 0.11).

The selection as known at filing (simulation/at_filing.py, baseline-bound-cap-filed.txt, 2026-12-09; 21,672 of
36,709 inspections grew after it), both arms under the rule: the model 1614% against the baseline's 34%, closer in
169 against 331, pinball 1.48 against 0.38. At filing an inspection holds mostly its first part; the model
forecasts that step alone.

Re-forecast as the selection grows (simulation/as_known.py, as-known-days-cap.txt, 2026-12-09): the baseline ahead
at filing (299 against 201), the model from the first step on (182 against 144, 214 against 112, 237 against 89;
13-18% against 17-29%), by then every part known.

### The spread around the forecast

The spread around the forecast (simulation/modality.py, modality.txt; days, log errors leave-one-out on 400
inspections a step, tested for a second mode holding 5% or more of the records): finalising has one in every setting
(6-8% of cases about 210 days against 45), which the descriptors tell apart (Cramer's V 0.33, no shuffle as high) but
do not remove, nor the office. The other three steps unimodal. Its records are the contested inspections
(modality-finalise.txt; any violation in the source's ContestedViolations, by citation number): they tell the sides
apart (Cramer's V 0.63, no shuffle as high), and as context remove the mode and halve the spread (sd 0.50 to 0.28 log
units), leaving a split near the middle (38% of cases at 36 days against 45), likely the 30 days an uncontested
assessment takes to become final from its receipt, which is not recorded. A contest is filed during finalising, so
this explains the mode; it is not a forecast.

### Why hours run under the forecast

Why hours run under the forecast (NOTES): worst for the smallest mines (forecast median 12 hours against 8 actual
under 2 employees), from the forecast's additive spread, not the violations.

### A job's steps added up

A job's steps added up as unrelated (jobs-days.txt, 1,000 inspections, 2026-12-16): 736 assessment jobs, typical
error 13%, 0.24 over at r 0.8, the same added as if they ran long together. On the master before, with the steps
running at each fold's start counted at least as long as they had run (jobs-days-bounded.txt, 2026-12-08, 713
jobs): 0.25, 14%; each job's contract (contracts-bounded.txt) 0.23 against 0.25.

### What the upstream agent adds downstream

What the inspecting office adds downstream (added-downstream.txt): violations cited per inspection, like mines
compared (type, commodity): the quarter of offices citing least 2.1, the quarter citing most 19.4; 8.7% of the
variation between offices (no shuffle of 200 as high), rank correlation 0.85 between halves; each violation goes with
about 5 days more downstream.

### Forecasting during progress, leave-one-out

Leave-one-out (unfolding-days-paired-others.txt, rerun 2026-12-07, the same inspections): after one step the whole
inspection is closer (194 against 131, p < 0.001; 15% against 17%), level after two, the steps well ahead after three
(19% against 27%, closer in 214 of 325, p < 0.001), the model better calibrated after one step (0.14 against 0.19),
level after.

### Forecasting during progress, forward in time

Forecasting during progress forward in time (unfolding-days-paired.txt, inspections whose steps did not overlap): the days still to
come after k steps done, model against the whole inspection given the days spent (run 2026-12-16). After one step
12% against 15% (0.18 against 0.32 over at r 0.8; closer in 179 against 143, p 0.05); after two 12% against 16% (0.22,
0.32; 214 against 108, p < 0.001); after three 18% against 28% (0.26, 0.31; 235 against 87, p < 0.001).

### Criteria on performance, newcomers set aside and placebos

Floors set at the cut, everything read through the model (floors.txt, rerun 2026-12-16, kept to the dataset's
years; hours, 4,000 second-half inspections against the model's forecast, which already reads the kind of
inspection, so floors-like.txt is the same): the level floor admits offices 0.87 times the forecast and 0.13 over its
r 0.8, against 1.12 and 0.28; the r 0.8 floor the same (0.86 and 0.12 against 1.10 and 0.27). The experience floor
gains nothing (0.98 and 0.21 against 1.00 and 0.19): its large gap before was the kind of inspection, which the
forecast now reads.

### Deviations, the certain overruns set aside

With half an inspection's steps done (claims.txt, rerun 2026-12-17; 359 inspections, 23% overrunning): the summed
flag followed by an overrun 54% of the time, a single step's 35%; leaving out the 9 already past the whole's r 0.8,
48% and 31% (21% overrunning). The warning holds. Earlier, at a third of the steps: a flag followed by an overrun 33%
of the time, little above the base.

### Allocation from the trace, read back

The top pick by the model's forecast in each eligible office's context did 13 of 1,496 inspections scored
(allocation.txt, rerun 2026-12-16, kept to the dataset's years): 0.93 times the forecast and 0.15 over its r 0.8,
against the others' 0.99 and 0.20, in the one like-case group 0.94 times; 19 of 50 placebo picks as quick, the
interval resampling 86 offices 0.58 to 1.63. Nothing shown (before, 0.77 times on 22 inspections, 6 placebos as
quick).

### Contracts over the eligible agents

Rerun 2026-12-17, 541 jobs in 300 inspections: identical either way, 100%, the inspecting office 47%, the operator
147%, the Review Commission 38% (contracts-eligible.txt); with a floor of five, 100% either way (0.24 and 0.26 over at
r 0.8), the office 47% against 46%, the operator 147% against 100%, closer on 177, further on 205
(contracts-eligible-floor5.txt).

### Attribution within the week and like inspections

Each inspection's hours against the model's forecast, then against its cell's median, the same ISO week and kind of
inspection (within-week.txt, rerun 2026-12-07; 36,402 inspections, 103 offices): 12.3% of the variation between
offices, beyond every shuffle, their order holding across the halves (+0.82, shuffled +0.02); their medians 0.89-1.10
times their cells'. Assessment and the operator's steps have no usable cells.

### Contracts re-issued after extension

Of 1,240 jobs begun in 500 inspections (reissue.txt, rerun 2026-12-07 with the model's own test of extension, through
a job's steps, their instances, inputs or outputs), the grown selection touched 298 (24%), every one the inspecting
office's (none changed a job's steps in the run before): the original contract 86% off, over at r 0.8 0.53; re-issued
29%, 0.28; closer in 237 of 298.

### Checks on chance (2026-12-05)

- Deviations, clean (claims.txt): with the outcome the steps still to come over their own r 0.8, the flag follows the
  base (half done: 20% against 21%; a third: 21-22% against 23%; rerun 2026-12-17): no warning ahead of time shown.
- Criteria (floors.txt, rerun 2026-12-16): the level and r 0.8 floors +0.14 and +0.15 in overruns, no placebo draw
  of 50 as high, +0.10 to +0.21 resampling offices; the experience floor -0.02 (38 draws), none. Against the office's
  own forecast: the level and r 0.8 floors +0.00 and -0.01, -0.04 to +0.03: the gap is the office's, which a forecast
  knowing the office carries.
- Persistence within the week (within-week.txt, 2026-12-07): offices +0.82 on 80, none of 200 shuffles as high.

### Working time against elapsed time

Each step's days read as working days, weekends out (simulation/working_time.py, working-time.txt, 2026-12-08;
1,000 steps with one record, 1% starting at a weekend; rerun 2026-12-17): level, 23% either way, every step within a
few points (abatement worse, 522% to 560%). Records over five times their step's median trimmed: on those kept 22% to
21%, trimmed 19%, abatement far worse (735%).

### Running steps counted in the other forward tests

The steps running at each cut counted at least as long as they had run (2026-12-08): during progress
(unfolding-days-paired-bounded.txt), over at r 0.8 after one, two and three steps 0.23, 0.27, 0.29 to 0.17, 0.21,
0.23, the typical error 13-18% to 13-17%; the learning curve forward at the full past (learning-curve-bounded.txt) 19%
to 17%, 0.13 to 0.16; floors (floors-bounded.txt) unchanged.

### Less history needed, with every categorical descriptor

The learning curve forward, the running steps capped, with every categorical descriptor read, adding citation type,
injury, likelihood, negligence and standard to those read already (learning-curve-bounded-cap-categorical.txt,
2026-12-09; 200 inspections, two draws of 10 past inspections each, against all 19,695).

- From 10: the model and the reference class each forecast 83 of 400 (289 as read before); both 33% (0.51 over at
  r 0.8).
- From all: each 139 of 200; the model 18% (0.22), the reference class 18% (0.23).
- As read before (learning-curve-bounded.txt, uncapped): from 10, both 16% (0.32); from all, 17% (0.16) against 15%
  (0.18).

The violation's descriptors split the past too finely: fewer forecast, and worse, from 10 and from all.

Capped without them (learning-curve-bounded-cap.txt): from 10, 289 of 400, both 16% (0.32); from all, 16% (0.18)
against 15% (0.18). With them and the fallback, each dropped where its value has no past, the reference class's where
fewer than 20 match (learning-curve-bounded-cap-categorical-fallback.txt, rerun 2026-12-17 on the master of six
steps): nearly every inspection forecast at every size. The model 23% (0.27) against the reference class's 36% (0.26)
from 10, 18-22% against 24-28% from 30 to 300, level from 1,000 (19-20% each), from all 17% (0.30) against 17%
(0.20). The fallback restores the forecasts and the model leads while the past is small; from all it is level and
runs over its r 0.8 more often.

### Supporting tests run 2026-12-16

On the master of six steps with the new descriptors read; these replace the figures for the same tests above.

| Test | Before | After |
|---|---|---|
| Leave-one-out, model / baseline (window.txt) | 17% / 15% | 15% / 17%, calibrated (0.17, 0.20) |
| Both with running steps counted, capped (baseline-bound-cap.txt) | 14% / 17%; closer in 263 against 220 | 15% / 20%; 281 against 199 (p < 0.001), 0.20 and 0.30 over at r 0.8 |
| Against a regression on the whole inspection (flat-baseline.txt) | 16% / 21% | 14% / 21%; closer in 297 of 493, the gap clear of zero (-10 to -4 points) |
| Past of finished inspections only (finished-only.txt) | 20% / 19% | 18% / 19% |
| Numerical descriptors only (descriptors-kinds.txt) | 15% | 17% |
| Contracts, the holder's total (contracts.txt) | 0.25 over at r 0.8 | 0.24; office 0.27, operator 0.22, Review Commission 0.21 (14) |
| An early warning, half the steps done (claims.txt) | catches 62% of overruns | 67%, right 35% of the time |
| What is selected next, Brier skill given the descriptors (next-nodes.txt) | +0.12 | +0.12 |
| An agent's steadiness between halves (risk-model.txt) | +0.16, level +0.69 | +0.01, level +0.66: level persists, steadiness does not |
| Coal from other commodities, 10 of its own (transfer-coal.txt) | pooled 41%, own 50% | pooled 42%, own 32%: coal's own cases enough |
| Metal from other commodities, days (run 2026-12-16, not run in days before) | | at 10 of its own, 20% against 40%; level by 100 (21%, 19%) |
| Running steps counted, uncapped, model / baseline (baseline-bound.txt) | 16% / 17%; closer in 265 against 218 | 15% / 19%; 290 against 191 (p < 0.001) |
| The past settled (settled.txt) | 14% / 15%, level | 15% / 18%; closer in 283 against 193 (p < 0.001) |
| Pinball loss as is, model / baseline (proper-scores.txt) | 0.15 / 0.15, level | 0.12 / 0.16, clear of chance |
| During progress, leave-one-out, after one, two, three steps (unfolding-days-paired-others.txt) | 17% / 15% (baseline closer), 16% / 16%, 19% / 27% | 13% / 15% (178 against 147, p 0.10), 14% / 17% (p < 0.001), 14% / 28% (p < 0.001) |
| Re-forecast as the selection grows (as-known-days-cap.txt) | model ahead from the first step | level after one (179 against 150, p 0.12), ahead from the second |
| The selection as known at filing (baseline-bound-cap-filed.txt) | 1614% / 34% | 1905% / 38%, far behind still |
| Whole past, forward (learning-curve.txt) | | 15% each; from 1,000, 16% / 18% where it was 18% / 16% |
| Every violation descriptor read, capped (learning-curve-bounded-cap-categorical.txt) | from 10, 83 of 400 forecast; from all, 139 of 200 | 35 and 137: fewer still from 10, no gain from all (17% / 18%) |
| Ladder of gains (ladder.txt) | whole 21%, steps 17%, descriptors 14%, month 17%, office 16% | 21%, 16%, 15%, 14%, 14%: only the steps' gain clear of chance (-12 to -2 points) |
| Top pick by the forecast (allocation.txt) | 0.77 times like cases', 6 of 50 placebos as quick | 0.94 times, 19 of 50: nothing shown |
| Contracts re-issued (reissue.txt) | 86% to 29%, over at r 0.8 0.53 to 0.28 | 79% to 35%, 0.51 to 0.28; now the operator's and the assessment office's jobs too (26 each) |
| Jobs, running steps counted (jobs-days-bounded.txt) | 0.25 over at r 0.8, 14% | 0.23, 13% |
| Offices within the week and like inspections, hours (within-week.txt) | 12.3% of the variation, +0.82 between halves | 11.5%, +0.87 |
| Each inspection step against its forecast, by year (drift.txt) | | rank correlation -0.07 (-0.10 to -0.04): 2019's a little quicker than forecast (0.88) |

Unchanged: floors (a performance floor admits fewer overruns, +0.14, gone once the forecast knows the office), contracts
over the eligible agents, the offices' own records, trends and knock-on (added-downstream.txt), working days, the fit
on logarithms, three seeds.

The final order's two modes (modality-finalise.txt) were mostly the contests: apart from them its spread falls from
0.50 to 0.21 in log, the smaller mode now 61 days against 41 (12%) where it was 210 against 45.

### The violations' descriptors, one at a time

Each of the violations' five descriptors added to the master of six steps, then all five (new-descriptors.txt,
2026-12-17, leave-one-out on 500 inspections, all forecast by every arm): the master 13% against the baseline's 15%
(0.18 over at r 0.8 each); with the standard, likelihood or citation type 13%, the injury or negligence 14%, over at
r 0.8 0.19-0.22; all five 15% (0.27). None adds; together they split the past too finely, as in the learning curve.

### Forecasting at the start, and the contest in hindsight

Each inspection forecast from its root alone, as a mix of the courses past inspections like it took (at-start.txt,
2026-12-17, 198 inspections): the model 90% typical error against the baseline's 76%, both over their r 0.8 in a
third (0.38, 0.32); with the course known 19% against 21%. The contest is added only once its first step is done, so
known in hindsight (RATIONALE.md); given the course but not the contest, the model is 20%, near the 19% with it:
knowing the contest adds a point, so the hindsight node does not carry the course-known result.

### Times against the law's periods

rule-periods.txt, rerun 2026-12-16 with the steps recorded at 0 days left out and counted (dated before the step
began, or done the same day). The records keep to the law closely:

- A contested penalty becomes final 41 days after the last decision in 98% of 2,259 inspections, the law's 40 days
  (Mine Act 113(d)(1)) and the day after; 73 at 0 days left out.
- An uncontested one is never final within the 30 days the operator has (24,313 inspections; 30 CFR 100.7(c)). The
  commonest is 45 days from the bill (35%), then 34 to 37, as the 30 days run from its receipt.
- A hearing is requested within 30 days of the bill in 69% of 1,950, 18% in the week after, the mailing on top; 13%
  later; median 24 days. 382 at 0 days left out.

### How far the inspections follow each arc

Of the inspections holding an arc's source step, the share holding its target too, with no step between (arc-use.txt,
2026-12-16, all 36,709): every arc is followed with nothing between, but for the bill to the final order where a
contest comes between (91% straight). The inspection leads to an abatement and a bill in 73%, those with a violation;
a hearing is requested on 9% of bills (2,332), and every request goes on to the contest and its final order.

Against the order the arcs citing a rule set (order-msha.txt, 2026-12-16): 296 of 26,645 inspections (1.1%) have a
target begun on an earlier day than its source, the final order before the bill in 270 and the hearing request before
the bill in 26; the bill dated by the last violation's, so these may be different violations' (see Times against the
law's periods).

### The time of day

The weekday and month each step became ready, as context against a placebo run alike (tally.txt, 2026-12-17): the
weekday ahead at 2 of 4 steps, the month at 3, their placebos at none.

## Reading

- Days are forecast about as well as by the baseline (14% against 17%), and calibrated better (0.23 against 0.29);
  most of an inspection's days are its violations' assessment and final order, which follow a set course.
- During progress the steps still to come beat the whole inspection from the second step on (12-18% against 16-28%).
- Hours are level with the baseline (33% against 32%), both near calibrated (0.23 and 0.24 over at r 0.8). On the
  sample before they ran well under the forecast (0.05): Why hours run under the forecast is from then.
- An office's own inspections cut the error a little at every level of experience (31-38% mixed against 33-59%
  pooled); offices keep their places (0.87) and do not change with experience.
- Inspections transfer: a commodity with few inspections of its own is forecast better from the others (coal, 10 of
  its own: 52% against 62%); with 100 or more, its own catch up.
