# Mine inspections (MSHA): forecasting results

Days and inspection hours. Forward folds of three months by the inspection's start, 2017 to 2018, 500 inspections
tested in all, each forecast from the records ended before its quarter. Typical error: the
median of |actual - forecast| / forecast at r 0.5. Over: the share over the forecast at r, against 1 - r. Full output
in evaluation-days.json, evaluation-hours.json, executors-weighted.txt, executor-trends.txt and transfer.txt in prospectingclaude/.

## Whole project, against the whole-project baseline

| | Days: model | Days: baseline | Hours: model | Hours: baseline |
|---|---|---|---|---|
| Typical error | 16% | 15% | 41% | 37% |
| Ratio error (over and under alike) | 18% | 17% | 59% | 45% |
| Over at r 0.5 (nominal 0.50) | 0.47 | 0.53 | 0.27 | 0.45 |
| Over at r 0.8 (nominal 0.20) | 0.21 | 0.30 | 0.05 | 0.17 |
| Over at r 0.9 (nominal 0.10) | 0.14 | 0.22 | 0.01 | 0.09 |

Rerun 2026-11-29 on the current build, 300 inspections a fold capped at 500 (72 a fold); all 500 forecast by both.
The hours' forecasts run high: the model's median above the actual for 73% of inspections, the baseline's 55%.

Baseline forecast, each step from its own past records alone (no descriptors or context), accumulated along the
process (descriptors-off-days.json, 500 forecast): days 16%, over at r 0.5 / 0.8 / 0.9 0.50 / 0.24 / 0.15.

What each violation records of what must be put right, added to the specification 2026-11-27 (new-descriptors.txt;
leave-one-out on 500 inspections, days, dataset.json's uses pinned to the descriptors read before): against 17%
(0.16 over at r 0.8), the standard cited 18%, likelihood 16%, injury 18%, negligence 17%, the citation's type 17%,
all five 19% (0.23); the baseline 14-17%. Read back from the citations, an upper bound for the steps after the
inspection, and still nothing gained: the count of violations already carries what the citations tell of the days.

## Steps, against the plain median of the step's past records

| Step | n | Model / plain | Over at r 0.5 / 0.8 |
|---|---|---|---|
| Inspect, days | 500 | 42% / 50% | 0.53 / 0.23 |
| Inspect, hours | 500 | 41% / 49% | 0.27 / 0.05 |
| Abate | 366 | 100% / no forecast: most abatements done during the inspection, forecast at zero | |
| Assess | 366 | 20% / 19% | 0.56 / 0.24 |
| Final order | 366 | 19% / 20% | 0.45 / 0.27 |

## Context

Load (how many other inspections were open at the step then) and the last 90 days only, with the fallback, on the
same inspections (msha-contexts.txt, rerun 2026-12-07): load 15%, the last 90 days 17% (over at r 0.8 0.26 and
0.23), against 16% (0.21): load a point sharper, at a cost in calibration.

The abatement deadline the inspector set, as a descriptor (msha-deadline.txt, rerun): most fall on the inspection day
itself (median 0 days). Abatement, 366 inspections: 1.5 days typical error with it and without, both calibrated
(0.20); on the 88 that ran past the inspection, 93% of the actual either way. No gain.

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
offices; per doubling of their own experience +0.2% (95% interval -0.5% to +1.0%), 43% getting quicker; rank
correlation between halves 0.83.

## Transfer

A commodity forecast from the other commodities' inspections, against its own (hours; k of its own, 200 tested;
transfer.txt, rerun 2026-11-27, steps).

| Commodity | Inspections | k | Other commodities | Its own |
|---|---|---|---|---|
| Metal | 222 | 10 / 100 / 400 | 36% / 36% / 36% | 45% / 42% / 42% |
| Nonmetal | 646 | 10 / 100 / 400 | 39% / 38% / 38% | 53% / 39% / 39% |
| Coal | 1,694 | 10 / 30 / 100 / 400 | 55% / 54% / 53% / 55% | 65% / 58% / 49% / 54% |

Metal keeps only 22 of its own past 200 tested, so its k 100 and 400 are k 22. Over at r 0.8: for metal and nonmetal
the others 0.12-0.15, their own 0.18-0.31; for coal the others run short (0.36-0.39), its own 0.07-0.22. Coal, rerun
on its own (transfer-coal.txt), borrows well with 10 of its own and is better on its own by 100.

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

