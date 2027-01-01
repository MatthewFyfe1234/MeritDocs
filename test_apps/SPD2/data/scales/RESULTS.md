# Courts (SCALES): forecasting results

Duration, days, on the master with service on the defendant. Forward folds of six months by filing, 2015 to 2017, cases
filed from 2018 left out of testing (those still open lack their longest), 500 cases tested in all, each forecast from
the records ended before its half-year. Typical error: the median of |actual - forecast| / forecast at r 0.5. Over: the
share over the forecast at r, against 1 - r. Figures are from the runs of 2026-12-16 and 17, but for Transfer. Outputs
are in prospectingclaude/, or in data/prospectingclaude/ where one file holds every source.

## Whole project, against the whole-project baseline

| | Model | Baseline |
|---|---|---|
| Typical error | 56% | 54% |
| Ratio error (over and under alike) | 72% | 75% |
| Over at r 0.5 (nominal 0.50) | 0.64 | 0.60 |
| Over at r 0.8 (nominal 0.20) | 0.38 | 0.42 |
| Over at r 0.9 (nominal 0.10) | 0.27 | 0.35 |

From evaluation-duration.json, on the 346 cases both forecast (the model 446). Pinball loss 0.28 against 0.31, clear of chance (proper-scores.txt).

- On every case, no sample (evaluation-duration-every.json, the 6,044 both forecast, the model 7,123 of 7,781): 56%
  against 55%, ratio error 74% against 72%, over at r 0.8 0.40 against 0.43.
- The overrun is the short history (window.txt): leave-one-out both are calibrated and level, 45% against 46% (0.23
  over at r 0.8 each); forward, the model's falls by third of the folds (0.46, 0.41, 0.31) as the past fills. With
  every block forecast only from the half-year before it, it returns in every block, 0.48 to 0.65 (scales-history.txt,
  the model 78%, the baseline 77% on 235 cases).
- The past of finished cases only (finished-only.txt, 370 cases): the model 54%, 53% from every ended step, the
  baseline 53%.
- A regression on the whole case (flat-baseline.txt, 446 cases): 54% against the model's 56%, level case by case (the
  model closer in 216 against 230, p 0.54).
- Descriptors (descriptors-kinds.txt, 446 cases): all 56%, categorical alone 56%, numerical alone and none 58%.
- The whole-case baseline's reference class (scales-reference.txt): the case type alone 95%; at filing (case type,
  origin, jury demand, pro se) 72%; the nodes, read from the docket as the case unfolds, 58%; both 53%. 23 points known
  at filing, the rest look-ahead. The model 55-59% throughout.

## Steps, against the plain median of the step's past records

| Step | n | Model / plain | Over at r 0.5 / 0.8 |
|---|---|---|---|
| Serve the defendant | 324 | 70% / 71% | 0.43 / 0.19 |
| Answer | 233 | 47% / 50% | 0.56 / 0.32 |
| Motion to dismiss | 134 | 35% / 38% | 0.58 / 0.29 |
| Response to it | 66 | 22% / 24% | 0.60 / 0.27 |
| Ruling on it | 65 | 82% / 72% | 0.63 / 0.37 |
| Settlement conference | 79 | 83% / 72% | 0.69 / 0.56 |
| Summary judgment motion | 37 | 42% / 59% | 0.73 / 0.36 |
| Response to it | 21 | 35% / 38% | 1.00 / 0.67 |
| Reply | 13 | too few past records to forecast | |
| Ruling on it | 26 | 243% / 147% | 1.00 / 0.71 |
| Close | 500 | 78% / 79% | 0.63 / 0.39 |
| Complaint | 500 | 0 by construction | |

The summary judgment motion gains; its ruling (26 cases) is far worse. Service is calibrated but varies widely around
a median of 7 days. The answer is counted from service where the docket dates it.

The rulings as a categorical metric, on the case descriptors with the step's base rate mixed in where few cases match
(categorical.txt): dismissal granted in 66% of 327 cases, Brier skill +0.03 against the base rate; summary judgment
granted in 81% of 63, +0.02. Level with the base rate.

## Context

With the fallback, on the 400 cases every run forecast (scales-contexts.txt): load 71% (0.53 over at r 0.8), US
holidays 56%, the last 90 days 55%, time elapsed 54%, none 54% (0.43). None adds.

The weekday and month each step became ready, against a placebo run alike (tally.txt): each ahead at 4 of 5 steps, its
placebo at 1.

