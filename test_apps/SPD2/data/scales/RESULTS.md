# Courts (SCALES): forecasting results

Duration, days. Forward folds of six months by filing, 2015 to 2017, cases filed from 2018 left out of testing (those
still open lack their longest). Typical error: the median of |actual - forecast| / forecast at r 0.5. Over: the share
over the forecast at r, against 1 - r. Full output in evaluation-duration.json, executor-trends.txt, converging-duration.txt
and unfolding-duration.txt in prospectingclaude/; the judges' and transfer tables from an earlier session, before 78 cases
with no integrated database record were dropped.

## Whole project, against the whole-project baseline

Rerun with each fold's past the records ended before it (evaluation-duration.json), 500 cases tested, scored on the
379 both forecast (the model 451).

| | Model | Baseline |
|---|---|---|
| Typical error | 57% | 53% |
| Ratio error (over and under alike) | 77% | 71% |
| Over at r 0.5 (nominal 0.50) | 0.64 | 0.65 |
| Over at r 0.8 (nominal 0.20) | 0.40 | 0.42 |
| Over at r 0.9 (nominal 0.10) | 0.28 | 0.33 |

On every case, no sample (evaluation-duration-every.json, the 6,037 both forecast, the model 7,152 of 7,781): 56%
against 55%, ratio error 74% against 72%, over at r 0.8 0.40 against 0.43.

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

The summary judgment motion gains; its ruling (26 cases) is far worse.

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

Development and stability (executor-trends.txt, each month adjusted; against the model's forecast, 2026-12-07):

| Step | Judges | Per doubling of own experience (95% interval) | Getting quicker | Rank correlation, halves |
|---|---|---|---|---|
| Motion-to-dismiss ruling | 31 | -3.3% (-10.4% to +3.4%) | 55% | 0.66 |
| Summary-judgment ruling | 18 | +2.2% (-7.8% to +12.8%) | 56% | too few |
| Answer | 80 | +0.5% (-1.3% to +3.3%) | 41% | 0.43 |
| Close | 51 | +1.8% (+0.0% to +3.4%) | 41% | 0.66 |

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

The case's own makeup at filing, added 2026-11-27 (new-descriptors.txt; dataset.json's uses pinned to the four
read before): the plaintiffs and defendants counted (a median of one each) and the amount demanded (given in 3,889
cases), numerical, leave-one-out on 500, on the 497 every variant forecast: the model 49% as now, 48-50% with any of
them; the baseline 47%, 46-47%. Nothing gained: the case type, origin, jury demand and pro se plaintiff already carry
what the makeup tells of the duration. The sub-category repeats the case type; class actions 2.

The rulings as a categorical metric, on the case descriptors with the step's base rate mixed in where few cases match
(categorical.txt, rerun 2026-11-26): dismissal granted in 62% of 324 cases, Brier skill +0.02 against the base rate;
summary judgment granted in 83% of 71, -0.02. Level with the base rate.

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

### The short history

The short history (scales-history.txt, rerun): every block forecast only from the cases filed in the half-year
before it, as the first block had to be. The overrun returns in every block, 0.49 to 0.63 over at r 0.8 (model 81%,
baseline 84% on 263 cases): the early overrun is a past holding only the cases that finished quickly.

### The window

The window (window.txt): forecast leave-one-out, so the long cases are in the past, both are calibrated and level (42%
each, 0.23 and 0.22 over at r 0.8), against 57% and 53% forward with 0.40-0.42; forward the overrun falls by third of
the folds (0.51, 0.41, 0.30) as the past fills. Forecasting during progress leave-one-out
(unfolding-duration-paired-others.txt, rerun 2026-12-07): the whole case given the days spent closer after one step
(259 against 207, p 0.02), level after two, the steps closer after three (85 against 46, p < 0.001) and ahead after
four (46% against 68%) and five (36% against 75%, 20 against 5), both near calibrated (0.08-0.30). So the courts' forward loss after one and two steps is partly the window, and
the steps' lead returns late in a case.

### Running steps as at least this long

