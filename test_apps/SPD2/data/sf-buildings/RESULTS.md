# San Francisco buildings (DBI): forecasting results

Days. Forward folds of three months by the permit's filing, 2017 to 2018, 500 permits tested in all, each forecast
from the records ended before its quarter. Permits run for months to years, so within two years a quarter's past
holds mostly the permits that finished quickly. Typical error: the median of |actual - forecast| /
forecast at r 0.5. Over: the share over the forecast at r, against 1 - r. Full output in evaluation-days-nocontext.json (no
context), evaluation-days.json (the month), executors-weighted.txt, executor-trends.txt and transfer.txt in prospectingclaude/.

## Whole project, against the whole-project baseline

| | Model | Baseline | Model, month as context |
|---|---|---|---|
| Typical error | 98% | 107% | 74% (baseline 80%) |
| Ratio error (over and under alike) | 164% | 171% | 111% (baseline 116%) |
| Over at r 0.5 (nominal 0.50) | 0.75 | 0.77 | 0.63 (0.70) |
| Over at r 0.8 (nominal 0.20) | 0.53 | 0.58 | 0.39 (0.47) |
| Over at r 0.9 (nominal 0.10) | 0.47 | 0.49 | 0.33 (0.36) |

Without context on the 461 permits both forecast (the model 485; evaluation-days-nocontext.json, rerun 2026-11-29 on
the current build); with the month, on the 244 both forecast (the model only 246 of 500, a stage whose month has no
past records getting none), 84 permits
a fold, the 500 spaced evenly through those eligible. The month column is the whole permit, which reads each later stage's month
from when it became ready, unknown at filing: hindsight, so not a gain to count. At the stage, forecast once ready,
on the reimport: the final inspection 81% with the month against 107% without (three placebos, on the sample before
the reimport, 97-100%), framing 70% against 79%, review 159% against 186% (placebos 100-201%, too spread to judge),
foundation worse (93% against 77%). Baseline forecast, each step from its own past
records alone (no descriptors or context), accumulated along the process (descriptors-off-days.json, 500 permits):
144%, over at r 0.8 0.59.

## Steps, against the plain median of the step's past records

With the month as context (as dataset.json), 500 permits:

| Step | n | Model / plain | Over at r 0.5 / 0.8 |
|---|---|---|---|
| Review | 500 | 210% / every plain forecast at zero | 0.57 / 0.30 |
| Start work | 17 | 86% / 89% | 0.50 / 0.25 |
| Foundation | 78 | 74% / 68% | 0.55 / 0.39 |
| Frame | 181 | 76% / 84% | 0.72 / 0.35 |
| Close in | 144 | 75% / 75% | 0.46 / 0.26 |
| Final | 500 | 78% / 87% | 0.66 / 0.39 |

## Context

Before the rerun, the month each stage became ready, read from the record's time: the whole permit 65% to 61% as
scored (see below), calibration held; frame 70% to 65%, start 94% to 84%; foundation and close slightly worse.
Construction has seasons; kept in dataset.json. Rerun with the fallback, on the 485 permits every run forecast
(coupled-days.txt): none 102%, the month 98%.

With the placebo fixed and four placebos rerun (sf-placebos.txt, the month's values shuffled across the records'
times, four draws), on the 245 permits every run forecast: none 78%, the month 74%, the placebos 73%, 73%, 76% and
78% (0.40-0.43 over at r 0.8). The month's gain is within what a meaningless split gives. The figures below are from
before the rerun.

Placebo (evaluation-days-placebo.json): a fake month, twelve values assigned at random, thinning the records as the
real month does. The whole permit 95% (none 94%): a split that means nothing adds nothing. At the stage, the final
inspection 111% (without the month 107%, with it 81%) and framing 83% (79%, 70%): where the real month helps, the
placebo does not, so its gain there is information, not the thinning.

The whole permit's gain is partly in which permits are scored (sf-context.txt): with the real month only 246 of the
500 get a whole-permit forecast (a stage whose month has no past records gets none), against 485 without. On the
246 every run forecast: none 79%, the real month 74%, the placebo 79% (0.40-0.43 over at r 0.8), the month's five
points within the four placebos' spread (sf-placebos.txt). Step by step, before the rerun, on the permits every run forecast there (sf-steps.txt): the final inspection 71% to
69% (placebo 72%), foundation worse (63% to 72%, placebo 76%, 121 permits), the rest level within a point; the
whole permit's gain is the final inspection's.

