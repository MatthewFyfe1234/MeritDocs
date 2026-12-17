# San Francisco buildings (DBI): forecasting results

Days. Forward folds of three months by the permit's filing, 2017 to 2018, 500 permits tested in all, each forecast
from the records ended before its quarter. Permits run for months to years, so within two years a quarter's past
holds mostly the permits that finished quickly. Typical error: the median of |actual - forecast| /
forecast at r 0.5. Over: the share over the forecast at r, against 1 - r. Full output in evaluation-days-nocontext.json (no
context), evaluation-days.json (the month), executors-weighted.txt, executor-trends.txt and transfer.txt in prospectingclaude/.

## Whole project, against the whole-project baseline

| | Model | Baseline | Model, month as context |
|---|---|---|---|
| Typical error | 88% | 99% | 86% (baseline 99%) |
| Ratio error (over and under alike) | 136% | 150% | 131% (baseline 150%) |
| Over at r 0.5 (nominal 0.50) | 0.72 | 0.76 | 0.68 (0.76) |
| Over at r 0.8 (nominal 0.20) | 0.52 | 0.57 | 0.52 (0.57) |
| Over at r 0.9 (nominal 0.10) | 0.45 | 0.50 | 0.45 (0.50) |

Run 2026-12-16 with the kinds of work, the purpose, the change of use and units, and the building's and lot's age and
areas read. This table, the steps, Forecasting during progress, forward in time and the first figures of A job's steps
added up are from that run; the rest is from the descriptors before unless dated 2026-12-16. On the 450 permits both
forecast (the model 478), 84 permits a fold, the 500 spaced evenly through those eligible.

The new descriptors sharpen the forecast: on the 478 permits the model forecasts with and without them, no context,
91% against 101%, closer in 312 against 166 (p < 0.001), 0.54 over at r 0.8 against 0.55. Leave-one-out nearly all of
the gain is the kinds of work (new-descriptors.txt). The permits still run long: the window, not the descriptors.

The month column is the whole permit, which reads each later stage's month from when it became ready, unknown at
filing: hindsight, so not a gain to count. At the stage, forecast once ready, the month adds little: the final
inspection 97% against 98% without, framing 72% against 74%, foundation 95% against 113% (78 permits). Baseline
forecast, each step from its own past records alone (no descriptors or context), accumulated along the process
(descriptors-off-days.json, 500 permits): 143%, over at r 0.8 0.59.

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
| Additions, alterations or repairs (rerun 2026-12-17) | 2,118 | 109% | 42% | 81% | 51% |
| Over-the-counter alterations | 25,684 | 78% | 72% | 76% | 74% |
| New construction, wood frame (19 tested) | 38 | 253% | 24% | 139% | 30% |
| New construction (17 tested) | 34 | 48% | 23% | 49% | 40% |

Sign erection and demolitions are no longer types in the reimported permits. The other types are mostly
over-the-counter alterations, so a type of larger work is forecast too short from them (additions 0.64 over at r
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

The capped bound is the one rule (2026-12-09; see EVIDENCE). The Kaplan-Meier fill (-km, rerun 2026-12-17 on the new
descriptors): 64% against 75%, 0.35 over at r 0.8, the model closer in 243 against 205 (p 0.08); during progress better than the draw from two stages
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

A job's stages added up as unrelated (jobs-days.txt, run 2026-12-16, 1,000 permits, forward): 520 jobs of two or
more stages; over the forecast at r 0.5 / 0.8 / 0.9 0.77 / 0.59 / 0.50, typical error 84%; added as if they ran long
together 0.81 / 0.56 / 0.43, 110%. Worst at four stages (over at r 0.8: two 0.59, three 0.55, four 0.71).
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

Steps running long together (correlated.txt, 478 permits at the start, rerun 2026-12-16 on the new descriptors):
the shared factor fitted on the permits finished before each began is 0.05, the sum then the independent one's (113%,
over at r 0.5 / 0.8 / 0.9 in 0.77 / 0.58 / 0.49 against 0.75 / 0.59 / 0.49); summed as if every stage ran at the same
quantile the error grows (148%). Before, fitted on permits begun before (0.99), the factor took up the window's
shortfall (above), shared by every stage; fitted only on permits finished, the stages share little.

