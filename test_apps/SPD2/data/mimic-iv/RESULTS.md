# MIMIC-IV: forecasting results

Duration, hours. Leave-one-out, the dates being shifted per patient: 1,500 admissions tested (500 in the rerun of
2026-11-26, every arm scored on the same stays), evenly spaced through the 20,775 of the three case types, each
forecast from every other. Forecasting during progress, transfer, the reference class and the responses are from
before the rerun. Typical error: the median of |actual - forecast|
/ forecast at r 0.5. Over: the share over the forecast at r, against 1 - r. Full output in evaluation-duration-v1.txt
(the first cut), evaluation-duration.txt (the cut with ICU arrival from the cardiac ICU transfer), executors.txt and unfolding-duration.txt in prospectingclaude/. What else is forecastable, from screens: OPTIONS.md.

## Whole project, against the whole-project baseline

The corrected cut (ICU arrival from the cardiac ICU transfer where OR Received is not charted), with the ward split
into before and after intensive care and at the discharge order, the admission's billing group a descriptor every
step reads. Rerun 2026-11-26, 500 stays, every arm on the same stays (evaluation-duration.json); before it, on 1,500
stays and before the billing group, 39% against 35%.

| | Model | Baseline |
|---|---|---|
| Typical error | 36% | 37% |
| Over at r 0.5 (nominal 0.50) | 0.48 | 0.53 |
| Over at r 0.8 (nominal 0.20) | 0.19 | 0.19 |
| Over at r 0.9 (nominal 0.10) | 0.11 | 0.10 |

Baseline forecast, each step from its own past records alone (no descriptors or context), accumulated along the
process (descriptors-off-duration.json, 500 stays): 42%, over at r 0.8 0.22. The categorical descriptors (the
admission and its billing group) carry the gain, 36% alone; the numerical (age, weight, grafts) none, 42% alone
(descriptors-kinds.txt). The proper score and the bootstrap interval put model and baseline level (pinball 0.25
against 0.24; typical error -3 to +2 points, proper-scores.txt).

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

The ward split again at the doctor's last discharge order (18,469 stays; the discharge step from the order to leaving,
mimic-discharge.txt): the order comes a median 1.9 hours before leaving (2.2 from the first order), so it marks the
day's paperwork, not medical readiness. The whole stay is unchanged (37%, 0.19 over at r 0.8); the discharge step
43% against its plain 42%. Kept for the step's metric, where the patient goes (Destination, below).

## Context

The date shift is by whole days, so the hour survives (operations peak at 7-10 in the morning); the weekday does not
(operations spread evenly over all seven days). The hour an ED or ICU stay began, as context
(evaluation-duration-hour.txt): ICU 54% to 52%, ED unchanged, the whole stay unchanged (38% against 36%).

Each context at every step for the whole stay, with and without the descriptors, on the same 500 stays, with the
fallback to everyone's records where fewer than 20 past stays share the value (coupled-duration.txt, rerun): beside
the descriptors none 36% (over at r 0.8 0.18); the hour each step began 36%; the attributed caregiver 36% (0.20); the
service holding the patient (medicine, cardiac surgery...) 37%; the ventilator's make 37%; the propofol dose in thirds
37%. Nothing sharpens the whole stay. Without the descriptors: none 42% (0.22); the hour 40%, the caregiver 39%, the
service 38%; the make and the propofol dose 42%. Load cannot be read: the dates are shifted per patient, so stays
cannot be lined up in time. The ICU nurse and the hour overlap little (Cramer's V 0.28; mimic-overlap.txt).

The caregiver and the service are tied to the admission (Cramer's V 0.52 and 0.54 over the steps, caregivers and
services specialising by it), so without descriptors they recover most of the descriptors' six points, and add
nothing beside them; the hour is tied to the planned admission at pre-op (0.80, elective surgery in the morning). For forecasting the tie does not
matter; it means MIMIC cannot attribute an effect to a caregiver apart from the case type. The caregiver's own
records pooled with everyone's (coupled-duration-pooled.txt) the same: 42% to 38% without the descriptors, 37% to 39%
beside them.

The skillsets consulted in the ward's first 24 hours as context for its hours still to come (rehabilitation, social
work, palliative, nursing, specialists; 500 stays still on the ward then; consults.txt): 47% against 48%, nothing.
The ED's admit order (disciplines admit): placed during the ED stay in 3,005 of 14,952, a median 0.8 hours before
leaving, so there is little boarding to split off.

