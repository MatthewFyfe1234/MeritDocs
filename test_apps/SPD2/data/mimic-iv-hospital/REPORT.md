# MIMIC-IV, the hospital model: report

Source: MIMIC-IV Clinical Database 3.1 (PhysioNet, credentialed), read through the hospital model of the viewer
(models/hospital): its teams, jobs, steps and the products between them, authored from the MIMIC-IV demo, with a
specification built as the hospital model intends it. 10,000 admissions of ten case types.

## Preparation

### The cut

Fixed before any forecast was run on the dataset (testing/sources/mimic_iv/roles_scope.py, importers/import_mimic_hospital.py):

- The five commonest billing groups (HCFA DRG, its severity dropped) whose admissions are first under a service the
  hospital model has the team for: sepsis, digestive disorders, heart failure, stroke, psychoses. Vaginal delivery and
  caesarean section, first and seventh by count, have no team in the model.
- Five more, for descriptors that should drive what a stay uses: GI haemorrhage, coronary bypass, cardiac valve
  surgery, diabetes, major joint replacement of the lower limb.
- At most 1,000 admissions of each, evenly spread by admission id.

### The specification

As the hospital model intends it, each tier a finding that extends the selection, and so the process:

| Tier | Node | From the data | Brings |
|---|---|---|---|
| 0 | Patient | the admission | bed management, discharge coordination, coding |
| 1 | Route, beside the area | emergency department, transfer or planned | that door's admissions officer, the emergency physician or the transfer coordinator |
| 1 | Body area | the principal diagnosis, placed by the source's anatomy | the investigations: lab, radiographer, radiologist |
| 2 | Body system | the principal diagnosis's ICD chapter; cerebrovascular disease to Nervous | the system's specialist's assessment |
| 3 | Malady | the principal diagnosis's ICD category; under 30 of every type, its system's other conditions | the specialist's treatment, the pharmacist, the ward nurse |
| 4 | Procedure | the procedures the source's own builder places for the stay | the source's links; where it has none, its siblings' operating jobs |

Beside the tiers, the source's own Care coordination for the teams no tier brings (general medicine and the surgical
teams). The system-to-specialist table is authored. The patient carries age, sex, admission route, weight and
height, prior admissions, the case type, the systems coded on earlier admissions, and the first of eight labs within
12 hours of arrival.

### The transformation

The importer writes:

1. master_specification.json: 510 nodes in the tiers above.
2. master_process.json: 49 jobs, 131 steps, 322 arcs (289 between steps, 7 bridged within a job). The source's
   product edges and each job's steps in order; arcs only within a team or between teams its network contracts,
   never to an earlier generation. Within a job a step hands on its own product.
3. resources.json: 3,336 agents, who made each recorded step's end event; 115 materials, the drugs and fluids started
   at Give drugs, fluids and blood; three tools, the invasive and non-invasive ventilator and the CRRT filter.
4. selections.json: one per admission.
5. trace.json, 134,329 records, by metric:
   - duration, 37,378 records at the 22 steps the data times at both ends: each from its start kind's first event to
     its end kind's first after; Operate by the theatre (the first recovery or cardiac ICU transfer to leaving recovery
     or the ICU's OR Received); Release bed from the last discharge order to the patient leaving;
   - what untimed steps use, one record per admission, total and per day: lab tests (9,540), ward doses (5,186), ICU
     fluids (3,199);
   - the first decision of three drugs, against the latest lab before it: insulin (2,432; 2,681 first orders of 0
     units left out as no dose decided), diuretic (4,026), transfusion (841);
   - every decision: the first three orders of insulin, diuretic and enoxaparin at the ward nurse's Give medication
     and care, each against the latest lab before it;
   - a dose's effect, the lab after against the lab before, depending on the dose: the glucose fall after the first
     insulin, the haemoglobin rise after the first transfusion, the magnesium and PTT rises after magnesium and heparin
     in the ICU, the potassium and creatinine falls after haemodialysis and CRRT at the ICU's dialysis nurse;
   - the first antibiotic, the material chosen, and hours on a ventilator, the machine as the record's tool;
   - three outcomes: where the patient goes (10,000), dated at the last discharge order; readmission within 30 days,
     dated at the discharge; ICU or ward after the decision to admit (6,020), the deciding physician as its agent.
6. dataset.json: leave-one-out folds, scored by step ("score": "steps"); the hour as context at the 22 timed steps;
   each metric's uses: duration every node and the patient's descriptors but the decision labs (written by the
   importer); the decisions and doses their own lab before; ICU or ward the patient's descriptors known at arrival and
   the deciding physician's ICU share over their other stays; the other outcomes, doses and volume the patient's
   descriptors only.

Only the write-ups, the settings, the masters and the results are committed; the trace and selections name
admissions (the PhysioNet data use agreement).

## Limitations

1. 109 of the 131 steps are unrecorded: the data records the first event of a kind, not when such a step starts and
   ends. No admission has every step recorded, so the evaluation scores steps one by one, and whole admissions are
   untestable: every admission brings the coder's and the admin steps, which no data times.
2. The unit stays time the emergency physician's, the intensivist's and critical care nurse's, and the ward nurse's
   jobs whole, but not their steps, so those jobs' contracts, accumulated from their steps, are untestable too.
3. A recorded step's span is one event kind to another, not the step's own work; Operate is the theatre as the
   transfers time it, not the operation.
4. The diagnoses are coded at discharge: the selection, the case type and the specialists it brings are known in
   hindsight, partly circular where the derived teams are scored; the comorbidities are from earlier admissions only.
5. The system-to-specialist table and the unlinked procedures' fallback are the distillation's, not the source's.
6. A step repeated in a stay is recorded once: the ward nurse gives drugs before and after an operation.
7. From the source: the Psychiatry nodes bring the Haematologist's and the biomedical scientist's steps; the
   psychiatrist's job is written for a consult patient; Cardiology's cardiologist does all its ordering.
