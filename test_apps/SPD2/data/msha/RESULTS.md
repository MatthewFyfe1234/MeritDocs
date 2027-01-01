# Mine inspections (MSHA): forecasting results

Days and inspection hours, on the master of six steps, the contest apart from the final order, with the hours worked
and parts worked at the mine and the miles from the office read. Forward folds of three months by the inspection's
start, 2017 to 2018, 500 inspections tested in all, each forecast from the records ended before its quarter. Typical
error: the median of |actual - forecast| / forecast at r 0.5. Over: the share over the forecast at r, against 1 - r.
Every figure is from the runs of 2026-12-16 and 17. Outputs are in prospectingclaude/, or in data/prospectingclaude/
where one file holds every source.

## Whole project, against the whole-project baseline

| | Days: model | Days: baseline | Hours: model | Hours: baseline |
|---|---|---|---|---|
| Typical error | 14% | 17% | 33% | 32% |
| Ratio error (over and under alike) | 16% | 19% | 41% | 39% |
| Over at r 0.5 (nominal 0.50) | 0.50 | 0.53 | 0.54 | 0.50 |
| Over at r 0.8 (nominal 0.20) | 0.23 | 0.29 | 0.23 | 0.24 |
| Over at r 0.9 (nominal 0.10) | 0.14 | 0.21 | 0.12 | 0.14 |

From evaluation-days.json, on the 493 inspections both forecast, and evaluation-hours.json, on all 500. Pinball loss on the days 0.12 against 0.16, clear of
chance (proper-scores.txt).

- Baseline forecast, each step from its own past records alone (descriptors-off-days.json, 495 forecast): 15%, over at
  r 0.5 / 0.8 / 0.9 in 0.50 / 0.21 / 0.12.
- A regression on the whole inspection (flat-baseline.txt): 21% against the model's 14%, the model closer in 297 of
  493, the gap -10 to -4 points.
- Leave-one-out (window.txt): 15% (0.17) against the baseline's 17% (0.20).
- The past of finished inspections only (finished-only.txt, 486 inspections): 18%, against 16% from every ended step
  and the baseline's 19%.
- Numerical descriptors alone 17%, categorical alone 15% (descriptors-kinds.txt).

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
not work.

## Context

Load (how many other inspections were open at the step then) and the last 90 days only, with the fallback, on the 490
inspections every run forecast (msha-contexts.txt): load 15% (0.24 over at r 0.8), the last 90 days 16% (0.23), without
either 15% (0.22). Neither helps.

The abatement deadline the inspector set, as a descriptor read by the abatement alone (msha-deadline.txt, 359
abatements): 1.6 days typical error against 1.7 without, 0.21 over at r 0.8 against 0.18; where the abatement ran past
the inspection (84), 91% of the actual against 93%. It adds nothing: set on the inspection day almost always (median 0
days, the quartiles too), it separates no work.

The inspecting office with and without the descriptors (coupled-days.txt, coupled-hours.txt; typical error, over at r
0.8):

| | Neither | Office | Descriptors | Both |
|---|---|---|---|---|
| Days | 15% (0.21) | 13% (0.19) | 14% (0.23) | 14% (0.25) |
| Hours | 46% (0.22) | 45% (0.24) | 33% (0.23) | 33% (0.29) |

The office is tied to the mine's commodity (Cramer's V 0.57 to 0.60), both regional. For days it stands in for the
descriptors; for hours it adds nothing to them.

The month within each office's own inspections (within-agent.txt, days): 1.0% of the log days at inspection (0.0% for
shuffles within the office), against 4.3% across everyone and 52% for the office itself; at the contest 1.4% (0.5%);
abatement and the hearing request within chance.

The weekday and month each step became ready, against a placebo run alike (tally.txt): the weekday ahead at 2 of 4
steps, the month at 3, their placebos at none.

The ladder of gains, leave-one-out (ladder.txt, 500 inspections, days): the whole inspection 21%, its steps 16%, with
the descriptors 15%, the month 14%, the office 14%; 0.17 to 0.22 over at r 0.8. Only the steps' gain is clear of chance
(-12 to -2 points, the inspections resampled). The whole inspection with the descriptors is 16%.

## Executors