## Executors

A step's attributed individual (whoever ordered or charted most), their own other admissions against everyone's, and
the two mixed with own's share h / (h + k), best k shown: the doctors at the ED, admission and ward, the nurse at the
ICU. The table is the earlier run, on each individual's other admissions (executors-weighted-before-split.txt and the
ward-split run before 2026-11-26). The rerun of 2026-11-26 (executors-weighted.txt) counts an individual's past as the
records ended before the tested step began, which across patients orders shifted dates, so its bands are not
meaningful for MIMIC; in it everyone's records are level with or better than own at every step, the mix level with
everyone's.

| Step | Individual's other admissions | Pooled | Own | Mixed | n |
|---|---|---|---|---|---|
| ED, doctor | 0-5 | 39% | 41% | 34% (k 5) | 171 |
| ED, doctor | 20-100 | 34% | 33% | 33% | 740 |
| Pre-op, admitting doctor | 20-100 | 64% | 48% | 49% (k 5) | 76 |
| Pre-op, admitting doctor | 100+ | 50% | 57% | 57% | 196 |
| Ward, doctor | 20-100 | 48% | 48% | 46% (k 50) | 310 |
| Ward, doctor | 100+ | 25% | 26% | 25% (k 50) | 284 |
| ICU, nurse | 20-100 | 54% | 57% | 52% (k 50) | 459 |
| ICU, nurse | 100+ | 44% | 53% | 47% (k 50) | 58 |

For the whole stay (500 stays; mimic-pooled.txt, mimic-own.txt): everyone's records 37% (0.18); each caregiver's own
mixed in with own's share h / (h + 20) 39% (0.20); own only 44% (0.27). The mix falls between, nearer everyone's: own
records are worse for the caregivers with the most, who weigh most in the mix.

Development and stability: not tested, the dates being shifted per patient.

## Transfer

Each case type forecast from the steps shared with the other two (ED, ICU, ward), k of its own stays in training, 200
tested (mimic-transfer-*.txt). Typical error (over at r 0.8):

| Type | Steps, other types | Steps, own type, k 2 / 10 / 100 |
|---|---|---|
| Renal failure | 44% (0.12) | 197% / 56% / 44% (0.19) |
| Sepsis | 54% (0.43) | 47% / 52% / 42% (0.17) |
| Coronary bypass | 35-46% (0.05-0.10) | 25% / 39% / 20% (0.16) |

Renal failure borrows well, at 44% from the start, its own stays catching up only by 100. Sepsis stays longer in the
same settings, so the others' records run short (0.43 over); bypass's ICU and ward differ from the medical stays'.
Transfer holds where the types are alike in the steps they share.

The two mixed at each step, the type's own share h / (h + 20) for h of its stays there (mimic-transfer-mixed-*.txt):
renal failure 44% / 43% / 45% at k 2 / 10 / 100, as the other types', never its own collapse (197% at 2); sepsis 53%
/ 50% / 45%, the best of the three at 10; bypass 32% / 44% / 22%. Never the worse of the two, 2 to 7 points behind the
type's own where the others mislead, and better calibrated than the type's own early (bypass at 2, 0.05 over at r
0.8 against 0.47).

## Reference class

The whole-stay baseline matched on (mimic-reference-*.txt, 500 stays): the case type alone 41%; the nodes known at
admission (case type and grafts) 41%; every node selected 38%; with the descriptors 36%. The selection's gain is the
care settings, read back from the transfers: it sharpens the forecast once the course of care is known, not at
admission.

