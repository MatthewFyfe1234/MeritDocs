# Courts (SCALES): forecasting results

Duration, days. Forward folds of six months by filing, 2015 to 2017, cases filed from 2018 left out of testing (those
still open lack their longest). Typical error: the median of |actual - forecast| / forecast at r 0.5. Over: the share
over the forecast at r, against 1 - r. Full output in evaluation-duration.txt, executor-trends.txt, converging-duration.txt
and unfolding-duration.txt in prospectingclaude/; the judges' and transfer tables from an earlier session, before 78 cases
with no integrated database record were dropped.

## Whole project, against the whole-project baseline

Rerun with each fold's past the records ended before it (evaluation-duration.json), 500 cases tested, scored on the
379 both forecast (the model 451).

| | Model | Baseline |
|---|---|---|
| Typical error | 57% | 53% |
| Over at r 0.5 (nominal 0.50) | 0.64 | 0.65 |
| Over at r 0.8 (nominal 0.20) | 0.40 | 0.42 |
| Over at r 0.9 (nominal 0.10) | 0.28 | 0.33 |

Baseline forecast, each step from its own past records alone (no descriptors or context), accumulated along the
process (descriptors-off-duration.json, 494 cases): 60%, over at r 0.5 / 0.8 / 0.9 0.68 / 0.44 / 0.34.

Before the rerun, over at r 0.8 by fold, model / baseline, with the finished cases each fold learns from: 2015 H2 0.67 / 0.64 (378),
2016 H1 0.51 / 0.49 (1,252), 2016 H2 0.42 / 0.44 (2,490), 2017 H1 0.33 / 0.34 (3,808), 2017 H2 0.26 / 0.29 (5,319).
The overrun is the short history: early folds learn only from cases that finished quickly, and both forecasts near
the nominal 0.20 as the past fills.

## Steps, against the plain median of the step's past records

| Step | n | Model / plain | Over at r 0.5 / 0.8 |
|---|---|---|---|
| Answer | 233 | 43% / 44% | 0.55 / 0.27 |
| Motion to dismiss | 134 | 34% / 31% | 0.53 / 0.26 |
| Response to it | 66 | 21% / 24% | 0.60 / 0.27 |
| Ruling on it | 66 | 81% / 71% | 0.60 / 0.36 |
| Settlement conference | 79 | 81% / 72% | 0.68 / 0.55 |
| Summary judgment motion | 37 | 51% / 61% | 0.69 / 0.38 |
| Response to it | 22 | 36% / 40% | 1.00 / 0.71 |
| Ruling on it | 26 | 243% / 147% | 1.00 / 0.75 |
| Close | 500 | 78% / 77% | 0.63 / 0.39 |
| Complaint | 500 | 0 by construction | |

Before the rerun (1,500 cases), the summary judgment motion was 43% against 94% and its ruling 48% against 137%;
on the smaller sample now the motion still gains, its ruling (26 cases) is far worse.

## Context

With the fallback, on the same cases (scales-contexts.txt, 451 cases): load 75% (0.57 over at r 0.8), US holidays 57%,
the last 90 days 57%, against 56% (0.44) without. Time elapsed 58% here; a case forecast at its start reads how long
its earlier steps took before they are known, a look-ahead in any case; in forecasting during progress, where it is
fair, it is worse (Further tests).

## Executors

Before the rerun: each step forecast from the judge's own past records, against all judges' pooled; both uses own
once the judge has 20 past records at the step. Each cell: typical error (over at r 0.8, n).

| Step | Judge's past records | Pooled | Own | Both |
|---|---|---|---|---|
| Motion-to-dismiss ruling | 0-5 | 198% (0.61, 244) | 95% (0.68, 25) | 198% (0.61, 244) |
| | 5-20 | 88% (0.38, 313) | 72% (0.43, 116) | 88% (0.38, 313) |
| | 20-100 | 77% (0.30, 127) | 71% (0.47, 74) | 80% (0.44, 127) |
| Summary-judgment ruling | 0-5 | 60% (0.65, 122) | 27% (0.90, 10) | 60% (0.65, 122) |
| | 5-20 | 60% (0.59, 22) | 250% (0.60, 5) | 60% (0.59, 22) |
| Close | 5-20 | 100% (0.55, 135) | 76% (0.62, 69) | 100% (0.55, 135) |
| | 20-100 | 79% (0.41, 265) | 74% (0.47, 200) | 83% (0.45, 265) |
| | 100+ | 67% (0.28, 298) | 71% (0.29, 275) | 73% (0.30, 298) |

Weighted, the judge's own and the pooled mixed with own's share h / (h + k), best k shown (executors-weighted.txt,
rerun, each arm on the same cases):

