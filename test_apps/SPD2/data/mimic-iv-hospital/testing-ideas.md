# MIMIC-IV hospital: testing ideas

From the source's profile (source/ARCHITECTURE.md), 2026-12-29, counts by script. SNN.md runs 32 tests on the cut, the most of any source (fluids, diffusion, caregiver ranking, kidney injury); the ideas below are those it does not cover. The importer reads 10,000 admissions of ten case types; of the 31 tables on disk it leaves unread chartevents, datetimeevents, outputevents, ingredientevents, microbiologyevents, pharmacy, emar_detail, poe_detail and hcpcsevents.

## SNN

### The full data

- **The whole hospital** (SNN test 25, open in NOTES.md). Every admission instead of 10,000, and all 94,458 ICU stays instead of 3,198. The tests thin per caregiver become readable: outcome effects, diffusion through shared stays (21 caregiver-band pairs), test 21's instrument on 36 caregivers, test 32's units. Also the commons by service or unit (21 services, 46 care units) and transfer between case types the cut leaves out.

### Steps timed by the systems

Each a step the master lacks or leaves untimed, done thousands of times.

- **The lab.** Order (poe), specimen drawn (labevents charttime), result stored (storetime), a median 70 minutes drawn to stored. STAT 81.5 million and ROUTINE 69.2 million (95% carry one): a production step with its contract's priority, STAT against routine turnaround.
- **Microbiology.** Specimen to result, in days (charttime to storedate), preliminary and final by test sequence.
- **Pharmacy verification.** Order entered to verified (pharmacy entertime, verifiedtime), and dispensing (the dispensation field: cabinet against floor stock).
- **Consults.** Order to status time on 108,789 consults: a hand-off between teams. The status time is when the consult was accepted or placed under review, not when it was done.
- **The ED wait.** edregtime to edouttime on 69% of admissions: arrival to admission, time waiting for a bed before the stay's steps.
- **The Discharge Lounge.** 71,241 transfers through it: a bed released before the patient leaves, a practice to test against Release bed.

### The contract and its control

- **Consult urgency.** 125,371 consult orders carry an urgency: Routine (within 24 hours) 112,766, Urgent (within 2 hours) 11,161, Immediate 1,444. Of the 98,208 accepted with a time, routine a median 1.07 hours to acceptance (95.3% within 24), urgent 0.78 hours (62.5% within 2), immediate 0.96. Parkinson: whether routine consults bunch toward the 24 hours and urgent ones toward the 2. Specialties compared at the same urgency (Infectious Disease 18,535 routine, Nephrology 8,073, ...).
- **Doses due against given.** emar's scheduled time beside the given time on 28.4 million doses: a median 5 minutes after, 14% over an hour late. emar_detail's dose due against dose given, complete dose not given, will the remainder be given. Delivery against the contract dose by dose, by nurse, unit and shift; lateness bunching just inside the allowed window as Parkinson.
- **Doses not given.** Of 73 event types, Not Given 3.0 million (7.0%) beside Administered 28.4 million, and Not Given per Sliding Scale 0.9 million: missed and partial doses as failures at the nurse's step, with their own outcome.
- **Titration.** ChangeDose/Rate on 26.9% of inputevents (2.9 million) and of ingredientevents (3.8 million); Stopped 537,296 and Paused 409,268 in inputevents; original amount and rate against what ran; orderid and linkorderid chaining the changes. Control as recorded: each adjustment a correction of the delivery. 12,232 ICU procedures stopped.
- **Orders changed and stopped.** Of 52.2 million orders, 20% discontinued by a later order, and 5.7 million changes; pharmacy's Discontinued 6.1 million and Expired 2.1 million. The need re-specified in execution: whether it lengthens the stay, and whether some providers (10,195 ordering) change far more than like cases need.
- **Consults placed under review.** 5,088 of 108,789 not accepted outright: a hand-off refused.
- **Discharge Now.** 547,289 "Discharge When: Discharge Now" orders: the wait from that order to leaving is test 5's bed release; the order states no time, so it sets no term.
- **Code status as eligibility.** Do-not-resuscitate on 74,368 order details: what may be done, and so which steps a stay can bring.
- **Observation status.** Admission types observation, and hcpcsevents' observation hours (144,139 rows): a different contract for the same patient.

### Agents

