# San Francisco buildings (DBI): forecasting results

Days, with the kinds of work, the purpose, the change of use and units, and the building's and lot's age and areas
read, on the 27,874 permits missing no descriptor. Forward folds of three months by the permit's filing, 2017 to 2018,
500 permits tested in all, each forecast from the records ended before its quarter. Permits run for months to years, so
within two years a quarter's past holds mostly the permits that finished quickly. Typical error: the median of
|actual - forecast| / forecast at r 0.5. Over: the share over the forecast at r, against 1 - r. Every figure is from
the runs of 2026-12-16 and 17. Outputs are in prospectingclaude/, or in data/prospectingclaude/ where one file holds
every source.

## Whole project, against the whole-project baseline

| | Model | Baseline | Model, month as context |
|---|---|---|---|
| Typical error | 88% | 99% | 86% (baseline 99%) |
| Ratio error (over and under alike) | 136% | 150% | 131% (baseline 150%) |
| Over at r 0.5 (nominal 0.50) | 0.72 | 0.76 | 0.68 (0.76) |
| Over at r 0.8 (nominal 0.20) | 0.52 | 0.57 | 0.52 (0.57) |
| Over at r 0.9 (nominal 0.10) | 0.45 | 0.50 | 0.45 (0.50) |

From evaluation-days-nocontext.json and, for the month, evaluation-days.json, on the 450 permits both forecast (the
model 478). Pinball loss 0.54 against 0.63, clear of chance (proper-scores.txt).
The month column reads each later stage's month from when it became ready, unknown at filing: hindsight, so not a gain
to count.

- The window, not the model, makes both run over (window.txt): leave-one-out the model 52% (0.19 over at r 0.8), the
  baseline 55% (0.21). Forward, the model falls from 146% (0.71) in the first third of the folds to 60% (0.39) in the
  last, as the past fills.
- The past of finished permits only (finished-only.txt, 443 permits): the model 113% against 95% from every ended
  stage, the baseline 108%. The forward lead is the running permits' records, which only the steps can use.
- A regression on the whole permit (flat-baseline.txt): 93% against the model's 91%, the model closer in 291 of 478
  but the gap within chance (-22 to +5 points).
- Descriptors (descriptors-kinds.txt, 478 permits): all 91%, numerical alone 105%, categorical alone 110%, none 123%
  (143% on all 500, descriptors-off-days.json).
- The whole-project baseline's reference class (sf-reference.txt): matched on the permit type alone 200%, on what is
  known at filing 154%, on the nodes alone 150%, on both 107%; the model 98-135% on the same permits, ahead of each.

## Steps, against the plain median of the step's past records

With the month as context (as dataset.json), 500 permits:

| Step | n | Model / plain | Over at r 0.5 / 0.8 |
|---|---|---|---|
| Review | 500 | 100% / every plain forecast at zero | 0.56 / 0.32 |
| Start work | 17 | 117% / 211% | 0.73 / 0.60 |
| Foundation | 78 | 95% / 87% | 0.70 / 0.52 |
| Frame | 181 | 72% / 83% | 0.59 / 0.36 |
| Close in | 144 | 81% / 81% | 0.56 / 0.34 |
| Final | 500 | 97% / 137% | 0.71 / 0.52 |

Once the stage is ready, the month adds little: the final inspection 97% against 98% without, framing 72% against 74%,
foundation 95% against 113%.

## Context

On the 478 permits every run forecast, typical error (over at r 0.8):

| Context | Error | Against none, 91% (0.54) |
|---|---|---|
| Month each stage became ready (sf-placebos.txt) | 88% (0.55) | a few points beyond four placebos, the month's values shuffled (91-94%) |
| Season (sf-coarse.txt) | 127% (0.60) | far worse |
| Load (sf-contexts.txt, 450 permits) | 152% (0.71) | far worse, against 88% |
| US holidays (sf-contexts.txt, 450 permits) | 90% (0.52) | nothing, against 88% |
| The applicant's permits before: first, 1 to 9, 10 or more (sf-repeat-applicant.txt) | 91% (0.54) | nothing |
| The permit's inspections failed before the stage: none, one, two or more (sf-failed-before.txt) | 91% (0.54) | nothing; mixed with everyone's records at h / (h + 20), the same (mixed-contexts.txt) |
| Last 90 days as the past (sf-recency.txt, 451 permits) | 78% (0.46) | against 90% without and 86-89% for as many past permits at random (p under 0.01 each) |