An office's own past inspections against all offices' (hours; executors-weighted.txt), and the two mixed with own's
share h / (h + k), best k shown; each arm on the same inspections.

| Office's past records | Pooled | Own | Mixed | n |
|---|---|---|---|---|
| 0-5 | 34% | 43% | 28% (k 5) | 63 |
| 5-20 | 36% | 35% | 32% (k 20) | 240 |
| 20-100 | 33% | 31% | 28% (k 50) | 717 |
| 100+ | 33% | 31% | 31% (any k) | 1,049 |

Development and stability (executor-trends.txt, each month adjusted, against the model's forecast): 89 offices; per
doubling of their own experience +0.2% (95% interval -0.5% to +0.9%), 51% getting quicker; rank correlation between
halves 0.89.

Steadiness (risk-model.txt, days, 42 agents at a step with 10 or more records in each half): an agent's level persists
between the halves (+0.66), its spread does not (+0.01).

## Transfer

A commodity forecast from the other commodities' inspections, against its own (hours; k of its own, 200 tested;
transfer.txt, steps).

| Commodity | Inspections | k | Other commodities | Its own |
|---|---|---|---|---|
| Metal | 1,115 | 10 / 30 / 100 / 400 | 45% / 44% / 42% / 39% | 81% / 55% / 47% / 45% |
| Nonmetal | 2,853 | 10 / 30 / 100 / 400 | 43% / 43% / 43% / 43% | 56% / 60% / 47% / 34% |
| Coal | 5,244 | 10 / 30 / 100 / 400 | 65% / 52% / 49% / 47% | 71% / 60% / 45% / 39% |

Metal is forecast better from the others at every count; coal is better on its own by 100, nonmetal by 400. Over at
r 0.8: for metal the others 0.10-0.12, its own 0.19-0.34; for nonmetal 0.20 and 0.26-0.65; for coal the others'
forecasts fall short (0.48-0.59), its own 0.21-0.41.

Days: metal from the others is ahead at 10 of its own (20% against 40%) and level by 100 (21%, 19%). Coal
(transfer-coal.txt) is better from its own from 10 on, 32% against 42%, and level by 400 (34% against 35%), though the
others' still fall short (0.51-0.54 over at r 0.8 against its own 0.19-0.34).

## Further tests

### Running steps as at least this long

Each step running at a quarter's start entered the model's past at least as long as it had run, and each inspection
still open the baseline's alike; capped, the same up to the 0.9 quantile. Days, the 493 inspections every arm forecast,
typical error (over at r 0.8):

| | Model | Baseline | Closer: model / baseline |
|---|---|---|---|
| As is | 14% (0.23) | 17% (0.29) | |
| Bounded (baseline-bound.txt) | 15% (0.19) | 19% (0.28) | 290 / 191 (p < 0.001) |
| Capped (baseline-bound-cap.txt) | 15% (0.20) | 20% (0.30) | 282 / 200 (p < 0.001) |
| The past settled (settled.txt) | 15% (0.21) | 18% (0.28) | 283 / 193 (p < 0.001) |

The pinball loss is clear of chance bounded and capped (0.14 against 0.18; proper-scores-both.txt). Against itself as
is, the model's median is level bounded (226 against 238, p 0.61) and capped (225 against 231), so the bound buys
calibration at no loss of closeness.

### The selection as known

With the selection as it stood at filing (baseline-bound-cap-filed.txt, 21,672 of 36,709 inspections grew after it),
both arms capped: the model 1905% against the baseline's 38%, closer in 167 against 333. At filing an inspection holds
mostly its first part, and the model forecasts that step alone.

Re-forecast as the selection grows (as-known-days-cap.txt), the baseline is ahead at filing (304 against 195), the two
level after one step (the model closer in 179 against 150, p 0.12), and the model ahead after two (212 against 117) and
three (235 against 94); 13-18% against 16-28% after filing.

Forecast from the root alone, as a mix of the courses past inspections like it took (at-start.txt, 198 inspections):
the model 90% against the baseline's 76%, both over their r 0.8 in a third (0.38, 0.32); with the course known 19%
against 21%. The contest is added only once its first step is done, so known in hindsight (RATIONALE.md); given the
course but not the contest, the model is 20%, so the hindsight node does not carry the course-known result.