### Forecasting during progress, leave-one-out

Forecasting during progress leave-one-out (unfolding-days-paired-others.txt; each permit forecast from every other,
so the long permits are in the past): after review the model 95% against 88% but closer in 338 of 498 (p < 0.001),
calibrated (0.16 against 0.11 over at r 0.8); after two stages 58% against 59%, closer in 152 of 252 (p 0.001); after
three level (53% against 51%). The forward runs' shortfall (both 0.4-0.5 over at r 0.8) is the test window.

### Forecasting during progress, forward in time

Forecasting during progress: the days still to come after k stages done, 500 permits (unfolding-days-paired.txt, run
2026-12-16), each checkpoint on the permits every arm forecast. Each cell: typical error (over at r 0.8).

| Stages done | n | Model | Adjusted by the permit's own record | Baseline | Closer: model / baseline |
|---|---|---|---|---|---|
| 1 (review) | 443 | 100% (0.40) | 100% (0.27) | 100% (0.46) | 289 / 153 (p < 0.001) |
| 2 | 224 | 82% (0.50) | 82% (0.39) | 139% (0.61) | 140 / 84 (p < 0.001) |
| 3 | 64 | 89% (0.52) | 76% (0.42) | 285% (0.67) | 45 / 19 (p 0.002) |

The model is closer permit by permit at each, and both run long, the past holding the permits that finished quickly.
With the stages running at each fold's start counted at least as long as they had run
(unfolding-days-paired-bounded.txt, run 2026-12-16), the model 64% (0.33 over at r 0.8) after two and 61% (0.38)
after three.

### Time elapsed in forecasting during progress

On 1,500 permits, with each stage still to do depending on the days spent before it
(unfolding-days-dependent-paired.txt): after review 100% each, after two stages 90% against the model's 96%, after
three 118% against 133%. The model closer than the baseline after review (872 against 312, p < 0.001) and after two
stages (313 against 239, p 0.002), level after three.

### The project's own record

The permit's own record so far (own-record.txt, rerun 2026-12-16 on the new descriptors, 500 permits, where the
model gives 100%, 88% and 104% after one, two and three stages, 0.43-0.59 over at r 0.8): how far its done stages
ran over their forecasts carried into the rest by a share fitted on the permits finished before it began, 20 or more
(243 of 478 permits after review, 155 of 259 after two, 22 of 95 after three; the share 0.04, 0.13, 0.05). After
review level on typical error (100% each), closer than the model in 144 permits against 96 (p 0.002) but level with
a placebo (another permit's record, 148 against 148). After two stages 82% against the model's 88%, level permit by
permit (73 against 82); after three, 22 permits fitted, too few. At a time into the permit, every permit
(own-record.txt, sf-buildings-time, 178 of 389 fitted): at the median span 414% against the model's 409% and the
placebo's 397%, level (80 against 89). Before, fitted on permits begun before it (rerun 2026-12-07, the old
descriptors), the record seemed to show after review (closer than the placebo in 265 against 199, p 0.003), and
larger gains later were the forecasts' general shortfall corrected; now the descriptors forecast the later stages
better (88% against 125% after two) and the record shows nothing beyond the placebo.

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

Floors set at the cut, everything read through the model (floors.txt, rerun 2026-12-16 on the new descriptors, kept
to the dataset's years; days, 5 steps, 4,000 second-half stages done by one contractor, against the model's forecast,
which already reads the kind of permit, so floors-like.txt is the same): the level floor admits 0.98 times the
forecast and 0.29 over its r 0.8, against 1.80 and 0.42; the r 0.8 floor 1.08 and 0.32 against 1.89 and 0.40. The
experience floor a little better (1.66 and 0.45 against 1.90 and 0.49). The forecast runs short at these stages
(everyone 0.46 over its r 0.8).