How large an effect these contexts could hide (context-planted.txt): a fifth of the stages marked at random, their days
multiplied by 1, 1.25, 1.5, 2 and 3, the mark read as a context. The whole project with it against without: 98%
against 101% at 1 (no effect), 107% against 112%, 110% against 118%, 122% against 125%, 140% against 152%; over r 0.8
moves 0.01 at most. A context with no effect gains 3 points here, and one tripling a fifth of the stages 12. The rows
above that read "nothing" rule out only large effects.

The recent past makes up in part for the stages still running: the whole past with them counted gives 68%, closer than
the 90 days in 278 permits against 173. The month at a stage, against a placebo run alike (tally.txt), is ahead at 3 of
5 stages, its placebo at none; the weekday at none, its placebo at 3.

The month and the contractor with and without the descriptors (coupled-days.txt, 478 permits): none 123%, the month
114%, the contractor 117%; the descriptors 91%, with the month 89%, with the contractor 88%. The contractor is tied to
the units, the building's area and the stories (Cramer's V 0.70, 0.55, 0.45), the month to none (0.06 at most). Within
each contractor's own permits the month explains 2.7% of foundation's log days (1.0% for shuffles) and 0.6% of
framing's, nothing at the other stages (within-agent.txt).

The ladder of gains, leave-one-out (ladder.txt, 497 permits): the whole permit 78%, its stages 68%, with the
descriptors 57%, the month 61%, the contractor 60%; 0.20-0.22 over at r 0.8. The stages (-14 to -5 points) and the
descriptors (-16 to -5) are clear of chance, the permits resampled; the month and the contractor are not. The whole
permit with the descriptors is 61%.

Each group of descriptors added in turn, leave-one-out on 500 permits (new-descriptors.txt, "described"): 64% without,
the kinds of work 57%, the purpose 63%, the change of use and units 64%, the building's age and areas 65%, all 57%.
Nearly all the gain is the kinds of work. Of what else the permit states at filing (same file), the use 59%, occupancy
61%, structural notification 62%, construction type 63%, ADU 64%, all five 57%; forward, on 484 permits, 104% without,
98% with the use and 103% with all five.

## Executors

A stage one contractor did alone (executors-weighted.txt): pooled, the contractor's own, and the two mixed with own's
share h / (h + k), best k shown; each arm on the same cases.

| Step | Contractor's past records | Pooled | Own | Mixed | n |
|---|---|---|---|---|---|
| Foundation | 0-5 | 42% | 72% | 44% (k 50) | 45 |
| Foundation | 5-20 | 57% | 50% | 44% (k 5) | 12 |
| Frame | 0-5 | 80% | 89% | 77% (k 50) | 176 |
| Frame | 5-20 | 66% | 70% | 62% (k 20) | 70 |
| Frame | 20-100 | 38% | 34% | 29% (k 20) | 33 |
| Close in | 0-5 | 81% | 81% | 76% (k 5) | 121 |
| Close in | 5-20 | 68% | 82% | 66% (k 50) | 41 |
| Final | 0-5 | 91% | 109% | 89% (k 20) | 390 |
| Final | 5-20 | 69% | 72% | 67% (k 50) | 245 |
| Final | 20-100 | 59% | 56% | 54% (k 5) | 141 |
| Final | 100+ | 90% | 41% | 41% (k 5) | 30 |

Development and stability (executor-trends.txt, each month adjusted, against the model's forecast):

| Step | Contractors | Per doubling of own experience (95% interval) | Getting quicker | Rank correlation, halves |
|---|---|---|---|---|
| Foundation | 46 | +10.6% (+1.4% to +21.6%) | 41% | 0.49 |
| Frame | 152 | -1.3% (-5.1% to +2.3%) | 49% | 0.65 |
| Close in | 80 | -0.1% (-7.1% to +6.7%) | 45% | 0.78 |
| Final | 564 | -1.7% (-3.8% to +0.3%) | 50% | 0.58 |

The first 10 stages against the next 10 (newcomers.txt, 7 contractors): 1.05 times, no learning shown.

## Transfer

A permit type forecast from the other types' permits, against its own (transfer.txt, transfer-otc.txt, and
transfer-half.txt with half of a small type tested, the rest kept to train on). Typical error at k 400 of its own (all
17 to 19 kept for the new construction types).

