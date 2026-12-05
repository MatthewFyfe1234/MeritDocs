# Forecasting options for the full MIMIC-IV

What is forecastable, from screens of the full database. Each screen uses a stand-in forecaster, the median of the
most similar past cases, not the model's own evaluation: they say where to look. Cases are split by patient, half to
train, half to test. Errors are typical (median) errors.

## Which steps and tools a case takes on

From its case type and pathway (first ICU unit, admission type): whether a case will need a tool, material or step.
In coronary bypass, skill against the base rate (Brier): arterial line 0.52, ventilator 0.48, central line 0.44,
X-rays 0.53, saline 0.62, propofol 0.54, insulin 0.56, vancomycin 0.49. Across all admissions, 0.24 to 0.45 for the
same. A test of the mapping from specification to process and tools (simulation/mimic_iv/explore.py, explore.txt).

## Time

Length of stay: joint replacement 17%, coronary bypass 23%, against 15% and 29% for the plain median. In SPD2's
evaluation (RESULTS.md), on the ward split: model 37%, whole-stay baseline 36%, both calibrated; at admission, not
knowing the course of care, 43% against 39% (admission.txt).

## At the decision

A dose forecast when it is decided, from the state known then: case type, age, sex, weight, the latest lab the drug
is dosed by (within 48 hours), and the previous dose (simulation/mimic_iv/decisions.py, decisions.txt).

- First decisions are mostly convention: the model rarely beats the plain median. Starting an insulin infusion is
  the exception, by glucose: 33% against 50%. Vancomycin, potassium and enoxaparin are standard doses.
- Later decisions are mostly the dose kept: the previous dose beats a forecast of the dose itself.
- The adjustment, the new rate over the previous, forecasts where it is the decision
  (simulation/mimic_iv/adjustments.py, adjustments.txt):
  - Heparin by PTT, 39,491 decisions: where the rate changed, 9% against 16% for keeping it; direction right 85%;
    whether it changes, skill 0.17. Decisions as forecast reached the PTT range more often than those departing from
    it, in most bands; at a low PTT (45), going above the forecast did better (55% against 44%).
  - Insulin by glucose: 33% against 40%, direction right 65%. Outcomes confounded: the glucose trend is not in the
    state.

## A material's effect

The response to a dose, forecast when it is given (simulation/mimic_iv/responses.py, responses.txt).

- Red cells, 14,947 transfusions: the haemoglobin rise depends on the haemoglobin before (+1.9 g/dL a unit from 5,
  +0.7 from 9). Error in the rise: forecast 0.50 g/dL, textbook (1 g/dL a unit) 0.60, plain 0.60.
- Potassium chloride, 34,613 orders: the same kind of curve, but no better than the rule (0.30 mmol/L each).
- Propofol and the fall in MAP: through the model, RESULTS.md (Further tests).

## Doses both ways

Forward and inverse, through the model, for eight materials: RESULTS.md (Further tests, responses-model.txt). A dose
from the median response reaches the target about half the time by construction: for probability r, the dose for
the r-percentile of the response, the weaker responders. The model's r applied to a decision; the standard 2 g of
magnesium acts as a high-r dose.

## Endpoints of materials and tools

Each started in the ICU, the change in each lab and vital around it, less the change around all starts, in units of
the endpoint's drift (simulation/mimic_iv/endpoints.py, endpoints.txt). Coverage 20% or more; most 85% or more.

- Materials: magnesium sulfate, magnesium +4.0; red cells, haemoglobin +3.2; calcium gluconate, calcium +1.5;
  potassium chloride, potassium +1.0; metoprolol, heart rate -2.0; hydralazine, MAP -1.4 and heart rate +1.0;
  labetalol, MAP and heart rate -0.7; insulin, glucose -0.6; albumin 5%, haemoglobin -1.7.
- Tools: haemodialysis, creatinine -12, urea -9, bicarbonate +3, phosphate -2.7, potassium -1.0; CRRT, creatinine -3;
  intubation, sedation -2.0, heart rate -1.7, MAP -1.2; non-invasive ventilation, respiratory rate and heart rate -1,
  pCO2 -0.7; extubation, SpO2 -1.0.
- Not seen: norepinephrine and propofol, started as the pressure falls, the response cancelling it (confounding by
  indication; needs the trajectory). Bicarbonate +1 and FiO2 everywhere: whole-number readings, artefacts.
- Each is a candidate dependent metric: the response forecast given the dose or the tool, as for red cells.

## Tools

Whether knowing the tool sharpens the forecast of how long the work takes (simulation/mimic_iv/tools.py, tools.txt):
each episode's tool, the one charted most during it, half the patients training.

