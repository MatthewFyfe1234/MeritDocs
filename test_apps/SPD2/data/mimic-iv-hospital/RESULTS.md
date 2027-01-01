# MIMIC-IV, the hospital model: forecasting results

Leave-one-out, the dates shifted per patient. No admission has every step recorded, so each recorded step of 500
admissions is held out and forecast from every other admission's records at it, against the plain median of those
records (dataset.json "score": "steps", simulation/evaluation.by_steps). Typical error: the median of |actual -
forecast| / forecast at r 0.5; over: the share over the forecast at r 0.8, against 0.20; closer: case by case against
the plain median, on ratio error, with the sign test.

## Duration

On the master rebuilt to the source's step rules (2026-12-05; five more steps timed, 141,133 records), every
recorded step:

| Reads | Every step | Plain median | Over at r 0.8 | Closer / further than the plain |
|---|---|---|---|---|
| No descriptor (descriptors-off) | 75% | 75% | 0.20 | 972 / 1,030, p 0.20 |
| The categorical ones (descriptors-categorical) | 68% | 75% | 0.21 | 1,120 / 959, p < 0.001 |
| The numerical ones and the nodes (descriptors-numerical) | 78% | 73% | 0.23 | 815 / 1,121 |
| Everything (descriptors-on) | 75% | 71% | 0.27 | 740 / 1,023 |

Before the rebuild (the steps then recorded): no descriptor 67%, categorical 60%, numerical 76%, everything 72%,
the plain 66% to 67%. The added steps are harder for every forecast (the plain 75% now); the pattern holds: the
categorical descriptors (case type, route, sex) gain about seven points; the numerical ones (age, weight, the
arrival labs) lose, the fit scaling durations that do not follow them. Figures below are from before the rebuild
unless marked.

### Without the case type

The case type is coded at discharge. The categorical descriptors without it, the route and sex, known on arrival
(descriptors-categorical-without-case-type-duration.json, rebuilt): 70% against the plain 75%, closer 1,090, further
987, p 0.025. Most of the gain is known on arrival; the case type adds two points (68% with it).

### The selection as the reference class

The case type alone against the case type and the care nodes (descriptors-only-*.json): 62% each (closer 998 and
972, further 785 and 802); route and sex alone 63%. For these steps, the handoffs the data times, the selection adds
nothing beyond a billing group.

### Regularised fits

Everything read (fit-ridge.txt, fit-robust.txt): as it is 75% against the plain 71%; the robust fit 68% (closer 800,
further 963); ridge 77%. The numerical descriptors' loss is mostly their outliers, which the robust fit discounts.
With the categorical descriptors alone (fit-robust-categorical.txt, 2026-12-05): the robust fit 68%, as without it
(68% against the plain 75%, closer 1,120 against 959), identical step by step: with no numerical input there is no
slope for it to reweight, the categories only separating the records. The categorical descriptors stay the best.

### Transfer across case types

Each type's recorded steps, 200 of its stays tested, forecast from k of its own others alone, or from those and every
other type's (the type not read), on the step records both forecast (transfer-steps.txt, rebuilt); typical error, over
at r 0.8:

| Type | k | Pooled | By type | Step records forecast, pooled / by type |
|---|---|---|---|---|
| Psychoses | 10 | 69% (0.26) | 80% (0.42) | 360 / 197 |
| | 100 | 68% (0.26) | 70% (0.32) | 492 / 437 |
| Diabetes | 10 | 76% (0.15) | 71% (0.25) | 796 / 444 |
| | 400 | 78% (0.17) | 85% (0.24) | 902 / 862 |
| GI haemorrhage | 10 | 75% (0.13) | 75% (0.20) | 755 / 509 |
| | 400 | 75% (0.17) | 72% (0.24) | 820 / 785 |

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

The hour each step began against a placebo hour (evaluation-duration-placebo.json; -categorical-*.json; rebuilt):
every descriptor read, 69% in the hour, 80% placebo, 75% none; the categorical ones, 66%, 76%, 68%. The hour carries
information the placebo does not, at the neurologist's discharge (74% against 93% placebo) and the cardiac
operation (58% against 85%); with the categorical descriptors it adds two points beyond them.

### Theatre

Operate, timed by the transfer to recovery or the cardiac ICU and its OR Received, not the operation itself: cardiac
surgeon 1,432 stays, 2.9 hours for a bypass (half within 1.8 to 4.3), 2.6 for valve surgery; general surgeon 345, 1.4;
vascular surgeon 95, 3.0; neurosurgeon 106, 1.2. Joint replacements rarely pass through a recovery unit in the
transfers (42 timed). Stays where OR Received is not charted are left untimed: the next cardiac ICU transfer would
add the wait for the ICU.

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