### Deviations, the certain overruns set aside

With half a permit's steps done (claims.txt; 485 permits, 55% overrunning): the summed flag followed by an overrun 81%
of the time; leaving out the 112 already past the whole's r 0.8 (373, 42% overrunning), 65%, catching 51% of overruns;
a single step's 60%. The warning holds. Earlier, at a third of the steps (the 35 already past left out; 231 permits,
53% overrunning): a flag followed by an overrun 66% of the time, catching 57%.

### Allocation from the trace, read back

The top pick by the model's forecast in each eligible contractor's context did 4 of 393 jobs scored (allocation.txt,
rerun 2026-12-16 on the new descriptors): 1.18 times the forecast and 0.25 over its r 0.8, against the others' 1.45
and 0.39; within the one like-case group 0.81 times; 21 of 50 placebo picks as quick, the interval resampling 121
contractors 0.50 to 1.04. Too few jobs to rest on, and no longer apart from chance (before, 0.55 times on 6 jobs). Contracts over the eligible agents: no job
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
- Criteria (floors.txt, rerun 2026-12-16): the level floor +0.13 in overruns, 3 placebo draws of 50 as high, +0.02
  to +0.26 resampling contractors; the r 0.8 floor +0.09 (4 draws; -0.03 to +0.19), not shown; the experience floor
  +0.04, none as high, +0.01 to +0.08. Against the contractor's own forecast: the level and r 0.8 floors +0.02 and
  -0.04 (21 and 39 draws as high), not shown; the experience floor +0.05, none as high, +0.01 to +0.08, holds.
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
- The permit's own record (own-record-bounded.txt, rerun 2026-12-16, fitted on the permits finished before each
  began): the share that carries 0.03 after one stage, 0.05 after two; after one, closer than the model and its
  placebo alike in 139 against 94 (p 0.004).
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
(learning-curve-bounded-cap-categorical-fallback.txt, rerun 2026-12-17): from 10, the model 372 of 400, the reference
class 306; on the 306, 92% (0.56) against 98% (0.57). From 30 to 3,000 level but at 300 (81% against 94%). From all,
both 200: 75% (0.43) against 82% (0.48), where the capped run without them had 80% (0.46).

With every permit forecast the descriptors gain five points from all, about half their gain on the 171 they forecast
without the fallback (80% to 71%), and little while the past is small.

The cap itself, rerun uncapped in the same setup (learning-curve-bounded.txt, 2026-12-09): from all 65% (0.27)
against 93% (0.48), as before, so the cap's 80% (0.46) is the cap's cost. It keeps 4,743 of the 9,289 stages
running at the cut, dropping those running longer than nine in ten ended stages. A permit's long stages are its
real length, not a backlog: dropped, the past is too short, and the forecast runs under.

A looser cap (learning-curve-bounded-cap0.95.txt, learning-curve-bounded-cap0.99.txt): at 0.95, 5,597 stages kept,
77% (0.42); at 0.99, 7,131 kept, 70% (0.36); none, 65% (0.27). Every cap costs the permits, the loss shrinking
with it: a fifth of the running stages have run longer than 99 in 100 ended ones, and they count.

### How far the permits follow each arc

