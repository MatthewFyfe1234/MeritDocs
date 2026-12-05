# MIMIC-IV: forecasting results

Duration, hours. Leave-one-out, the dates being shifted per patient: 500 admissions tested, every arm scored on the
same stays, evenly spaced through the 23,350, each forecast from every other. The responses are from before the
rerun. Typical error: the median of |actual - forecast| / forecast at r 0.5. Over: the share over the forecast at r,
against 1 - r. Full output in evaluation-duration.json, executors-weighted.txt and unfolding-duration.txt in prospectingclaude/. What else is forecastable, from screens: OPTIONS.md.

## Whole project, against the whole-project baseline

The corrected cut (ICU arrival from the cardiac ICU transfer where OR Received is not charted), with the ward split
into before and after intensive care and at the discharge order, the admission's billing group a descriptor every
step reads. 500 stays, every arm on the same stays, contexts off (evaluation-duration-nocontext.json): the hour
of intensive care, a context in dataset.json, is unknown at admission. With it (evaluation-duration.json) 38%,
0.46 and 0.19 over at r 0.5 and 0.8. Rerun 2026-11-29 with the weight on the patient, bound where recorded (20,775
stays) and read by every step its uses list; before, on a node that brought no step, it was read by none.

| | Model | Baseline |
|---|---|---|
| Typical error | 37% | 37% |
| Ratio error (over and under alike) | 50% | 52% |
| Over at r 0.5 (nominal 0.50) | 0.48 | 0.48 |
| Over at r 0.8 (nominal 0.20) | 0.19 | 0.22 |
| Over at r 0.9 (nominal 0.10) | 0.10 | 0.11 |

On the rebuild of 2026-11-28 (23,350 stays: those with no weight kept, ventilation a step for every ventilated stay,
prior admissions, dialysis before and the arrival labs added), 499 stays: the baseline a point ahead. Over three seeds the model 37.5-37.9% and the baseline 36.7-36.9%, the baseline ahead by 0.7 to 1.1
points each time: the draws move the figures under half a point, so the lead is the baseline's (seeds.txt).

During progress (unfolding-duration-paired-merged-discharge-remaining.txt, 1,500 stays): after two or more steps
the model forecasts the time still to come well ahead of the whole-stay baseline (after three, 25% against 35%), and
level with the remaining steps forecast whole (23% against 25%; closer in 220 against 246): the lead is knowing
which steps remain, not the steps forecast one by one. Steps run long together hardly at all (correlated.txt, 1,411
stays: the fitted correlation 0.01; independent, together and fitted all 38%).

Baseline forecast, each step from its own past records alone (no descriptors or context), accumulated along the
process (descriptors-off-duration.json, 500 stays): 42%, over at r 0.8 0.22. The categorical descriptors (the
admission and its billing group) carry the gain, 36% alone; the numerical (age, weight, grafts) none, 42% alone
(descriptors-kinds.txt in data/prospectingclaude/). The proper score and the bootstrap interval put model and baseline level (pinball on the log
scale 0.19 each, on the rebuild; typical error -3 to +2 points, proper-scores.txt).

## Steps, against the plain median of the step's past records

| Step | n | Model / plain | Over at r 0.5 / 0.8 |
|---|---|---|---|
| ED | 363 | 36% / 34% | 0.45 / 0.19 |
| Ward before intensive care | 35 | 87% / 88% | 0.43 / 0.26 |
| Pre-op | 106 | 48% / 90% | 0.55 / 0.18 |
| Operate | 106 | 27% / 31% | 0.49 / 0.17 |
| Ventilate | 97 | 48% / 41% | 0.48 / 0.15 |
| ICU | 288 | 54% / 54% | 0.51 / 0.21 |
| Ward | 461 | 40% / 46% | 0.48 / 0.20 |
| Discharge | 441 | 43% / 42% | 0.50 / 0.20 |

The billing group sharpens the ward (40% against 46%) and pre-op carries the most (48% against 90%); the ward before
intensive care, how long a patient stays on a ward before deteriorating, is barely forecastable (87%).

Pre-op's gain is the planned admission (preop-planned.txt, rerun 2026-11-30, leave-one-out, 107 workups): with nothing 90%,
the admission (planned or not) alone 58%, every descriptor but the admission 89%, every descriptor 59%; the plain
median 90%. Pre-op runs to leaving for theatre, so it is mostly the wait for a theatre slot (REPORT.md, Limitations):
a planned patient's workup a median of 8 hours (1,611 stays), an unplanned one's 61 (3,385). The descriptors' lead
here is elective against urgent surgery, the hospital's scheduling, not the patient's condition.

