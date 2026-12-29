# Taipei buildings: forecasting results

Days. Forward folds of twelve months by the permit's application, 2001 to 2019, 500 buildings tested in all, each
forecast from the records ended before its year. Five steps: Apply for permit, Approve permit, Start work, Build,
Approve occupancy. Typical error: the median of |actual - forecast| / forecast at r 0.5. Over: the share over the
forecast at r, against 1 - r. Runs 2026-12-18 on the build reading the district, the site area and the minor works,
the months allowed no longer read (RATIONALE.md). Outputs in prospectingclaude/.

## Whole project, against the whole-project baseline

| | Model | Baseline |
|---|---|---|
| Typical error | 42% | 50% |
| Ratio error (over and under alike) | 47% | 54% |
| Over at r 0.5 (nominal 0.50) | 0.76 | 0.79 |
| Over at r 0.8 (nominal 0.20) | 0.63 | 0.63 |
| Over at r 0.9 (nominal 0.10) | 0.54 | 0.56 |

On the 352 buildings both forecast, contexts off (evaluation_taipei_days_300.log, baseline-bound.txt). Both run long:
forward in time the past holds the quick buildings first, the long ones still being built. On the earlier build, 441
buildings forecast, 38% against 42%: the district splits the past buildings alike, so fewer are forecast.

Without the district (model_trials_taipei_without_district.log): 425 forecast; on the 352, 35% against 42%, closer on
185, further on 161 (p 0.22), Approve occupancy most (67% to 61%); on the 73 it adds, 41% against the baseline's 45%
(p 0.030). The district costs coverage and likely accuracy: better dropped from what the forecasts read. Falling back
to fewer descriptors where none match (model_trials_taipei_fallback.log): 467 forecast, the 352 unchanged; on the 115
it adds, 39% against the baseline's 47%, closer on 71, further on 30 (p below 0.001). Worth taking.

### Running steps as at least this long

Counting the steps running at each fold's start as at least as long as they had run (baseline-bound.txt): the model
39%, 0.54 over at r 0.8, the baseline 42%, 0.58; the model closer in 193 buildings against 135 (p 0.002; by fold 0.020).
Capped at the 0.9 quantile (baseline-bound-cap.txt) 40% against 43%, closer on 200, further on 129 (p below 0.001; by
fold 0.004).
On proper scores, unbounded (proper_scores_taipei.log, 352): the model ahead on the log error (0.38 against 0.43,
95% -0.092 to -0.011) and the pinball loss (0.29 against 0.43, -0.264 to -0.042), level on the overruns (0.63 each).
Both bounded (proper_scores_taipei_bounded_both.log): level on the log error (0.38 against 0.37), ahead on the
pinball loss (0.30 against 0.44, -0.278 to -0.018). The test of the selection as known at filing does not apply: it
takes a part as known once its step begins, but a building's storeys, basement and roof are in the design applied
for.

Chosen per domain (per_domain_taipei.log; bound, calibrate, fallback, which favours the model): 500 forecast; on the
352, 33% and 0.30 over at r 0.8, against the calibrated baseline's 34% and 0.36, level building by building (178
against 172, p 0.79).

### The steps

By step (evaluation_taipei_days_300.log): Build 44% against its plain past's 57%, Approve permit 64% against 63%,
Start work 66% against 63%, Approve occupancy 75% against 49%. Apply for permit is timed at 0 days, its error
infinite: a check, not a result. On the 352 every run forecast (descriptors_taipei_kinds.log): all descriptors 42%,
the numerical alone 36%, the categorical alone 44%, none 50%; so the categorical (now with the district) cost the
model six points. The optional nodes (basement, roof, minor works) change no step's forecast
(node_presence_taipei.log).

### Leave-one-out, and the past by when it was built

Each building forecast from every other (window_taipei.log, others): 27% against the baseline's 27%, both near
calibrated (0.28); forward 42% against 50%, the middle and latest thirds worst (44% and 45%, 0.62 and 0.66 over). The
forward shortfall is the window, as elsewhere. Building takes longer each year (drift_taipei_forecast.log: +0.18
rank correlation of the year with the days against the forecast, +0.14 to +0.21): the past runs short.

### Against the forecast, year by year