What is selected next (next-nodes.txt): Brier skill +0.12 given the descriptors, nothing from the selection alone.

### The spread around the forecast

The days' log errors leave-one-out on up to 400 inspections a step, tested for a second mode holding 5% or more of the
records (modality.txt, modality-finalise.txt):

- The final order has one in every setting (13% of cases, 62 days against 41, a spread of 0.24 in log). Neither the
  descriptors, the office nor whether the penalty was contested removes it. Likely the 30 days an uncontested
  assessment takes to become final run from its receipt, which is not recorded.
- The assessment has one beside the descriptors (6%, 95 days against 47), gone with the contested violations.
- The inspection's (9%, 85 days against 2) goes with the descriptors.
- The abatement's appears only with the office read (7%, 35 days against 15). The hearing request and the contest have
  none.

### A job's steps added up

A job's steps added up as unrelated (jobs-days.txt, 1,000 inspections): 736 assessment jobs, typical error 13%, 0.24
over at r 0.8, the same added as if they ran long together. With running steps counted (jobs-days-bounded.txt, 765
jobs), 13% and 0.23.

### What the upstream agent adds downstream

What the inspecting office adds downstream (added-downstream.txt): violations cited per inspection, like mines
compared: the quarter of offices citing least 3.7 fewer than usual, the quarter citing most 9.2 more; 8.7% of the
variation between offices (no shuffle of 200 as high), rank correlation 0.85 between halves; each violation goes with
about 5 days more downstream.

### Forecasting during progress

The days still to come after k steps done, the model against the whole inspection given the days spent, on inspections
whose steps did not overlap; typical error (over at r 0.8).

| Steps done | Forward: model / baseline | Closer | Leave-one-out: model / baseline | Closer |
|---|---|---|---|---|
| 1 | 12% (0.18) / 15% (0.32) | 179 / 143 (p 0.05) | 13% (0.12) / 15% (0.18) | 178 / 147 (p 0.10) |
| 2 | 12% (0.22) / 16% (0.32) | 214 / 108 (p < 0.001) | 14% (0.17) / 17% (0.18) | 201 / 124 (p < 0.001) |
| 3 | 18% (0.26) / 28% (0.31) | 235 / 87 (p < 0.001) | 14% (0.21) / 28% (0.15) | 238 / 87 (p < 0.001) |

Forward in unfolding-days-paired.txt, leave-one-out in unfolding-days-paired-others.txt. With running steps counted
(bound-paired-days.txt) the forward model's errors are as close, and over at r 0.8 in 0.13, 0.17 and 0.21.

### Criteria on performance, newcomers set aside and placebos