The ward split again at the doctor's last discharge order (18,469 stays; the discharge step from the order to leaving,
mimic-discharge.txt): the order comes a median 1.9 hours before leaving (2.2 from the first order), so it marks the
day's paperwork, not medical readiness. The whole stay is unchanged (38%, 0.18 over at r 0.8); the discharge step
43% against its plain 45%. Kept for the step's metric, where the patient goes (Destination, below).

## Context

The date shift is by whole days, so the hour survives (operations peak at 7-10 in the morning); the weekday does not
(operations spread evenly over all seven days). The hour an ED or ICU stay began, as context: the whole stay level
with and without it (coupled-duration.txt, below).

Each context at every step for the whole stay, with and without the descriptors, on the same 500 stays, with the
fallback to everyone's records where fewer than 20 past stays share the value (coupled-duration.txt, rerun): beside
the descriptors none 37% (over at r 0.8 0.19); the hour each step began 36%; the attributed caregiver 37% (0.20); the
service holding the patient (medicine, cardiac surgery...) 38%; the ventilator's make 38%; the propofol dose in thirds
38%. The hour a point, the rest none or a point worse. Without the descriptors: none 43% (0.22); the hour 41%, the
caregiver 39%, the service 37%; the make 43% and the propofol dose 43%. Load cannot be read: the dates are shifted per patient, so stays
cannot be lined up in time. The ICU nurse and the hour overlap little (Cramer's V 0.17 over 7,578 ICU stays of the 184 nurses with 20 or more;
simulation.mimic_iv.overlap, mimic-overlap.txt).

The caregiver and the service are tied to the admission (Cramer's V 0.52 and 0.54 over the steps, caregivers and
services specialising by it), so without descriptors they recover most of the descriptors' six points, and add
nothing beside them; the hour is tied to the planned admission at pre-op (0.80, elective surgery in the morning). For forecasting the tie does not
matter; it means MIMIC cannot attribute an effect to a caregiver apart from the case type. The caregiver's own
records pooled with everyone's (coupled-duration-pooled.txt) the same: 43% to 38% without the descriptors, 37% each
beside them.

The hour within each caregiver's own steps (within-agent.txt; the share of a step's log duration the hour explains
among one caregiver's steps, against shuffles within the caregiver, 0.2-0.7%): before surgery 10.1%, surgery 15.3%,
ventilation 5.5%, discharge 5.7%, the ED 1.8%, the ICU 0.7%, the ward 0.3%. Each duration first taken against like
cases' at the step (the same categorical descriptors, the admission and its billing group), so night surgery's
emergencies cannot stand in: surgery 13.2%, before surgery 8.5%, ventilation 5.2%, discharge 5.6%. As context at each step, on the same stays
(evaluation-duration-cd-hour.json against descriptors-on-duration.json): surgery 32% against 27%, before surgery 51%
against 48%, discharge 40% against 43%, the rest within three points. The hour differs within a caregiver but does
not sharpen a step of about 100 stays split 24 ways. In four bands with the fallback, against the bands shuffled
within each step (mimic-hourband.txt, rerun on the rebuild): before surgery 49% against 54% without and 57% for the
placebo; surgery 52% against 57% without and 54% for the placebo; the ward, ICU, ED, ventilation and discharge within
two or three points of both, the bands a little ahead of the placebo at most; the whole stay 37% against 38% (the
placebo 38%). Banded, the hour sharpens the step before surgery, beyond its placebo. Mixed in rather than filtered (mixed-contexts.txt,
each step from everyone's records mixed with those sharing its hour by h / (h + 20)): the whole stay 36% as without;
before surgery 50% (filtered 51%, without 48%), surgery 31% (32%, 27%), discharge 41% (40%, 43%); its placebo mixed
alike 67% before surgery and 41% at surgery. Mixing costs less than mixing noise, but does not make the hour pay.

The skillsets consulted in the ward's first 24 hours as context for its hours still to come (rehabilitation, social
work, palliative, nursing, specialists; 500 stays still on the ward then; consults.txt, rerun): 49% against everyone's 52%, a little.
The ED's admit order (disciplines admit): placed during the ED stay in 3,005 of 14,952, a median 0.8 hours before
leaving, so there is little boarding to split off.

## Executors

A step's attributed individual (whoever ordered or charted most), their own other admissions against everyone's, and
the two mixed with own's share h / (h + 20), the one weight used across datasets: the doctors at the ED, admission
and ward, the nurse at the ICU. Rerun 2026-11-27 on 1,500 admissions evenly spaced (executors-weighted.txt), each
individual's past their other admissions, the dates being shifted per patient.