Seasons, or the month with the fallback to no context where fewer than 20 past permits share it (sf-coarse.txt), on
the 246 permits every run forecast: 74% each, as the month alone, against 79% without. Further contexts with the fallback, rerun
(sf-contexts.txt), on the 482 permits every run forecast: US holidays 100% against 101%; load far worse, 183% (0.73
over at r 0.8); the last 90 days only 85% (0.48), against 101% (0.55): a recent past sharpens a forecast whose full
past is the quick permits; time elapsed 94%, which reads later stages' timing at the start, a look-ahead, not counted.

## Executors

A stage one contractor did alone (executors-weighted.txt): pooled, the contractor's own, and the two mixed with own's
share h / (h + k), best k shown; each arm on the same cases.

| Step | Contractor's past records | Pooled | Own | Mixed | n |
|---|---|---|---|---|---|
| Foundation | 0-5 | 80% | 84% | 80% | 33 |
| Foundation | 5-20 | 69% | 49% | 48% (k 50) | 8 |
| Frame | 0-5 | 87% | 112% | 86% (k 20) | 83 |
| Frame | 5-20 | 74% | 71% | 65% (k 20) | 39 |
| Frame | 20-100 | 51% | 38% | 40% (k 5) | 20 |
| Close in | 0-5 | 73% | 86% | 73% (k 50) | 75 |
| Close in | 5-20 | 43% | 39% | 39% (k 20) | 16 |
| Final | 0-5 | 133% | 194% | 121% (k 5) | 231 |
| Final | 5-20 | 85% | 77% | 72% (k 5) | 158 |
| Final | 20-100 | 69% | 58% | 59% (k 5) | 86 |
| Final | 100+ | 67% | 49% | 49% | 15 |

Development and stability (executor-trends.txt, each month adjusted):

| Step | Contractors | Per doubling of own experience (95% interval) | Getting quicker | Rank correlation, halves |
|---|---|---|---|---|
| Foundation | 46 | +2.7% (-4.7% to +11.3%) | 41% | 0.50 |
| Frame | 159 | -2.1% (-5.3% to +1.8%) | 50% | 0.51 |
| Close in | 82 | -1.4% (-7.4% to +4.9%) | 55% | 0.56 |
| Final | 570 | -5.0% (-7.4% to -2.8%) | 55% | 0.68 |

## Transfer

A permit type forecast from the other types' permits, against its own (rerun 2026-11-27 on the types since the
reimport; transfer.txt, transfer-otc.txt, and transfer-half.txt with half of a small type tested, the rest kept to
train on). Typical error at k 400 of its own (k 10 to 19 for the new construction types).

| Permit type | Permits | Steps: other types | Steps: its own | Whole: other types | Whole: its own |
|---|---|---|---|---|---|
| Additions, alterations or repairs | 2,118 | 258% | 43% | 188% | 46% |
| Over-the-counter alterations | 25,684 | 78% | 72% | 76% | 74% |
| New construction, wood frame (19 tested) | 38 | 253% | 24% | 139% | 30% |
| New construction (17 tested) | 34 | 48% | 23% | 49% | 40% |

Sign erection and demolitions are no longer types in the reimported permits. The other types are mostly
over-the-counter alterations, so a type of larger work is forecast far too short from them (additions 0.75 over at r
0.8, wood frame 0.94).

The two mixed at each step, the type's own share h / (h + 20) (transfer-half-mix.txt): wood frame 57-71% (0.41 over
at r 0.8), new construction 31-36%. Mixing keeps a new type from the others' worst (253%), but stays behind its own
where the others' work differs this much.

## Further tests

### The model on the same records as the baseline

The model on the same records as the baseline (finished-only.txt, 2026-11-28): forward, the model learns from every
stage that had ended, those of permits still running included, the baseline only from permits finished. Cut to the
finished permits' records, on the 455 every arm forecast, the model 135% (0.59 over at r 0.8) against 104% (0.55)
with every ended stage; the baseline 144% (0.60). Most of the model's forward lead over the baseline is the running
permits' records, which only the steps can use.

### Running steps as at least this long