The parties at filing (new-descriptors.txt, leave-one-out, 497 cases): 48% now, with the plaintiffs counted 48%, the
defendants 47%, the amount demanded 48%, all three 48%. None adds: the case type, origin, jury demand and pro se
plaintiff already carry it.

## Executors

The judge's own past records against all judges' (executors-weighted.txt): pooled, own, and the two mixed with own's
share h / (h + k), best k shown; each arm on the same cases.

| Step | Judge's past records | Pooled | Own | Mixed | n |
|---|---|---|---|---|---|
| Close | 0-5 | 85% | 86% | 83% (k 5) | 482 |
| Close | 5-20 | 64% | 67% | 62% (k 5) | 416 |
| Close | 20-100 | 67% | 67% | 67% (k 5) | 173 |
| Motion-to-dismiss ruling | 0-5 | 92% | 96% | 92% (k 20) | 43 |

The judge's own records add next to nothing at any level.

Development and stability (executor-trends.txt, each month adjusted, against the model's forecast):

| Step | Judges | Per doubling of own experience (95% interval) | Getting quicker | Rank correlation, halves |
|---|---|---|---|---|
| Motion-to-dismiss ruling | 31 | -1.8% (-8.9% to +4.6%) | 55% | 0.78 (18 judges) |
| Summary-judgment ruling | 19 | -0.6% (-10.5% to +10.7%) | 53% | too few |
| Answer | 77 | +0.3% (-2.0% to +3.7%) | 44% | 0.81 (11) |
| Close | 51 | +1.8% (-0.0% to +3.4%) | 43% | 0.69 (38) |

The judge in the forecast (scales-judge_forecast.txt), on district judges' cases never reassigned (13,137 of 14,937, 43
judges, assigned at random), the judge as context at every step with the fallback, 451 cases: none 61%, the judge 60%,
the descriptors 61%, both 62% (0.40-0.47 over at r 0.8). The rulings, granted: no skill any way (dismissal 326 cases,
+0.00 to +0.02; summary judgment 55, none). The judge's effect is real (The judges) but too small, or too thinly
recorded per judge, to sharpen a forecast.

Continuing one's own work (handover.txt): a step after the agent's own takes 0.78 times one after another's, faster for
60% of 53 agents. An agent's level persists between halves weakly (+0.34), its steadiness does not (-0.10;
risk-model.txt, 27 agents).

## Transfer

From an earlier master, before service, with no output kept: to be rerun. A sparse case type forecast from steps shared
with the other types: 200 cases of the type tested, training on k other cases of the type and every case of the other
types. Each cell: typical error (over at r 0.8).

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

### Running steps as at least this long

Each step running at a fold's start entered the model's past at least as long as it had run, its value drawn from the
step's ended values that long or longer, and each running case the baseline's alike; capped, only while it has run no
longer than its 90th percentile; or filled by Kaplan-Meier. On the 346 cases every arm forecast, typical error (over at
r 0.8):

| | Model | Baseline | Closer: model / baseline |
|---|---|---|---|
| As is | 56% (0.38) | 54% (0.42) | |
| Bounded (baseline-bound.txt) | 48% (0.26) | 48% (0.29) | 153 / 183 (p 0.11) |
| Capped, the one rule (baseline-bound-cap.txt) | 48% (0.32) | 49% (0.33) | 171 / 163 (p 0.70) |
| Kaplan-Meier (baseline-bound-km.txt) | 45% (0.24) | 48% (0.26) | 157 / 181 (p 0.21) |
| The past settled (settled.txt, 327 cases) | 52% (0.31) | 52% (0.36) | 141 / 161 (p 0.27) |
| Bounded and calibrated on earlier folds (forward-combined.txt) | 48% (0.31) | 48% (0.32) | 191 / 153 (p 0.05) |

Counting the running cases brings the model closer than as is (199 against 143 bounded, 205 against 134 capped), and
the baseline given them too is level: the forward gain is the bound, open to either forecast, not the steps. On the
pinball loss the two are level bounded (0.25 against 0.26), the model just ahead capped (0.26 against 0.28;
proper-scores-both.txt). Weighting recent cases more as well (fit-recency-bounded.txt) changes nothing (47% against
48%).

### The selection as known

With the selection as it stood at filing (baseline-bound-cap-filed.txt, 412 cases), both arms capped: the model 104%
against the baseline's 57%, closer in 116 against 291. Level on the cases of two and three steps, the model further
behind the more a case grew (four steps 186% against 51%; where-level-cap-filed.txt).