| Step | Judge's past records | Pooled | Own | Mixed | n |
|---|---|---|---|---|---|
| Close | 0-5 | 88% | 96% | 86% (k 50) | 244 |
| Close | 5-20 | 59% | 59% | 59% | 219 |
| Close | 20-100 | 60% | 63% | 59% (k 20) | 89 |
| Motion-to-dismiss ruling | 0-5 | 88% | 92% | 88% | 25 |

No judge has 100 or more past closes in the rerun, so the earlier gain for the busiest judges (77% to 65%) is not
reproduced; the judge's own records add nothing at any level.

Development and stability (executor-trends.txt, each month adjusted):

| Step | Judges | Per doubling of own experience (95% interval) | Getting quicker | Rank correlation, halves |
|---|---|---|---|---|
| Motion-to-dismiss ruling | 31 | -0.7% (-7.3% to +5.5%) | 48% | 0.56 |
| Summary-judgment ruling | 19 | +1.4% (-7.5% to +10.5%) | 68% | too few |
| Answer | 80 | +0.3% (-1.5% to +3.1%) | 42% | 0.52 |
| Close | 51 | +2.3% (+0.6% to +3.9%) | 37% | 0.63 |

Unadjusted, close looked +10.8% per doubling: time, not the judges, the caseload growing over the years.

The whole-case baseline's reference class (scales-reference.txt, rerun, 500 cases): the case type alone 95%; at
filing (case type, origin, jury demand, pro se) 72%; the nodes, read from the docket as the case unfolds, 58%; both
53%. 23 points known at filing, the rest look-ahead. The model 56-59% throughout.

The judge in the forecast (scales-judge_forecast.txt), district judges' cases never reassigned (13,137 of 14,937, 43
judges, assigned at random), the same cases throughout, the judge as context at every step with the fallback: the
whole case none 60%, the judge 62%, the descriptors 61%, both 61% (457 cases, 0.41-0.47 over at r 0.8, the short
history); every step level or worse with the judge, the settlement conference included (48 cases). The rulings,
granted: no skill any way (dismissal 321 cases, -0.00 to +0.02; summary judgment 62, +0.00 to +0.02), only 43
dismissal rulings by a judge with 20 past. The judge's effect is real (Further tests) but too small, or too thinly
recorded per judge, to sharpen a forecast.

## Transfer

A sparse case type forecast from steps shared with the other types: 200 cases of the type tested, training on k
other cases of the type and every case of the other types. Each cell: typical error (over at r 0.8).

| Type | k | Steps pooled | Steps by type | Whole by type | Whole pooled |
|---|---|---|---|---|---|
| Contract | 10 | 43% (0.29) | 57% (0.45) | 42% (0.48, n 25) | 53% (0.32) |
| | 100 | 43% (0.30) | 55% (0.27) | 58% (0.37) | 52% (0.32) |
| Fair labor standards | 10 | 41% (0.23) | 45% (0.16) | 43% (0.28) | 40% (0.26) |
| | 100 | 41% (0.23) | 42% (0.20) | 50% (0.26) | 39% (0.26) |
| Employment | 10 | 38% (0.24) | 102% (0.53) | 53% (0.41) | 38% (0.22) |
| | 100 | 39% (0.23) | 34% (0.22) | 40% (0.27) | 38% (0.22) |
| Other civil rights | 10 | 54% (0.24) | 53% (0.53) | 43% (0.27) | 53% (0.27) |
| | 100 | 54% (0.25) | 49% (0.18) | 48% (0.25) | 53% (0.27) |
| ERISA | 10 | 61% (0.26) | 65% (0.30) | 78% (0.51) | 58% (0.28) |
| | 100 | 61% (0.26) | 71% (0.30) | 63% (0.34) | 58% (0.28) |
| Consumer credit | 10 | 38% (0.09) | 37% (0.31) | 38% (0.35) | 40% (0.10) |
| | 100 | 36% (0.10) | 36% (0.26) | 39% (0.29) | 40% (0.10) |

## Further tests

What the plaintiff's lawyer adds downstream (an earlier run of simulation.added_downstream), like case types compared: a motion to dismiss in
1% of the cases of the quarter of lawyers drawing fewest, 30% for the quarter drawing most (5.0% of the variation, no
shuffle of 200 as high, rank correlation 0.31), cases with one 423 days against 223; a settlement conference 0% against
26% (7.0%, 0.41), 523 days against 231; summary judgment 0% against 9% (2.1%, 0.28), 845 days against 231.

When a step that waits on others is ready (converging-duration.txt): 7,517 steps with two or more predecessors; the
model, sampling each path, about as accurate as each step at its median (37% against 38%), both too early, the more
so the more paths converge (0.27 over at r 0.8 with two, 0.48 with four, 0.59 with six). A contested case is slow on
every track at once, and nothing in the data says which cases are.

Forecasting during progress: the days still to come after k steps done, 500 cases
(unfolding-duration-paired.txt), each checkpoint on the cases every arm forecast. Each cell: typical error (over at r
0.8).