Each building's days against the model's forecast of them, leave-one-out, by the year of its first record
(trends_taipei.log): 0.77 to 0.86 times the forecast from 2001 to 2004, 0.91 to 1.00 from 2005 to 2010, 1.04 to 1.18
from 2011 to 2020, then under 1 again to 2024, when only the quick ones had finished. The model reads no year, so the slowing shows as a drift against it.

### Trials of the fit

Forward, contexts off, on the 352 buildings every arm forecast (fit_variants_taipei_*.log): as is 42% (0.63 over at
r 0.8). Ridge 40% (0.60), robust 42% (0.62), the fit on the ratio 51% (0.51). With the running steps counted (as is
39%, 0.54, on 365): recency 39% (0.52); the year as a descriptor 35% (0.51), its placebo 39% (0.55). Ridge gains two
points; the year now gains four against its placebo's none, where on the earlier build it lost: with the months
allowed no longer read, the year carries the slowing they partly held.

### The time of day

The weekday and month each step became ready, as context against a placebo run alike (tally_taipei.log, 358
buildings): the weekday ahead at none of 4 steps, its placebo at 1 (Build, 44% against 50%); the month at none, its
placebo at none. On the whole building the weekday and its placebo 44% each, against 46% with neither. Nothing shown.

### Forecasting during progress

The days still to come (unfolding_taipei_days_500_paired_bounded.log, 346 buildings, steps running counted): after
the permit 39% against the baseline's 56%, closer in 210 against 136; after the start 39% against 72%, 233 against
113; after the build 63% against 77%, 251 against 95. Leave-one-out (unfolding_others_taipei.log, 430) the model
ahead from the permit (30% against 35%, closer in 283 against 147) and after the start (29% against 41%).

### Learning curve

From N past buildings (learning_curve_taipei.log, 200 tested, leave-one-out) level with the baseline from 10 to all
5,940 (46% at 10, 31% from 30 on, the baseline 30% to 35%). Forward, steps running counted (learning_curve_taipei_forward_bounded.log, 200 tested): 34% at 10,
64% at 100, 47% at all 2,831 against the baseline's 53%.

### The past of finished buildings only

Forward (finished_only_taipei.log, 346): the model on every ended step 37%, on finished buildings only 44%, the
baseline 47%: half the model's lead is its partial records.

### The builders

The agents are the contractors, at Build alone. On this build few contractors are forecast against at Build (the
district splits their past), so the floors and allocation cannot be read: the level floor excludes 2 steps
(floors_taipei.log), the top pick did 2 of 212 jobs (allocation_taipei.log); experience admits no fewer overruns (17
placebos of 50 as high). On the earlier build, with 441 buildings forecast, the r 0.8 floor admitted 0.51 over at r 0.8
against the excluded's 0.72 (1 of 50 placebos) and experience 0.59 against 0.65 (1 of 50). A contractor's spread
persists between halves (+0.32), its level barely (+0.07; risk_model_taipei.log, 13 contractors), where before it was
the other way (level +0.40, spread +0.07, 15): too few to read. Their own spread calibrates worse than everyone's
(0.71 against 0.67 over at r 0.8, steadiest third).

### Forecasting at the start

From the root alone (at_start_taipei.log, 130 buildings): the model 61% against the baseline's 37%; with the course
known 37% against 45%. Approve permit's descriptors are the building as approved, so known in hindsight
(RATIONALE.md); with that step forecast from its past records alone, 33%, ahead of the baseline's 45%.

### Steps running long together, and early warning

The steps' log errors correlate within a building (claims_taipei.log, intraclass +0.13); totals over their r 0.8 in
0.64 against the steps' 0.48. Half the steps done, a step over its forecast is followed by an overrun 86% of the time
(64% of buildings overrun), catching 52%; clean (the steps still to come over their own r 0.8), 73% and 44%.

### Times against the Act's periods

rule-periods.txt: work started within the six months Art 54 allows in 63% of 6,651 buildings, median 138 days; 36%
later, the commonest 266 to 274 days, within the one extension of three months, which the source does not record.
Built within the months the permit allows (Art 53) in 67% of 6,636; the extension of up to a year not recorded.

### How far the buildings follow each arc

Every building holds every step, so each arc is followed by all 6,651, nothing between (arc-use.txt). In the trace
none has a target begun on an earlier day than its source (order-taipei.txt); the departures are the 111 buildings
the importer set aside with their dates out of order (RATIONALE.md), 1.6% of 6,762.