| Step | Individual's other admissions | Pooled | Own | Mixed | n |
|---|---|---|---|---|---|
| ED, doctor | 0-5 | 34% | 41% | 33% | 160 |
| ED, doctor | 5-20 | 32% | 41% | 33% | 209 |
| ED, doctor | 20-100 | 34% | 35% | 34% | 551 |
| Pre-op, admitting doctor | 20-100 | 59% | 45% | 50% | 86 |
| Pre-op, admitting doctor | 100+ | 49% | 58% | 58% | 178 |
| Ward, doctor | 0-5 | 47% | 65% | 50% | 301 |
| Ward, doctor | 5-20 | 44% | 58% | 45% | 618 |
| Ward, doctor | 20-100 | 39% | 41% | 38% | 177 |
| Ward, doctor | 100+ | 28% | 29% | 27% | 239 |
| ICU, nurse | 0-5 | 60% | 74% | 55% | 120 |
| ICU, nurse | 5-20 | 53% | 59% | 53% | 294 |
| ICU, nurse | 20-100 | 49% | 55% | 51% | 357 |

Own records are worse almost everywhere, most for individuals with few past admissions (0.35-0.47 over at r 0.8
against 0.17-0.28 for everyone's); the mix is level with everyone's. Before surgery own is better at 20-100 past
cases and worse past 100, so not a pattern to lean on.

For the whole stay (500 stays; mimic-pooled.txt, mimic-own.txt): everyone's records 38% (0.18); each caregiver's own
mixed in with own's share h / (h + 20) 38% (0.19); own only 41% (0.23). The mix is level with everyone's: own records
are worse for the caregivers with the most, who weigh most in the mix.

Development and stability: not tested, the dates being shifted per patient.

## Transfer

Each case type forecast from the steps shared with the other two (ED, ICU, ward), k of its own stays in training, 200
tested (mimic-transfer-*.txt, rerun 2026-11-27). Typical error (over at r 0.8):

| Type | Steps, other types, k 2 / 10 / 100 | Steps, own type, k 2 / 10 / 100 | Whole stay by type, k 2 / 10 / 100 |
|---|---|---|---|
| Renal failure | 40% / 40% / 44% (0.11-0.12) | 195% / 55% / 44% (0.19) | 90% / 51% / 46% |
| Sepsis | 46% / 49% / 52% (0.37-0.42) | 33% / 52% / 42% (0.16) | 42% / 58% / 44% |
| Coronary bypass | 36% / 47% / 26% (0.04-0.09) | 25% / 41% / 22% (0.15) | 25% / 23% / 22% |

Renal failure borrows well, at 40% from the start, its own stays catching up only by 100. Sepsis stays longer in the
same settings, so the others' records run short (0.37-0.42 over); bypass's ICU and ward differ from the medical
stays', and its whole stay by type is best from 10. Transfer holds where the types are alike in the steps they share.

The two mixed at each step, the type's own share h / (h + 20) for h of its stays there (mimic-transfer-mixed-*.txt,
rerun 2026-11-27): sepsis 46% / 48% / 45% at k 2 / 10 / 100, the best of the steps at 10; bypass 33% / 44% / 22%;
renal failure 42% / 42% / 44%, as the other types', never its own collapse (195% at 2). Never the worse of the two, and better calibrated than the type's own early (bypass at 2, 0.04 over at r
0.8 against 0.31 for its own steps and 0.48 for the whole stay).

## Reference class

The whole-stay baseline matched on (mimic-reference-*.txt, 500 stays): the case type alone 41%; the nodes known at
admission (case type and grafts) 41%; every node selected 38%; with the descriptors 36%. The selection's gain is the
care settings, read back from the transfers: it sharpens the forecast once the course of care is known, not at
admission.

## Further tests

### At admission

At admission strictly (admission.txt, 300 stays): the course of care (intensive care, wards, ventilation after
surgery) not known in advance, the model forecast as a mix over the courses past stays of the same case type,
admission and ED arrival took, weighted by how often they took them; the baseline on what is known at admission only.
Rerun 2026-11-30 (299 stays): model 41%, baseline 40%, both calibrated (0.22 and 0.21 over at r 0.8);
with the course known, 40% against 37%, the baseline ahead there too.

### Numeric descriptors scaling a quantity

Numeric descriptors scaling a quantity (weight-dose.txt), each stay's first order from the prescriptions, the
weight a descriptor fitted by least squares:

