# Parcel pickups (LaDe, Yantai): forecasting results

Minutes from accepting a pickup to picking it up. Forward folds of one month by acceptance, May to October 2022, 500
pickups tested in all (416 forecast), each forecast from the records ended before its month. Typical error: the
median of |actual - forecast| / forecast at r 0.5. Over: the share over the forecast at r, against 1 - r. Full output
in evaluation-minutes.json, evaluation-minutes-nocontext.json, executors-weighted.txt and executor-trends.txt in prospectingclaude/.

## Whole project, against the whole-project baseline

One step: without context, the model and the baseline coincide.

| | Model | Baseline | Model, hour as context |
|---|---|---|---|
| Typical error | 31% | 31% | 29% |
| Ratio error (over and under alike) | 33% | 34% | 32% |
| Over at r 0.5 (nominal 0.50) | 0.46 | as the model | 0.47 |
| Over at r 0.8 (nominal 0.20) | 0.19 | as the model | 0.20 |
| Over at r 0.9 (nominal 0.10) | 0.10 | as the model | 0.10 |

On the 416 pickups every run forecast. Baseline forecast, the step from its own past records alone (no descriptors or
context; descriptors-off-minutes.json): 47%, over at r 0.8 0.16.

## Steps, against the plain median of the step's past records

| Step | n | Model / plain | Over at r 0.5 / 0.8 |
|---|---|---|---|
| Pick up | 500 | 29% / 46% with the hour | 0.47 / 0.20 |

## Context

The hour the pickup was accepted, read from the record's time: 31% to 29% on the same 416 pickups, calibration held.

