# MIMIC-IV: report

Source: MIMIC-IV 3.1 (Johnson et al., PhysioNet, 2024, credentialed access): admissions to the Beth Israel Deaconess
Medical Center, Boston, with their transfers between care units, ICU procedure events, orders and charting, each
timed by the hospital's systems. The source is kept out of the repository; only aggregate results are reported.

## Preparation

### The cut

Fixed before any forecast was run:

- Every admission of three case types, chosen by its billing group (HCFA DRG): coronary bypass, renal failure, and
  septicaemia or severe sepsis. 20,775 admissions, each a project on one shared master process, the case type and
  the care a patient needs selecting which steps run.
- Left out, and counted: a bypass admission with no theatre or cardiac ICU recorded; an admission with no care
  recorded in the ED, an ICU or a ward; an admission with a step whose span has no end, or ends before it starts
  (251), as its path would skip a step it took; and one with no weight recorded (2,575: 609 bypass, 924 renal, 1,042
  sepsis), as every descriptor is bound.
- Record quality (trust-*.txt in data/prospectingclaude/): transfers and charting timed by the hospital's systems as
  the care happened, to the minute (1% of durations whole hours). In 6 stays a step began before one the derived
  process puts ahead of it (9 of 52,276 pairs), after the ward was split by its input (1,480 before).
- The dates are shifted per patient, one random offset into 2100-2200, keeping intervals within a patient and the
  hour of day, losing the weekday and season, and the order of a caregiver's work across patients.

### The transformation

The importer (importers/import_mimic.py) streams the tables, keeps the cases read in data/mimic-iv/source/cases.json,
and writes:

1. Steps: 8 in 5 jobs, following the hospital model cut down to what the raw data times: emergency assessment (ED),
   pre-operative workup and the operation (cardiac surgery), ventilation and weaning, and intensive care (critical
   care), ward care before intensive care and ward care (ward), and discharge (discharge planning), from the doctor's
   last discharge order on the ward to leaving (18,469 stays; poe). Each timed by the events that start and end it: the
   ED and ward stays by transfers; theatre from leaving for it to the ICU's OR Received event, or the first cardiac
   ICU transfer after theatre where that is not charted; ventilation to the end of the invasive ventilation event;
   intensive care, after surgery, from extubation, to the last cardiac ICU exit.
2. The ward split by its input: a patient admitted to a ward who deteriorates there takes "ward care before intensive
   care" (1,476 stays), so the ward after intensive care is fed by it alone.
3. master_process.json: 18 arcs, one per move between steps the stays make, each carrying the patient as a product
   named for the move; one reasoned, the ward before intensive care to the ward after, as each job's steps follow in
   turn and no stay moves straight between them.
4. master_specification.json: the patient (age, weight, planned or unplanned admission), the condition (bypass with
   its grafts and post-operative ventilation; renal failure; sepsis) and the care settings (emergency, early ward,
   intensive, wards, discharge planning), each care setting a node of its own as a case may not need it. The billing
   group (the case type) a categorical descriptor every step reads.
5. resources.json: 3,697 agents, as attributed (below); 3 tools (ventilator, non-invasive ventilator, CRRT machine);
   210 materials, the drugs and fluids given, carrier solutions and intake left out.
6. selections.json and trace.json: one selection per admission, one record per step and metric; the propofol dose
   and the fall in blood pressure after it recorded at ventilation and intensive care, a metric depending on another;
   where the patient goes (admissions.discharge_location) at the discharge step, a categorical metric, discharge
   planning's product.
7. dataset.json: duration accumulates along paths; the ED and ICU forecast in the hour they became ready.

Who executed each step is attributed from the events, not recorded as responsible:

- ED and wards: the provider with most orders there; the ward before intensive care counted over all the stay's ward
  time.
- Pre-operative workup: the admitting provider.
- Operation: the provider with most orders on the day of surgery, standing in for the surgeon, who is not recorded.
- Ventilation: the caregiver recording it; intensive care: the caregiver charting most, usually a nurse.

### Folds

