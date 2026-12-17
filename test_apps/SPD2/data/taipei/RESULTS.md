# Taipei buildings: forecasting results

Days. Forward folds of twelve months by the permit's application, 2001 to 2019, 500 buildings tested in all, each
forecast from the records ended before its year. Five steps: Apply for permit, Approve permit, Start work, Build,
Approve occupancy. Typical error: the median of |actual - forecast| / forecast at r 0.5. Over: the share over the
forecast at r, against 1 - r. First runs 2026-12-17, on the master of 2026-12-16; outputs in prospectingclaude/.

## Whole project, against the whole-project baseline

| | Model | Baseline |
|---|---|---|
| Typical error | 38% | 42% |
| Ratio error (over and under alike) | 41% | 45% |
| Over at r 0.5 (nominal 0.50) | 0.74 | 0.79 |
| Over at r 0.8 (nominal 0.20) | 0.56 | 0.61 |
| Over at r 0.9 (nominal 0.10) | 0.43 | 0.46 |

On the 441 buildings both forecast, contexts off (descriptors.txt, baseline-bound.txt). Both run long: forward in
time the past holds the quick buildings first, the long ones still being built.

### Running steps as at least this long

Counting the steps running at each fold's start as at least as long as they had run (baseline-bound.txt): the model
35%, 0.49 over at r 0.8, the baseline 42%, 0.54; the model closer in 292 buildings against 143 (p < 0.001). Capped at
the 0.9 quantile (baseline-bound-cap.txt) 36% against 43%. On a proper score (proper-scores-both.txt): the model ahead
on the log error (0.33 against 0.37, 95% -0.075 to -0.012) and the overruns (0.49 against 0.54), level on the
pinball loss. At filing (baseline-bound-cap-filed.txt) only 2 buildings forecast by every arm: not read, to look at.

Chosen per domain (per-domain.txt; bound, calibrate, fallback, which favours the model): 31% and 0.28 over at r 0.8,
against the calibrated baseline's 33% and 0.39, level building by building (201 against 235, p 0.11).

### The steps

By step (descriptors.txt): Build 43% against its plain past's 59%, Approve permit 60% against 62%, Start work 70%
against 64%, Approve occupancy 68% against 52%. Apply for permit is timed at 0 days, its error infinite: a check,
not a result. With the numerical descriptors alone (descriptors-kinds.txt) 36% against 45%. The optional nodes
(basement, roof) change no step's forecast (node-presence.txt).

### Leave-one-out, and the past by when it was built

Each building forecast from every other (window.txt, others): 28% against the baseline's 27%, both near calibrated
(0.27, 0.25); forward 38% against 42%, the latest third worst (43%, 0.62 over). The forward shortfall is the window,
as elsewhere. Building takes longer each year (drift.txt; +0.26 rank correlation with the year, the model's forecast
too, +0.19): the past runs short.

### Against the forecast, year by year

Each building's days against the model's forecast of them, leave-one-out, by the year of its first record (trends.txt,
2026-12-17, 6,552 buildings): 0.78 to 0.87 times the forecast from 2001 to 2004, 0.94 to 0.98 from 2005 to 2010,
1.07 to 1.27 from 2011 to 2020, then under 1 again to 2024, when only the quick ones had finished; rank correlation
with the year +0.21. The model reads no year, so the slowing shows as a drift against it.

### Trials of the fit

Forward, contexts off, on the 441 buildings every arm forecast (fit-*.txt, 2026-12-17): as is 38% (0.56 over at
r 0.8). Ridge 35% (0.56), robust 37% (0.55), widened 37%, shrunk 39%, the fallback 38% (forecasting 467), the fit on
the ratio 44% (0.52). With the running steps counted (as is 35%, 0.49): recency 36% (0.48); the year as a descriptor
38% (0.54), its placebo 36% (0.51). Only ridge gains, three points; the year, though building slows, makes the
forecast worse, the years forecast lying beyond those fitted.

### The time of day

The weekday and month each step became ready, as context against a placebo run alike (tally.txt, 2026-12-17): the
weekday ahead at none of 4 steps, its placebo at 1; the month at 1, its placebo at 3. Nothing shown.

### Forecasting during progress

The days still to come (unfolding-days-paired-bounded.txt, 447 buildings, steps running counted): after the permit
33% against the baseline's 39%, closer in 287 against 150; after the start 36% against 47%; after the build 39% against
61%. Leave-one-out (unfolding-days-paired-others.txt) the model level after the permit, ahead from the start of work
(29% against 32%, closer in 308 against 185).

### Learning curve

From N past buildings (learning-curve.txt, 200 tested, leave-one-out) level with the baseline from 10 to all 5,940
(29% to 25%). Forward, steps running counted (learning-curve-bounded.txt): 48% at 10, 41% at all 2,831 against the
baseline's 49%; with every categorical descriptor (learning-curve-bounded-cap-categorical.txt) 44% against 52% at
all.

### The past of finished buildings only

Forward (finished-only.txt, 447): the model on every ended step 34%, on finished buildings only 38%, the baseline 39%:
most of the model's lead is its partial records.

### The builders

The agents are the contractors, at Build alone. Floors set at the cut (floors.txt): the level floor admits 0.56 over
at r 0.8 against the excluded's 0.71 (8 placebos of 50 as high), the r 0.8 floor 0.51 against 0.72 (1 of 50, +0.03 to
+0.36 resampling contractors), the experience floor 0.59 against 0.65 (1 of 50). Against the contractor's own
forecast the r 0.8 floor still +0.21 (1 of 50, +0.08 to +0.35), experience +0.05 (4 of 50). A contractor's level
persists between halves (+0.40), its spread barely (+0.07; risk-model.txt, 15 contractors); their own spread
calibrates worse than everyone's (0.61 against 0.52 over at r 0.8, steadiest third). Allocation from the trace
(allocation.txt): the top pick did 17 of 247 jobs, 0.99 times the others within like cases, 24 of 49 placebos as
quick: nothing shown.

### Forecasting at the start

From the root alone (at-start.txt, 174 buildings): the model 47% against the baseline's 43%; with the course known
33% against 44%. Approve permit is forecast in hindsight, its descriptors the building as approved (RATIONALE.md); no
arm yet without them.

### Steps running long together, and early warning

The steps' log errors correlate within a building (claims.txt, intraclass +0.17); totals over their r 0.8 in 0.56
against the steps' 0.43. Half the steps done, a step over its forecast is followed by an overrun 79% of the time,
catching 44% of overruns; clean (the steps still to come over their own r 0.8), 63% and 34%.

### Times against the Act's periods

rule-periods.txt: work started within the six months Art 54 allows in 63% of 6,651 buildings, median 138 days; 36%
later, the commonest 266 to 274 days, within the one extension of three months, which the source does not record.
Built within the months the permit allows (Art 53) in 67% of 6,636; the extension of up to a year not recorded.

### How far the buildings follow each arc

Every building holds every step, so each arc is followed by all 6,651, nothing between (arc-use.txt). In the trace
none has a target begun on an earlier day than its source (order-taipei.txt); the departures are the 111 buildings
the importer set aside with their dates out of order (RATIONALE.md), 1.6% of 6,762.