A job's steps added up as unrelated (jobs-days.txt, 1,000 inspections, 2026-12-07): 708 assessment jobs, typical
error 14%; over its r 0.8 too often (0.29), adding them as if they ran long together a little better (0.27). The jobs run long more
than either way of combining their steps allows, as the assessment and final order do alone (0.24, 0.27). With the
steps running at each fold's start counted at least as long as they had run (jobs-days-bounded.txt, 2026-12-08, 713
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
come after k steps done, model against the whole inspection given the days spent (rerun 2026-12-07). After one step
13% against 15% (0.23 against 0.36 over at r 0.8; closer in 171 against 153, p 0.3); after two 14% against 17% (0.27,
0.36; 200 against 124, p < 0.001); after three 18% against 28% (0.29, 0.35; 226 against 97, p < 0.001).

### Criteria on performance, newcomers set aside and placebos

Floors set at the cut, everything read through the model (floors.txt, 2026-12-07; hours, 4,000 second-half
inspections against the model's forecast, which already reads the kind of inspection, so floors-like.txt is the
same): the level floor admits offices 0.86 times the forecast and 0.13 over its r 0.8, against 1.13 and 0.27; the r
0.8 floor the same (0.85 and 0.13 against 1.12 and 0.27). The experience floor gains nothing (0.99 and 0.21 against
1.02 and 0.21): its large gap before was the kind of inspection, which the forecast now reads.

### Deviations, the certain overruns set aside

With half an inspection's steps done (claims.txt, 2026-12-07; 366 inspections, 26% overrunning): the summed flag
followed by an overrun 56% of the time, a single step's 38%; leaving out the 7 already past the whole's r 0.8, 52% and
35% (25% overrunning). The warning holds. Earlier, at a third of the steps (366 inspections, 26% overrunning): a flag
followed by an overrun 35% of the time, little above the base.

### Allocation from the trace, read back

The top pick by the model's forecast in each eligible office's context did 22 of 1,500 inspections scored
(allocation.txt, 2026-12-07): 0.77 times the forecast and 0.05 over its r 0.8, against the others' 1.00 and 0.20, in
the one like-case group; 6 of 50 placebo picks as quick, the interval resampling 86 offices 0.69 to 0.99. Suggestive,
on 22 inspections.

### Contracts over the eligible agents

Rerun 2026-12-07, 527 jobs in 300 inspections (73 before): identical either way, 100%, the
inspecting office 43%, the operator 250% (contracts-eligible.txt); with a floor of five, 100% either way (0.25 and
0.27 over at r 0.8), the office 43% against 45%, the operator 250% against 261%, closer on 188, further on 186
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
  base (half done: 27% against 25%; a third: 25% against 26%): no warning ahead of time shown.
- Criteria (floors.txt, 2026-12-07): the level and r 0.8 floors +0.14 in overruns, no placebo draw of 50 as high,
  +0.09 to +0.18 resampling offices (42 and 41 each side); the experience floor +0.00 (26 draws), none. Against the
  office's own forecast (2026-12-08): the level and r 0.8 floors +0.00 and -0.01, -0.04 to +0.04: the gap is the
  office's, which a forecast knowing the office carries.
- Persistence within the week (within-week.txt, 2026-12-07): offices +0.82 on 80, none of 200 shuffles as high.

### Working time against elapsed time

Each step's days read as working days, weekends out (simulation/working_time.py, working-time.txt, 2026-12-08;
1,000 steps with one record, none starting at a weekend): level, 26% either way, every step within a few points
(abatement worse, 459% to 492%). Records over five times their step's median trimmed (7%): on those kept 25% to 21%,
abatement far worse (764%).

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
fewer than 20 match (learning-curve-bounded-cap-categorical-fallback.txt): every inspection forecast, from 10 the
model 19% (0.41) against 31% (0.31), from all 18% (0.26) against 16% (0.19). The fallback restores the forecasts;
the descriptors still make both worse.

## Reading

- Days are forecast as well as by the baseline (16% against 15%), and calibrated better (0.21 against 0.30); most of
  an inspection's days are its violations' assessment and final order, which follow a set course.
- During progress the steps still to come beat the whole inspection from the second step on (14-18% against 17-27%).
- Hours run under the forecast (0.05 over at r 0.8): the least squares fit's residuals, the large mines' wide ones,
  spread the small mines' forecasts upward; a fit on the logarithms was tried and did not help (log-fit-trial.txt).
- An office's own inspections cut the error a little at every level of experience (31-38% mixed against 33-59%
  pooled); offices keep their places (0.87) and do not change with experience.
- Inspections transfer: a commodity with few inspections of its own is forecast better from the others (coal, 10 of
  its own: 52% against 62%); with 100 or more, its own catch up.