| Dose | Orders tested | No descriptor | Weight | Weight and creatinine before |
|---|---|---|---|---|
| Enoxaparin, mg | 794 | 20 (0.16) | 15 (0.20) | |
| Heparin, first ICU infusion, units an hour | 1,000 | 208 (0.17) | 208 (0.19) | |
| Vancomycin, first dose, mg | 1,000 | 0 (0.15) | 55 (0.19) | |
| Vancomycin, daily, mg | 719 | 1,000 (0.17) | 593 (0.19) | 442 (0.19) |

Rerun 2026-11-29, the weight on the patient. Enoxaparin's dose follows the weight (50, 70, 80, 100 mg by quarter of
weight, forecast 59, 67, 74, 88), and heparin's rate (900 to 1,345 units an hour, forecast 942 to 1,334;
weight-dose-heparin.txt, 1,000 of 1,420 stays), though on the rerun without the rates above 5,000 units an hour
(2026-11-30) the weight no longer narrows the typical error (208 each; 247 to 205 before, the impossible rates
inflating the plain forecast's misses). Vancomycin's
first dose is 1,000 mg for nearly all; its daily dose follows the kidneys, not the weight. Age alone on the
destination: no skill at all (0.00), as the model's categorical forecast matches on categorical descriptors only.

### Ventilation in the medical stays

Ventilation in the medical stays (ventilation-check.txt, 2026-11-28, from the importer's caches): for bypass,
intensive care is timed from extubation, so ventilation runs before it; for a septic or renal patient it sat inside
intensive care, one step pooling two kinds of work. Sepsis: 2,184 stays ventilated in intensive care (19% of the
stays), one episode in 90%; the time in intensive care before the first intubation a median 0.8 hours (three
quarters within 6.6), after the last extubation 24 hours; the ventilation 70% of the intensive care time. Renal
failure: 70 stays ventilated. So ventilation can be cut as its own step for every ventilated stay, from arrival in
intensive care to the last extubation, intensive care the time after, as for bypass (the rebuild, NOTES).

### A material's quantity from the state

A material's quantity from the state, the dose forecast from the level before the order (dose-from-level.txt, 1,000
orders each): insulin from the glucose, median absolute error 0.68 against 0.80 without the level and 1.00 for the
plain median (units of 2), calibrated (0.19 over at r 0.8), the dose rising from 2 units below a glucose of 135 to 6
above 238; magnesium and potassium fixed at 2 g and 20 mEq whatever the level, the plain median exact.

### A metric depending on a material's quantity

A metric depending on a material's quantity, through the model's own forecast: the fall in MAP within the hour after
propofol starts, forecast at the dose given. The fall rises with the dose in the forecast (about 5 mmHg at 10
mcg/kg/min, 7.5 at 80), but the dose moves it less than stays differ (8.2 mmHg with the dose, 8.0 for the plain
median); with the MAP before as well, 7.4 (responses-propofol.txt, the table below).

### Metrics depending on a set of others at the step

Metrics depending on a set of others at the step, through the model (a metric may now depend on several; the
patient's age and weight as descriptors; leave-one-out; responses-model.txt, responses-heparin.txt,
responses-propofol.txt, responses-norepinephrine.txt, responses-tools.txt). Each cell: median absolute error, the
dose and level before against the plain median; all calibrated (0.18-0.24 over at r 0.8).

| Change | Stays | Dose and level before | Dose only | Plain median |
|---|---|---|---|---|
| Magnesium after magnesium sulfate | 1,000 | 0.19 | 0.22 | 0.20 |
| Glucose after rapid insulin | 1,000 | 35 | 40 | 40 |
| MAP after hydralazine | 837 | 7.1 | 7.9 | 8.0 |
| Haemoglobin after red cells | 1,000 | 0.56 | 0.62 | 0.60 |
| Potassium after potassium chloride | 1,000 | 0.28 | 0.30 | 0.30 |
| Calcium after calcium gluconate | 1,000 | 0.29 | 0.30 | 0.30 |
| Heart rate after metoprolol | 1,000 | 8.9 | 8.4 | 8.0 |
| MAP after labetalol | 186 | 12.2 | 11.8 | 12.0 |
| Next PTT after a heparin rate | 1,000 | 17.2 | 21.3 (no rate: 17.9) | 22.2 |
| MAP fall after propofol | 1,000 | 7.3 | 8.3 | 8.0 |
| MAP after norepinephrine (with the trend before) | 809 | 6.5 | 8.1 | 8.0 |
| Potassium over a haemodialysis run (hours as dose) | 329 | 0.29 | 0.52 | 0.50 |
| Urea over a haemodialysis run | 328 | 7.2 | 10.1 | 10.5 |
| Creatinine over a CRRT run | 233 | 0.74 | 1.35 | 1.40 |
| Urea over a CRRT run | 233 | 11.5 | 21.3 | 23.0 |

The level before carries the gain; the dose (amount, rate, hours on the machine) adds little anywhere, a dose being
set to the patient, so the records cannot show its own effect. Part of the level before's gain is the drift back
towards normal. Inverse, the least dose whose forecast reaches a target, against the dose given: given less, the
target reached less (red cells 46% against 69% given as forecast, hydralazine 27% against 70%, metoprolol 30%
against 56%); magnesium given more reached it more (90% against 81%); associations. Heparin's rates matched the
forecast in 4%, too few to read.

### A dose's own effect, where habit sets it

A dose's own effect, where the caregiver's habit sets it (habit.txt): each caregiver's mean dose over their other
stays standing for the dose given (two-stage least squares, the level before held; caregivers with 20+ orders;
intervals from 500 resamples of caregivers). Magnesium: +0.02 per gram from the dose given, +0.10 (0.01 to 0.23)
through the habit, the textbook 0.17; the habit unrelated to the level before (r -0.04) and setting the dose strongly
(F 108). Hydralazine: -3.5 mmHg per 10 mg from the dose given, -6.5 through the habit (-25 to +8). Red cells,
potassium and calcium: caregivers' doses barely differ (red cells 1.10-1.15 units), the habit too weak to read (F 0-5).
Caregivers are the nurses who chart the order, who may follow their unit's protocol rather than a habit of their own.

### A dose's effect apart from the state

Two more ways apart from the state (dose-effect.txt; every qualifying order; intervals from 300 resamples of
patients). Thresholds, where the median dose steps between adjacent bands of the level before, the jump in the
change compared either side (a line each side): heparin's rate is cut at a PTT of 100 (median change of rate -2%
below, -11% from it), and the next PTT's change drops there by 6 (3 to 9), the cut's own effect; magnesium,
potassium, calcium and red cells show no step (median 2 g, 20 mEq, 2 g, 1 unit either side), so nothing to read. The
same patient at different doses (each patient's means taken out): effects near zero (magnesium +0.004 per gram,
potassium +0.002 per 10 mEq, heparin +6.6 per unit of log rate), well under the textbook; a dose raised within a stay
follows what changed in it.