| Permit type | Permits | Steps: other types | Steps: its own | Whole: other types | Whole: its own |
|---|---|---|---|---|---|
| Additions, alterations or repairs | 2,118 | 109% | 42% | 82% | 51% |
| Over-the-counter alterations | 25,684 | 76% | 69% | 74% | 85% |
| New construction, wood frame (15 scored) | 38 | 273% | 83% | 149% | 30% |
| New construction (9 scored) | 34 | 30% | 34% | 52% | 35% |

The other types are mostly over-the-counter alterations, so a type of larger work is forecast too short from them
(additions 0.64 over at r 0.8, wood frame 0.93). The two mixed at each step, the type's own share h / (h + 20)
(transfer-half-mix.txt): wood frame 77% (0.53 over), new construction 23%. Mixing keeps a new type from the others'
worst.

## Further tests

### Running steps as at least this long

Each stage running at a fold's start entered the model's past at least as long as it had run, its value drawn from the
stage's ended values that long or longer, and each running permit the baseline's alike; capped, only while it has run
no longer than its 90th percentile; or filled by Kaplan-Meier. On the 450 permits every arm forecast, typical error
(over at r 0.8):

| | Model | Baseline | Closer: model / baseline |
|---|---|---|---|
| As is | 88% (0.52) | 99% (0.57) | |
| Bounded (baseline-bound.txt) | 68% (0.41) | 80% (0.45) | 255 / 192 (p 0.003) |
| Capped, the one rule (baseline-bound-cap.txt) | 79% (0.48) | 86% (0.52) | 235 / 212 (p 0.30) |
| Kaplan-Meier (baseline-bound-km.txt) | 64% (0.35) | 75% (0.43) | 243 / 205 (p 0.08) |
| The past settled (settled.txt) | 76% (0.48) | 86% (0.53) | 252 / 196 (p 0.009) |
| Bounded and calibrated on earlier folds (forward-combined.txt) | 72% (0.42) | 82% (0.47) | 254 / 195 (p 0.006) |

The model is ahead on the pinball loss each way, the interval clear of zero (0.40 against 0.53 bounded, 0.48 against
0.55 capped; proper-scores-both.txt). Every bound brings both closer than as is. The cap costs the permits because a
permit's long stages are its real length, not a backlog.

Weighting recent permits more, with the running stages counted (fit-recency-bounded.txt): 68% either way. The filing
year as a numerical input to each stage's fit (fit-year-bounded.txt): 108%, against 67% for the years shuffled.

### The selection as known

With the selection as it stood at filing (baseline-bound-cap-filed.txt, 10,614 of 27,874 permits grew after it), both
arms capped: the model 99% against the baseline's 93%, behind permit by permit (185 against 291). The lead at the start
rests on the stages known only once they began.

Re-forecast as the selection grows (as-known-days-cap.txt): the baseline ahead at filing (275 against 210), the model
from the first stage on (331 against 150, 166 against 84, 67 against 17).

Forecast from the root alone, before the course of work is known (at-start.txt, 178 permits): 127% against the
baseline's 139%; with the course known 109% against 115%.

What is selected next (next-nodes.txt): Brier skill +0.04 given the descriptors, as so many rarely match (1,002 of
13,937 permits).

### The spread around the forecast

The days' log errors leave-one-out on up to 400 permits a step, tested for a second mode holding 5% or more of the
records (modality.txt): with the descriptors every stage has one mode. Without them review has two (26% of permits, 301
days against 12), which the descriptors remove.

### A job's steps added up

A job's stages added up as unrelated, over the forecast at r 0.5 / 0.8 / 0.9 and typical error (1,000 permits):

| | Jobs | Unrelated | As if running long together |
|---|---|---|---|
| Forward (jobs-days.txt) | 520 | 0.77 / 0.59 / 0.50, 84% | 0.81 / 0.56 / 0.43, 110% |
| Forward, running stages counted (jobs-days-bounded.txt) | 526 | 0.65 / 0.45 / 0.38, 60% | 0.70 / 0.42 / 0.30, 70% |
| Leave-one-out (jobs-days-others.txt) | 497 | 0.42 / 0.16 / 0.11, 47% | 0.54 / 0.18 / 0.07, 48% |

