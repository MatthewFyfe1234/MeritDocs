# Mine inspections (MSHA): forecasting results

Days and inspection hours. Forward folds of three months by the inspection's start, 2017 to 2018, 500 inspections
tested in all, each forecast from the records ended before its quarter. Typical error: the
median of |actual - forecast| / forecast at r 0.5. Over: the share over the forecast at r, against 1 - r. Full output
in evaluation-days.txt, evaluation-hours.txt, executors.txt, executor-trends.txt and transfer.txt in prospectingclaude/.

## Whole project, against the whole-project baseline

| | Days: model | Days: baseline | Hours: model | Hours: baseline |
|---|---|---|---|---|
| Typical error | 16% | 15% | 41% | 37% |
| Over at r 0.5 (nominal 0.50) | 0.47 | 0.53 | 0.27 | 0.45 |
| Over at r 0.8 (nominal 0.20) | 0.21 | 0.30 | 0.05 | 0.17 |
| Over at r 0.9 (nominal 0.10) | 0.14 | 0.22 | 0.01 | 0.09 |

Baseline forecast, each step from its own past records alone (no descriptors or context), accumulated along the
process (descriptors-off-days.json, 500 forecast): days 16%, over at r 0.5 / 0.8 / 0.9 0.50 / 0.24 / 0.15.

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
same inspections (msha-contexts.txt, rerun): load 17%, the last 90 days 19% (over at r 0.8 0.21-0.22), against 16%.

The abatement deadline the inspector set, as a descriptor (msha-deadline.txt, rerun): most fall on the inspection day
itself (median 0 days). Abatement, 366 inspections: 1.5 days typical error without it, 1.3 with it, both calibrated
(0.20); on the 88 that ran past the inspection, 93% of the actual to 90%. (Before the rerun, on 1,511: 2.2 to 1.8
days, and 87% to 78%.)

The inspecting office with and without the descriptors (coupled-days.txt, coupled-hours.txt, 500 inspections): days,
none 16%, the office 14%, the descriptors 16%, both 15%; inspection hours, 49%, 49%, 41%, 38%. The office is tied to
the mine's commodity (Cramer's V 0.57-0.60; employees 0.28-0.31), offices and commodities both regional. For days it
partly stands in for them; for hours it adds only beside them, 41% to 38%: the office's own pace within a commodity
and size. Days 0.21-0.24 over at r 0.8, hours 0.05-0.08.

## Executors

An office's own past inspections against all offices' (hours; executors-weighted.txt), and the two mixed with own's
share h / (h + k), best k shown; each arm on the same inspections.

| Office's past records | Pooled | Own | Mixed | n |
|---|---|---|---|---|
| 0-5 | 59% | 41% | 38% (k 5) | 26 |
| 5-20 | 33% | 30% | 30% (k 5) | 118 |
| 20-100 | 35% | 33% | 31% (k 5) | 363 |
| 100+ | 36% | 32% | 31% (k 50) | 539 |

Development and stability (executor-trends.txt, each month adjusted): 89 offices; per doubling of their own experience
+0.0% (95% interval -0.8% to +1.0%), 53% getting quicker; rank correlation between halves 0.87.

## Transfer

A commodity forecast from the other commodities' inspections, against its own (hours; k of its own; transfer.txt).

| Commodity | Inspections | k | Other commodities | Its own |
|---|---|---|---|---|
| Metal | 242 | 10 / 100 / 400 | 43% / 43% / 43% | 45% / 42% / 42% |
| Nonmetal | 665 | 10 / 100 / 400 | 40% / 40% / 39% | 44% / 41% / 40% |
| Coal | 2,063 | 10 / 30 / 100 / 400 | 52% / 47% / 45% / 43% | 62% / 47% / 41% / 44% |

## Further tests

What the inspecting office adds downstream (added-downstream.txt): violations cited per inspection, like mines
compared (type, commodity): the quarter of offices citing least 2.1, the quarter citing most 19.4; 8.7% of the
variation between offices (no shuffle of 200 as high), rank correlation 0.85 between halves; each violation goes with
about 5 days more downstream.

A job's steps added up as unrelated (jobs-days.txt, 500 inspections): 351 assessment jobs, typical error 14%; over
its r 0.8 too often (0.30), adding them as if they ran long together a little better (0.27). The jobs run long more
than either way of combining their steps allows, as the assessment and final order do alone (0.24, 0.27).

Leave-one-out (unfolding-days-paired-others.txt, the same inspections): after one step the whole inspection is
closer (195 against 130, p < 0.001; 15% against 17%), level after two, the steps well ahead after three (19% against
27%, closer in 213 of 325, p < 0.001), the model better calibrated throughout (0.13-0.18 against 0.16-0.19).

Forecasting during progress forward in time (unfolding-days-paired.txt, inspections whose steps did not overlap): the days still to
come after k steps done, model against the whole inspection given the days spent. After one step 13% against 14%
(0.22 against 0.35 over at r 0.8; closer in 170 against 151, p 0.3); after two 14% against 17% (0.26, 0.35; 197
against 123, p < 0.001); after three 18% against 27% (0.28, 0.33; 219 against 95, p < 0.001).

Why hours run under the forecast (NOTES): worst for the smallest mines (forecast median 12 hours against 8 actual
under 2 employees), from the forecast's additive spread, not the violations.

The spread around the forecast (simulation/modality.py, modality.txt; days, log errors leave-one-out on 400
inspections a step, tested for a second mode holding 5% or more of the records): finalising has one in every setting
(6-8% of cases about 210 days against 45), which the descriptors tell apart (Cramer's V 0.33, no shuffle as high) but
do not remove, nor the office. The other three steps unimodal. Its records are the contested inspections
(modality-finalise.txt; any violation in the source's ContestedViolations, by citation number): they tell the sides
apart (Cramer's V 0.63, no shuffle as high), and as context remove the mode and halve the spread (sd 0.50 to 0.28 log
units), leaving a split near the middle (38% of cases at 36 days against 45), likely the 30 days an uncontested
assessment takes to become final from its receipt, which is not recorded. A contest is filed during finalising, so
this explains the mode; it is not a forecast.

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