Each stage running at a fold's start entered its past at least as long as it had run, its value drawn from the
stage's ended values that long or longer (simulation/running_bound.py; forward-combined.txt, arms declared in
advance), on the 461 permits every arm forecast: the model 98% to 75% (ratio error 164% to 113%, 0.53 to 0.40 over
at r 0.8) against the baseline's 107%. Calibrated on earlier folds as well, no further gain (78%); the baseline
calibrated alike 82% (ratio error 145% against the model's 117%), the model closer on 261 permits against 199 (p
0.004). Given running permits as a lower bound too (simulation/baseline_bound.py, baseline-bound.txt), the baseline
reaches 81% (ratio error 131%, 0.47 over at r 0.8) against the bounded model's 75% (113%, 0.40), the model closer in
268 permits against 192 (p < 0.001): the lead holds on equal terms, the steps' own.

### The whole-project baseline's reference class

The whole-project baseline's reference class (sf-reference.txt, rerun, 500 permits): matched on the permit type alone
200%; on what is known at filing (type, owner-builder, estimated cost, stories, units) 154%; on the nodes alone, the
stages read back from the inspections, 150%; on both 107%. What is known at filing is worth 46 points over the type,
the stages a further 47, known only as the permit unfolds. The model 98-135% against them, ahead of each. (Before the
rerun: 90%, 84%, 88%, 74%, the model 62-70%.)

### The ladder of gains

The ladder of gains, leave-one-out (ladder.txt, 500 permits): the whole permit 78%, its stages 68%, with the
descriptors 64%, the month 62%, the contractor mixed in 60%, and only where they have five or more records at the
stage 60%; the whole permit with the descriptors 58%; 0.20-0.23 over at r 0.8.

### The rest of what the permit states at filing

