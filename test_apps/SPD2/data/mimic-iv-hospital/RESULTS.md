# MIMIC-IV, the hospital model: forecasting results

Leave-one-out, the dates shifted per patient. No admission has every step recorded, so each recorded step of 500
admissions is held out and forecast from every other admission's records at it, against the plain median of those
records (dataset.json "score": "steps", simulation/evaluation.by_steps). Typical error: the median of |actual -
forecast| / forecast at r 0.5; over: the share over the forecast at r 0.8, against 0.20; closer: case by case against
the plain median, on ratio error, with the sign test.

## Duration

| Reads | Every step | Over at r 0.8 | Closer / further than the plain |
|---|---|---|---|
| No descriptor (descriptors-off) | 67% | 0.19 | 879 / 856, p 0.60 |
| The categorical ones (descriptors-categorical) | 60% | 0.20 | 1,003 / 789, p < 0.001 |
| The numerical ones and the nodes (descriptors-numerical) | 76% | 0.21 | 695 / 1,062 |
| Everything (descriptors-on) | 72% | 0.25 | 711 / 946 |

The plain median: 66% to 67%. The categorical descriptors (case type, route, sex) gain; the numerical ones (age,
weight, the arrival labs) lose, the fit scaling durations that do not follow them.

### Without the case type

The case type is coded at discharge. The categorical descriptors without it, the route and sex, known on arrival
(descriptors-categorical-without-case-type-duration.json): 63% against the plain 67%, closer 966, further 829, p
0.001. Most of the gain is known on arrival; the case type adds three points.

### The selection as the reference class

The case type alone against the case type and the care nodes (descriptors-only-*.json): 62% each (closer 998 and
972, further 785 and 802); route and sex alone 63%. For these steps, the handoffs the data times, the selection adds
nothing beyond a billing group.

### Regularised fits

Everything read (fit-ridge.txt, fit-robust.txt): as it is 72% against the plain 66%; the robust fit 65% (closer 775,
further 882); ridge 75%. The numerical descriptors' loss is mostly their outliers, which the robust fit discounts.

### Transfer across case types

Each type's recorded steps, 200 of its stays tested, forecast from k of its own others alone, or from those and every
other type's (the type not read), on the step records both forecast (transfer-steps.txt); typical error, over at r 0.8:

| Type | k | Pooled | By type | Step records forecast, pooled / by type |
|---|---|---|---|---|
| Psychoses | 10 | 68% (0.24) | 84% (0.42) | 389 / 228 |
| | 100 | 67% (0.22) | 72% (0.30) | 501 / 449 |
| Diabetes | 10 | 78% (0.15) | 71% (0.21) | 794 / 475 |
| | 400 | 79% (0.16) | 87% (0.24) | 889 / 861 |
| GI haemorrhage | 10 | 74% (0.12) | 75% (0.18) | 752 / 537 |
| | 400 | 73% (0.15) | 72% (0.23) | 804 / 780 |

The shared steps transfer: pooled, every type's steps are forecast more often and stay calibrated, where its own few
records run narrow; the typical error is level or ahead, but for diabetes at small k.

### Replication

On the 500 admissions between those tested (offset 1, -offset1.json): the categorical descriptors 67% against the
plain 71%, closer 962, further 842, p 0.005; the hour with them 62% against the placebo's 71%; lab tests per day 26%
against 34%, closer 289, further 202, p < 0.001; ICU or ward, Brier 0.146 against 0.194, the likeliest taken 82%
against 74%; destination home, 0.201 against 0.226, the likeliest 45% against 35%.

### The steps, the categorical descriptors read

| Step | n | Categorical | Plain |
|---|---|---|---|
| Release bed | 482 | 45% | 48% |
| Emergency physician, Decide admission | 322 | 67% | 73% |
| General physician, Order tests and consults | 211 | 61% | 63% |
| General physician, Discharge or transfer | 209 | 70% | 78% |
| Critical care nurse, Bedside care and samples | 156 | 47% | 77% |
| Cardiac surgeon, Operate | 84 | 49% | 51% |
| Psychiatrist, Treat | 46 | 48% | 54% |
| Neurologist, Discharge or transfer | 43 | 65% | 66% |

