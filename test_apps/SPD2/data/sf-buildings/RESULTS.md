# San Francisco buildings (DBI): forecasting results

Days. Forward folds of three months by the permit's filing, 2017 to 2018, 500 permits tested in all, each forecast
from the records ended before its quarter. Permits run for months to years, so within two years a quarter's past
holds mostly the permits that finished quickly. Typical error: the median of |actual - forecast| /
forecast at r 0.5. Over: the share over the forecast at r, against 1 - r. Full output in evaluation-days-nocontext.json (no
context), evaluation-days.json (the month), executors-weighted.txt, executor-trends.txt and transfer.txt in prospectingclaude/.

## Whole project, against the whole-project baseline

| | Model | Baseline | Model, month as context |
|---|---|---|---|
| Typical error | 98% | 107% | 99% (baseline 144%) |
| Ratio error (over and under alike) | 164% | 171% | 167% (baseline 188%) |
| Over at r 0.5 (nominal 0.50) | 0.75 | 0.77 | 0.73 (0.78) |
| Over at r 0.8 (nominal 0.20) | 0.53 | 0.58 | 0.53 (0.60) |
| Over at r 0.9 (nominal 0.10) | 0.47 | 0.49 | 0.47 (0.52) |

Without context on the 461 permits both forecast (the model 485; evaluation-days-nocontext.json, rerun 2026-11-29 on
the current build); with the month, on the 455 both forecast (evaluation-days.json, rerun 2026-12-07; 244 before,
when it read 74% against 80%), 84 permits a fold, the 500 spaced evenly through those eligible. On the permits it now
forecasts, the month gains nothing over no context (99% against 98%). The month column is the whole permit, which
reads each later stage's month from when it became ready, unknown at filing: hindsight, so not a gain to count. At the stage, forecast once ready,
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

Development and stability (executor-trends.txt, each month adjusted; against the model's forecast, 2026-12-07):

| Step | Contractors | Per doubling of own experience (95% interval) | Getting quicker | Rank correlation, halves |
|---|---|---|---|---|
| Foundation | 46 | +3.8% (-3.6% to +12.5%) | 39% | 0.42 |
| Frame | 158 | -0.3% (-4.0% to +3.6%) | 47% | 0.47 |
| Close in | 82 | -2.0% (-7.9% to +4.5%) | 51% | 0.58 |
| Final | 569 | -5.0% (-7.5% to -2.8%) | 55% | 0.63 |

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

The two mixed at each step, the type's own share h / (h + 20) (transfer-half-mix.txt, rerun 2026-12-07): wood frame
54-74% (0.41 over at r 0.8), new construction 31-35%. Mixing keeps a new type from the others' worst (253%), but stays behind its own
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

Each against itself, both bounded medians closer than as is (the model 302 against 159, the baseline 299 against
162). During progress (simulation/bound_paired.py, bound-paired-days.txt): after one stage 100% either way, the
bounded median closer in 269 against 215 (p 0.02); after two 125% to 72%, after three 166% to 92%, after four 318%
to 216%, each p < 0.001. Capped, a running stage counted only while it has run no longer than its 90th percentile
(-cap files): the model 86% (0.51 over at r 0.8) against the baseline's 91% (0.51), the model closer in 264 against
196 (p 0.002); during progress closer than as is more often still (326 against 158 after one stage), at a higher
typical error (86%, 124% and 248% after two to four). Proper scores with both bounded (proper-scores-both.txt): the
model ahead on pinball loss (0.41 against 0.46), log error (0.75 against 0.84) and calibration (0.40 against 0.47);
capped alike, calibration level. The cap files' headers count the running permits before the cap.

The capped bound is the one rule (2026-12-09; see EVIDENCE). The Kaplan-Meier fill (-km): 72% against 77%, 0.36
over at r 0.8, the model closer in 250 against 210 (p 0.07); during progress better than the draw from two stages
(63% against 72% after two, closer in 172 against 92). The past settled (settled.txt): 0.53 to 0.49 over at r 0.8,
the model 85% against 86%, closer in 280 against 179 (p < 0.001), both far closer than as is.

The selection as known at filing (simulation/at_filing.py, baseline-bound-cap-filed.txt, 2026-12-09; 10,614 of
27,874 permits grew after it), both arms under the rule: the model 119% against the baseline's 99%, the baseline
closer in 297 against 188, pinball 0.57 against 0.54. The lead rested on the stages known only once they began.

Re-forecast as the selection grows (simulation/as_known.py, as-known-days-cap.txt, 2026-12-09): the baseline ahead
at filing (306 against 185), the model from the first stage on (330 against 160, 167 against 92, 74 against 19, 19
against 2); late on the baseline has little or nothing left to forecast.

### The whole-project baseline's reference class

The whole-project baseline's reference class (sf-reference.txt, rerun, 500 permits): matched on the permit type alone
200%; on what is known at filing (type, owner-builder, estimated cost, stories, units) 154%; on the nodes alone, the
stages read back from the inspections, 150%; on both 107%. What is known at filing is worth 46 points over the type,
the stages a further 47, known only as the permit unfolds. The model 98-135% against them, ahead of each. (Before the
rerun: 90%, 84%, 88%, 74%, the model 62-70%.)

### The ladder of gains

The ladder of gains, leave-one-out (ladder.txt, 500 permits): the whole permit 78%, its stages 68%, with the
descriptors 64%, the month 62%, the contractor mixed in 57%, and only where they have five or more executions at the
stage 58%; the whole permit with the descriptors 58%; 0.20-0.23 over at r 0.8 (2026-12-07). With a 95% interval on
each rung's gain, the permits resampled (2026-12-08): the stages a gain (-14 to -5 points), the contractor too (-8 to
-1); the descriptors (-9 to +2) and the month within chance.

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