The make the ICU charted (devices-vent.txt, 1,378 ventilation steps with a forecast): Drager (885) and Hamilton (481)
both 0.29 over r 0.8; the spread of log actual over forecast 1.50 then 1.54 (Drager) and 1.24 then 1.27 (Hamilton),
earlier against later. Hamilton's runs are a little steadier, and each make's spread holds, but neither runs over
more often.

### Telemetry with a known end: infusions

Infusions ordered as a bag volume and run to it (testing.forecasting.telemetry, telemetry.txt), the hours still to come at a
quarter, half and three quarters of the bag given, from the volume left at the current rate against the past
infusions of the same item and bag, split in half by start; typical error (over at r 0.8, nominal 0.20). Not the
model's step forecast: the trace records the ICU's fluids by stay, not by infusion.

| Given | One rate (n 21,595): without / progress | Rate changed (n 5,016): without / progress | Progress closer, rate changed |
|---|---|---|---|
| 25% | 9% (0.26) / 0% (0.27) | 47% (0.22) / 15% (0.49) | 3,825 |
| 50% | 2% (0.23) / 0% (0.27) | 50% (0.12) / 9% (0.46) | 4,210 |
| 75% | 2% (0.21) / 0% (0.30) | 64% (0.03) / 3% (0.37) | 4,634 |

At one rate the end is the volume over the rate, so progress is exact by construction. Where the rate changed,
progress is far closer (3-15% against 47-64%) but runs over too often (0.37-0.49): the later changes slow it.

The spread taken instead from the past infusions alike in whether their rate had changed by the checkpoint, what is
known then (rerun 2026-12-05; 57,822 infusions, about 4,900 with a change scored at each checkpoint): the same
medians, over at r 0.8 0.38, 0.31 and 0.25 at a quarter, half and three quarters given, against 0.50, 0.46 and 0.38
pooled; nearer calibration, not yet at it before the end. At one rate, over a little too often either way
(0.27-0.32).

Against the order itself, known before the infusion starts (the bag over its first rate, less the hours spent, its
spread from the past infusions of the item; rerun 2026-12-05): at one rate the two are the same (0% each, closer
about as often either way). Where the rate changed, the order is 30%, 44% and 71% off at a quarter, half and three
quarters given (0.45-0.46 over at r 0.8), progress 15%, 9% and 3%, closer than the order in 3,080 of 4,907, 3,599 of
4,946 and 4,523 of 4,951. The gain is the progress read after the rate changes, not the rate the order set.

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
the same day: 42% against, over the 35 arcs, every one now the source's own edge. Most is the ward nurse's Give
medication and care: begun before the vascular surgeon's assessment and operation (320 and 308 against), a step given
before and after surgery but recorded once, and still going after the physician's Discharge or transfer (348
against). Then the psychiatrist's Treat before Assess mental state (148 against), 112 of them in stays under
psychiatry from the start and 36 under another service first (psych-order.txt): mostly the source's job written for
a consult patient.

## Further checks (2026-12-05)

### Criteria on performance, newcomers set aside and placebos