Re-forecast as the selection grows (as-known-duration-cap.txt): the baseline ahead at filing (241 against 163), level
after one step, the model ahead after two (194 against 152, p 0.03), level after three.

Forecast from the root alone, before the course is known (at-start.txt, 142 cases): 69% against the baseline's 64%;
with the course known 59% against 62%.

What is selected next (next-nodes.txt): Brier skill +0.10 given the descriptors, +0.01 from the selection alone.

### The judges

The judge closing the case as the agent. District judges are assigned at random, so differences between them are not
the cases'. On district judges alone (scales-district.txt; the 12 magistrates' cases and the 1,531 reassigned left out,
13,137 cases, 38 judges with 20 or more):

| | Variation between judges | Shuffles as high, of 200 | Rank correlation, halves |
|---|---|---|---|
| A settlement conference held | 4.0% | 0 | 0.72 |
| A motion to dismiss filed | 0.5% | 2 | 0.00 |
| A motion for summary judgment filed | 0.6% | 0 | 0.47 |
| Days to rule on dismissal | 19.8% | 0 | 0.60 |
| Days to the conference | 8.1% | 0 | 0.36 |
| Days to close | 4.6% | 0 | 0.86 |
| Days to the answer | 0.7% | 98 | 0.03 |

The quarter of judges holding conferences most hold them 20 points above like cases, the least 5 below. Knowing the
judge does not sharpen the forecast of the ruling (85%, the same as without). With the magistrates included, who close cases
only where the parties consent, not at random (scales-judges.txt, 13,406 cases), conferences vary more (7.2%).

### What the upstream agent adds downstream

What the plaintiff's lawyer adds downstream, like case types compared (added-downstream.txt, 14,947 cases, 109 lawyers
with 20 or more): a motion to dismiss 5.0% of the variation between lawyers, no shuffle of 200 as high, rank
correlation between halves 0.30, cases with one 490 days against 268; a settlement conference 7.0%, none of 200 as
high, 0.42, 591 days against 275; summary judgment 2.1%, 1 of 200 as high, 0.27, 915 days against 269.

### The spread around the forecast

Each step's log errors, leave-one-out on up to 400 cases, tested for a second mode holding 5% or more of the records
(modality.txt): the answer has one, 23% answered around 21 days against 60 for the rest, which the descriptors do not
remove: the rule's two times, 21 days from service and 60 from a waiver. The reply on summary judgment has one that
goes with the descriptors (36%, 14 days against 54). The other nine steps have none.

### Steps that wait on others

When a step that waits on others is ready (converging-duration.txt, rerun 2026-12-30 on 3,000 cases): 4,498 steps
with two or more predecessors; the model, sampling each path, a little more accurate than each step at its median (47%
against 50%), both too early, the more so the more paths converge (0.24 over at r 0.8 with two, 0.42 with four, 0.52
with six). A contested case is slow
on every track at once, and nothing in the data says which cases are.

### A job's steps added up

Jobs of two or more steps, 1,000 cases: added as unrelated, 64% typical error, 0.25 over at r 0.8; as if they ran long
together, 67% and 0.24 (jobs-duration.txt, 820 jobs). The 72 jobs of three steps: 27% and 0.25. With the running steps
counted (jobs-duration-bounded.txt, 872 jobs): 57% and 0.23.

A shared factor fitted on the cases finished before each began is 0.00 (correlated.txt): the steps do not run long
together.

### Forecasting during progress

The days still to come after k steps done, the model against the whole case given the days spent, on the cases every arm
forecast; typical error (over at r 0.8).

| Steps done | Forward: model / baseline | Closer | Leave-one-out: model / baseline | Closer |
|---|---|---|---|---|
| 1 | 58% (0.38) / 56% (0.40) | 162 / 184 (p 0.26) | 50% (0.25) / 49% (0.23) | 206 / 248 (p 0.05) |
| 2 | 61% (0.39) / 59% (0.43) | 131 / 152 (p 0.23) | 49% (0.24) / 49% (0.22) | 175 / 189 (p 0.50) |
| 3 | 84% (0.48) / 77% (0.48) | 67 / 81 (p 0.29) | 63% (0.31) / 60% (0.22) | 104 / 111 (p 0.68) |
| 4 | 69% (0.28) / 90% (0.46) | 26 / 13 (p 0.05) | 56% (0.20) / 67% (0.22) | 58 / 31 (p 0.006) |
| 5 | 70% (0.38) / 90% (0.50) | 7 / 1 (p 0.07) | 28% (0.15) / 69% (0.36) | 26 / 7 (p 0.001) |