## Further tests

Forecasting during progress: the hours still to come after k steps done, 500 admissions, on the first cut
(unfolding-duration.txt). Each cell: typical error (over at r 0.8).

| Steps done | n | Model | Adjusted by the admission's own record | Baseline |
|---|---|---|---|---|
| 1 | 469 | 45% (0.20) | 58% (0.27) | 42% (0.21) |
| 2 | 213 | 43% (0.18) | 50% (0.23) | 36% (0.13) |
| 3 | 93 | 30% (0.06) | 35% (0.13) | 26% (0.15) |
| 4 | 89 | 25% (0.12) | 41% (0.19) | 29% (0.09) |
| 5 | 11 | 23% (0.09) | 13% (0.18) | 26% (0.09) |

Paired, on the ward split, 1,500 stays (unfolding-duration-paired.txt): typical error (over at r 0.8), and stays
where each median is closer.

| Steps done | n | Model | Baseline | Model closer / baseline closer |
|---|---|---|---|---|
| 1 | 1,405 | 41% (0.20) | 39% (0.19) | 616 / 789 (p < 0.001) |
| 2 | 705 | 38% (0.20) | 35% (0.14) | 311 / 394 (p 0.002) |
| 3 | 410 | 32% (0.14) | 31% (0.14) | 197 / 213 |
| 4 | 292 | 25% (0.10) | 31% (0.10) | 168 / 124 (p 0.01) |
| 5 | 33 | 25% (0.09) | 41% (0.09) | 24 / 9 (p 0.01) |

The whole stay given the hours spent leads early, the steps late, both beyond chance.

Deviations, with half a stay's steps done (claims, 500 stays; overruns at r 0.8 19%): any step over flags 29% of
stays, 35% of them overrunning, catching 53% of overruns; the steps' sum over flags 22%, 39% overrunning, catching
45%. A warning doubles the chance of an overrun; the sum is a little more precise, catching fewer. The steps' errors
are uncorrelated within a stay (intraclass correlation 0.00), so a warning reflects the hours already spent only.

Job totals (jobs-duration.txt, 233 jobs of two steps): the steps summed as independent, over at r 0.5 / 0.8 / 0.9
0.49 / 0.20 / 0.10, nominal; as if running long together 0.52 / 0.17 / 0.09, a little cautious.

With each step depending on the time elapsed before it, on the ward split (unfolding-duration-dependent.txt): no
better than the steps alone (42% each after one step, 32% against 30% after three), the whole stay given the hours
spent still ahead (37%, 30%).

A metric depending on a material's quantity, through the model's own forecast: the fall in MAP within the hour after
propofol starts, forecast at the dose given. The fall rises with the dose in the forecast (about 5 mmHg at 10
mcg/kg/min, 7.5 at 80), but the dose moves it less than stays differ (8.2 mmHg with the dose, 8.0 for the plain
median); with the MAP before as well, 7.4 (responses-propofol.txt, the table below).

At admission strictly (admission.txt, 300 stays): the course of care (intensive care, wards, ventilation after
surgery) not known in advance, the model forecast as a mix over the courses past stays of the same case type,
admission and ED arrival took, weighted by how often they took them; the baseline on what is known at admission only.
Rerun 2026-11-26: model 41%, baseline 39%, both calibrated (0.22 and 0.19 over at r 0.8); with the course known,
34% against 35% (before, 43% against 39% and 37% against 36%).

When a step fed by several paths is ready (converging-duration.txt, rerun): 806 such steps, the model, sampling each
path, 46% against 47% for the critical path of medians, and calibrated where the medians run late (0.18 over at r
0.8 against 0.52): the merge bias avoided.