Floors set from a random half of the admissions, the dates being shifted by patient, everything read through the
model (floors.txt, 2026-12-07; duration, 17 steps, 4,000 second-half steps done by one caregiver, against the
model's forecast, which already reads the case, so floors-like.txt is the same): the performance floors pick the
worse. The level floor admits 1.01 times the forecast and 0.37 over its r 0.8, against 1.39 and 0.20 (25 steps
excluded); the r 0.8 floor 1.03 and 0.39 against 0.98 and 0.28. The experience floor gains nothing (0.80 and 0.24
against 0.76 and 0.25). Against chance: the level and r 0.8 gaps -0.17 and -0.11, 48 and 49 placebo draws of 50 as
high, -0.27 to -0.10 and -0.21 to -0.01 resampling caregivers; the experience floor +0.01 (20 draws). Against the
caregiver's own forecast (2026-12-08): -0.10 and -0.13, the experience floor +0.00, still none.

### Continuity

A step after the same caregiver's own step in the stay, against after another's (handover.txt; each step against the
model's forecast of it, 2026-12-07; 12 caregivers, 110 steps after their own): 0.36 times as long, quicker for 67%.
Few, as most of a stay's steps are shared by several caregivers and now left out.

### Forecasting during progress over the recorded steps

No admission records every derived step, so the time still to come is read over each admission's recorded steps:
after each k done, the steps still ahead summed, against the recorded steps' whole forecast given the time spent,
leave-one-out (testing/sources/mimic_iv/recorded_progress.py, recorded-progress.txt; 500 admissions). Summing holds where
the steps run in turn, and 370 of the 500 have recorded steps that overlap, left out; 20 have one step.

| After | Admissions | Steps still ahead | Whole, given the time spent | Steps closer / further |
|---|---|---|---|---|
| 1 | 99 | 60% (1.4 hours), over r 0.8 0.28 | 90% (18.2 hours), 0.05 | 89 / 10 (p < 0.001) |
| 2 | 20 | 68% (1.5 hours), 0.20 | 99% (58.3 hours), 0.10 | 17 / 3 (p 0.003) |

Knowing which steps remain wins clearly, the whole far wider and off by hours, the steps a little narrow after one.
On the rebuilt master (2026-12-05): 94 admissions after one step, the steps 59% against the whole's 90%, closer in 82
of 94; after two, 15 of 18; 383 of 500 left out for overlapping. A clear result on a narrow sample, not a strong
control result: it rests on the 110 of 500 admissions whose recorded
steps run in turn, the shorter, simpler stays, and on 20 after two steps; and the whole, given the time spent, is an
easy comparison to beat, far too wide (0.05 over at r 0.8).

### Forward in time, between anchor year groups

MIMIC shifts each patient's dates but keeps their anchor year group, a three-year band of the real years. Each later
group's recorded steps forecast from the earlier groups' records alone, beside leave-one-out on the same steps
(testing/sources/mimic_iv/forward.py, forward-bands.txt, 2026-12-05; the dataset's uses, everything read; 300 admissions a
group; admissions by group 4,244, 2,105, 1,728, 1,355 and 568 from 2008-2010 to 2020-2022):

| Group | Steps | Forward | Leave-one-out | Plain median | Over at r 0.8, forward / leave-one-out |
|---|---|---|---|---|---|
| 2011-2013 | 911 | 73% | 78% | 64% | 0.30 / 0.26 |
| 2014-2016 | 918 | 77% | 77% | 69% | 0.32 / 0.29 |
| 2017-2019 | 1,055 | 75% | 72% | 75% | 0.35 / 0.30 |
| 2020-2022 | 1,024 | 80% | 80% | 74% | 0.33 / 0.32 |

(Rebuilt master.) Forward costs little: within five points of leave-one-out either way, and a little more often over
(by 0.01-0.05). Both lose to the plain median here, as everything read does on every step (75% against 71%, Regularised
fits above). Within a group the
admissions stay unordered, so this is forward between groups only.

With the categorical descriptors alone, the reading that gains (forward-bands-categorical.txt, 2026-12-05):

| Group | Steps | Forward | Leave-one-out | Plain median | Forward closer / further | Over at r 0.8, forward / leave-one-out |
|---|---|---|---|---|---|---|
| 2011-2013 | 1,054 | 65% | 59% | 68% | 555 / 495 (p 0.07) | 0.25 / 0.20 |
| 2014-2016 | 1,087 | 65% | 62% | 69% | 596 / 491 (p 0.002) | 0.26 / 0.23 |
| 2017-2019 | 1,183 | 64% | 63% | 76% | 682 / 496 (p < 0.001) | 0.26 / 0.24 |
| 2020-2022 | 1,009 | 67% | 66% | 71% | 526 / 464 (p 0.05) | 0.25 / 0.24 |

Forward, the categorical descriptors still beat the plain median in every group, by 3 to 12 points, the gain growing
as the past fills (one earlier group 3 points behind leave-one-out, three or four groups 1). Forecasts run a little
over (0.25-0.26 at r 0.8, against 0.20-0.24 leave-one-out). On the rebuilt master (2026-12-05, more steps scored):
forward 67%, 69%, 70% and 70% against the plain 70%, 77%, 80% and 77%, leave-one-out 62%, 67%, 66% and 69%; ahead of
the plain in every group (p 0.21 for the first, 0.007 or less after), over at r 0.8 0.25-0.27.

### Well-formedness of the master

Rebuilt 2026-12-05 to follow the hospital model's sources: every product flow it draws between the master's steps
(133 had been dropped by its team-contract and generation rules; a generation is a distance from arrival, not the
order of work, and a specific flow better evidence than a network summary leaving it out), none closing a cycle; an
arc from outside into the first step of each root job, where a patient arrives (the admissions officer, the
emergency physician, the transfer coordinator); and each result the source sends out of the process (a lab result,
an ECG, an echo) given its arc out, whatever else the step feeds. The records and selections unchanged.

Then rebuilt again to the source's step rules (authored/job_steps.json; 2026-12-05):

- The bed manager's first step, Check availability, optional and needing an availability request only the transfer
  coordinator makes, now comes with the Transfer route, not every admission (the bed is Allocate bed, step 3).
- The porter's two steps come with every patient (its first needs a bed allocated, a theatre or a move).
- Each job a node brings comes whole: its steps not optional, and its optional ordering and reviewing steps; an
  optional procedure with no stated trigger (draining ascites, a kidney biopsy) left out.
- A step needing any one of several inputs (the cardiologist's first: a consult request, an assessment, the porter's
  move) is fed by every kept step making one: 66 arcs. 57 arcs closing a cycle dropped.

The master 148 steps in 50 jobs (131 in 49 before). Admissions with a step nothing feeds: 9,991 to 2,979; with a
product reaching nothing: 355 to 32. What remains unfed is fed in the source only by roles those admissions do not
run: the psychiatrist's first step (a psychiatry consult request, in 933), the orthopaedic surgeon's first (873), the
first lab and radiology steps (549 each), the vascular surgeon's first (475). Every kept job is now whole within its
team; the 49 steps of kept jobs still absent all belong to a job's instance in another team that nothing in the cut
brings (the microbiologist in Laboratory medicine, kept in Infectious diseases; the dialysis nurse in Nephrology,
kept in Critical care), and no kept step requires them. Five of the steps added are timed in the data (the cardiac
surgeon's and haematologist's discharges, the intensivist's step down, the critical care nurse's hand-over, the
neurosurgeon's operation), so the records grew from 134,329 to 141,133; the step forecasts of the earlier steps read
the same records, but every-step figures above predate the added steps.

### Contracts re-issued after extension

Of 1,593 jobs begun in 500 admissions (reissue.txt, rerun 2026-12-07 with the model's own test of extension, through
a job's steps, their instances, inputs or outputs), the grown selection touched 460 (29%), none scorable either way
(before, by steps alone, none touched; 221 of 1,458, 15%, before the rebuild, none scorable: a job's contract needs
every step of it forecast, and the job's unrecorded steps have none).

### Working time against elapsed time

A control: each step's duration read as working time, Monday to Friday 09:00-17:00 (testing/forecasting/working_time.py,
working-time.txt, 2026-12-08; 1,000 steps with one record, 65% starting outside the calendar, the hospital working
round the clock): worse, 68% to 92% on the 594 forecast both ways, bed management 46% to 93%.

### The need re-specified

9,727 admissions by quarter of their orders changed or stopped over those placed (respecified.txt): steps against their
forecast 0.74 times in the lowest quarter, 0.80 in the others; over r 0.8 0.21 rising to 0.26. Within 10 case types,
the top quarter against the bottom 1.16 times, 5.7 points more over. D/C counts routine stops too.

Read as it runs (respecified-window.txt, 13,916 steps that lasted their forecast median): those with an order changed
before the median elapsed 0.55 over r 0.8 against 0.53 with none, +0.034 within case types; with an order stopped
0.54 both, +0.011. A change or stop known during the step says little about its running over.

### Orders and what was given

Administrations name their order (orders-given-join.txt, 10,000 admissions): 97% of 687,898 name a MAIN prescription,
but only 33% of MAIN prescriptions have any administration recorded. In the ICU (orders-given-icu.txt, 4,368 stays) the
administration record covers 50% of stays, the ICU's infusion record 92%, both 43%. What was given is recorded for a
part of the orders, and the ICU's part sits in another table.

Doses given against those the prescription implies (orders-given-implied.txt, 85,046 MAIN prescriptions given at least
once): within 20% on 65%, fewer on 22%, more on 13%, the median given over implied 0.98. Ordered doses are mostly
given. Within the 5,216 admissions emar records administrations for, every order counted (107,485): 21% never given,
51% within 20%, 38% fewer. Where emar covers the ward, one order in five is never given at all. The admission's doses step against its forecast (4,507 admissions), by third of given over implied: over r 0.8
0.21, 0.27 and 0.19, actual over forecast 0.89, 1.03 and 0.89. Doses short of the order do not mark the forecast's
misses.

### Consults

Steps with a consult ordered before they began (devices-consults.txt, 31,525 steps): 0.27 over r 0.8 with one, 0.26 with
two or more, against 0.23 with none; within case types +0.009. The consult goes with the case, not the step's running
over.

### Not testable here

Deviations read at the project: no admission records every derived step (claims.txt, 0 projects), as for the whole
admission. Allocation, contracts over the eligible agents and attribution within the week: the dates are shifted by
patient, so no order in time or week across admissions.