### Context

The hour each step began against a placebo hour (evaluation-duration-placebo.json; -categorical-*.json): every
descriptor read, 68% in the hour, 77% placebo, 72% none; the categorical ones, 60%, 67%, 60%. The hour carries
information the placebo does not, at the neurologist's discharge (53% against 91% placebo) and the cardiac
operation (59% against 98%); with the categorical descriptors it adds nothing beyond them.

### Theatre

Operate, timed by the transfer to recovery or the cardiac ICU and its OR Received, not the operation itself: cardiac
surgeon 1,432 stays, 2.9 hours for a bypass (half within 1.8 to 4.3), 2.6 for valve surgery; general surgeon 345, 1.4;
vascular surgeon 95, 3.0; neurosurgeon 106, 1.2. Joint replacements rarely pass through a recovery unit in the
transfers (42 timed). The first mimic-iv's 4.0 for a bypass takes the next cardiac ICU transfer where OR Received is
not charted, so adds the wait for the ICU; here those stays are left untimed.

## What the steps use

Per day of the stay, one record per admission (evaluation-<metric>-nocontext.json):

| Metric | Model | Plain | Closer / further |
|---|---|---|---|
| Lab tests per day | 28% | 35% | 281 / 209, p 0.001 |
| Ward doses per day | 31% | 35% | 262 / 233, p 0.21 |
| ICU fluids per day (the patient's descriptors only) | 50% | 42% | 204 / 254 |

## Decisions

The first dose of each drug, against the latest lab before it:

| Decision | n | Model | Plain | Closer / further |
|---|---|---|---|---|
| First diuretic dose, creatinine | 494 | 46% | 0% | 133 / 294 |
| First insulin dose, glucose | 350 | 0% | 0% | 61 / 186 |
| First transfusion, haemoglobin (mL in 24 hours) | 124 | 50% | 41% | 58 / 66, p 0.53 |

A first dose is a standard dose (furosemide 20 or 40 mg, insulin by protocol): the plain median is exact for most,
and the lab does not move it.

### Every dose

The first three doses of each drug, each against the latest lab before it (evaluation-<drug> dose <k>-nocontext.json):

| Dose | n | Model | Plain | Closer / further |
|---|---|---|---|---|
| Insulin 1, glucose | 419 | 8% | 0% | 117 / 220 |
| Insulin 2 | 307 | 71% | 33% | 101 / 201 |
| Insulin 3 | 245 | 74% | 47% | 84 / 155 |
| Diuretic 1, creatinine | 466 | 38% | 0% | 98 / 291 |
| Diuretic 2 | 444 | 43% | 50% | 139 / 252 |
| Diuretic 3 | 372 | 50% | 50% | 144 / 191, p 0.01 |
| Enoxaparin 1, creatinine | 101 | 20% | 25% | 37 / 52, p 0.14 |
| Enoxaparin 2 | 14 | 62% | 0% | 2 / 8 |

The plain median wins at every dose. Later insulin doses vary (sliding scale), but not with the glucose before them
as the fit reads it; enoxaparin's later doses are too few.

### A dose's effect

Depending on the dose given (Metric.depends, read at the dose recorded at the step), against the latest lab before it
(evaluation-<metric>-nocontext.json):

| Metric | n | Model | Plain | Closer / further |
|---|---|---|---|---|
| Glucose fall, 1 to 6 hours after the first insulin dose | 44 | 99% | 218% | 23 / 9, p 0.02 |
| Haemoglobin rise, 1 to 36 hours after the first transfusion | 109 | 67% | 60% | 37 / 52, p 0.14 |
| Magnesium rise after magnesium given in the ICU, grams | 171 | 71% | 75% | 56 / 80, p 0.05 |
| PTT rise after heparin given in the ICU, units | 18 | 93% | 86% | 5 / 8 |

The glucose fall follows the dose and the glucose before it, on few stays (a glucose drawn within 6 hours of a dose
ordered); the haemoglobin, magnesium and PTT rises do not follow the amount given. The responses to dialysis and
filtration (potassium, creatinine) and the filter's life are untestable here: 7, 3 and 0 records, at the ICU's
dialysis nurse, where the source links haemodialysis.

On every stay with a glucose fall, not only the 500 tested (-sampleall.json; an offset tests the same stays, the
sample holding fewer than the cap): n 254, 126% against 195%, closer 105, further 67, p 0.005, over at r 0.8 0.31.

### The material chosen

The first antibiotic prescribed, a categorical metric at the ward nurse's Give medication and care, from what is known
at arrival (the patient's descriptors and the case type): the likeliest taken 52% against 41% for always the
commonest; Brier, cefazolin 0.104 against the base rate's 0.241, ceftriaxone 0.092 against 0.111, vancomycin 0.105
against 0.109. The case type tells the surgical prophylaxis (cefazolin) from the treatment of an infection.

### Ventilation, with its machine as the tool

Hours on a ventilator at the respiratory therapist's Manage airway, ventilator and oxygen, the machine named as the
record's tool (evaluation-ventilation hours-nocontext.json, -tool.json): 60% against the plain 56%, 0.34 over at r
0.8; the tool as context changes nothing, 1,761 spells on an invasive ventilator to 57 non-invasive, too few to
separate.

## Outcomes

From what is known at arrival (the patient's descriptors and the arrival labs), Brier score against the base rate
and how often the likeliest value is taken:

| Outcome | Brier, model / base rate | Likeliest taken, model / the commonest |
|---|---|---|
| ICU or ward after the decision to admit | 0.152 / 0.183 | 82% / 76% |
| Destination, home | 0.198 / 0.219 | 43% / 32% |
| Destination, home health care | 0.191 / 0.218 | |
| Destination, skilled nursing | 0.150 / 0.153 | |
| Readmitted within 30 days, at discharge, everything read | 0.132 / 0.138 | 84% / 84% |

### The decider as context

ICU or ward with the emergency physician who decided as the context (evaluation-first unit-agent.json): the likeliest
taken 27% against 82% without, Brier 0.431 against 0.152. Matching on the physician leaves a handful of records each
(3 to 9 for most), too few to forecast from.

As a descriptor instead, the physician's ICU share over their other stays (5 or more; bound for 2,444 of the 6,020
decisions), added to the uses (evaluation-first unit-nocontext.json, against -without-share.json): Brier 0.151
against 0.152, the likeliest taken 82% either way. Who decides does not move the forecast beyond the patient.

## The derived process against who acts

The teams each admission's derived process brings against those the data shows acting (derived-teams.txt): precision
0.82, recall 0.96. Partly circular: the diagnosis that brings a team is the stay's own, coded at discharge, and the
source's Care coordination brings general medicine and the surgical teams from their taking the patient on.

| Team | Precision | Recall |
|---|---|---|
| Emergency medicine | 0.93 | 1.00 |
| General medicine | 1.00 | 0.99 |
| Critical care | 0.94 | 0.84 |
| Cardiac surgery | 0.98 | 0.88 |
| Orthopaedics | 0.92 | 0.94 |
| Psychiatry | 0.91 | 0.98 |
| Neurology | 0.80 | 0.95 |
| Cardiology | 0.24 | 0.95 |

Cardiology's and Inpatient care's (0.54) gaps are partly the test's: only their service taking the patient on, and
ward doses, show them acting. By case type, 0.80 to 0.88, but psychoses 0.59: the generalist's tier brings radiology
into 709 stays with no imaging.

## Order

The derived processes' order against the order the steps began (order-mimic-iv-hospital.txt), on pairs not begun
the same day: bridged arcs 18% against, the source's own edges 46%. Most is the ward nurse's Give medication and
care before an operation (cardiac surgery 630 against), a step given before and after surgery but recorded once; and
the psychiatrist's Treat before Assess mental state (148 against), 112 of them in stays under psychiatry from the
start and 36 under another service first (psych-order.txt): mostly the source's job written for a consult patient.
