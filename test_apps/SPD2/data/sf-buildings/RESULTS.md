# San Francisco buildings (DBI): forecasting results

Days. Forward folds of three months by the permit's filing, 2017 to 2018, 500 permits tested in all, each forecast
from the records ended before its quarter. Permits run for months to years, so within two years a quarter's past
holds mostly the permits that finished quickly; before the rerun a quarter of the records each fold learnt from had
not ended by then. Typical error: the median of |actual - forecast| /
forecast at r 0.5. Over: the share over the forecast at r, against 1 - r. Full output in evaluation-days.txt (no
context), evaluation-days-month.txt, executors-weighted.txt, executor-trends.txt and transfer.txt in prospectingclaude/.

## Whole project, against the whole-project baseline

| | Model | Baseline | Model, month as context |
|---|---|---|---|
| Typical error | 98% | 107% | 74% (baseline 80%) |
| Over at r 0.5 (nominal 0.50) | | | 0.63 (0.70) |
| Over at r 0.8 (nominal 0.20) | 0.53 | 0.58 | 0.39 (0.47) |
| Over at r 0.9 (nominal 0.10) | | | 0.33 (0.36) |

Without context on the 461 permits both forecast (the model 485); with the month, on the 244 both forecast (the model
only 246 of 500, a stage whose month has no past records getting none). Baseline forecast, each step from its own past
records alone (no descriptors or context), accumulated along the process (descriptors-off-days.json, 500 permits):
144%, over at r 0.8 0.59. Before the rerun: model 65%, baseline 75%, calibrated (0.23 against 0.34 over at r 0.8).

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

The placebo's rerun forecast no permit at all (a fault in simulation.placebo for this dataset, to fix), so the
placebo, the coarse cuts and sf-context below are from before the rerun.

Placebo (evaluation-days-placebo.json, before the rerun): a fake month, twelve values assigned at random, thinning the records as the
real month does. The whole permit 67% (none 65%, real month 61%), frame 72% (70%, 65%), final 74% (72%, 71%): a split
that means nothing makes forecasts slightly worse, the real month better, so its gain is information. Foundation is
the exception, worse with the real month too (72% against 68%).

The whole permit's gain is mostly in which permits are scored (sf-context.txt): with the real month only 902 of the
1,825 get a whole-permit forecast (a stage whose month has no past records gets none), against 1,796 without. On the
897 every run forecast: none 62%, the real month 61%, the placebo 63%, calibration held. The month gains about a point
on the whole permit. Step by step on the permits every run forecast there (sf-steps.txt): the final inspection 71% to
69% (placebo 72%), foundation worse (63% to 72%, placebo 76%, 121 permits), the rest level within a point; the
whole permit's gain is the final inspection's.

Seasons, or the month with the fallback to no context where fewer than 20 past permits share it (sf-coarse.txt), on
the 897 permits every run forecast: 61% each, against 62% without. Further contexts with the fallback, rerun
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

A permit type forecast from the other types' permits, against its own (k 400 of its own; transfer.txt).

| Permit type | Permits | Steps: other types | Steps: its own | Whole: other types | Whole: its own |
|---|---|---|---|---|---|
| Additions, alterations or repairs | 2,253 | 268% | 49% | 222% | 50% |
| Sign, erect | 310 | 117% | 62% | 206% | 62% |
| Demolitions | 107 | 254% | too few | 424% | too few |
| New construction, wood frame | 41 | 242% | too few | 130% | too few |

## Further tests

Each context with and without the descriptors (coupled-days.txt, 485 permits): none 123%, the month 115%, the
contractor 118%; the descriptors 102%, with the month 98%, with the contractor 101% (0.54-0.57 over at r 0.8). The
contractor is tied to the units and stories (Cramer's V 0.70, 0.45) and adds a point within them; the month, untied
(0.03-0.04), adds four.

The whole-project baseline's reference class (sf-reference.txt, rerun, 500 permits): matched on the permit type alone
200%; on what is known at filing (type, owner-builder, estimated cost, stories, units) 154%; on the nodes alone, the
stages read back from the inspections, 152%; on both 107%. What is known at filing is worth 46 points over the type,
the stages a further 47, known only as the permit unfolds. The model 98-136% against them, ahead of each. (Before the
rerun: 90%, 84%, 88%, 74%, the model 62-70%.)

Forecasting during progress leave-one-out (unfolding-days-paired-others.txt; each permit forecast from every other,
so the long permits are in the past): after review the model 95% against 88% but closer in 338 of 498 (p < 0.001),
calibrated (0.16 against 0.11 over at r 0.8); after two stages 58% against 59%, closer in 152 of 252 (p 0.001); after
three level (53% against 51%). The forward runs' shortfall (both 0.4-0.5 over at r 0.8) is the test window.

A job's stages added up as unrelated (jobs-days.txt, before the rerun): 217 jobs; calibrated (0.21 over at r 0.8) and more accurate
than adding them as if they ran long together (53% against 71%). The model's way of combining a job's steps holds.

Forecasting during progress: the days still to come after k stages done, 500 permits (unfolding-days-paired.txt),
each checkpoint on the permits every arm forecast. Each cell: typical error (over at r 0.8).

| Stages done | n | Model | Adjusted by the permit's own record | Baseline | Closer: model / baseline |
|---|---|---|---|---|---|
| 1 (review) | 387 | 100% (0.41) | 99% (0.20) | 100% (0.41) | 281 / 106 (p < 0.001) |
| 2 | 185 | 95% (0.49) | 96% (0.40) | 84% (0.46) | 94 / 91 (p 0.88) |
| 3 | 46 | 97% (0.50) | 86% (0.46) | 95% (0.50) | 27 / 19 (p 0.30) |

Before the rerun the model led on typical error too (84% against 100% after review, 57% against 68% after two) and
was calibrated (0.19-0.21); now the model is closer permit by permit after review, level on typical error, and both
run long, the past holding the permits that finished quickly.

On 1,500 permits, with each stage still to do depending on the days spent before it
(unfolding-days-dependent-paired.txt): after review 100% each, after two stages 90% against the model's 96%, after
three 118% against 133%. The model closer than the baseline after review (872 against 312, p < 0.001) and after two
stages (313 against 239, p 0.002), level after three.

The spread around the forecast (simulation/modality.py, modality.txt; days, log errors leave-one-out on 400 permits a
step, tested for a second mode holding 5% or more of the records): all six stages unimodal in every setting.

## Reading

- With each quarter's past only the records ended before it, both forecasts fall far short (0.53-0.58 over at r 0.8)
  and the whole permit's error rises by half (the model 98% against the baseline's 107%): two years of permits that
  run for years leave a past of the quick ones. Leave-one-out both are calibrated and level (60% each, window.txt);
  the shortfall is the window. Before the rerun, the model 65% against 75%, calibrated.
- The construction stages beat the plain median at framing and the final inspection; review does not: its time is
  the city's queue, not the permit.
- A contractor's own permits help once it has five or more at the stage, most when mixed with everyone's; with fewer
  they hurt (final inspection 194% own against 133% pooled).
- Contractors keep their places (0.50-0.68) and get a little quicker at the final stage (-5% per doubling).
- Permit types do not transfer: each is different work.
- During progress the model is closer permit by permit after review (281 of 387), level after; both run long.
- The month's gain survived a placebo before the rerun; with the fallback it gains four points on the rerun.
- Tested on the cut after permits missing a descriptor were dropped (27,874 kept); the transfer predates it.