Each step running at a fold's start entered its past at least as long as it had run, its value drawn from the step's
ended values that long or longer (simulation/running_bound.py; forward-combined.txt, arms declared in advance), on
the 379 cases every arm forecast: the model 57% to 47% (ratio error 77% to 65%, 0.40 to 0.26 over at r 0.8), ahead of
the baseline's 53%. Calibrated on earlier folds as well, no further gain (48%); the baseline calibrated alike 50%
(ratio error 63% against the model's 64%), the model closer on 209 cases against 168 (p 0.04). Given running cases as a
lower bound too (simulation/baseline_bound.py, baseline-bound.txt: each case begun before the half-year and not
finished entering the baseline's past at least as long as it had run), the baseline reaches 50% (ratio error 63%,
0.28 over at r 0.8) against the bounded model's 47% (65%, 0.26), closer in 186 cases against 172 (p 0.49): level.
The courts' forward gain was the bound, open to either forecast, not the steps.

Each against itself: the model's bounded median closer than as is in 224 cases against 152 (p < 0.001), the
baseline's in 178 against 153 (p 0.19). During progress (simulation/bound_paired.py, bound-paired-duration.txt):
after one step 56% to 47% (closer in 275 against 182), after two 81% to 55% (185 against 87), both p < 0.001; later
level. Capped, a running step counted only while it has run no longer than its step's 90th percentile (-cap files):
the model 51% (0.32 over at r 0.8) against the baseline's 50% (0.32), level (164 against 178); during progress 49%
and 61% after one and two steps, closer than as is in 274 against 177 and 195 against 78. The cap keeps the gain,
a little less calibrated. Proper scores with both bounded (proper-scores-both.txt): level, pinball loss just the
model's (0.25 against 0.26), capped clearly (0.26 against 0.28). The cap files' headers count the running cases
before the cap.

The capped bound is the one rule (2026-12-09; see EVIDENCE). The Kaplan-Meier fill (-km): a little further, 47%
each, 0.25 over at r 0.8, level with the baseline (180 against 185); during progress after two steps 52% against the
draw's 55%, closer than it in 156 against 101. The past settled (settled.txt, 364 cases): 0.38 to 0.32 over at r
0.8, the model 53% against the baseline's 50%, the baseline closer in 190 against 152 (p 0.05).

The selection as known at filing (simulation/at_filing.py, baseline-bound-cap-filed.txt, 2026-12-09; 8,685 of
14,958 cases grew after it), both arms under the rule: the model 98% against the baseline's 55%, closer in 99
against 285, pinball 0.42 against 0.30. Level on the cases of two steps, which do not grow (49% each), the model
further behind the more a case grew (four steps 237% against 49%; where-level-cap-filed.txt).

Re-forecast as the selection grows (simulation/as_known.py, as-known-duration-cap.txt, 2026-12-09): the baseline
ahead at filing (246 against 195), the model after one step (299 against 137), level after two to four.

### The judges

The judges (scales-judges.txt; the judge closing the case as the agent, through simulation.added_downstream and
downstream). District judges are assigned at random, so differences between them are not the cases'. Settlement
conferences (13,406 cases, like cases compared): the quarter of judges holding them least 5 points below like cases,
the most 35 above, persistent between halves (0.72), 7.4% of the variation; motions to dismiss ruled at the judge's own
pace (14.7% of the variation, persistent 0.61, against the model's forecast, 2026-12-07), though knowing the judge
does not sharpen that forecast (83% either way); whether a motion to dismiss or for summary judgment is filed, under
1%; the defendant's answer barely (1.0%, 13 shuffles of 200 as high, not persistent). The closing judge included
magistrates where the parties consented, not assigned at random. On district judges alone, rerun
(scales-district.txt; the 12 magistrates' cases and the 1,531 reassigned left out, 13,137 cases, 38 judges with 20 or
more): settlement conferences 4.0% of the variation (no shuffle of 200 as high), persistent (0.76), the quarter of
judges holding them most 20 points above like cases, the least 5 below; rulings on dismissal at the judge's own pace,
17.4% of the variation, persistent 0.69; the answer 0.8%, within chance (61 of 200 shuffles as high). With assignment
at random, the judges' own effects.

### The spread around the forecast

The spread around the forecast (simulation/modality.py, modality.txt; each step's log errors, leave-one-out on 400
cases, tested for a second mode holding 5% or more of the records): all nine steps unimodal in every setting. Before
the rerun the ruling on a motion to dismiss had one with nothing accounted for (25% of cases ruled far sooner),
gone with the descriptors.

### Steps that wait on others

When a step that waits on others is ready (converging-duration.txt, rerun 2026-12-07): 7,517 steps with two or more
predecessors; the model, sampling each path, about as accurate as each step at its median (37% against 38%), both too
early, the more so the more paths converge (0.26 over at r 0.8 with two, 0.48 with four, 0.59 with six). A contested case is slow on
every track at once, and nothing in the data says which cases are.

### What the upstream agent adds downstream

What the plaintiff's lawyer adds downstream (added-downstream.txt, the complaint sections, rerun 2026-11-28 on 14,947
cases, 109 lawyers with 20 or more), like case types compared: a motion to dismiss 5.0% of the variation between
lawyers, no shuffle of 200 as high, rank correlation between halves 0.30, cases with one 490 days against 268; a
settlement conference 7.0%, none of 200 as high, 0.42, 591 days against 275; summary judgment 2.1%, 1 of 200 as high,
0.27, 915 days against 269.

### Forecasting during progress

Forecasting during progress: the days still to come after k steps done, 500 cases
(unfolding-duration-paired.txt, rerun 2026-12-07), each checkpoint on the cases every arm forecast. Each cell:
typical error (over at r 0.8).

| Steps done | n | Model | Adjusted by the case's own record | Baseline | Closer: model / baseline |
|---|---|---|---|---|---|
| 1 | 399 | 56% (0.39) | 56% (0.39) | 55% (0.42) | 151 / 204 (44 tied, p 0.006) |
| 2 | 215 | 82% (0.49) | 89% (0.47) | 64% (0.50) | 91 / 122 (p 0.04) |
| 3 | 69 | 72% (0.30) | 80% (0.30) | 80% (0.43) | 38 / 31 |
| 4 | 14 | 73% (0.43) | 74% (0.43) | 72% (0.50) | 8 / 6 |

The baseline is the closer after one and two steps, and level after.

### Time elapsed in forecasting during progress

Time elapsed in forecasting during progress (unfolding-duration-dependent-paired.txt, rerun 2026-12-07, 1,500 cases):
each step still to do forecast as depending on the time spent before it is level with the model after one step (57%
each) and worse after (after two 84% against 81%, after three 74% against 65%).

### The project's own record

The case's own record so far (own-record.txt, 500 cases): how far its done steps ran over their forecasts carried
into the rest by a share fitted on the cases begun before it (20 or more). After one step the record reads even in
every case, so even taken in full it leaves the forecast as it was; after two a share of 0.61 fitted (rerun
2026-12-07), the error 82% against the model's 81%, closer than a placebo in 130 against 126; after three worse than
the model case by case (further in 30 against 13, p 0.01), not than the placebo (41 against 38). At a time into the
case instead of after k steps (own-record.txt, scales-time, every case, steps overlapping included): at the median
case's span 159% against the model's 165% and a placebo's 167%, but level case by case with both (closer than the
model in 185 against 170, than the placebo in 205 against 212). The record carries nothing.