The rest of what the permit states at filing, added to the specification 2026-11-27 (new-descriptors.txt;
leave-one-out on 500 permits, dataset.json's uses pinned to the five read before): against 64% (0.22 over at r 0.8),
the proposed construction type 63%, occupancy 61%, use 59%, structural notification 62%, ADU 64%, all five 57%
(0.22); the baseline given the same 58-62%. Use and all five together sharpen the model by 5 and 7 points, calibration
held. The baseline's reference classes fell back only where no permit matched, so with five more categories some held
two or three permits; rerunning with the same minimum of 20 as contexts before comparing the two. Forward in time
(new-descriptors.txt, sf-buildings forward; each quarter learning only from what ended before it, the minimum of 20
for the baseline), on the 484 every variant forecast: now 104% (0.55 over at r 0.8), with the use 98% (0.56), with
all five 103% (0.59); the baseline 144%, 135%, 140%. The use holds a gain of 6 points forward, both forecasts alike;
all five together do not.

### Each context with and without the descriptors

Each context with and without the descriptors (coupled-days.txt, 485 permits): none 123%, the month 115%, the
contractor 118%; the descriptors 102%, with the month 98%, with the contractor 101% (0.54-0.57 over at r 0.8). The
contractor is tied to the units and stories (Cramer's V 0.70, 0.45) and adds a point within them; the month, untied
(0.03-0.04), adds four.

### The spread around the forecast

The spread around the forecast (simulation/modality.py, modality.txt; days, log errors leave-one-out on 400 permits a
step, tested for a second mode holding 5% or more of the records): all six stages unimodal in every setting.

### A job's steps added up

A job's stages added up as unrelated (jobs-days.txt, rerun 2026-11-27, every permit, forward): 12,371 jobs of two or
more stages; over the forecast at r 0.5 / 0.8 / 0.9 0.79 / 0.60 / 0.51, typical error 102%; added as if they ran long
together 0.84 / 0.57 / 0.44, 134%. Worse the more stages (over at r 0.8: two 0.57, three 0.62, four 0.77, five 0.88).
Leave-one-out on
1,000 permits (jobs-days-others.txt, 498 jobs), so the test window does not enter: calibrated, 0.45 / 0.17 / 0.09
over, 49% typical error, at every number of stages (four 0.20 at r 0.8); together 0.59 / 0.17 / 0.07, 51%. The
forward overrun is the window, not the stages running long together.

### Steps running long together

Steps running long together (correlated.txt, 484 permits at the start): the shared factor fitted on earlier permits
is 0.99, every stage running long together forward, the window's shortfall (above) shared by all of them, not a
factor of a permit's own; summed together the error grows (166-172% against 129%).

### Forecasting during progress, leave-one-out

Forecasting during progress leave-one-out (unfolding-days-paired-others.txt; each permit forecast from every other,
so the long permits are in the past): after review the model 95% against 88% but closer in 338 of 498 (p < 0.001),
calibrated (0.16 against 0.11 over at r 0.8); after two stages 58% against 59%, closer in 152 of 252 (p 0.001); after
three level (53% against 51%). The forward runs' shortfall (both 0.4-0.5 over at r 0.8) is the test window.

### Forecasting during progress, forward in time

Forecasting during progress: the days still to come after k stages done, 500 permits (unfolding-days-paired.txt),
each checkpoint on the permits every arm forecast. Each cell: typical error (over at r 0.8).

| Stages done | n | Model | Adjusted by the permit's own record | Baseline | Closer: model / baseline |
|---|---|---|---|---|---|
| 1 (review) | 387 | 100% (0.41) | 99% (0.20) | 100% (0.41) | 281 / 106 (p < 0.001) |
| 2 | 185 | 95% (0.49) | 96% (0.40) | 84% (0.46) | 94 / 91 (p 0.88) |
| 3 | 46 | 97% (0.50) | 86% (0.46) | 95% (0.50) | 27 / 19 (p 0.30) |

The model is closer permit by permit after review, level on typical error, and both run long, the past holding the
permits that finished quickly.

### Time elapsed in forecasting during progress

On 1,500 permits, with each stage still to do depending on the days spent before it
(unfolding-days-dependent-paired.txt): after review 100% each, after two stages 90% against the model's 96%, after
three 118% against 133%. The model closer than the baseline after review (872 against 312, p < 0.001) and after two
stages (313 against 239, p 0.002), level after three.

### The project's own record

The permit's own record so far (own-record.txt, 500 permits on the reimport, where the model gives 100%, 117% and
171% after one, two and three stages, 0.43-0.64 over at r 0.8): how far its done stages ran over their forecasts
carried into the rest by a share fitted on the permits begun before it, 20 or more (0.33 after review, 0.47 after
two, 0.61 after three). After review level on typical error (100% each) but closer than a placebo (another permit's
record) in 267 permits against 197 (p 0.001). After two stages 79% against the model's 117%, closer in 141 against
103 (p 0.02), but the placebo 82% and as often closer (124 against 120): the gain corrects the forecasts' general
shortfall, not this permit's. After three 82% against the placebo's 110% and the model's 171%, on 99 permits, but
not beyond chance permit by permit (42 against 37). Fitted on every other permit, later ones included (the run
before), after three read 67% against 91%. At a time into the permit, every permit (own-record.txt,
sf-buildings-time): at the median span 301% against the model's 470%, the placebo 309%. So the permit's own record
shows only after review, and the larger gains later are the shortfall corrected.

### The project's own record as a context

The permit's own record as a context the model matches on (simulation/own_record_context.py, own-record-context.txt;
added 2026-11-28): at each stage, how the stages ended before it ran against each stage's usual days, banded under,
on or over (or "start"), with the fallback below 20 past permits, against the bands shuffled among each stage's
permits. At the stage, forecast once ready: the final inspection 123% against 138% without and 141% for the
placebo; foundation 83% against 90% (the placebo 85%); framing worse (80% against 75%, the placebo 81%); the rest
level. The whole permit (123% against 132%, the placebo 138%) reads later stages' bands at the start, from how the
earlier stages actually ran, a look-ahead, so not counted. As context, the permit's own record sharpens its final
inspection beyond the placebo.

## Reading

- With each quarter's past only the records ended before it, both forecasts fall far short (0.53-0.58 over at r 0.8)
  and the whole permit's error rises by half (the model 98% against the baseline's 107%): two years of permits that
  run for years leave a past of the quick ones. Leave-one-out both are calibrated and level (60% each, window.txt);
  the shortfall is the window.
- The construction stages beat the plain median at framing and the final inspection; review does not: its time is
  the city's queue, not the permit.
- A contractor's own permits help once it has five or more at the stage, most when mixed with everyone's; with fewer
  they hurt (final inspection 194% own against 133% pooled).
- Contractors keep their places (0.50-0.68) and get a little quicker at the final stage (-5% per doubling).
- Permit types do not transfer: each is different work.
- During progress the model is closer permit by permit after review (281 of 387), level after; both run long.
- Against four placebos the month's gain is within chance (74% against 73-78%).
- Tested on the cut after permits missing a descriptor were dropped (27,874 kept).