A job's stages added up as unrelated (jobs-days.txt, rerun 2026-12-07, 1,000 permits, forward): 526 jobs of two or
more stages; over the forecast at r 0.5 / 0.8 / 0.9 0.79 / 0.60 / 0.51, typical error 100%; added as if they ran long
together 0.84 / 0.56 / 0.44, 128%. Worst at four stages (over at r 0.8: two 0.60, three 0.56, four 0.79).
Leave-one-out on
1,000 permits (jobs-days-others.txt, 498 jobs), so the test window does not enter: calibrated, 0.45 / 0.17 / 0.09
over, 49% typical error, at every number of stages (four 0.20 at r 0.8); together 0.59 / 0.17 / 0.07, 51%. The
forward overrun is the window, not the stages running long together. Forward with the stages running at each fold's
start counted at least as long as they had run (jobs-days-bounded.txt, 2026-12-08, 529 jobs): 0.67 / 0.46 / 0.38
over, 66% typical error; about half the window's overrun removed. Each job's contract alike (contracts-bounded.txt,
243 jobs): 0.38 over at r 0.8 against 0.55, 70% against 97%. Weighting recent permits more, with the running stages
counted (fit-recency-bounded.txt, 2026-12-08, 461 permits, whole permit): 77% against 75%, 0.41 against 0.40 over
at r 0.8, no gain. The overrun left is likely the bound itself, a running stage's value drawn from the stages already
ended, still the shorter.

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

The permit's own record so far (own-record.txt, rerun 2026-12-07, 500 permits, where the model gives 100%, 125% and
166% after one, two and three stages, 0.43-0.64 over at r 0.8): how far its done stages ran over their forecasts
carried into the rest by a share fitted on the permits begun before it, 20 or more (0.34 after review, 0.47 after
two, 0.61 after three). After review level on typical error (100% each) but closer than the model in 259 permits
against 203 (p 0.01) and than a placebo (another permit's record) in 265 against 199 (p 0.003). After two stages
80% against the model's 125%, closer in 141 against 103 (p 0.02), but the placebo 82% and as often closer (123
against 121): the gain corrects the forecasts' general shortfall, not this permit's. After three 82% against the
placebo's 84% and the model's 166%, on 99 permits, but not beyond chance permit by permit (42 against 37). Fitted on
every other permit, later ones included (an earlier run), after three read 67% against 91%. At a time into the
permit, every permit (own-record.txt, sf-buildings-time): at the median span 299% against the model's 478%, the
placebo 299%. So the permit's own record
shows only after review, and the larger gains later are the shortfall corrected.

### The project's own record as a context

