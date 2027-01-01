# Tablet batches (pharmaceutical): forecasting results

Hours at the press. Forward folds of three months, 500 of the 849 batches tested (468 forecast by both), each
forecast from the batches whose records ended before its block. Typical error: the median of |actual - forecast| / forecast at r 0.5. Over: the share over the forecast at r,
against 1 - r. Full output in evaluation-hours.json in prospectingclaude/.

## Whole project, against the whole-project baseline

The batch's own descriptors: product code, strength, tablets and whether it opens its campaign; the baseline on the
same.

| | Model | Baseline |
|---|---|---|
| Typical error | 5% | 5% |
| Ratio error (over and under alike) | 5% | 5% |
| Over at r 0.5 (nominal 0.50) | 0.49 | 0.49 |
| Over at r 0.8 (nominal 0.20) | 0.22 | 0.22 |
| Over at r 0.9 (nominal 0.10) | 0.14 | 0.15 |

On every batch, no sample (evaluation-hours-every.json, the 794 both forecast): 5% each, ratio error 5% each, over
at r 0.8 0.23 against 0.24.

Baseline forecast, each step from its own past records alone (no descriptors or context), accumulated along the
process (descriptors-off-hours.json, 500 forecast): 44%, over at r 0.5 / 0.8 / 0.9 0.65 / 0.20 / 0.11.


## Steps, against the plain median of the step's past records

| Step | n | Model / plain | Over at r 0.5 / 0.8 |
|---|---|---|---|
| Start-up | 500 | 19% / 20% | 0.54 / 0.25 |
| Production | 500 | 3% / 52% | 0.45 / 0.23 |

With the lots' results: start-up 33%, production 33%.

## Context

The weekday a step became ready (pharma-weekday.txt, rerun): no gain, the whole batch 5% with it and without,
calibration slightly worse (0.26 against 0.22 over at r 0.8; rerun 2026-12-17). Weekend stops do not show this way.
Weekday or weekend instead (pharma-coarse.txt), on the 468 batches every run forecast: 4% against 5%, calibration a
little worse (0.24). The
batch's place in its run of one product (domain-specific, pharma-campaign.txt, rerun): 5% against 4%; the last 90
days only: 6%.

## Executors

Not tested: no operator or press is recorded.

## Transfer

Product codes forecast from the other codes (pharma-transfer.txt), k of the code's own batches in training, each k
scored on the batches every arm forecast: the code's own five batches 3-5%, the other codes 4-31%; with thirty, 3-6%
against 5-25%. Codes 1 and 21 are forecast as well from the others (4-6%); code 15 is not, 25-38% from the others
against 2-4% from its own. Each product runs at its own press speed, so the others can miss one badly.

## Further tests

### The lots' laboratory results one at a time

On the build of 2026-11-27, when the lots' laboratory results were descriptors; the present build holds none, so this
cannot be rerun. Each added alone to the batch's descriptors (pharma-lab.txt, pharma-lab-waste.txt): each of the 16 makes the batch's time worse, 5% to 6-11%, through production, start-up unchanged (about 20%); and its
waste level or worse, 45-52% against 46%.

### Waste

Waste (pharma-waste.txt, rerun on the rebuild with the lots as materials): the whole batch 44% against the baseline's
47% (0.26 and 0.25 over at r 0.8); start-up waste 47% against the plain median's 52%, production waste 88% against 90%.

### Waste depending on the hours the step took

Waste depending on the hours the step took, through the model, leave-one-out (responses-pharma.txt, rerun on the
rebuild 2026-11-27, the plain median now leaving the batch's own cases out too; 930 of 936 batches, the 6 alone in
their product code, strength and campaign opening having no past batch to match), median absolute error in tablets:
start-up 1,648 with the hours against 1,958 on the descriptors alone and 2,512 for the plain median; production
worse with the hours (395 against 244, the plain median 237). All calibrated (0.22 over at r 0.8). Before the
rebuild 1,486, 1,811 and 2,493; production 295 against 215.

### The changeover

The changeover (pharma-changeover.txt, rerun), two descriptors known before a batch starts, the days since its product
last ran and the hours since the press's last batch: time level or worse (5-6%), waste 44-46% against 46-47%.

### The opening batch of a campaign

The opening batch of a campaign (pharma-opening.txt, rerun): start-up 0.99 hours against 0.74 (medians), start-up
waste 7,034 tablets against 4,466; the whole batch forecast 5% against 4%, over at r 0.8 0.25 against 0.21.

### Each context with and without the descriptors

The weekday with and without the descriptors (coupled-hours.txt, rerun on the rebuild): none 44%, the weekday 50%
(500 batches); the descriptors 5%, with the weekday 5% but over at r 0.8 0.26 against 0.22 (468). With the lots
materials, the weekday is set against the batch's own descriptors only, tied to them little (Cramer's V 0.10-0.17,
the product code most). No agents are recorded.

### The lot itself as context

The lot itself as context (testing/forecasting/material_context.py, material-context.txt; added 2026-11-28): each batch
draws one lot of each of four materials, so at each step the lot of each, with the fallback where fewer than 20 past
batches share it, against the lots shuffled among each step's batches and against the month (consecutive batches
share a lot within a campaign, so a lot is also a time). On the 468 batches every run forecast, press hours 5% with
none, 4-5% with each lot, 5-6% with their placebos, 5% with the month; waste 44% with none, 44-45% with each lot,
43-48% with the placebos, 46% with the month. No lot sharpens either forecast beyond its placebo or the month: a batch
forecast from the batches that drew the same lot does no better than from all of them.

### The spread around the forecast