- Ventilation by ventilator make: 69% by ICU unit, 69% by unit and make. Dräger runs median 25.6 hours, Hamilton
  35.2. Within one unit and period the makes differ where the units are medical, surgical or trauma: Hamilton runs
  longer in nearly every period, most in 2017-2019 as the hospital moved to it (surgical ICU 26 hours on Dräger
  against 44 on Hamilton, medical 45 against 76); no difference in the cardiac and coronary units. Assignment checked:
  in 2008-2010 Hamilton took the worse-oxygenated (pO2 at the start 89 against 149), but by 2017-2019 the two start
  alike (pO2 92 against 94) and Hamilton runs are still longer (58 hours against 33); and as each unit switched, its
  median over all runs rose (medical ICU 62, 48, 55, 70, 86 hours as the Hamilton share went 0.19 to 0.99; trauma 38
  to 59). Partly assignment, partly what came with the machines (their weaning modes, or practice changing with
  them), time confounded with the switch, the last period with COVID. Tested within 50 groups of like runs (unit,
  period, starting pO2 band, first or repeat ventilation; 10,458 runs): Hamilton runs about 16% longer by median, no
  permutation of the make within groups in 1,000 as extreme (p < 0.001). Significant, not causal: what the groups do
  not hold (modes, sedation, other severity) may explain it.
- Ventilation by mode: 69% to 67%. A mode is a stage of the course (spontaneous and CPAP while weaning), not a tool
  chosen beforehand.
- Dialysis (CRRT) by mode: one mode in practice (CVVHDF, 4,740 runs), nothing to compare.
- Dialysis by catheter type (tools-values.txt for what is charted): Quinton runs shorter (median 34 hours against 53
  on a temporary 3-lumen) and ending in a clotted filter three times as often (3.7% against 1.2%): plausibly the
  catheter's flow wearing the filter. Clots charted rarely (350 in all), types perhaps of different years.
- Impella by model: 2.5/CP 40 hours of support, 5.0 181, 5.5 303; chosen by how sick the heart is, few patients.
- Brands proper: ventricular assist devices (HeartMate 3, HeartWare, HeartMate II), 57 patients, too few. No CRRT
  filter type is charted.
- Exposure and decay of the individual unit (simulation/mimic_iv/device_days.py, device-days.txt): each line, catheter
  and tube a unit, its exposure its days in place, its failure a positive culture of its kind from 48 hours in (a
  proxy). Per 1,000 device-days: PICC 4.4, arterial 5.6, multi-lumen 5.8, dialysis catheter 9.1, urinary catheter
  9.9. The PA catheter decays with time in place: 13 per 1,000 days in days 2-4, 27 in days 8-15, 33 after; central
  and arterial lines rise gently after the first week, PICCs hardly. A type's decay curve and a unit's age together
  give its risk tomorrow: the two factors, type and unit, to weight a forecast by. Scored as a forecast (117,465
  line-days held out, the chance each fails the next day): Brier skill against one pooled rate +0.001 by type, +0.001
  by type and age; PA catheters by age no better than by type. Failure is too rare (about 1% of days) for the real
  differences in rate to sharpen a unit's forecast: they bear on many units (expected infections, a policy to remove
  a type early), not on one.
- No tool effect shows: one hospital standardises its equipment, and what varies follows the patient. A tool test
  needs comparable work done with different tools by choice, with their use logged (fleets, machines, fuel or
  energy); no dataset here records individual tool units over time, so a tool's decay cannot be shown either.

## Practitioners

A caregiver's own past decisions against everyone's (simulation/mimic_iv/practitioners.py, practitioners.txt).

- Heparin: own 6%, pooled 6%; outcome gaps between caregivers hold weakly across halves of patients (0.30).
- Insulin: own 37%, pooled 39%; outcome gaps hold moderately (0.52).

## Not forecastable, or not worth it

- Drug and fluid totals over a stay from the case's start: 40% to 90%, the first labs adding a few points.
- Counts of scans and cultures: mostly one each. Device hours: time again.
- Death, a blood culture growing, MRSA, from the case's start: no skill.

## Untested

- Ventilator weaning, from readiness to extubation, with reintubation within 48 hours.
- Lab turnaround by section, priority and time of day: 39% (52%) on the demo. Order to administration: 55% (59%).
- Insulin with the glucose trend in the state, and hypoglycaemia as its own failure.

Since tested, in RESULTS.md: the discharge destination (Destination), combined forecasts under independence (job
totals), responses against stays given no dose (treated.txt, stimulus.txt), the endpoint scan's responses at the
dose and norepinephrine against the trend before (responses-model.txt).