### Given against not given

Given against not given, at the same level (treated.txt, stimulus.txt): the stay's first
reading in the range, the dose within 2 hours (zero if none), the change to the next reading 3-12 hours on; through
the model, every stay learnt from, the treated and untreated scored apart. Median absolute error (over at r 0.8),
the level before alone against the level before and the dose:

| Material, level | Treated | Untreated | Treated: before / with the dose | Untreated: before / with the dose |
|---|---|---|---|---|
| Magnesium sulfate, magnesium 1.4-2.0 | 506 | 3,371 | 0.32 (0.60) / 0.15 (0.26) | 0.14 / 0.13 |
| Haemodialysis, potassium 4.5-7 | 15 | 7,234 | 0.69 / 0.51 | 0.31 / 0.31 |
| Potassium chloride, potassium 3.0-3.8 | 398 | 3,079 | 0.28 (0.30) / 0.27 (0.20) | 0.27 / 0.26 |
| Red cells, haemoglobin 6-8 | 132 | 2,446 | 0.68 / 0.70 | 0.73 / 0.72 |

Knowing the magnesium given halves the treated stays' error and brings their forecast near calibration, the
untreated unchanged. Furosemide, urine in the 6 hours after (9,066 stays): 236 mL to 203 with given or not, nothing
more from the dose among the given (nearly all 20 mg). A change of FiO2 or PEEP adds nothing to the SpO2 before
(0.78 to 0.77, 0.69 each); a fluid bolus's volume nothing to the MAP before (6.07 to 6.12, 8,073 boluses).

### A tool's exposure