Leave-one-out, the dates being shifted per patient: 1,500 admissions tested, evenly spaced through the 20,775, each
forecast from every other.

## Limitations

1. The dates are shifted per patient, so no forward folds, weekday or season, and no ordering of a caregiver's work
   across patients: exposure and experience cannot build up in time.
2. Agents are attributed by who ordered or charted most, not who was responsible; the surgeon is a stand-in.
3. Weight is the outpatient reading nearest the admission, however far from it.
4. The ICU span runs to the last cardiac ICU exit, so a readmission to the ICU absorbs the ward time between.
5. Diagnoses are recorded only at discharge, without anatomy, so the condition is a case type, not nested under the
   anatomy it affects; the care settings hang beside it, so their steps do not read the case type (node-presence.txt).
6. The selection, the care settings included, is known to the forecasts in advance: generous to both the model and
   the whole-stay baseline.
7. Three case types; nursing steps on the wards are not separated.

## Mapping assumptions

Judged from the hospital model and the events (importer, STEPS, AGENTS, PRODUCTS):

- The case type is the billing group; the care settings are those the transfers record.
- Pre-operative workup: from admission, or leaving the ED, to leaving for theatre (the first PACU or CVICU transfer).
- Operation: from leaving for theatre to arriving in the ICU (OR Received, else the cardiac ICU transfer).
- Ventilation and weaning: from arriving from theatre to the end of the invasive ventilation event.
- Intensive care: time in intensive care units; after surgery, from extubation.
- Ward care before intensive care: time on wards before the first ICU transfer, for a patient who deteriorates there.
- Ward care: time on wards; after surgery, from leaving the ICU; to the last discharge order where there is one.
- Discharge: from that order to leaving. The order comes about two hours before leaving, so the step holds the day's
  paperwork and transport, not the wait on discharge planning, which falls within the ward step unrecorded.
- Each move's product named for the move (an arriving patient, a patient for theatre, a patient stepped down).

## Checklist

Status: ✓ shown, ✗ not shown, – not possible here (why), ☐ to do. Each note gives the headline figure; the
tables are in RESULTS.md.

### Mechanics

| Item | Status | Note |
|---|---|---|
| Specification to process mapping | ✓ | 23 distinct processes from 39 distinct selections, each stay's recorded steps its derived steps. |
| Extension | ✓ | Every step and order kept in 20,775 of 20,775. |
| Contracts and self-selection | – | Care is assigned, not chosen; job totals calibrated as unrelated (0.20 over at r 0.8). |
| Eligibility, floors and experience | ✓ | Floors on performance: admitted 0.11 over at r 0.8 against 0.25 excluded. |
| Accumulation along paths | ✓ | Duration, by the time operators; a stay's care runs in turn, so along paths equals the sum (38% each). |
| Dependent metrics | ✓ | Fifteen responses from the level before, calibrated; insulin's dose from the glucose. |
| Numerical descriptors | ✓ | The weight scales enoxaparin's dose (20 to 14 mg off) and heparin's rate; no stay's length. |
| Categorical metric | ✓ | The destination from the skillsets consulted by 48 hours: home skill +0.06 to +0.14. |
| Context in the trace | ✓ | The hour an ED or ICU stay began: ICU 54% to 52%; no context sharpens the whole stay. |

### Empirical forecasting

| Item | Status | Note |
|---|---|---|
| Calibration | ✓ | Whole stay 0.20 over at r 0.8, model and baseline alike. |
| Steps against the whole project | ✗ | The whole stay leads at admission (35% against 39%); the steps lead after four steps (25% against 31%). |
| More projects of one series | – | Leave-one-out only, the dates shifted. |
| Transfer to sparse project types | ✓ | Renal failure from the other types' shared steps 44% from the start; sepsis and bypass not. |
| Executor-specific forecasts | ✓ | Little gain: ward doctors 48% to 46%, ICU nurses 54% to 52%. |
| Context after binding | ✓ | The hour, as above. |
| Executor ranking stability | ✓ | Persistence between random halves of the stays (0.25). |
| Exposure predicting performance | – | Dates shifted per patient. |