Of the permits holding an arc's source stage, the share holding its target too, with no stage between (arc-use.txt,
2026-12-16, all 27,874): review to the start of work 4% (991), the start to the foundation 24%, the foundation to the
frame 56%, the frame to closing in 39%, closing to the final inspection every one. Most permits skip the stages
between, their product passing on (review's past the start in 26,883): the permit records the inspections it needed,
not every stage. No arc cites a rule, so none is tested against the order a rule sets (order-sf-buildings.txt).

### Supporting tests run 2026-12-16

With the new descriptors read; these replace the figures for the same tests above. Before and after are not on quite
the same permits, as each run scores those it could forecast.

| Test | Before | After |
|---|---|---|
| Leave-one-out, model / baseline (window.txt) | 60% / 60% | 52% / 55%, calibrated (0.19, 0.21) |
| Past of finished permits only, model / baseline (finished-only.txt) | 135% / 144% | 113% / 108%: the forward lead is the partial records |
| Against a regression on the whole permit (flat-baseline.txt) | 102% / 109% | 91% / 93%; closer in 291 of 478, the gap within chance |
| Numerical descriptors only (descriptors-kinds.txt) | 126% | 109% |
| Last 90 days as the past (sf-recency.txt, 451 permits) | | 78% against 90% without and 86-89% for as many past permits at random (three draws, p under 0.01 each); but the whole past with the running stages counted 68%, closer in 278 against 173: the window only makes up in part for the stages still running |
| Load (sf-contexts.txt) | 187% | 158%, still far worse than none (90%; rerun 2026-12-17) |
| The permit's own record as a context (own-record-context.txt) | 116% against 104% without | 104% against 101%; placebos 97-103%: no gain (rerun 2026-12-17) |
| Stages running long together (claims.txt, correlated.txt) | +0.02; rho 0.24 | +0.11; rho 0.16: weak either way |
| The year as a context, steps bounded (fit-year-bounded.txt) | 107% against 75% without | 108% against 68% |
| Weighting recent permits more, steps bounded (fit-recency-bounded.txt) | 77% against 75% | 68% against 68%: no gain |
| What is selected next, Brier skill given the descriptors (next-nodes.txt) | +0.18 | +0.04: so many descriptors rarely match (1,002 of 13,937 permits) |
| Samples below zero (negative-samples.txt) | 9.8% | 14.8%, most at start work (34%) and review (31%); no permit's total |
| Running stages counted, model / baseline (baseline-bound.txt) | 75% / 81%; closer in 268 against 192 | 68% / 80%; 255 against 192 (p 0.003), 0.41 and 0.45 over at r 0.8 |
| Calibrated on earlier folds as well (forward-combined.txt) | 78% / 82% | 72% / 82%; 254 against 195 (p 0.006) |
| The past settled (settled.txt) | 85% / 86%; 280 against 179 | 76% / 86%; 252 against 196 (p 0.009) |
| From the start, before the course of work is known (at-start.txt) | 155% / 177% | 127% / 139%; course known 109% / 115% |
| The selection as known at filing (baseline-bound-cap-filed.txt) | 119% / 99%, behind | 99% / 93%, behind still (185 against 291) |
| Re-forecast as the selection grows (as-known-days-cap.txt) | baseline at filing, model after | the same: 275 against 210 at filing, the model from the first stage |
| During progress, leave-one-out, after one, two, three stages (unfolding-days-paired-others.txt) | closer after one and two | closer after each (329 against 168, 157 against 94, 61 against 40, p 0.05) |
| Each stage to come depending on the days before it (unfolding-days-dependent-paired.txt) | a little better late | worse after each stage (111%, 111%, 133% against 100%, 82%, 89%) |
| Ladder of gains (ladder.txt) | stages 68%, descriptors 64%, month 62%, contractor 57% | 68%, 57%, 61%, 59%: the descriptors' gain now clear (-16 to -5 points), the contractor's gone (-7 to +3) |
| Top pick by the forecast (allocation.txt) | 0.37 times like cases', 1 of 50 placebos as quick (6 jobs) | 0.81 times, 21 of 50 (4 jobs): nothing shown |
| Each stage against its forecast, by year (drift.txt) | rank correlation -0.05 (-0.08 to -0.01) | -0.01 (-0.04 to +0.03), the years 1.00-1.05: no drift once the work is described |
| Jobs, running stages counted; leave-one-out (jobs-days-bounded.txt, -others.txt) | 0.46 over at r 0.8, 66%; 0.17, 49% | 0.45, 60%; 0.16, 47% |
| Contracts from agents with five or more (contracts-eligible-floor5.txt) | 97% / 96% | 94% / 108%: the floor does not help |
| Contractors within the week and like permits (within-week.txt) | 22.6% of the variation, +0.67 between halves | 20.1%, +0.64 |
| The first 10 stages against the next 10 (newcomers.txt, 7 contractors) | 0.69 times | 1.05 times: no learning shown |
| Additions and alterations, 400 of its own (transfer, days) | others' 258%, own 43% | others' 109%, own 42% |
| Arcs reasoned, some dropped (master-sensitivity.txt) | 97-218% against 87% as built | 88-90% against 83%: the arcs matter much less |
| Whole past, forward, uncapped (learning-curve-bounded.txt) | 65% / 93% | 63% / 85%; capped 72%, so the cap still costs the permits |

Unchanged: the floors (the experience floor's +0.04 to +0.06 in overruns holds, no placebo of 50 as high; the
performance floors do not hold once the forecast knows the contractor, the level floor with running stages counted no
longer, +0.00 where it was +0.10), working days.

Rerun 2026-12-17 on the new descriptors: the month against four placebos (sf-placebos.txt), on the 478 permits every
run forecast, 88% against 91% without and 91-94% for the placebos (0.54-0.56 over at r 0.8): a few points beyond
chance. The capped comparison of the whole permit (baseline-bound-cap.txt): the model 79% against the baseline's 86%
(0.48 and 0.52 over at r 0.8), level permit by permit (235 against 212, p 0.30), ahead on the pinball loss (0.48
against 0.55, the interval clear of zero; proper-scores-both.txt).

The contractors, each month adjusted (executor-trends.txt): the gain with experience at the final inspection goes
once the kind of work is read, -1.7% per doubling (-3.8% to +0.3%) against -5.0% before; foundation slower, +10.6%
(+1.4% to +21.6%, 46 contractors); frame -1.3% and close -0.1%, unclear. They keep their places: 0.49, 0.65, 0.78 and
0.58. At the final inspection (executors-weighted.txt), own records hurt less than before where the contractor has
few (0-5: 97% own, 88% pooled) and help most where it has many (20-100: 55% against 64%; 100 or more: 30% against 77%,
26 cases).

### The time of day

The weekday and month each stage became ready, as context against a placebo run alike (tally.txt, 2026-12-17): the
month ahead at 3 of 5 stages, its placebo at none; the weekday at none, its placebo at 3. The month sharpens the
stages, the weekday does not.

## Reading

- With each quarter's past only the records ended before it, both forecasts fall far short (0.52-0.57 over at r 0.8)
  and the whole permit's error rises by half (the model 88% against the baseline's 99%): two years of permits that
  run for years leave a past of the quick ones. Leave-one-out both are calibrated and near level (52% and 55%);
  the shortfall is the window.
- The construction stages beat the plain median at framing and the final inspection; review does not: its time is
  the city's queue, not the permit.
- A contractor's own permits help once it has about 20 at the stage (final inspection 55% own against 64% pooled);
  with fewer they hurt a little (97% against 88% under five).
- Contractors keep their places (0.49-0.78). Their gain with experience at the final stage goes once the kind of work
  is read (-1.7% per doubling, -3.8% to +0.3%).
- Permit types do not transfer: each is different work.
- What the permit says of the work sharpens the forecast: 91% against 101% on the same permits, closer in two of three.
- During progress the model is closer permit by permit after each of the first three stages; both run long.
- Before the new descriptors, the month's gain was within chance against four placebos (74% against 73-78%); three of
  them are to be rerun.
- The descriptors take up what looked like the contractor's gain, the years' drift and most of the arcs' weight.
- Tested on the cut after permits missing a descriptor were dropped (27,874 kept).