Floors set at the cut, everything read through the model (floors.txt; hours, 4,000 second-half inspections against the
model's forecast, which already reads the kind of inspection, so floors-like.txt is the same). Over at r 0.8, admitted
against excluded:

| Floor | Admitted / excluded | Gap, offices resampled | Placebos as large, of 50 | Gap against the office's own forecast |
|---|---|---|---|---|
| Level | 0.13 / 0.28 | +0.10 to +0.19 | 0 | +0.00 |
| r 0.8 | 0.12 / 0.27 | +0.11 to +0.21 | 0 | -0.01 |
| Experience | 0.21 / 0.19 | -0.08 to +0.05 | 38 | -0.00 |

A performance floor admits fewer overruns, but the gap is the office's, which a forecast knowing the office carries.
Counting the running steps (floors-bounded.txt) changes nothing.

### Deviations

With half an inspection's steps done (claims.txt; 359 inspections, 23% overrunning): the summed flag is followed by an
overrun 54% of the time, a single step's 35%, catching 67% of overruns; leaving out the 9 already past the whole's
r 0.8, 48% and 31% (21% overrunning). At a third of the steps, 33% either way. With the outcome the steps still to
come over their own r 0.8, the flag follows the base (half done 20% against 21%, a third 21-22% against 23%): no
warning ahead of time shown.

### Allocation from the trace, read back

The top pick by the model's forecast in each eligible office's context did 13 of 1,496 inspections scored
(allocation.txt): 0.93 times the forecast and 0.15 over its r 0.8, against the others' 0.99 and 0.20; in the one
like-case group 0.94 times, 19 of 50 placebo picks as quick, the interval resampling 86 offices 0.58 to 1.63. Nothing
shown.

### Contracts

Each job's contract from everyone's first-half records against what its holder did (contracts.txt, 541 jobs in 300
inspections, days): 100% typical error, 0.24 over at r 0.8.

| Job | n | Everyone's | Over at r 0.8 | Eligible agents', five records or more |
|---|---|---|---|---|
| Inspecting office | 300 | 47% | 0.27 | 46% |
| Operator | 227 | 147% | 0.22 | 100% |
| Review Commission | 14 | 38% | 0.21 | 40% |

From the eligible agents' records with no floor, identical (contracts-eligible.txt); with a floor of five, closer on
177 and further on 205 (contracts-eligible-floor5.txt). With running steps counted, 0.23 over (contracts-bounded.txt).

Re-issued after extension (reissue.txt): of 1,266 jobs begun in 500 inspections, the grown selection touched 350
(28%), 298 of them the inspecting office's and 26 each the operator's and the assessment office's. The original
contract 79% off, over at r 0.8 in 0.51; re-issued 35%, 0.28; closer in 242 of 350.

### Attribution within the week and like inspections

Each inspection's hours against the model's forecast, then against its cell's median, the same ISO week and kind of
inspection (within-week.txt; 36,292 inspections, 103 offices): 11.5% of the variation between offices, beyond every
shuffle, their order holding across the halves (+0.87 on 80 offices, no shuffle of 200 as high); their medians
0.88-1.11 times their cells'. The other jobs have no usable cells.

### Working time against elapsed time

Each step's days read as working days, weekends out (working-time.txt; 1,000 steps with one record, 1% starting at a
weekend): level, 23% either way, every step within a few points (abatement worse, 522% to 560%). Records over five
times their step's median trimmed: on those kept 22% to 21%, trimmed 19%, abatement far worse (735%).

### Drift and the year

Each step against its forecast by the year it began (drift.txt): rank correlation -0.07 (-0.10 to -0.04), 2019's a
little quicker than forecast (0.88 times, 100 steps).

### Less history needed

The learning curve forward, 200 inspections, two draws at each size, typical error (over at r 0.8), the model against
the reference class.

| Past inspections | As read (learning-curve.txt) | Every categorical descriptor, with the fallback |
|---|---|---|
| 10 | 14% (0.25) / 15% (0.23), 227 of 400 forecast | 23% (0.27) / 36% (0.26), 386 of 400 |
| 30 | 19% (0.38) / 21% (0.38) | 19% (0.40) / 26% (0.33) |
| 100 | 20% (0.20) / 21% (0.20) | 22% (0.30) / 28% (0.19) |
| 300 | 18% (0.18) / 22% (0.20) | 18% (0.32) / 24% (0.19) |
| 1,000 | 16% (0.16) / 18% (0.17) | 20% (0.27) / 19% (0.20) |
| All 19,689 | 15% (0.16) / 15% (0.17) | 17% (0.30) / 17% (0.20) |

The second column adds citation type, injury, likelihood, negligence and standard, the running steps capped, each
descriptor dropped where its value has no past and the reference class's where fewer than 20 match
(learning-curve-bounded-cap-categorical-fallback.txt). Without the fallback these split the past too finely: 35 of 400
forecast from 10, 137 of 200 from all (17% against 18%). The fallback restores the forecasts and the model leads while
the past is small, but runs over its r 0.8 more often. Running steps counted or capped leaves the first column as it
is.

### The violations' descriptors, one at a time

Each of the violations' five descriptors added, then all five (new-descriptors.txt, rerun 2026-12-30 leave-one-out on
250 inspections, as 500 holds more memory than a test may; all forecast by every arm): without them 13% against the
baseline's 16% (0.22 over at r 0.8 each); with the likelihood 12%, the standard, injury or citation type 13%, the
negligence 14%, over at r 0.8 0.22-0.25; all five 14% (0.29). None adds; together they split the past too finely.

### Times against the law's periods

rule-periods.txt, the steps recorded at 0 days left out and counted (dated before the step began, or done the same
day). The records keep to the law closely:

- A contested penalty becomes final 41 days after the last decision in 98% of 2,259 inspections, the law's 40 days
  (Mine Act 113(d)(1)) and the day after; 73 at 0 days left out.