A tool's exposure (filters.txt): CRRT filters, 5,686 in 2,184 admissions, median life 37 hours. The transmembrane
pressure rises with the filter's age (median 66 in its first 6 hours, 85 after 48), the pressure drop 36 to 42.
Urea's clearance falls with it (2.2% an hour in the first 6 hours, 1.1% at 24-48), but a filter's age mostly follows
the run's, and clearance slows as urea falls; through the model, age and pressure add nothing (0.78, 0.76, 0.77 against 0.74 on
the descriptors alone and the plain median's 0.76; rerun, 224 cases). The hours a running filter has left, at 6, 12 and 24 hours in (filters-telemetry.txt, rerun, 254-381
filters): the pressure and its rise no sharper than the descriptors (30.3 hours off against 30.3 at 6 hours, 29.6
against 30.6 at 12, 28.3 against 27.9 at 24), the plain median best at 24 (25.8). The filter's life could not be tested: 72 charted as clotted, 4 stays with early pressures.

### Fresh against old filters

Fresh against old at the same point in a run (filters-matched.txt; 124 admissions changed filter mid-run): the
pressure is the filter's, not the run's (TMP 68 on a filter under 12 hours old against 84 on one 24 or more, at 48-96
hours into the run; 73 against 86 after 96). Clearance fitted on the filter's age, the run's hours and the urea
before: 0.08% an hour less per day of the filter's age (0.02 to 0.12), apart from the run's own 0.11 (0.08 to 0.16);
small, the fresh filters few.

### The spread around the forecast

The spread around the forecast (simulation/modality.py, modality.txt; each step's duration, log errors leave-one-out
on 400 stays, tested for a second mode holding 5% or more of the records): on the rebuild the operation is
unimodal throughout. Pre-op has a second mode in every setting (6% of stays about a minute against 38 hours), which
the service and the hour tell apart (V 0.14 and 0.30, shuffles as high 0.05 and 0.00) without removing it; whether
the stay came through the ED does not (0.09, shuffles as high 0.09; modality-pre-op.txt). Pre-op runs from leaving the ED, or from admission, to leaving for theatre: likely an admission recorded as
the patient left for theatre. The other six steps unimodal throughout.

### Steps that wait on others

When a step fed by several paths is ready (converging-duration.txt, rerun): 1,157 such steps, the model, sampling each
path, 43% against 45% for the critical path of medians, and calibrated where the medians run late (0.19 over at r
0.8 against 0.56): the merge bias avoided.

### A job's steps added up

Job totals (jobs-duration.txt, 807 jobs of two steps): the steps summed as independent, over at r 0.5 / 0.8 / 0.9
0.48 / 0.19 / 0.10, nominal; as if running long together 0.52 / 0.19 / 0.09, much the same.

### What the upstream agent adds downstream

What the ED doctor adds downstream (added-downstream.txt), like case types and admissions compared: the quarter of
ED doctors sending fewest patients to intensive care 33%, the quarter sending most 62% (4.2% of the variation, no
shuffle of 200 as high, rank correlation 0.31 between halves), stays with intensive care 226 hours on average against
131 without; distinct drugs and fluids 3.0 against 8.3, each one more going with about 8 hours; devices 0.07 against
0.28. The admitting doctor and ventilation after bypass: no clear effect, nearly all ventilated.

### Forecasting during progress

Forecasting during progress: the hours still to come after k steps done, 500 admissions, on the first cut
(unfolding-duration.txt). Each cell: typical error (over at r 0.8).

| Steps done | n | Model | Adjusted by the admission's own record | Baseline |
|---|---|---|---|---|
| 1 | 469 | 45% (0.20) | 58% (0.27) | 42% (0.21) |
| 2 | 213 | 43% (0.18) | 50% (0.23) | 36% (0.13) |
| 3 | 93 | 30% (0.06) | 35% (0.13) | 26% (0.15) |
| 4 | 89 | 25% (0.12) | 41% (0.19) | 29% (0.09) |
| 5 | 11 | 23% (0.09) | 13% (0.18) | 26% (0.09) |

Paired, on the ward split, 1,500 stays (unfolding-duration-paired.txt, before the rerun): typical error (over at r
0.8), and stays where each median is closer.

| Steps done | n | Model | Baseline | Model closer / baseline closer |
|---|---|---|---|---|
| 1 | 1,405 | 41% (0.20) | 39% (0.19) | 616 / 789 (p < 0.001) |
| 2 | 705 | 38% (0.20) | 35% (0.14) | 311 / 394 (p 0.002) |
| 3 | 410 | 32% (0.14) | 31% (0.14) | 197 / 213 |
| 4 | 292 | 25% (0.10) | 31% (0.10) | 168 / 124 (p 0.01) |
| 5 | 33 | 25% (0.09) | 41% (0.09) | 24 / 9 (p 0.01) |