Forward in unfolding-duration-paired.txt, leave-one-out in unfolding-duration-paired-others.txt. Level until late, the
steps ahead from the fourth. On 1,500 cases forward (unfolding-duration-dependent-paired.txt) the lead after four is
clear (86 against 32, p < 0.001), and each step to come made to depend on the time spent before it is level, then worse
(97% against 71% after five).

With the running steps counted, the forward model is closer to the actual than without after each of the first three
steps (bound-paired-duration.txt): 58% to 49%, 61% to 48%, 79% to 65%, each p < 0.001; still level with the baseline
case by case (unfolding-duration-paired-bounded.txt).

### The project's own record

The case's own record so far (own-record.txt, 500 cases): how far its done steps ran over their forecasts carried
into the rest by a share fitted on up to 100 cases finished before its half-year began. After one step the record
reads even in every case. After two the share is 0.06, level with the model (closer in 153, further in 142) and with
a placebo, another case's record; after three 0.06 and after that none. At a time into the case instead of after k
steps (scales-time, steps overlapping included) the share is 0.00 throughout. With the running steps counted
(own-record-bounded.txt) the shares are 0.10 and 0.14 after two and three steps, again level (143 against 159, 62
against 84). The record does not carry.

### Criteria on performance, newcomers set aside and placebos

Floors set at the cut, everything read through the model (floors.txt; duration, 11 steps, 4,000 second-half steps done
by one agent, against the model's forecast, which already reads the kind of case, so floors-like.txt is the same). Over
at r 0.8, admitted against excluded:

| Floor | Admitted / excluded | Gap, agents resampled | Placebos as large, of 50 | Gap against the agent's own forecast |
|---|---|---|---|---|
| r 0.8 | 0.26 / 0.36 | +0.04 to +0.17 | 0 | +0.00 |
| Level | 0.29 / 0.34 | -0.04 to +0.13 | 2 | -0.01 |
| Experience | 0.30 / 0.33 | -0.01 to +0.08 | 3 | -0.01 |

The r 0.8 floor holds, but not once the forecast knows the agent. With the running steps counted (floors-bounded.txt):
experience +0.05 (none as high), level +0.05 (3), r 0.8 +0.04 (4).

### Deviations

With half a case's steps done (claims.txt; 446 cases, 43% overrunning): a flag followed by an overrun 72% of the time,
catching a third of overruns; leaving out the 21 already past the whole's r 0.8 (40% overrunning), 62-63%. With the
outcome the steps still to come over their own r 0.8, half done 40-41% against a 38% base, a third done 62% against
46%, raised on 6%: weak at half-way, some warning earlier on few cases.

### Allocation from the trace, read back

Each second-half job done by one agent alone, the eligible at the cut ranked by the model's forecast in each one's
context (allocation.txt, 889 jobs scored): the top pick did 37, 1.11 times the model's forecast and 0.24 over its r 0.8,
against the others' 1.31 and 0.35; within like cases 0.79 times, 11 of 50 placebo picks as quick, the interval
resampling 111 agents 0.49 to 1.34. Nothing shown beyond chance.

### Contracts

Each job's contract from everyone's first-half records against what its holder did (contracts.txt, 766 jobs in 300
cases): 60% typical error, 0.26 over at r 0.8; with the running steps counted 57% and 0.22 (contracts-bounded.txt).

| Job | n | Everyone's | Over at r 0.8 | Eligible agents', five records or more |
|---|---|---|---|---|
| Defence attorney | 151 | 32% | 0.14 | 33% |
| District judge | 293 | 57% | 0.25 | 58% |
| Magistrate judge | 28 | 48% | 0.32 | 50% |
| Plaintiff's attorney | 294 | 100% | 0.32 | 117% |

From the eligible agents' records with no floor, the same (contracts-eligible.txt); with a floor of five, 65%, closer on
104 and further on 139 (contracts-eligible-floor5.txt): worse.

Re-issued after extension (reissue.txt, 1,334 jobs): the grown selection touched 531 (40%); there the original contract
runs over its r 0.8 in 0.77, the re-issued in 0.24, at 69% typical error, closer in 288 of 529. The plaintiff's
attorney 0.86 to 0.24 (403), the defence attorney 0.49 to 0.22 (111).

### Attribution within the week and like cases

Each step done by one agent, as a ratio to the model's forecast of it, against its cell's median, the same ISO week
and kind of case (within-week.txt; 200 shuffles within cells):

| Job | Variation between agents | Shuffles as high | Rank correlation, halves |
|---|---|---|---|
| Plaintiff's attorney | 29.7% | 0 | +0.68 on 24 (none of 200 as high) |
| District judge | 2.6% | 0 | +0.41 on 28 (10 of 200) |
| Magistrate judge | 21.1% | 0 | too few |
| Defence attorney | 41.2% | 9 | too few |

District judges, assigned at random, differ by very little, their medians within 2% of their cells'.

### Working time against elapsed time

Each step's days read as working days, weekends out (working-time.txt; 1,000 steps with one record, 2% dated at a
weekend): level, 54% either way, every step within a point.