Leave-one-out is calibrated at every number of stages, so the forward overrun is the window, not the stages running
long together.

### Steps running long together

The shared factor fitted on the permits finished before each began (correlated.txt, 478 permits at the start) is 0.05,
the sum then the independent one's (113%, 0.58 over at r 0.8 against 0.59); summed as if every stage ran at the same
quantile the error grows (148%). The stages share little.

### Forecasting during progress

The days still to come after k stages done, the model against the whole permit given the days spent, on the permits
every arm forecast; typical error (over at r 0.8).

| Stages done | Forward: model / baseline | Closer | Leave-one-out: model / baseline | Closer |
|---|---|---|---|---|
| 1 (review) | 100% (0.40) / 100% (0.46) | 289 / 153 (p < 0.001) | 94% (0.18) / 82% (0.12) | 329 / 168 (p < 0.001) |
| 2 | 82% (0.50) / 139% (0.61) | 140 / 84 (p < 0.001) | 58% (0.19) / 60% (0.10) | 157 / 94 (p < 0.001) |
| 3 | 89% (0.52) / 285% (0.67) | 45 / 19 (p 0.002) | 54% (0.17) / 55% (0.02) | 61 / 40 (p 0.05) |

Forward in unfolding-days-paired.txt, leave-one-out in unfolding-days-paired-others.txt. With the running stages
counted (unfolding-days-paired-bounded.txt), the forward model 100% (0.30), 64% (0.33) and 61% (0.38). Each stage still
to do made to depend on the days before it (unfolding-days-dependent-paired.txt): worse after each, 111%, 111%, 133%.

### The project's own record

The permit's own record so far (own-record.txt, 500 permits): how far its done stages ran over their forecasts
carried into the rest by a share fitted on up to 100 permits finished before its quarter began. After review a share
of 0.08 gains a little: closer than the model in 176 permits against 115 (p < 0.001) and than a placebo, another
permit's record, in 169 against 124 (p 0.01), though the typical error stays 100%. After two stages 0.15, 81% against
88% but level permit by permit (108 against 106); after three none is fitted. With the running stages counted
(own-record-bounded.txt) the gain after review is beyond the placebo (269 against 218, p 0.02) but not the model (259
against 226, p 0.15). At a time into the permit (sf-buildings-time) no gain at any point.

As a context the model matches on instead (own-record-context.txt): how the stages ended before ran against their usual
days, banded under, on or over, with the fallback below 20 past permits. 104% against 101% without, the bands shuffled
97-103%: no gain.

### Criteria on performance, newcomers set aside and placebos

Floors set at the cut, everything read through the model (floors.txt; days, 5 steps, 4,000 second-half stages done by
one contractor, against the model's forecast, which already reads the kind of permit, so floors-like.txt is the same).
Over at r 0.8, admitted against excluded:

| Floor | Admitted / excluded | Gap, contractors resampled | Placebos as large, of 50 | Gap against the contractor's own forecast |
|---|---|---|---|---|
| Level | 0.29 / 0.42 | +0.02 to +0.26 | 3 | +0.02 (21) |
| r 0.8 | 0.32 / 0.40 | -0.03 to +0.19 | 4 | -0.04 (39) |
| Experience | 0.45 / 0.49 | +0.01 to +0.08 | 0 | +0.05 (0; +0.01 to +0.08) |

Only the experience floor holds once the forecast knows the contractor. With the running stages counted
(floors-bounded.txt) it is +0.06 and +0.05, none as high, and the performance floors are within chance.

### Deviations

With half a permit's steps done (claims.txt; 478 permits, 54% overrunning): the summed flag followed by an overrun 76%
of the time, a single step's 73%; leaving out the 113 already past the whole's r 0.8 (40% overrunning), 54% and 51%.
With the outcome the steps still to come over their own r 0.8, the flag follows the base (42% against 40%; at a third
of the steps, 54% against 53%): no warning ahead of time shown.

### Allocation from the trace, read back

The top pick by the model's forecast in each eligible contractor's context did 4 of 393 jobs scored (allocation.txt):
1.18 times the forecast and 0.25 over its r 0.8, against the others' 1.45 and 0.39; within the one like-case group 0.81
times, 21 of 50 placebo picks as quick, the interval resampling 121 contractors 0.50 to 1.04. Nothing shown.

### Contracts

Each contractor's contract from everyone's first-half records against what its holder did (contracts.txt, 243 jobs): 94%
typical error, 0.52 over at r 0.8; with running stages counted 72% and 0.39 (contracts-bounded.txt). From the eligible
contractors' records the same (contracts-eligible.txt); with a floor of five, 108%, closer on 104 and further on 122
(contracts-eligible-floor5.txt): the floor does not help.

### Attribution within the week and like permits

Each permit step's days against the model's forecast, then against its cell's median, the same ISO week and kind of
permit (within-week.txt; 40,234 steps, 3,682 contractors): 20.1% of the variation between contractors, beyond every
shuffle, their order holding across the halves (+0.64 on 106, no shuffle of 200 as high); their medians 0.80-1.31 times
their cells'. Plan review has no usable cells.

### Working time against elapsed time

Each stage's days read as working days, weekends out (working-time.txt; 1,000 stages with one record, none starting at
a weekend, working time a median 0.71 of elapsed): level, 71% either way.