The permit's own record as a context the model matches on (simulation/own_record_context.py, own-record-context.txt;
added 2026-11-28): at each stage, how the stages ended before it ran against each stage's usual days, banded under,
on or over (or "start"), with the fallback below 20 past permits, against the bands shuffled among each stage's
permits. At the stage, forecast once ready (rerun 2026-12-07): the final inspection 128% against 136% without and
134% for the placebo; foundation level (90% each, the placebo 105%); framing level (74% against 75%, the placebo
81%); closing worse (93% against 82%, the placebo 88%); the rest level. The whole permit (123% against 132%, the
placebo 125%) reads later stages' bands at the start, from how the earlier stages actually ran, a look-ahead, so not
counted. Four more shuffles (2026-12-08): the final inspection 127-140% for the placebos against 128% for the
true bands, the whole permit 119-130% against 123%. The final inspection's gain was the draw of one shuffle. As
context, the permit's own record adds nothing beyond chance, and costs at closing.

### Criteria on performance, newcomers set aside and placebos

Floors set at the cut, everything read through the model (floors.txt, 2026-12-07; days, 5 steps, 4,000 second-half
stages done by one contractor, against the model's forecast, which already reads the kind of permit, so
floors-like.txt is the same): the level floor admits 0.91 times the forecast and 0.26 over its r 0.8, against 1.65
and 0.43; the r 0.8 floor 1.07 and 0.27 against 1.70 and 0.43. The experience floor a little better (1.79 and 0.46
against 2.05 and 0.50). The forecast runs short at these stages (everyone 0.48 over its r 0.8).

### Deviations, the certain overruns set aside

With half a permit's steps done (claims.txt; 485 permits, 55% overrunning): the summed flag followed by an overrun 81%
of the time; leaving out the 112 already past the whole's r 0.8 (373, 42% overrunning), 65%, catching 51% of overruns;
a single step's 60%. The warning holds. Earlier, at a third of the steps (the 35 already past left out; 231 permits,
53% overrunning): a flag followed by an overrun 66% of the time, catching 57%.

### Allocation from the trace, read back

The top pick by the model's forecast in each eligible contractor's context did 6 of 395 jobs scored (allocation.txt,
2026-12-07): 0.55 times the forecast, none over its r 0.8, against the others' 1.49 and 0.40; 1 of 50 placebo picks
as quick, the interval resampling 121 contractors 0.06 to 0.90. Too few jobs to rest on. Contracts over the eligible agents: no job
forecast both ways (contracts-eligible.txt).

### Attribution within the week and like permits

Each permit step's days against the model's forecast, then against its cell's median, the same ISO week and kind of
permit (within-week.txt, rerun 2026-12-07; 41,531 steps, 3,721 contractors): 22.6% of the variation between
contractors, beyond every shuffle, their order holding across the halves (+0.67, shuffled +0.00); their medians
0.78-1.34 times their cells'. Plan review has no usable cells.

### Checks on chance (2026-12-05)

- Deviations, clean (claims.txt): the outcome the steps still to come over their own r 0.8; half done, the summed
  flag followed 46% of the time against a 39% base; a third done, 63% against 54%. Modest, smaller than the 65-81%
  that counted the flagged stages in their own outcome.
- Criteria (floors.txt, 2026-12-07): the level floor +0.16 and the r 0.8 +0.15 in overruns, 1 and 4 placebo draws of
  50 as high, +0.03 to +0.33 resampling 46 and 44 contractor-stages; the experience floor +0.04, none as high, +0.01 to
  +0.08. Against the contractor's own forecast (2026-12-08): the level and r 0.8 floors +0.06 and +0.03 (13 and 19
  draws as high, -0.08 to +0.19), not shown; the experience floor +0.05, none as high, +0.01 to +0.08, holds.
- Persistence within the week (within-week.txt, 2026-12-07): contractors +0.67 on 109, none of 200 shuffles as high.

### Working time against elapsed time

Each stage's days read as working days, weekends out (simulation/working_time.py, working-time.txt, 2026-12-08;
1,000 stages with one record, none starting at a weekend, working time a median 0.71 of elapsed): level, 73% either
way, every stage within a point or two. Records over five times their stage's median trimmed (13%): review far
worse (1726%), the rest level or worse.

### Running steps counted in the other forward tests

The stages running at each cut counted at least as long as they had run (simulation/running_bound.py, 2026-12-08):

- During progress (unfolding-days-paired-bounded.txt, 500 permits): after one stage 100% either way, 0.41 to 0.30
  over at r 0.8; after two 113% to 68% (0.54 to 0.40); after three 153% to 81% (0.58 to 0.44).
- The learning curve forward, at the full past (learning-curve-bounded.txt): 89% to 65%, 0.49 to 0.27.
- The permit's own record (own-record-bounded.txt): the share that carries 0.34 to 0.25 after one stage, 0.52 to
  0.34 after two; after one, closer than its placebo in 264 against 207 (p 0.01), than the model in 253 against 216
  (p 0.10).