The spread around the forecast (testing/forecasting/modality.py, modality.txt; each step's log errors, leave-one-out on 400
batches, tested for a second mode holding 5% or more of the records; rerun 2026-12-17): production has one with
nothing accounted for (22% of batches far shorter, 2.4 hours against 8.5), which the descriptors tell apart (Cramer's
V 0.88) and remove; with them production is unimodal, with or without the weekday. Start-up unimodal throughout.

### Forecasting during progress

Forecasting during progress (unfolding-hours-paired.txt, rerun 2026-12-07): after start-up, the production still to
come, 794 batches: model 19% (0.27 over at r 0.8) against the whole batch given the hours spent, 41% (0.17); the
model's median closer in 578 against 215 (p < 0.001). The whole-batch view, mid-course, matches batches only by having run at least as
long, losing the product and size that fix production's time.

### Progress read from the press's own count

Progress read from the press's own count (telemetry.txt, rerun): the production hours still to come at a quarter,
half and three quarters of the tablets made, from the press's rate so far against the model's step forecast given
the hours spent: 3% against 5%, 4% against 7%, 5% against 14%, calibrated (0.16-0.19 over at r 0.8 against
0.21-0.24), closer in 268, 284 and 327 of about 466 batches.

### Material quantity against its minimum

The tablets pressed (made and rejected) as the material a batch uses, forecast whole on the batch's descriptors,
its tablets to make taken as the minimum derivable from them (pharma-material.txt, evaluation-pressed.json; 936 batches,
468 forecast): typical error under 0.5% (the baseline likewise), over at r 0.8 0.09 (nominal 0.20; the baseline
0.19), so too wide. The forecast at r 0.5 sits at or above the minimum for 3 of 468 batches, at r 0.8 for 332. 851 of
936 batches press fewer tablets than the size, by up to about 4%: the size is not a minimum here but a nominal yield,
which the press falls short of, so the records below it are the rule, not tells. The test needs a source whose
minimum is a floor.

### Deviations, the certain overruns set aside

With half a batch's steps done (claims.txt, 2026-12-05; 468 batches, 22% overrunning): a flag followed by an overrun
73% of the time; leaving out the 45 already past the whole batch's r 0.8 (423, 13% overrunning), 54%, catching 61% of
overruns. The warning holds.

### Deviations, clean (2026-12-05)

With the outcome the production still to come over its own r 0.8, no flagged step inside it (claims.txt): a start-up
over its r 0.8 followed 21% of the time against a 25% base. The warning's 54% counted the start-up in its own
outcome: no warning ahead of time shown.

### Working time against elapsed time

A check: each step's hours read on weekdays, weekends out (testing/forecasting/working_time.py, working-time.txt,
2026-12-08; 1,000 steps with one record, 6% starting at a weekend): level, 9% against 10%, as for a line running
round the clock.

### Running steps as at least this long

Each step running at a quarter's start entered the model's past at least as long as it had run
(simulation/running_bound.py, running-bound.txt, 2026-12-08; contexts off, 468 batches, 0 to 3 added a quarter):
unchanged, 5% and 0.22 over at r 0.8 either way. Likewise during progress (unfolding-hours-paired-bounded.txt, 19%,
0.27 either way) and the learning curve forward (learning-curve-bounded.txt, 5%). No batch is running at a quarter's
start for the baseline (baseline-bound.txt): both 5% and 0.22, level (198 against 225, p 0.21), and during progress
no forecast changes (bound-paired-hours.txt). Under the one rule, capped, and with the past settled
(baseline-bound-cap.txt, settled.txt, 2026-12-09): the same, level.

### Less history needed, with every categorical descriptor

Code, opens campaign and strength are read already (learning-curve-bounded-cap-categorical.txt, 2026-12-09): as
before. From 10, both forecast 287 of 400, 6% (0.40 over at r 0.8) against 15% (0.43); from all, 5% (0.19) against
5% (0.18).

### The material's certificate

1,005 batches, 64 failing on quality (certificate.txt): a lot at its product's tail of any of the 16 tests marks no more
failures than the rest (p 0.07 to 0.98 against the lots shuffled).

### Corrective action

A new running speed held a minute within the first hour of production, on 4 of 1,005 batches (control-foretell.txt,
control-follow.txt): too few, whether against the quality result or against a start-up running past its r 0.8 forecast
(196 of 930).

A new fill or compression force held for six readings in the first hour is common (fill 617 of 1,005 batches,
compression 396; control-*-fill.txt, control-*-compression.txt). Within products, a start-up past its r 0.8 forecast
is followed by a correction no more often than one within it (fill −0.028, compression +0.044), and corrected batches
fail on quality no less (+0.028, −0.002), their dissolution within a quarter point (−0.21, +0.22). Nothing either way.
Counting only changes over 2% (control-*-0.02.txt): fill changes are small (quartiles 0.4% to 0.7%, 6% over 2%, 102
batches corrected), compression's not (1.7% to 2.3%, 53% over 2%, 196). The same nothing: past r 0.8 followed by a
correction +0.005 and −0.024, quality +0.003 and −0.009, dissolution +0.46 and +0.95 points.

## Reading

- The batch's planned size, product and strength fix its production time almost exactly (3% against 53% for the
  plain median): a press runs a product at a set speed.
- The model and the whole batch are level (5% each), as they should be where every batch has the same two steps.
- The lots' laboratory results, added as numerical descriptors to a straight-line fit, make both forecasts much worse
  (5% to 20% and 29%): too many inputs for the batches in each product's group. Whether any one of them carries
  information is being tested one at a time: none so far.
- The opening batch of a campaign is where the forecast misses most: the changeover's start-up and waste.
- Calibration near nominal (0.22 over at r 0.8); the long tail is the weekend and holiday stops.