What the ED doctor adds downstream (added-downstream.txt), like case types and admissions compared: the quarter of
ED doctors sending fewest patients to intensive care 33%, the quarter sending most 62% (4.2% of the variation, no
shuffle of 200 as high, rank correlation 0.31 between halves), stays with intensive care 226 hours on average against
131 without; distinct drugs and fluids 3.0 against 8.3, each one more going with about 8 hours; devices 0.07 against
0.28. The admitting doctor and ventilation after bypass: no clear effect, nearly all ventilated.

Effects across the network (downstream-before-split.txt; the ward-related runs repeated on the ward split in
downstream.txt, the same picture: the ED doctor and the ward 5.1% of its variation, persistent 0.34, the forecast 48%
to 47%; fairly 2.0%, 167 of 200 shuffles as high; the ICU nurse and the ward, fairly, 4.1%, 46 of 200): does who did
an earlier step change a later one done by others? Random halves, the dates being shifted. The ED doctor and the ward stay: persistent (rank correlation 0.47 between halves),
4.9% of the ward stays' variation between ED doctors (no shuffle of 200 as high), the forecast 49% to 48%. The ED
doctor and the ICU stay, the admitting doctor and the ward, the surgeon's stand-in and the ICU: no clear effect.
Measured fairly, each ward doctor's own tendency taken out and only ED doctors whose patients reached 3+ ward doctors
compared: the ED doctor's link vanishes (2.0%, 168 of 200 shuffles as high, rank correlation 0.09); it was the ward
doctor's. Other hand-offs, fairly: the admitting doctor and the operation's length 3.4% (no shuffle as high, rank
correlation 0.20); the ICU nurse and the ward 4.3% (15 of 200 as high, 0.03); the surgeon's stand-in and ventilation
or the ICU, the ventilation and the ICU: nothing.

Metrics depending on a set of others at the step, through the model (a metric may now depend on several; the
patient's age and weight as descriptors; leave-one-out; responses-model.txt, responses-heparin.txt,
responses-propofol.txt, responses-norepinephrine.txt, responses-tools.txt). Each cell: median absolute error, the
dose and level before against the plain median; all calibrated (0.18-0.24 over at r 0.8).

| Change | Stays | Dose and level before | Dose only | Plain median |
|---|---|---|---|---|
| Magnesium after magnesium sulfate | 1,000 | 0.19 | 0.24 | 0.30 |
| Glucose after rapid insulin | 1,000 | 34 | 41 | 41 |
| MAP after hydralazine | 839 | 7.0 | 7.9 | 8.0 |
| Haemoglobin after red cells | 1,000 | 0.58 | 0.59 | 0.65 |
| Potassium after potassium chloride | 1,000 | 0.27 | 0.29 | 0.30 |
| Calcium after calcium gluconate | 1,000 | 0.28 | 0.30 | 0.30 |
| Heart rate after metoprolol | 1,000 | 8.5 | 8.8 | 8.0 |
| MAP after labetalol | 193 | 11.5 | 12.0 | 11.0 |
| Next PTT after a heparin rate | 1,000 | 17.2 | 21.3 (no rate: 17.5) | 22.1 |
| MAP fall after propofol | 1,000 | 7.4 | 8.2 | 8.0 |
| MAP after norepinephrine (with the trend before) | 835 | 6.5 | 8.1 | 8.0 |
| Potassium over a haemodialysis run (hours as dose) | 333 | 0.28 | 0.50 | 0.50 |
| Urea over a haemodialysis run | 332 | 6.9 | 10.6 | 10.5 |
| Creatinine over a CRRT run | 243 | 0.68 | 1.30 | 1.30 |
| Urea over a CRRT run | 243 | 11.7 | 20.0 | 21.0 |

The level before carries the gain; the dose (amount, rate, hours on the machine) adds little anywhere, a dose being
set to the patient, so the records cannot show its own effect. Part of the level before's gain is the drift back
towards normal. Inverse, the least dose whose forecast reaches a target, against the dose given: given less, the
target reached less (red cells 45% against 68% given as forecast, hydralazine 25% against 71%, metoprolol 35%
against 56%); magnesium given more reached it more (91% against 79%); associations. Heparin's rates matched the
forecast in 4%, too few to read.