- **Caregivers across every ICU table.** caregiver_id in chartevents (96%, 433 million rows), inputevents, outputevents, ingredientevents, datetimeevents (all 100%) and procedureevents (81%); 17,984 caregivers. Far more records per nurse than the importer's. Patients per caregiver per hour and charting rate that shift as workload, read from what was done by then.
- **Providers.** admit_provider_id (2,046), order_provider_id in poe (99%), labevents (28%), microbiology and prescriptions (100%); enter_provider_id in emar (14%); 42,244 providers. Physicians as the ones deciding, each decision timed, beside the ICU caregivers tests 8 to 19 rank.
- **Shift and weekday.** Hours and weekdays survive the date shift (test 26): a shift change mid-step as a hand-off.

### Tools and materials

- **The material's maker.** prescriptions' NDC, whose labeller code names the manufacturer; the formulary code; emar_detail's product code. A material's supplier as context, on every dose.
- **Tools at the bedside.** emar_detail's barcode type and reason for no barcode (scanner failures, damaged barcodes), infusion rate changes, the dispensing cabinet against floor stock. A tool failing during the step, and its effect.
- **Lines and devices.** procedureevents' location and its category (22% filled: invasive venous, arterial), datetimeevents' insertion and dressing-change dates. Days a device was in, as exposure to harm.

### Harm acquired in care

Beside tests 29 to 32's kidney injury by creatinine.

- **Infection acquired in care.** A positive culture 48 hours or more after admission (microbiologyevents: organism, isolate, resistance S, I or R). Line infection where a blood culture follows an invasive line; C. difficile after antibiotics; resistance emerging during the stay.
- **Kidney injury by urine output.** outputevents, urine in mL by hour: KDIGO's second criterion, which creatinine alone misses.
- **Pressure injury and safety checks.** d_items' Skin - Impairment (412 items), and the checks before procedures: hand cleansing (by line, PICC, A-line, ...), barrier precautions, patient identified correctly. Harm in care, and the checks done against it, per caregiver.
- **Death after discharge.** patients' date of death (11%): the late outcome beyond readmission, for the surrogate chain (test 7).

### Descriptors and context