### Criteria on performance, newcomers set aside and placebos

Floors set at the cut, everything read through the model (floors.txt, 2026-12-07; duration, 9 steps, 4,000
second-half steps done by one agent, against the model's forecast, which already reads the kind of case, so
floors-like.txt is the same): the r 0.8 floor admits 1.05 times the forecast and 0.21 over its r 0.8, against 1.13
and 0.28; the level floor quicker (1.01 against 1.22) but barely fewer overruns (0.23 against 0.26). The experience
floor gains nothing.

### Deviations, the certain overruns set aside

With half a case's steps done (claims.txt; 451 cases, 43% overrunning): the summed flag followed by an overrun 86% of
the time; leaving out the 53 already past the whole's r 0.8 (398, 35% overrunning), 75%, a single step's 72%, each
catching a third of overruns. The warning holds. Earlier, at a third of the steps (274 cases, 53% overrunning): a
flag followed by an overrun 74% of the time, catching 24%.

### Allocation from the trace, read back

Each second-half job done by one agent alone, the eligible at the cut (5 or more executions, the model's count)
ranked by the model's forecast in each one's context (allocation.txt, 2026-12-07; 1,500 jobs drawn, 1,011 scored):
the top pick did 18, 0.98 times the model's forecast against the others' 1.04; within like cases 1.13 times, quicker
in 2 of 4 groups; 33 of 50 placebo picks as quick, the interval resampling 88 agents 0.79 to 2.41. The pick read at r
0.8 did 23 jobs, 1.37 times the forecast. Nothing shown: the gain before (0.52 times, against like cases' medians)
does not hold against the model's forecast.

### Contracts over the eligible agents

89% either way (contracts-eligible.txt; 773 jobs); with a floor of five, 90% against 92%, closer on 75, further on 91.

### Contracts re-issued after extension

Each job's contract from the selection known when the job began against the contract re-offered from the grown one
(reissue.txt, rerun 2026-12-07 with the model's own test of extension, through a job's steps, their instances,
inputs or outputs; 500 cases, 1,333 jobs): the grown selection touched 413 (31%); there the original contract runs
over its r 0.8 in 0.55, the re-issued in 0.38, closer in 86 of 411; the plaintiff's attorney 0.59 to 0.45 (284), the
defence attorney 0.49 to 0.21 (111). The typical error is unreadable either way (infinite, forecasts of zero days).

### A job's steps added up

Jobs of two or more steps (jobs-duration.txt, 2026-12-07; 300 jobs): added as unrelated, over at r 0.8 in 0.36,
typical error 44%; as if they ran long together, 0.34 and 47%; both too narrow, the courts' forward overrun (Forecasting during progress).
With the steps running at each fold's start counted at least as long as they had run (jobs-duration-bounded.txt,
2026-12-08, 347 jobs): 0.32, 41%; each job's contract (contracts-bounded.txt, 773 jobs) 0.28 against 0.32, 81%
against 89%. The steps lengthen year on year (drift.txt: 0.87 of their usual value in 2015 to 1.24 in 2020, rank
correlation +0.10), so a past of earlier years runs short even with the running steps counted. Weighting recent
cases more, with the running steps counted (fit-recency-bounded.txt, 2026-12-08, 379 cases, whole case): 47% either
way, 0.28 over at r 0.8 against 0.26; the drift too gentle for recency to take up. What remains is likely the bound
itself, a running step's value drawn from the steps already ended, still the shorter.

### Attribution within the week and like cases

Each step done by one agent, as a ratio to the model's forecast of it, against its cell's median, the same ISO week
and kind of case (within-week.txt, 2026-12-07; 200 shuffles within cells). District judges, assigned at random: 2.8%
of the variation between them, beyond every shuffle, their order holding across the halves weakly (+0.32 on 33,
shuffled -0.00, 13 shuffles of 200 as high), their medians within 2% of their cells' (1.00-1.02): judges differ, by
very little. Magistrate judges 16% between them (+0.06); defence attorneys 39% (+0.55 on 5, 45 shuffles of 194
reaching it); plaintiffs' attorneys 70%, within the shuffles (96 of 200), too few in both halves.

### Checks on chance (2026-12-05)

- Deviations, clean (claims.txt): the outcome the steps still to come over their own r 0.8; half done, a flag followed
  34% of the time against a 32% base; a third done, 64% against 52%. Weak at half-way, some warning earlier.
- Criteria (floors.txt, 2026-12-07): the r 0.8 floor +0.07, 1 placebo draw of 50 as high, +0.02 to +0.11 resampling
  agents (44 and 42); the level floor +0.02 (10 draws) and the experience floor +0.01 (7 draws), not shown. Against
  the agent's own forecast (2026-12-08): every floor -0.02 to +0.00, none.
- Persistence within the week (within-week.txt, 2026-12-07): district judges +0.32 on 33, 13 of 200 shuffles as high
  (p about 0.07, +0.43 and p 0.03 before), not shown; defence attorneys +0.55 on 5, 45 of 194, and magistrate judges
  +0.06 on 6, 90 of 200, not shown.

### Working time against elapsed time

Each step's days read as working days, weekends out (simulation/working_time.py, working-time.txt, 2026-12-08;
1,000 steps with one record, 1% dated at a weekend): level, 50% either way, every step within a point. The filings
are dated by day, so taking weekends out barely moves them.