### Drift and the year

Each permit stage against the model's forecast of it, by the year it began (drift.txt): rank correlation -0.01 (-0.04
to +0.03) on 3,717 stages, and -0.01 (-0.05 to +0.03) sampled evenly across the years to 2025, the years 0.90 to 1.16
times the forecast with no rise. Against the stage's median it is +0.08: later permits are of kinds that take longer,
which the descriptors read.

### Less history needed

The learning curve forward, 200 permits, two draws at each size, typical error (over at r 0.8), the model against the
reference class on the permits both forecast.

| Past permits | As read (learning-curve.txt) | Every categorical descriptor, with the fallback, capped |
|---|---|---|
| 10 | 84% (0.46) / 96% (0.51), 210 of 400 both | 92% (0.56) / 98% (0.57), 306 of 400 |
| 30 | 98% (0.52) / 133% (0.50) | 145% (0.56) / 149% (0.62) |
| 100 | 73% (0.37) / 81% (0.44) | 85% (0.52) / 83% (0.48) |
| 300 | 78% (0.46) / 83% (0.49) | 81% (0.49) / 94% (0.53) |
| 1,000 | 80% (0.47) / 85% (0.50) | 90% (0.53) / 89% (0.51) |
| 3,000 | 80% (0.48) / 87% (0.51) | 81% (0.55) / 82% (0.51) |
| All 9,286 | 81% (0.51) / 85% (0.50) | 75% (0.43) / 82% (0.48) |

From 10 the model forecasts 270 of 400 and the reference class 210. The second column adds ADU, construction type,
occupancy, structural notification and use, each dropped where its value has no past and the reference class's where
fewer than 20 match (learning-curve-bounded-cap-categorical-fallback.txt); without the fallback only 133 of 400 are
forecast from 10 and 164 of 200 from all (62% against 71% on the 156 both forecast).

From all, with the running stages counted and no cap, the model is 63% (0.29) against 85% (learning-curve-bounded.txt).
Every cap costs, the loss shrinking with it: at the 0.9 quantile 72% (0.42), 0.95 73% (0.41;
learning-curve-bounded-cap0.95.txt), 0.99 71% (0.35; learning-curve-bounded-cap0.99.txt). A fifth
of the running stages have run longer than 99 in 100 ended ones, and they count.

### The arcs

Some arcs are reasoned. With some dropped (master-sensitivity.txt), the error is 88-90% against 83% as built.