A dose's own effect, where the caregiver's habit sets it (habit.txt): each caregiver's mean dose over their other
stays standing for the dose given (two-stage least squares, the level before held; caregivers with 20+ orders;
intervals from 500 resamples of caregivers). Magnesium: +0.02 per gram from the dose given, +0.10 (0.01 to 0.23)
through the habit, the textbook 0.17; the habit unrelated to the level before (r -0.04) and setting the dose strongly
(F 108). Hydralazine: -3.5 mmHg per 10 mg from the dose given, -6.5 through the habit (-25 to +8). Red cells,
potassium and calcium: caregivers' doses barely differ (red cells 1.10-1.15 units), the habit too weak to read (F 0-5).
Caregivers are the nurses who chart the order, who may follow their unit's protocol rather than a habit of their own.

Two more ways apart from the state (dose-effect.txt; every qualifying order; intervals from 300 resamples of
patients). Thresholds, where the median dose steps between adjacent bands of the level before, the jump in the
change compared either side (a line each side): heparin's rate is cut at a PTT of 100 (median change of rate -2%
below, -11% from it), and the next PTT's change drops there by 6 (3 to 9), the cut's own effect; magnesium,
potassium, calcium and red cells show no step (median 2 g, 20 mEq, 2 g, 1 unit either side), so nothing to read. The
same patient at different doses (each patient's means taken out): effects near zero (magnesium +0.004 per gram,
potassium +0.002 per 10 mEq, heparin +3.4 per unit of log rate), well under the textbook; a dose raised within a stay
follows what changed in it.

Given against not given, at the same level (treated.txt, stimulus.txt, stimulus-furosemide.txt): the stay's first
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

A tool's exposure (filters.txt): CRRT filters, 5,686 in 2,184 admissions, median life 37 hours. The transmembrane
pressure rises with the filter's age (median 66 in its first 6 hours, 85 after 48), the pressure drop 36 to 42.
Urea's clearance falls with it (2.2% an hour in the first 6 hours, 1.1% at 24-48), but a filter's age mostly follows
the run's, and clearance slows as urea falls; through the model, age and pressure add nothing (0.80, 0.79, 0.80, 0.81;
rerun). The hours a running filter has left, at 6, 12 and 24 hours in (filters-telemetry.txt, rerun, 254-381
filters): the pressure and its rise no sharper than the descriptors (30.3 hours off against 30.3 at 6 hours, 29.6
against 30.6 at 12, 28.3 against 27.9 at 24), the plain median best at 24 (25.8); before the rerun they had
sharpened it (38.6 to 31.4 at 6 hours), the descriptors since better. The filter's life could not be tested: 72 charted as clotted, 4 stays with early pressures.

Fresh against old at the same point in a run (filters-matched.txt; 124 admissions changed filter mid-run): the
pressure is the filter's, not the run's (TMP 68 on a filter under 12 hours old against 84 on one 24 or more, at 48-96
hours into the run; 73 against 86 after 96). Clearance fitted on the filter's age, the run's hours and the urea
before: 0.08% an hour less per day of the filter's age (0.02 to 0.12), apart from the run's own 0.11 (0.08 to 0.16);
small, the fresh filters few.

A material's quantity from the state, the dose forecast from the level before the order (dose-from-level.txt, 1,000
orders each): insulin from the glucose, median absolute error 0.70 against 0.80 without the level and 1.00 for the
plain median (units of 2), calibrated (0.22 over at r 0.8), the dose rising from 2 units below a glucose of 136 to 6
above 236; magnesium and potassium fixed at 2 g and 20 mEq whatever the level, the plain median exact.

Numeric descriptors scaling a quantity (weight-dose.txt), each stay's first order from the prescriptions, the
weight a descriptor fitted by least squares:

| Dose | Orders tested | No descriptor | Weight | Weight and creatinine before |
|---|---|---|---|---|
| Enoxaparin, mg | 791 | 20 (0.15) | 14 (0.20) | |
| Heparin, first ICU infusion, units an hour | 1,000 | 250 (0.17) | 214 (0.20) | |
| Vancomycin, first dose, mg | 1,000 | 0 (0.11) | 57 (0.19) | |
| Vancomycin, daily, mg | 719 | 500 (0.11) | 508 (0.18) | 396 (0.18) |

Enoxaparin's dose follows the weight (50, 70, 80, 100 mg by quarter of weight, forecast 60, 67, 74, 88), and heparin's
rate (900 to 1,359 units an hour, forecast 952 to 1,309; weight-dose-heparin.txt). Vancomycin's
first dose is 1,000 mg for nearly all; its daily dose follows the kidneys, not the weight. Age alone on the
destination: no skill at all (0.00), as the model's categorical forecast matches on categorical descriptors only.

The spread around the forecast (simulation/modality.py, modality.txt; each step's duration, log errors leave-one-out
on 400 stays, tested for a second mode holding 5% or more of the records): the operation has one with nothing
accounted for (5% of operations about 28 hours against 4.6), gone with the descriptors, which tell its records apart
(Cramer's V 0.25, shuffles as high 0.01). Pre-op has one in every setting (8% of stays about a minute against 24
hours), which the service and the hour tell apart (V 0.18 and 0.26, shuffles as high 0.02 and 0.01) without removing
it; whether the stay came through the ED tells them apart weakly (0.13, modality-pre-op.txt) and does not remove it
either. Pre-op runs from leaving the ED, or from admission, to leaving for theatre: likely an admission recorded as
the patient left for theatre. The other six steps unimodal throughout.

## Destination

Where the patient goes (admissions.discharge_location), the discharge step's categorical metric, forecast through the
model, leave-one-out on 500 stays, with the skillsets consulted on the ward as context where 20 or more share them
(destination48.txt; destination.txt for the consults up to the discharge order). Consults in the ward's first 48
hours, for stays still there (15,067), a forecast made during the stay: Brier skill against the base rate, from the
descriptors | with the skillsets:

| Destination | Took it | Descriptors | With the skillsets | Consults up to the order |
|---|---|---|---|---|
| Home health care | 44% | +0.09 | +0.09 | +0.14 |
| Home | 23% | +0.06 | +0.14 | +0.31 |
| Skilled nursing facility | 20% | 0.00 | +0.05 | +0.05 |
| Hospice | 3% | +0.01 | +0.09 | +0.17 |

The likeliest destination taken 44% from the descriptors, 48% with the skillsets (51% with the consults up to the
order). Calibrated: home forecast 0.37 taken 0.39, 0.04 taken 0.07; skilled nursing a little high (0.39 against 0.32).
A rehabilitation consult by 48 hours: 7% go home, against 43% with none. About half the gain up to the order was the
decision itself (a palliative consult is largely the hospice decision); the rest is known two days in.

The heparin rate set at an adjustment, forecast when it is decided, from the state then, against the rate prescribed
(responses-heparin-rate.txt, rerun, 1,000 of 8,055 adjustments): the previous rate carries it (227 units an hour off
against the plain median's 350, the descriptors alone 292), the PTT before adding a little beside it (217), calibrated
(0.18-0.20 over at r 0.8); before the rerun 133 against 349 and too cautious (0.04-0.06).

The ventilator's type and mode and CRRT's mode within the unit (tools.txt, rerun): no sharper (ventilation 69% by the
unit, 69% with the type, 68% with the mode; CRRT 68% each), though the medians differ (Hamilton 34 hours against
Drager's 26).

Decisions, doses, endpoints, tools and device exposure: OPTIONS.md.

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
  ward; the weight scales enoxaparin's dose and heparin's rate; the glucose insulin's.