- **Severity as the hospital codes it.** drgcodes' APR severity and mortality, 1 to 4 (the APR rows, 48% of DRG rows): the descriptor that may scale the steps where age and arrival labs do not.
- **Where the patient goes next.** discharge_location, 13 values (home, home health care, skilled nursing, ...): a bed waiting on a place elsewhere, Release bed's driver beside the hour (test 5).
- **The service holding the patient** (open in NOTES.md) and service changes (services' previous and current): a stay handed between services.
- **Admission details.** The admit category (inpatient 1,066,142, observation 427,289), tubes and drains (a Foley on 472,821 orders).
- **Outpatient readings.** omr's weight (2.1 million) and blood pressure (2.8 million) before the admission: a baseline the arrival labs lack.
- **Language, insurance and marital status.** English 90%, then Spanish 18,303, Russian 8,143, Chinese 7,598; Medicare 45%, Private 32%, Medicaid 19%. Context on the delivery (an interpreter's wait, a payer's rules), and whether like cases are treated alike across them, as SNN's priorities would make visible.
- **Nutrition delivered.** ingredientevents' calories and water against the rate ordered: a second dose-against-order series.
- **Occupancy.** Patients boarding in the ED or held in observation (101,347 ED Observation transfers) when the wards are full: the hospital's occupancy that hour, counted from transfers.

### Diffusion beyond fluids and transfusion

Each a known-answer practice, read by year band.

- **Antibiotic narrowing** after susceptibilities return (microbiology S against the drug given, then a change within 72 hours).
- **Sliding-scale insulin** (pharmacy's sliding scale) falling out of use.
- **Barcode scanning** (emar_detail's barcode type) taken up across units.

### The records' behaviour

- **Stored after the fact.** storetime against charttime in every ICU table, labevents and emar: batched charting at shift end, entries hours late. The integrity of records, by caregiver, and whether late charters' steps forecast worse.
- **Flags and voids.** chartevents' warning, labevents' abnormal flag (29%), deleted and voided specimen lab items: how records are corrected.

### Beyond forecast error

- **Screening.** Flag stays forecast to overrun their DRG's typical length, or consults forecast to miss their urgency, and count the catch against the flagged.
- **Choosing.** A consultant specialty or a unit among those used for like cases, as test 15 does for caregivers.

### What it cannot test

- Price and pay: no charges. Anything needing real dates (shifted; only year bands, weekday and hour survive): no weather or calendar joins. Caregivers' roles: ids only. The work itself on most steps: timed by first events, not their own spans (REPORT.md limitation 1).

### Order

1. The whole hospital (test 25, a reimport).
2. The lab and consults as system-timed steps with their priorities, and doses due against given (Parkinson).
3. Harm acquired in care: infection, kidney injury by urine output.
4. Failures kept: orders changed and stopped, doses not given, titration.
5. Charting load as workload.
6. The rest.

Largest gain upstream, the same PhysioNet credential (not downloaded): eICU (over 200 US hospitals, 2014 to 2015), for the commons, transfer and diffusion between organisations, which one hospital cannot show. Then MIMIC-IV-ED (triage acuity, the department's vitals and drugs, the steps before admission) and MIMIC-IV-Note and MIMIC-CXR (the notes and the radiologist's report as a timed step).

## SPD

RESULTS.md tests every recorded step against its median, the descriptors (categorical against numerical), transfer across case types, the hour, what the steps use, decisions and a dose's effect, the material chosen, ventilation with its machine as the tool, infusions as telemetry, outcomes, the derived teams against who acts, order, floors, forecasting during progress, forward between year groups, well-formedness and re-issue. Allocation and anything across admissions in time are untestable, the dates shifted per patient. The ideas are above; here each is read against SPD's definitions.

### Contract

- **Consults as contracts between teams, with a term** (above, Consult urgency). A job offered to another team with its term stated: the term against the forecast at r, and whether urgency changes delivery at all (urgent 62.5% within its 2 hours, routine 95.3% within 24). The status time is the acceptance, not the consult done. Needs a step the importer times from request to acceptance; then an entry in forecasting.terms.
- **The lab's priority as a term** (above, The lab): the same step under two terms, STAT against routine, once the importer times a lab step from order to stored.

### Materials

- **The material's quantity against its minimum** (above, Doses due against given). emar_detail's dose due and dose given, on separate rows of one administration: of 42.8 million administrations, 29.3 million carry both, 28.5 million in one unit; the dose given equals the dose due on 28.2 million, falls below it on 311,324 (1.1%), exceeds it on 1,284: the master section's material quantity, forecast whole against what is ordered, a quantity below it a tell; a drug titrated to response its own example, minimum zero.
- **The material's maker** (above): a material's supplier as context, on every dose.

### Tools

- **Tools failing** (above, Tools at the bedside): the barcode scanner's failures and infusion rate changes, a tool's failure during the step.

### Repeated work and control

- **Repeated until a condition is met** (above, Titration): reassessing and adjusting until stable, the master section's own example; charted vitals and ventilator weaning folded into the step's value or counted. Each adjustment as control recorded.

### Selection and extension

- **The need re-specified** (above, Orders changed and stopped): the selection extended and cut during the stay, timed, where re-issue found nothing scorable on the cut.
- **Code status as eligibility** (above): which steps a stay may bring.

### Methods compared

- **Guidelines as plans.** The Surviving Sepsis bundles' hours (lactate, cultures before antibiotics, antibiotics, fluids) as maximums: the plan's promise against the forecast, as in RATIONALE.md's proposals.

### What it cannot test

Allocation, self-selection and anything ordered across admissions (dates shifted); qualifications (provider and caregiver ids carry no role); carbon. Worth much to SPD for contracts with terms, materials' quantities and control recorded, on steps done millions of times.

### Order

1. Consults as contracts with a term.
2. The material's quantity against its minimum.
3. Titration as control and repeated work.
4. Guidelines as plans.

Largest gain upstream: as for SNN, eICU, for transfer between hospitals; for SPD also MIMIC-IV-ED, whose triage acuity sets the first term a patient is given.

### From EVIDENCE.md, claim by claim (2026-12-30)

Only what the sections above do not hold, in the order to test.

- **A specification written before the work.** The orders (poe, prescriptions) are written before the administrations and procedures they specify: the derived process and well-formedness tested against them. EVIDENCE.md says only the tablets have one.
- **Work repeated as often as the selection determines.** A prescription's frequency and duration fix its administrations: emar's count against that, shortfalls as deviations; the second case after the machine shop. Count the emar-to-prescription join first.
- **Readings reconciled.** emar's administration time against the ICU's charted infusion start (inputevents), same drug and patient; the forecasts scored where the two agree against where they do not.
- **Paths converging, nodes interacting.** The convergence run, whole and by step, and the interaction check by the number of orders.
- **A tool's own risk.** Each ventilator and pump make's spread around the forecast, held between halves (count the device-days first).
- **Position in the network.** Consults ordered by another team, the depth effect washington's chain showed.