### Running steps counted in the other forward tests

The steps running at each cut counted at least as long as they had run (simulation/running_bound.py, 2026-12-08):

- During progress (unfolding-duration-paired-bounded.txt, 500 cases): after one step 56% to 49%, 0.39 to 0.28 over
  at r 0.8; after two 82% to 57% (0.49 to 0.36); after three 72% to 68% (0.30 to 0.19).
- The learning curve forward, at the full past (learning-curve-bounded.txt): 49% to 43%, 0.37 to 0.25.
- The case's own record (own-record-bounded.txt): the share that carries after two steps 0.51 to 0.30; no gain over
  the model either way.
- Floors (floors-bounded.txt): the experience floor +0.03 against everyone's forecast (no placebo of 50 as high),
  +0.01 against the agent's (6 of 50); the level and r 0.8 floors none.

### Less history needed, with every categorical descriptor

The learning curve forward, the running steps capped, with every categorical descriptor read, adding class action and
sub-category to those read already (learning-curve-bounded-cap-categorical.txt, 2026-12-09; 200 cases, two draws of
10 past cases each, against all 3,780).

- From 10: the model forecasts 98 of 400, the reference class 85, as before; on the 85, 53% (0.58 over at r 0.8)
  against 57% (0.59), as before.
- From all: the model 192 of 200, the reference class 175; on the 175, 44% (0.31) against 47% (0.38); before
  (learning-curve-bounded.txt, uncapped) 43% (0.25) against 47% (0.38).

The two added descriptors change nothing from 10; from all, within the cap's difference.

Capped without them (learning-curve-bounded-cap.txt): the same figures, so they change nothing. With every categorical
descriptor given the fallback, each dropped where its value has no past, the reference class's where fewer than 20
match (learning-curve-bounded-cap-categorical-fallback.txt): from 10, the model 308 of 400, the reference class 278;
on the 278, 85% (0.65) against 64% (0.51). From all, 200 and 193; on the 193, 44% (0.31) against 49% (0.38). The
fallback forecasts many more cases from 10, the model behind on them; from all, the same errors on more cases.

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