### Drift and the year

The steps lengthen year on year against their own medians (drift.txt): 0.88 times in 2015 to 1.22 in 2020, rank
correlation +0.07 (+0.06 to +0.09). A past of earlier years so runs short even with the running steps counted.

### Less history needed

The learning curve forward, 200 cases, two draws at each size, typical error (over at r 0.8), the model against the
reference class on the cases both forecast.

| Past cases | As read (learning-curve.txt) | With the fallback, capped |
|---|---|---|
| 10 | 58% (0.62) / 61% (0.66), 60 of 400 both | 92% (0.63) / 87% (0.65), 250 of 400 |
| 30 | 50% (0.31) / 63% (0.52) | 63% (0.48) / 59% (0.45) |
| 100 | 59% (0.51) / 57% (0.48) | 58% (0.53) / 48% (0.41) |
| 300 | 57% (0.40) / 51% (0.41) | 53% (0.41) / 51% (0.39) |
| 1,000 | 50% (0.38) / 47% (0.38) | 50% (0.40) / 47% (0.37) |
| 3,000 | 50% (0.36) / 49% (0.38) | 48% (0.38) / 49% (0.37) |
| All 3,780 | 48% (0.37) / 47% (0.37) | 45% (0.31) / 47% (0.36) |

With the running steps counted the model from all is 44% (0.25), capped 46% (0.31). Reading every categorical descriptor
(class action and sub-category added) changes nothing. The fallback, dropping each where its value has no past and the
reference class's where fewer than 20 match (learning-curve-bounded-cap-categorical-fallback.txt), forecasts many more
cases, 308 of 400 from 10 against 78, no closer than the reference class.

### The arcs

The master's arcs (master-sensitivity.txt, 272 cases): 64% as built, with a reasoned arc dropped, and with each job one
step. The forecast does not turn on the arcs.

Of the cases whose derived process holds an arc's source step, the share holding its target too, and of those the
cases with no step they derived between the two ends, which alone moved along the arc (arc-use.txt, all 14,958 cases). A
case that skips the target does not follow the arc.

- Holding both ends, every arc has 81 cases or more. Moving along it with nothing between, the skips from the
  Complaint and Service to summary judgment rest on a handful (14 and 4 cases), and to settlement on few (45, 64);
  the arcs within a job that carry a product past a skipped step have none, as they should.
- The rules' arcs, with nothing between: Complaint → Serve the defendant 63% (4(c); the rest have no dated service);
  Motion for summary judgment → Response 49% (LR 56.1); Serve the defendant → Answer 42% (12(a)(1)(A); 48% holding
  both); Response → Reply 36% (LR 56.1); Ruling on the motion to dismiss → Answer 25% (12(a)(4)); Serve the defendant
  → Motion to dismiss 20% (12(b)); Answer → Motion for summary judgment 10% (56(b)).
- Of the 1,233 cases with a ruling on the motion to dismiss, 760 (62%) go straight to Close, the commonest move after
  it, the ruling passing on through the summary judgment ruling they skip, of the same job.

The rules set what may follow, not what must: but for the complaint and service, no rule's arc is followed by most of
the cases that could.

Against the order the arcs citing a rule set (order-scales.txt): in the trace none of 9,757 cases has a target begun on
an earlier day than its source. The departures are the 174 services the importer set aside as out of the rules' order
(RATIONALE.md): 55 dated before the complaint, 119 after a stage they come before.

### Answers against their deadline

The docket states the day an answer falls due when the summons or waiver is returned: 21 days from service, or 60 from
a waiver (FRCP 12(a)(1)(A)). On the cases with one due date and no motion to dismiss (rule-periods.txt), more time asked
only where the defendant moved for time to answer:

- No more time asked (1,972 cases): 65% answered by the day, 44% on it; 7% the day before, 4 in 100 or fewer on any
  other day. 30% came a week late or more.
- More time asked (1,236 cases): answered 27 days after the first due date at the median, most often 21 (16%) or 28
  (9%), the time given.
- So the answer is timed by the rule and the extensions, not by the work; what stays unknown is whether more time is
  asked.
- The due date itself as a descriptor of the Answer (scales-answer-due.txt; 7,531 of 9,366 served cases have one, 21
  days from service at the median, quartiles 21 and 24): on 199 answers 48% typical error against 47% without, 0.29
  over at r 0.8 against 0.32. It adds nothing, as almost every due date is the rule's 21 days, and it is known only once
  the defendant is served, after the filing the forecast is made at.

Service itself, due within 90 days of the complaint (FRCP 4(m), cases filed from 1 December 2015): kept in 97% of
7,664 cases, 7 days at the median, quartiles 3 and 16. Only cases whose service the docket dates, so none that failed
for want of it.

### Monitoring and the plan revised

20,498 steps that lasted their forecast median, read up to it (resets.txt): with a status hearing held, 0.43 over r 0.8
against 0.39 (+4 points, +2 to +5); with a hearing or date reset, 0.38 against 0.42 (−3, −4 to −2), at answer and close
alike, the summary judgment reply the exception (+18).

### The court's dates as terms

210 briefing terms (terms.txt; the base rate from terms already due before the fold): met 79%, the model's chance 58%,
Brier 0.348 against the base rate's 0.171 (skill −1.03). Met about as often whatever the chance: under 0.2 met 82%,
over 0.8 met 73%.

Why (terms-ratio.txt, 477 terms, the actual over the term, no forecast): 62% are filed on the due day exactly, 6% in
the 5% before it and 3% in the 5% after; 2.5% before half the term. Re-set terms are met on the day 71%. The brief is
filed at the deadline, whatever the work, so its time is the term, which a forecast blind to the term cannot give.
With the forecast held (terms.txt, "paced", 206 terms), the log actual moves with the log term at 0.94 (0.84 to 1.04),
the responses as first set 1.01: the term sets the time.

### Forecast again at the status hearing

595 steps with a status hearing held inside them, forecast again on its day (reforecast.txt): typical error at the
start 63% (over r 0.8 0.36), with the time elapsed known 39% (0.23), with the hearing known as well 40% (0.19), closer
than elapsed alone on 262 against 258 (p 0.90). The hearing adds to the calibration at close (0.17 against 0.24) but
not to the median; at the response to a motion to dismiss it moves every forecast the wrong way (21 of 21 further).
The three listed (reforecast.txt, cases) show why: the hearing scales the forecast by 0.88 to 1.02, small shifts,
each away from the actual, as the response is filed at its deadline, not by the hearing. The typical error moves only
36% to 39%: 21 small shifts all one way, not a large harm.

### The answer's second mode

The answer's spread around its forecast has a second mode, 21% to 23% of answers far quicker (median 21 days against
60) (modality-answer.txt). Read with the defendant's motion for more time to answer, or a waiver of service, the spread
is unimodal (bootstrap share 0.29, the placebo 0.30), and the factor tells the two sides apart (Cramer's V 0.37, no
shuffle as high); the agent does too (0.15, 1% of shuffles), the month not (0.15, 71%). The factor EVIDENCE.md named
accounts for the second mode.

### Holidays

5,976 steps, 4,177 spanning a federal holiday weekday (calendar-holidays.txt): within each step and quarter of the
span, each holiday weekday 1.10 times longer (correlation +0.35). As many ordinary weekdays drawn at random in each
year (20 draws) give 1.09 (+0.33), as high as the holidays in 2 of 20: a longer step spans more weekdays of any kind,
and the holidays add nothing beyond it.

## Reading

- Forward in time the model is level with the whole-case baseline, better on the pinball loss, and both run under: the
  past holds only the cases closed by then. Leave-one-out both are calibrated. Counting the running cases helps either.
- The steps beat their plain median at the motions and responses; the court's own rulings, the settlement conference
  and the close are hard to forecast.
- The judge adds nothing to a forecast, though judges, assigned at random, differ stably in how often they hold
  settlement conferences and how long they take to rule. They do not change with experience once the years are taken
  out.
- The court's timing follows its docket and its rules more than the judge.
- During progress the steps are level with the whole case given the time spent until late, and ahead from the fourth
  step.