| Steps done | n | Model | Adjusted by the case's own record | Baseline | Closer: model / baseline |
|---|---|---|---|---|---|
| 1 | 399 | 56% (0.39) | 56% (0.39) | 55% (0.42) | 156 / 208 (35 tied, p 0.007) |
| 2 | 209 | 82% (0.50) | 86% (0.49) | 61% (0.48) | 86 / 122 (p 0.015) |
| 3 | 53 | 71% (0.28) | 76% (0.30) | 56% (0.26) | 26 / 27 |
| 4 | 11 | 67% (0.36) | 76% (0.45) | 63% (0.36) | 5 / 6 |

The baseline is now the closer after one and two steps, and level after; before the rerun the model led at every
checkpoint in typical error (77% against 85% after two steps), the cases closer about equally often.

Time elapsed in forecasting during progress (unfolding-duration-dependent-paired.txt, before the rerun, 1,500 cases):
each step still to do forecast as depending on the time spent before it is worse than the model at every checkpoint
(after one step 56% against 54%, after three 74% against 61%).

The short history (scales-history.txt, rerun): every block forecast only from the cases filed in the half-year
before it, as the first block had to be. The overrun returns in every block, 0.49 to 0.63 over at r 0.8 (model 81%,
baseline 84% on 263 cases): the early overrun is a past holding only the cases that finished quickly.

The window (window.txt): forecast leave-one-out, so the long cases are in the past, both are calibrated and level (42%
each, 0.23 and 0.22 over at r 0.8), against 57% and 53% forward with 0.40-0.42; forward the overrun falls by third of
the folds (0.51, 0.41, 0.30) as the past fills. Forecasting during progress leave-one-out
(unfolding-duration-paired-others.txt): the whole case given the days spent closer after one step (255 against 211,
p 0.05), level after two, the steps closer after three (82 against 46, p 0.002) and ahead after four (40% against
54%), both near calibrated (0.15-0.29). So the courts' forward loss after one and two steps is partly the window, and
the steps' lead returns late in a case.

The judges (scales-judges.txt; the judge closing the case as the agent, through simulation.added_downstream and
downstream). District judges are assigned at random, so differences between them are not the cases'. Settlement
conferences: the quarter of judges holding them least in 5% of cases, the most in 50%, persistent between halves
(0.81), 8.6% of the variation; motions to dismiss ruled at the judge's own pace (15% of the variation, persistent
0.70), though knowing the judge does not sharpen that forecast (79% either way); whether a motion to dismiss or for
summary judgment is filed, under 1%; the defendant's answer untouched (1%, within chance). The closing judge included
magistrates where the parties consented, not assigned at random. On district judges alone, rerun
(scales-district.txt; the 12 magistrates' cases and the 1,531 reassigned left out, 13,137 cases, 38 judges with 20 or
more): settlement conferences 4.0% of the variation (no shuffle of 200 as high), persistent (0.76), the quarter of
judges holding them most 20 points above like cases, the least 5 below; rulings on dismissal at the judge's own pace,
17.4% of the variation, persistent 0.69; the answer 0.8%, within chance (61 of 200 shuffles as high). With assignment
at random, the judges' own effects.

The spread around the forecast (simulation/modality.py, modality.txt; each step's log errors, leave-one-out on 400
cases, tested for a second mode holding 5% or more of the records): all nine steps unimodal in every setting. Before
the rerun the ruling on a motion to dismiss had one with nothing accounted for (25% of cases ruled far sooner),
gone with the descriptors.

## Reading

- Forward in time the whole-case baseline is a little ahead (53% against 57%), and both run under: cases take
  longer than either forecasts (0.40-0.42 over at r 0.8), the past holding only the cases closed by then.
- The steps beat their plain median at the motions and responses; the court's own rulings, the settlement conference
  and the close are hard to forecast, the rulings worse than the plain median on the rerun's few cases.
- The judge adds nothing to a forecast: their own records level with pooled at every level of experience. Judges keep
  their places moderately (0.52-0.63) and do not change with experience once the years are taken out.
- The court's timing follows its docket more than the judge.
- Pooling across types helps a type with little history: at k 10, forecasts from the type's own cases are often
  missing or badly calibrated (over at r 0.8 up to 0.53), while steps pooled forecast every case, calibrated.
- Step structure beats the whole pooled clearly only for contract (43% against 53%); elsewhere they are level.
- During progress forward in time the steps do not beat the whole case given the time spent: the baseline is closer
  after one and two steps (82% against 61% after two), level after; both run under (0.26-0.50 over at r 0.8).
  Leave-one-out, the steps lead from the third step (closer in 82 of 128), calibrated.
- The overrun is the short history: by fold it fell from 0.67 to 0.26 over at r 0.8 as the finished cases grew
  (before the rerun).