- Floors (floors-bounded.txt): against the contractor's own forecast, the level floor +0.10 (1 of 50 placebos as
  high, +0.01 to +0.19), from +0.06 (13 of 50); the experience floor +0.05 either way.

### Drift and the year

Each permit stage against the model's forecast of it, leave-one-out with its descriptors (drift.txt "forecast",
4,000 stages, the sample reaching only to 2020): the year's rank correlation -0.05 (-0.08 to -0.01), against +0.08 on
the stage's median. Sampled evenly across the years ("forecast spread", 2,338 stages to 2025): 0.00 (-0.04 to
+0.04), the stages 1.1 to 1.4 times the forecast every year with no rise. The later permits are of kinds that take
longer, which the descriptors read; the work is no slower. The filing year as a numerical input to each
stage's fit, with the running stages counted (fit-year-bounded.txt, 461 permits): 75% to 107%, 0.40 to 0.49 over at
r 0.8; its placebo, the years shuffled, 76% and 0.40. The year makes the forecast worse.

### Less history needed, with every categorical descriptor

The learning curve forward, the running steps capped, with every categorical descriptor read, adding ADU,
construction type, occupancy, structural notification and use to those read already
(learning-curve-bounded-cap-categorical.txt, 2026-12-09; 200 permits, two draws of 10 past permits each, against all
9,286).

- From 10: the model forecasts 163 of 400, the reference class 132 (324 and 268 as read before). On the 132: 85%
  (0.45 over at r 0.8) against 96% (0.53).
- From all: the model 171 of 200, the reference class 164. On the 164: 71% (0.38) against 81% (0.41).
- As read before (learning-curve-bounded.txt, uncapped): from 10, 91% (0.52) against 94% (0.57); from all, 65% (0.27)
  against 93% (0.48).

Capped without the added descriptors (learning-curve-bounded-cap.txt): from 10 as uncapped; from all, 200 forecast,
80% (0.46) against 93% (0.48), the cap costing the model against 65% uncapped. With the descriptors and the fallback,
each dropped where its value has no past, the reference class's where fewer than 20 match
(learning-curve-bounded-cap-categorical-fallback.txt): from 10, the model 372 of 400, the reference class 306; on the
306, 92% (0.56) against 130% (0.63). From all, both 200: 80% (0.47) against 91% (0.46).

Against the capped run, the descriptors' gain from all (80% to 71%) is on the 171 permits they still forecast; with
every permit forecast it is gone. The descriptors pick out the permits they fit, without improving the forecast.

The cap itself, rerun uncapped in the same setup (learning-curve-bounded.txt, 2026-12-09): from all 65% (0.27)
against 93% (0.48), as before, so the cap's 80% (0.46) is the cap's cost. It keeps 4,743 of the 9,289 stages
running at the cut, dropping those running longer than nine in ten ended stages. A permit's long stages are its
real length, not a backlog: dropped, the past is too short, and the forecast runs under.

A looser cap (learning-curve-bounded-cap0.95.txt, learning-curve-bounded-cap0.99.txt): at 0.95, 5,597 stages kept,
77% (0.42); at 0.99, 7,131 kept, 70% (0.36); none, 65% (0.27). Every cap costs the permits, the loss shrinking
with it: a fifth of the running stages have run longer than 99 in 100 ended ones, and they count.

## Reading

- With each quarter's past only the records ended before it, both forecasts fall far short (0.53-0.58 over at r 0.8)
  and the whole permit's error rises by half (the model 98% against the baseline's 107%): two years of permits that
  run for years leave a past of the quick ones. Leave-one-out both are calibrated and level (60% each, window.txt);
  the shortfall is the window.
- The construction stages beat the plain median at framing and the final inspection; review does not: its time is
  the city's queue, not the permit.
- A contractor's own permits help once it has five or more at the stage, most when mixed with everyone's; with fewer
  they hurt (final inspection 194% own against 133% pooled).
- Contractors keep their places (0.42-0.63) and get a little quicker at the final stage (-5% per doubling).
- Permit types do not transfer: each is different work.
- During progress the model is closer permit by permit after review (281 of 387), level after; both run long.
- Against four placebos the month's gain is within chance (74% against 73-78%).
- Tested on the cut after permits missing a descriptor were dropped (27,874 kept).