- An uncontested one is never final within the 30 days the operator has (24,313 inspections; 30 CFR 100.7(c)). The
  commonest is 45 days from the bill (35%), then 34 to 37, as the 30 days run from its receipt.
- A hearing is requested within 30 days of the bill in 69% of 1,950, 18% in the week after, the mailing on top; 13%
  later; median 24 days. 382 at 0 days left out.

### How far the inspections follow each arc

Of the inspections holding an arc's source step, the share holding its target too, with no step between (arc-use.txt,
all 36,709): every arc is followed with nothing between, but for the bill to the final order where a contest comes
between (91% straight). The inspection leads to an abatement and a bill in 73%, those with a violation; a hearing is
requested on 9% of bills (2,332), and every request goes on to the contest and its final order.

Against the order the arcs citing a rule set (order-msha.txt): 296 of 26,645 inspections (1.1%) have a target begun on
an earlier day than its source, the final order before the bill in 270 and the hearing request before the bill in 26;
the bill dated by the last violation's, so these may be different violations' (see Times against the law's periods).

### Completion dated by the return

6,115 abatements running past the inspection's end (return-visit.txt) all run far over their forecast, 4.08 to 4.48
times, 0.61 to 0.71 over r 0.8, whether a follow-up, another inspection or no return dates their end; within 44
offices, dated by a return 3.2 points more over.

### The regulator's criteria

9 operators with 5 or more abatements in each half (history-points.txt): too few to read. By the mine instead
(history-points-mine.txt), no mine has 5 in each half of 5,087 abatements: too few as well, as the abatements spread over 4,505 mines,
6 at most to one.

### The abatement's term

3,000 terms (terms.txt): met 68%, the model's chance 48%, Brier 0.375 against the base rate's 0.160 (skill −1.34); worst
where 0 to 1 days are given (met 83%, chance 38%). The chance is inverted: under 0.2 met 61%, over 0.8 met 33%. Read
against the latest due date of a term extended (terms-extended.txt) met rises to 72% and skill falls to −1.50; read with the
term among the forecast's descriptors (terms-term.txt), −1.23. Neither repairs it: the forecast of days does not know
what was given.

The actual over the term (terms-ratio.txt, 5,135 terms of a day or more, no forecast; a term of 0 days, nearly always
met during the inspection, has no ratio): 21% under half the term, 6% on the due day exactly, 51% over twice it. A
small spike on the day where 4 to 7 days are given (9%, against under 3% just either side), none elsewhere. Abatement
is not paced to the term: past the inspection itself most run well beyond it. With the forecast held (terms.txt,
"paced", 721 terms), the log actual moves with the log term at 0.36 (0.08 to 0.80); within bands of the days given the
slopes run from −0.06 to 0.98 with intervals too wide to read.

### Forecast again at the original due date

599 abatements extended past their original due date, forecast again on that date (reforecast.txt): typical error at
the start 1,558% (over r 0.8 0.97), with the days elapsed known 132% (0.59), with the extension known as well 45%
(0.15), closer than elapsed alone on 413 of 599 (p 9e−21). An extension granted is a term re-issued; read as it
happens, it brings the forecast back to calibration.

### Nodes chosen together

493 inspections (claims.txt): the log error against distinct nodes +0.02, against instances (violations counted each)
+0.02; over r 0.8 0.33 in the quarter with most instances, 0.24 in the rarest quarter of nodes. Nothing.

### Steps that wait on two others

1,598 steps with two predecessors, each when it was ready against its forecast (converging-days.txt): the model 23%
typical error, over r 0.5, 0.8, 0.9 0.63, 0.43, 0.33; the medians along the paths 24%, 0.65 over. Both run late where
paths meet, the model's spread too narrow to cover it.

## Reading

- Days are forecast a little closer than by the baseline and calibrated better; most of an inspection's days are its
  violations' assessment and final order, which follow a set course. Hours are level with the baseline.
- During progress the steps still to come beat the whole inspection from the second step on.
- The descriptors carry the hours; for the days the steps alone do most of it.
- An office's own inspections mixed in cut the error a little at every level of experience; offices keep their places
  and do not change with experience.
- A commodity with few inspections of its own is forecast better from the others, coal's days apart.