The whole stay given the hours spent leads early, the steps late, both beyond chance. Rerun 2026-11-26 with the ward
split at the discharge order: the steps closer at every checkpoint (after one 35% against 41%, 831 against 647;
after two 35% against 93%, 1,021 against 296). The split ends every stay with a step of about two hours, so many
checkpoints have only it left (after two steps, 116 of 265 have the ED and the ward done; progress-check.txt), which
the steps know and the whole stay, given only the hours spent, does not. With the discharge folded into the ward
(unfolding-duration-paired-merged-discharge.txt):

| Steps done | n | Model | Baseline | Model closer / baseline closer |
|---|---|---|---|---|
| 1 | 1,405 | 34% (0.19) | 39% (0.19) | 736 / 669 (p 0.08) |
| 2 | 705 | 28% (0.18) | 34% (0.15) | 414 / 291 (p < 0.001) |
| 3 | 410 | 23% (0.18) | 30% (0.15) | 249 / 161 (p < 0.001) |
| 4 | 291 | 25% (0.19) | 30% (0.11) | 182 / 109 (p < 0.001) |
| 5 | 32 | 26% (0.25) | 42% (0.09) | 19 / 13 |

The steps lead from the first step, calibrated.

### Time elapsed in forecasting during progress

With each step depending on the time elapsed before it, on the ward split (unfolding-duration-dependent.txt): no
better than the steps alone (38% each after one step, 29% each after three), both ahead of the whole stay given the
hours spent (42%, 67%).

### The project's own record

The stay's own record so far (own-record.txt, the same 1,500 stays, the discharge folded in): how far its done steps
ran over their forecasts carried into the rest. In full, worse at every checkpoint (after one 34% to 53%, after two 28%
to 52%); by a share fitted on the stays begun before (20 or more; the dates shifted per patient, so "before" is an
arbitrary order, a share learnt from other stays), almost none carries (0.03 after one, 0.01 after two and three),
the error as the model's (35%, 28%, 23%), closer than a placebo (another stay's record) about as often as not (657
against 649 after one). A stay running long so far says nothing of the steps left.

### Effects across the network

Effects across the network (before the ward split; the ward-related runs on the split in downstream.txt, the same
picture: the ED doctor and the ward 3.9% of its variation, persistent 0.38, the forecast 44%
either way; fairly 2.1%, 111 of 200 shuffles as high; the ICU nurse and the ward, fairly, 4.0%, 111 of 200): does who did
an earlier step change a later one done by others? Random halves, the dates being shifted. The ED doctor and the ward stay: persistent (rank correlation 0.47 between halves),
4.9% of the ward stays' variation between ED doctors (no shuffle of 200 as high), the forecast 49% to 48%. The ED
doctor and the ICU stay, the admitting doctor and the ward, the surgeon's stand-in and the ICU: no clear effect.
Measured fairly, each ward doctor's own tendency taken out and only ED doctors whose patients reached 3+ ward doctors
compared: the ED doctor's link vanishes (2.0%, 168 of 200 shuffles as high, rank correlation 0.09); it was the ward
doctor's. Other hand-offs, fairly: the admitting doctor and the operation's length 3.4% (no shuffle as high, rank
correlation 0.20); the ICU nurse and the ward 4.3% (15 of 200 as high, 0.03); the surgeon's stand-in and ventilation
or the ICU, the ventilation and the ICU: nothing.

### Deviations, with half a stay's steps done

Deviations, with half a stay's steps done (claims, 500 stays; overruns at r 0.8 19%): any step over flags 29% of
stays, 35% of them overrunning, catching 53% of overruns; the steps' sum over flags 22%, 39% overrunning, catching
45%. A warning doubles the chance of an overrun; the sum is a little more precise, catching fewer. The steps' errors
are uncorrelated within a stay (intraclass correlation 0.00), so a warning reflects the hours already spent only.

## Destination

Where the patient goes (admissions.discharge_location), the discharge step's categorical metric, forecast through the
model, leave-one-out on 500 stays, with the skillsets consulted on the ward as context where 20 or more share them
(destination48.txt; destination-to-order.txt for the consults up to the discharge order). Consults in the ward's first 48
hours, for stays still there (15,067), a forecast made during the stay: Brier skill against the base rate, from the
descriptors | with the skillsets:

| Destination | Took it | Descriptors | With the skillsets | Consults up to the order |
|---|---|---|---|---|
| Home health care | 43% | +0.10 | +0.12 | +0.13 |
| Home | 22% | +0.09 | +0.20 | +0.25 |
| Skilled nursing facility | 25% | 0.00 | +0.04 | +0.08 |
| Hospice | 3% | 0.00 | +0.13 | +0.09 |

