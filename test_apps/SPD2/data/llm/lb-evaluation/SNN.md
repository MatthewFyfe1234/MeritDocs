# Open LLM Leaderboard, its evaluation: tests for the SNN paper

One question each, on the leaderboard's requests and runs (RATIONALE.md; data/llm/CLAIMS.md 6 to 15). Written
2026-12-29, before any run.

## Predictions

1. A step's time from the need (`descriptors lb-evaluation metric=minutes`): at Evaluation, the model's typical error
   against the step's plain median. Pass if a fifth or more below. Expected to pass by far: a run's time scales with
   the model's parameters.
2. The run's own floor (`noise_floor lb-evaluation minutes repeats step=evaluation run=evaluation-minutes-plain`):
   re-runs of one job, their spread as the floor of a forecast of the run's time, against the evaluation's typical
   ratio error at Evaluation. Pass if twice its floor or more. Expected to pass: re-runs differ by the cluster's
   state, a tenth or so, the forecast more.
3. Failure forecast (`categorical lb-evaluation failed evaluation:yes`): the Brier score against the base rate, on
   the time folds. Pass if below, its interval below. Expected to pass, a small skill: failures gather in new
   architectures, adapters and quantised precisions.
4. Rework (`categorical lb-evaluation failed evaluation:yes uses=<all but failed before>`): 3 without the requests
   failed before. Pass if 3's Brier score is below this one's. Expected to pass: a model failing once fails again
   for the same cause.
5. The harness as a tool (`prospecting lbeval-tools`): each step forecast in the harness's version as context
   against none, and against the calendar month. Pass if below both, each interval below zero. Expected not to pass
   against the month: the versions follow one another in time.
6. The GPUs as a tool (the same run): pass if below none, its interval below zero. Expected to pass where the GPUs
   are named: fewer or older GPUs run longer.
7. The hour as a condition (`prospecting lbeval-hour`): pass if below none and both placebos, each interval below
   zero. Expected not to pass: the cluster runs around the clock.
8. Load on the queue (`prospecting lbeval-load`): how many requests were waiting, in thirds, as context. Pass if
   below none, its interval below zero. Expected to pass: the wait is the backlog.
9. The pipeline accumulated (the run of 1): the project's minutes, queue then run, forecast step by step against the
   whole forecast at once (the baseline). Pass if the model's typical error is a tenth or more below the baseline's.
   Expected to pass: the queue and the run have different drivers, the backlog and the model's size.

Added 2026-12-29, after 1, 3, 4 and 9's results, before any run of it. "Failed before" rebuilt as a category: none
5,786, once 147, more 9.

10. Rework, readable (`categorical lb-evaluation failed evaluation:yes`, with and without `model.failed before`): 4
    again. Same pass mark. Expected not to pass: 3 showed no skill at all, and 156 requests with a failure before
    are too few to move a Brier score over 500.

Added 2026-12-31, after 10's result, before any run of it.

11. Rework, in time (`lbeval_rework`): every request in order of submission, forecast from the requests whose
    evaluation had ended by then: the share failing in the 30 days before (the period's rate), and for a request
    whose model failed before, the share failing among earlier such requests, held towards the period's rate as if 5
    more. No folds. Pass if the Brier score with "failed before" is below the period's rate alone, its interval
    below zero. Beside, the period's rate against the share failing over all the past. Expected to pass: 65% of
    requests fail after one failure, 22% after none.

## Results

### 1. A step's time from the need

Not passed. At Evaluation the model's typical error is 35% with the descriptors, 30% without, the plain median 30%
(500 projects, descriptors.txt). Parameters do rank the run's time (rank correlation 0.73 over 4,421 runs), but the
cluster's speed moved over time: fitted on the earlier 60% of runs, a log fit on parameters errs 67% on the later
runs, the earlier median 29%.

### 3. Failure forecast

Not passed. Brier 0.204 against the base rate's 0.203 (24% failed). The calibration runs backwards: requests forecast
at 1% failed 34% of the time.

### 4. Rework

Cannot be read: identical to 3 to the third decimal. "Failed before" is a count, and a categorical metric's forecast
reads only categorical descriptors (forecasting.distribution), so it never entered. My design fault; to ask it, the
count would need to be a category (none, once, more).

### 9. The pipeline accumulated

Not passed. Whole project, model 95% against the baseline's 92% (descriptors off, 416 projects); 95% against 97% with
them (319). The queue sets it: its typical error is 99% at both, the run's 30%.

### 10. Rework, readable: not passed, as expected

With "failed before" a category, Brier 0.204 with it and without, skill −0.01 against the base rate. The 156 requests
with a failure before move the calibration's lowest band a little (took 0.30 against 0.34), nothing more. On the time
folds, which models fail is not foreseen from the request.

The failures counted by two months (prospectingclaude/lbeval-failures.txt, 1,401 of 5,964): from 13% to 40% by period
(July 2024 40%, March 2025 39%), not a steady share. A request whose model failed before fails 65% of the time after
one failure and 78% after more (9), against 22% after none. The failures cluster in periods and on models that failed
before, which the time folds' base rate and the category's 156 requests leave the forecast unable to use.

### 11. Rework, in time (`lbeval_rework`): passed

Run 2026-12-31, 5,941 requests in order, 1,401 failed. Brier: the past's rate 0.1895, the period's 0.1827, with
rework 0.1786; with rework less the period's −0.0040 (−0.0054 to −0.0026), the period's less the past's −0.0068
(−0.0086 to −0.0050). On the 156 requests whose model failed before (65% failing), 0.404 to 0.250, forecast at 57%.
Read in time, with the period's rate and the model's own past failures, rework is foreseen: a model failing once
fails again.