Of the permits holding an arc's source stage, the share holding its target too, with no stage between (arc-use.txt, all
27,874): review to the start of work 4% (991), the start to the foundation 24%, the foundation to the frame 56%, the
frame to closing in 39%, closing to the final inspection every one. Most permits skip the stages between, their product
passing on (review's past the start in 26,883): the permit records the inspections it needed, not every stage. No arc
cites a rule, so none is tested against the order a rule sets (order-sf-buildings.txt).

### Samples below zero

Of the samples drawn, 14.8% fall below zero (negative-samples.txt), most at the start of work (34%) and review (31%);
no permit's total does.

### The specification changed

Permits whose revised cost is more than 10% off the estimate run against their forecast as the rest do, at every stage
(revised-longer.txt; review 1.16 times revised up against 1.13 not revised, final 1.03 against 0.94).
Re-issued at the revised cost, 500 revised permits (revised-reissued.txt, every other permit's records): typical error
71% as filed against 70%, over r 0.8 0.26 both; the re-issued forecast closer on 799 steps, further on 646 (p below
0.001), at review 207 against 164 (p 0.03), at frame 140 against 106 (p 0.04). Consistently a little closer, by little.

### The failed inspection as quality

The failed inspections before a stage passed, forecast with the stage's first inspector as a context (sf-inspector.txt,
the run without made alongside): over r 0.8 0.31 against 0.23 without. The inspector widens the miss. Typical error
cannot be read, most stages failing none. In points instead (paired-points-evaluation-failed-inspector.txt, 478
cases): the absolute error at the median 0.376 with the inspector against 0.316 without, the pinball loss 0.177
against 0.151 (+0.026, +0.006 to +0.050), over r 0.8 0.22 both; closer on 187, further on 212 (p 0.23). The inspector
makes the forecast worse. As one number instead, the inspector's fail rate on their inspections before the stage in
four bands (sf-inspector-rate.txt): over r 0.8 0.27 against 0.23 without. Worse too, if less so than the name.

Failures against the permit's overrun of its forecast total (sf-trace-overrun.txt, 1,234 permits with every stage):
with failures at frame, close or final the permit runs 1.08 to 1.14 times its forecast against 1.01 to 1.03 without;
at foundation 1.03 both. Taken together, each failure adds 1.06 times at frame and 1.03 at close and final, none at
review or foundation. A failure late in the work marks a modest overrun.

Forecast again at the stage's first failure (reforecast.txt, 595 stages): typical error 70% at the start, 42% knowing
only the time elapsed, 32% knowing the failure too (closer on 413, further on 182, p 1e-21); over r 0.8 0.29, 0.09 and
0.18. Every stage gains: final 66% to 30%, frame 69% to 31%, close 95% to 34%. A failure known when it happens
re-issues the stage's contract well, where known before the stage it told nothing.

### Hand-offs

Of 27,874 permits, 1,068 name two or more contractors, 852 with the first ending before the final passed (handoffs.txt).
Stages begun after the hand-off run 0.97 times their forecast, 0.21 over r 0.8, against 0.93 and 0.19.

### COVID and portfolio risk

Stages open in 2020 from 15 March ran 3.20 times their forecast, 0.66 over r 0.8 (298), against 0.95 and 0.21 for
those ended before and 0.85 and 0.22 for those begun after (calendar-covid.txt); final inspection 3.95 times (181),
review 3.45 (33). The same window in years without COVID: 1.06 in 2017, 1.31 in 2018, 2.45 in 2019 (0.57 over). A
stage open in a window is likelier a long one, the more so the nearer the records' end, so most of 2020's 3.20 is that
selection; 2020 runs 1.3 times 2019's window.

19,597 stages by one contractor, 2,304 contractors with two or more (portfolio.txt). Log ratios less the contractor's
own mean: stages under way at the same time correlate −0.10, those not −0.06, the overlapping no higher than in 200
worlds dealt within contractors. A contractor's month of starts runs 1.03 times as wide as its stages taken alone,
none of 200 dealt as high: a little shared, at most; 1.04 with each stage less the month's mean over other
contractors, so the little there is the contractor's own, not the month's. Limits at r 0.8 on the book's sum (3,006
books): with its steps' spreads added as independent, 19% of books run over, as do 19% of steps over their own; the
other half's factor (0.89 and 0.91) leaves it at 20%. Read job by job, a contractor's book is right.

## Reading

- With each quarter's past only the records ended before it, both forecasts fall far short: two years of permits that
  run for years leave a past of the quick ones. Leave-one-out both are calibrated and near level. Counting the stages
  still running takes back much of the shortfall.
- What the permit says of the work, above all the kinds of work, sharpens the forecast, and takes up what looked like
  the contractor's gain, the years' drift and most of the arcs' weight.
- The stages beat the plain median at framing and the final inspection; review's time is the city's queue, not the
  permit's.
- A contractor's own permits help once it has about 20 at the stage, and hurt a little with under five. Contractors keep
  their places and are not shown to gain with experience.
- Larger work does not transfer from over-the-counter alterations: it is different work.
- During progress the model is closer permit by permit after each of the first three stages; both run long.