Rerun on the rebuild (16,945 stays; the consults up to the order on the stays reaching it, where the shares taken
differ a little). The likeliest destination taken 43% from the descriptors, 51% with the skillsets, 52% with the
consults up to the order. Calibrated: home forecast 0.38 taken 0.40, 0.04
taken 0.03; skilled nursing near (0.40 against 0.37).
A rehabilitation consult by 48 hours: 7% go home, against 43% with none. About half the gain up to the order was the
decision itself (a palliative consult is largely the hospice decision); the rest is known two days in.

The heparin rate set at an adjustment, forecast when it is decided, from the state then, against the rate prescribed
(responses-heparin-rate.txt, rerun 2026-11-30 without the rates above 5,000 units an hour, 1,000 of 7,087
adjustments): the descriptors alone 281 units an hour off against the plain median's 316; the previous rate carries
it (90), the PTT before nothing alone (277), both 75; calibrated (0.19-0.20 over at r 0.8). The rate left as it was
(heparin-check.txt, every adjustment the test could read): 90-109 units an hour off in each group, against 286-398
for the group's median, whether the adjustment falls during ventilation or not; on the same 1,000, keeping the rate
85 off against the model's 75, but closer in 523 against 477 (sign test p 0.16). So the model, given the previous
rate and the PTT, is level with keeping the rate. Against the published weight-based nomogram (Raschke 1993, the
rate changed by set units per kilogram an hour in each band of the PTT; simulation/responses.py heparin-rate, on
the same 1,000): the nomogram 102 units an hour off, the model closer in 559 against 441 (sign test p 0.0002). The
unit's prescribers change the rate less than the nomogram would; the model forecasts their practice, not the rate
that is right. Before the cut it was far behind (285 with the previous rate): 29
rates up to 192,000 units an hour flattened the fit on the previous rate (slope 0.015, 0.89 without them).

The ventilator's type and mode and CRRT's mode within the unit (tools.txt, rerun): no sharper (ventilation 69% by the
unit, 69% with the type, 68% with the mode; CRRT 68% each), though the medians differ (Hamilton 34 hours against
Drager's 26).

Decisions, doses, endpoints, tools and device exposure: OPTIONS.md.

### The hospital model's care tree as the specification

The sepsis stays mimic-iv-hospital samples (1,000), leave-one-out among them, contexts off, with whether each stay
reached each care-tree node a numerical descriptor on the patient (simulation/mimic_iv/care_tree.py; care-tree.txt,
care-tree-24h.txt; a node bringing no step serves none, so is read nowhere):

| | Model (ratio error) | Baseline | Against as is, stay by stay |
|---|---|---|---|
| As is | 45% (60%) | 47% | |
| The nodes the whole stay reaches (93) | 37% (51%) | 42% | closer 268, further 218, p 0.03 |
| The nodes reached in its first 24 hours (65) | 47% (74%) | 56% | closer 234, further 260, p 0.26 |

The gain is hindsight: a long stay reaches many nodes, so the whole stay's tree tells its length. Known within a day
the tree adds nothing (the ICU 61% to 79%), but at the emergency department, under way when those nodes are known
(38% to 34%). The care settings in this model's selections are known in advance alike (Reading).

## Reading

- Both forecasts are calibrated (0.19 over at r 0.8).
- With the billing group as a descriptor the steps match the whole stay (36% against 37%, level on the proper
  score); pre-op gains most (48% against 90%), the ward a little (40% against 46%).
- The care settings are in the selection, known to both forecasts in advance: generous to both. Without them, the
  whole stay is a little ahead (39% against 41%), the model mixing its forecasts over the courses a stay could take.
- During progress the whole stay given the hours spent stays ahead (39% against 41% after one step, 35%
  against 38% after two); the steps lead after four (25% against 31%) and five (25% against 41%). Both know the care settings ahead, so
  knowing which steps remain is no advantage here, and the time already spent is a strong signal for a stay.
- The attributed individual adds little, and mixing in their own record neither helps nor harms much (ward doctors
  48% to 46%, ICU nurses 54% to 52%); attributed, not recorded as responsible.
- For time, MIMIC is as good as its case type and care settings make it: no context, caregiver, service or consult
  sharpens the stay, and the numeric descriptors (age, weight, grafts) add nothing (42% with them alone, as without).
- Other metrics carry what time does not: the skillsets consulted forecast where a patient goes, two days into the
  ward; the weight scales enoxaparin's dose (heparin's rate follows it, the forecast no closer); the glucose insulin's.