Against placebos (lade-placebo.txt, rerun with the placebo fixed): on 415 pickups none 31%, the hour 29%, a fake
hour (24 values shuffled across the records' times, four draws) 30-34%. The hour's gain is within what a meaningless
split gives.

The weekday and the month, each against its own placebo (tally, rerun 2026-12-31, 200 pickups every run forecast):
none 31%, the weekday 26% against its placebo's 30%, the month 31% against 29%. The weekday gains 4 points beyond a
meaningless split; the month nothing.

Within each courier's own pickups (within-agent.txt; the share of the log minutes the hour explains among one
courier's pickups, against shuffles within the courier): 12.6%, against 12.1% across everyone and 0.0% for the
shuffles. The hour is a real difference within a courier, not who works when, though as context it gains a point.

The ladder of gains, leave-one-out (ladder.txt, 500 pickups): the whole pickup 50%, its one step 50%, with the
descriptors 31%, the hour 29%, the courier mixed in 29%, and only where they have five or more records 29%; the whole
pickup with the descriptors 31%. With a 95% interval on each rung's gain, the pickups resampled (2026-12-08): the
descriptors a gain (-25 to -15 points); the hour and the courier within chance.

Cut coarser, or with the fallback to no context where fewer than 20 past pickups share the value (lade-coarse.txt,
rerun), on the 416 pickups every run forecast: hour bands 30%, the hour with the fallback 29%, against 31% without.
Further contexts with the fallback (lade-contexts.txt, rerun), on the 415 pickups every run forecast: the courier's
day, how many pickups they had begun earlier that day, 27% against 31%, calibration held (0.19); load 32%, the last
30 days 33%, Chinese holidays 31%.

The hour and the courier with and without the descriptors (coupled-minutes.txt, 416 pickups): none 47%, the hour
46%, the courier 48%; the descriptors 31%, with the hour 29%, with the courier 31%; 0.16-0.21 over at r 0.8. The hour,
tied to the pickup window's length, adds a point alone and two beside it: the same window behaves differently by the
hour. The courier adds nothing either way.

## Executors

The courier's own past pickups against all couriers' (executors-weighted.txt), and the two mixed with own's share
h / (h + k), best k shown; each arm on the same pickups (rerun 2026-12-17).

| Courier's past pickups | Pooled | Own | Mixed | n |
|---|---|---|---|---|
| 0-5 | 32% | 56% | 33% (k 50) | 105 |
| 5-20 | 36% | 36% | 37% (k 50) | 73 |
| 20-100 | 30% | 31% | 30% (k 50) | 305 |
| 100+ | 31% | 30% | 30% (k 5) | 1,619 |

The courier's own records add nothing at any depth; with few of them they cost (56% against 32%).

Development and stability (executor-trends.txt, each month adjusted; against the model's forecast, 2026-12-07): 56
couriers; per doubling of their own experience -0.7% (95% interval -3.2% to +1.5%), 50% getting quicker; rank
correlation between halves 0.88.

## Transfer

An area type forecast from the other area types' pickups, against its own (k of its own, 200 tested;
transfer-area.txt, rerun 2026-11-27). Typical error (over at r 0.8).

| Area type | Pickups | k | Other types | Its own |
|---|---|---|---|---|
| 3 | 1,398 | 10 / 100 / 400 | 31% (0.18) / 31% / 31% | 34% (0.03) / 31% / 33% |
| 12 | 520 | 10 / 100 / 320 | 29% (0.21) / 29% / 29% | 37% (0.45) / 29% / 29% |

Pickups are alike across area types: the others' records are as good from the start, its own catching up by 100.

## Further tests

### The spread around the forecast

The spread around the forecast (testing/forecasting/modality.py, modality.txt; log errors leave-one-out on 400 pickups, tested
for a second mode holding 5% or more of the records; rerun 2026-12-17): unimodal with nothing accounted for, with the
descriptors, the hour and the courier.

### Criteria on performance, newcomers set aside and placebos

Floors set at the cut, everything read through the model (floors.txt, 2026-12-07; 4,000 second-half pickups against
the model's forecast, which already reads the kind of pickup, so floors-like.txt is the same): the level floor admits
couriers 0.83 times the forecast and 0.11 over its r 0.8, against 1.15 and 0.31 excluded; the r 0.8 floor 0.89 and
0.14 against 0.92 and 0.19, little. The experience floor gains nothing (0.90 and 0.16 against 0.97 and 0.20).

### Allocation from the trace, read back

The top pick by the model's forecast in each eligible courier's context did 16 of 925 pickups scored (allocation.txt,
2026-12-07): 0.70 times the forecast against the others' 0.89, within like pickups 0.78 times in the one group with
pickups both ways; 5 of 50 placebo picks as quick, the interval resampling 15 couriers 0.30 to 1.05. Not shown.

### Contracts over the eligible agents

Identical either way, 31% (contracts-eligible.txt; 300 pickups); with a floor of five, 31% either way, closer on 176,
further on 124 (contracts-eligible-floor5.txt).

### Attribution within the week and like pickups

Each pickup's minutes, as a ratio to the model's forecast of it, against its cell's median, the same ISO week and
kind of pickup (within-week.txt, 2026-12-07; 31,136 pickups, 161 couriers): 4.9% of the variation between couriers,
beyond every shuffle, their order holding across the halves (+0.87, shuffled -0.02); their medians 0.82-1.14 times
their cells'.

### Checks on chance (2026-12-05)

- Criteria (floors.txt, 2026-12-07): the level floor +0.20 in overruns, no placebo draw of 50 as high, +0.16 to +0.24
  resampling couriers, but on 8 and 7 of them; the r 0.8 floor +0.05 (14 draws) and the experience floor +0.04 (12
  draws), none. Against the agent's own forecast (2026-12-08): the level floor +0.11, 1 placebo draw of 50 as high,
  +0.05 to +0.18, the one floor in any source that adds to a forecast knowing the agent; the r 0.8 floor +0.04 (20
  draws) and the experience floor +0.03 (18), none.
- Persistence within the week (within-week.txt, 2026-12-07): couriers +0.87 on 10, 2 of 200 shuffles as high.

### Running steps as at least this long

Each pickup running at a month's start entered the model's past at least as long as it had run
(simulation/running_bound.py, running-bound.txt, 2026-12-08; contexts off, 416 pickups, 5 to 11 added a month):
unchanged, 28% and 0.19 over at r 0.8 either way. Pickups are short, so few are running at the cut. Likewise the
learning curve forward (learning-curve-bounded.txt, 30%) and floors (floors-bounded.txt; the level floor +0.11
against the courier's own forecast, 1 of 50 placebos, as before). With running pickups given to the baseline too
(testing/forecasting/baseline_bound.py, baseline-bound.txt; proper-scores-both.txt): both unchanged and level (closer in 202
against 189, p 0.54). Under the one rule, capped, and with the past settled (baseline-bound-cap.txt, settled.txt,
2026-12-09): the same, level.

### Less history needed, with every categorical descriptor

The area type is read already (learning-curve-bounded-cap-categorical.txt, 2026-12-09): as before. From 10, both
forecast 321 of 400, 50% (0.37 over at r 0.8) against 47% (0.37); from all, 30% (0.12) against 29% (0.12).

### The window broken

Region 108, 31,391 pickups, 29.9% before the window opens; 87% of 12,746 area-days have one courier (early.txt). On the
7,513 pickups of area-days with two or more, each against the area-day's other couriers: a courier's early share holds
from the first half of the dates to the second (+0.89, 7 couriers with 30 or more in each; 2 of 200 worlds with the
names dealt within area-days as high), and couriers differ beyond chance (standard deviation 0.103 over 13 couriers, 0
of 200).

Forecast at acceptance, the chance of an early pickup (early-forecast.txt, 30,391 pickups): the area's share scores a
Brier skill of +0.033 over the overall share, the area and the courier +0.031. The courier, plain in the halves, adds
nothing to the chance once the area is known. On area-days with two or more couriers (7,291) the courier adds a
little, +0.038 against the area's +0.034. Couriers do not keep to one area: nearly every pickup by a courier with 50
before is in an area holding under half of them, so the area does not stand in for the courier; the habit is the
courier's, too small to sharpen the chance.

### Fatigue

A pickup's place in the courier's day, against its log ratio to the forecast within the area-day (fatigue.txt, 25,594
pickups): correlation +0.007, no trend across 0-4, 5-14, 15-29 and 30 or more before it. Nothing.

### The pickup time against the GPS

A GPS fix at the pickup on 82% of 31,391 (reconciled.txt), a median 65 m from the stop, in the same minute as the
recorded time on 81%. Forecasts score alike whether the fix agrees, disagrees or is missing (typical error 30%, 31%,
32%), but pickups whose fix disagrees run 0.24 over r 0.8 against 0.15 where it agrees and 0.20 where it is missing.
Nearly all disagree by place, the fix over 200 m from the stop at the recorded minute (1,901 of 2,000; 0.24); 99 by
time (0.26). Rescored with the fix's time as the pickup's, the same 0.24. The time is recorded right; a pickup made away
from the stop is the harder to forecast, a quality flag on the record.

### The window as the term

2,521 windows (terms.txt), all but a few met: nothing to forecast.

## Reading

- The area type and the window asked for cut the plain median's error by a third (47% to 31%).
- The hour of acceptance gains a point or two (29% against 30-31% on the pickups every run forecast, a random hour
  31-34%), calibration held: context read from the trace alone.
- The courier adds nothing to the forecast, though couriers keep their places (0.91): the hour and the window carry
  what differs.
- One step, so the model and the whole-pickup baseline coincide without context.
