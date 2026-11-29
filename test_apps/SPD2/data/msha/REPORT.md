# Mine inspections (MSHA): report

Source: MSHA's Open Government Data sets (inspections, violations, assessed violations, mines, quarterly
employment): regular safety and health inspections (E01) of US mines begun in 2017 and 2018, 36,709 kept.

## Record quality

From trust-*.txt in data/prospectingclaude/.

- Dates entered by MSHA's staff.
- Days bunch on multiples of 5 (33%, against 20% by chance), the abatement deadlines inspectors set.
- 296 of 26,645 inspections (1.1%) have a step begun before one feeding it.
- Employees are the quarter before's, averaged over the mine's subunits; inspections with none recorded (4.0%) are
  left out.

## Preparation

### The cut

Fixed before any forecast was run on the dataset:

- The projects are the regular safety and health inspections (activity E01), the kind every mine receives on a
  schedule, begun in 2017 and 2018; years late enough for their violations to have run through to a final order.
- An inspection is kept with its start, end, logged hours, mine and the mine's employees the quarter before
  recorded, and all its violations terminated, billed and made final (left out: 1,086 with a violation not through,
  1,536 with no employees recorded).
- Chosen as a document-control process run the same way across thousands of mines and offices. Not chosen by how
  well it forecasts.

### The transformation

The importer (importers/import_msha.py) reads the tables in data/msha/source/ and writes:

1. master_specification.json: the inspection, with its mine's type and commodity (categorical), employees in the
   quarter before and active sections (numerical); a violation node for each violation cited, with whether it is
   significant and substantial. Added 2026-11-27, what each violation records of what must be put right,
   categorical, "None" where blank: the standard cited, grouped by its part and its section's subject (56.14
   machinery, 75.4 combustible materials), the inspector's gravity (likelihood, injury), the negligence and the
   citation's type (cached in data/msha/source/violation-fields.json). Cited during the inspection, all of it is
   read back: known before the abatement, not before the inspection.
2. master_process.json: four steps in three jobs: inspect (the inspecting office), abate (the operator), assess and
   final order (Assessments); seven arcs.
3. resources.json: the field offices and the operators cited, by number: organisations, not people; the assessment
   steps name no agent.
4. selections.json: one per inspection, its violations as instances.
5. trace.json: one record per step and metric.
   - days: the inspection from start to end; each later step the days it ran past the inspection's end (or the
     bill), to its last violation's date (terminated, billed, final): 0 where it was done by then, as most
     abatements are, during the inspection (107,533 violations, against 39,588 abated after). No date in the cut is
     out of order.
   - hours: the inspection's hours logged, all inspectors.
6. dataset.json: days accumulate along paths; the forecasts read the descriptors read before the violations' fields
   were added (uses), so earlier results stand; the fields' worth is tested apart (RESULTS.md).

Not done: each violation's own steps (a project's steps run to its last violation); the inspectors themselves (only
their office is recorded); penalties as a metric.

### Folds

Forward in time by quarter of the inspection's start, 2017 to 2018, each quarter tested on the records dated before
it, up to 300 inspections a quarter; the first quarter is history only.

## Limitations

1. A project's later steps run to its last violation, so one slow violation sets the step's time.
2. Most abatements are done the day they are cited: the abate step has no time to forecast.
3. The office, not the inspector, is recorded: executors are offices.
4. Violations are cited during the inspection, so knowing them before it is a stretch for forecasting its hours.
5. Only finished work is kept, every violation through to a final order: the latest inspections lean to the quick
   ones, most in the last forward fold, where calibration is then optimistic.
6. No tools or materials.

## Mapping assumptions

- Inspect: INSPECTION_BEGIN_DT to INSPECTION_END_DT, plus a day; hours SUM(TOTAL_INSP_HOURS). Agent: INSPECT_OFFICE_CD.
- Abate: from the inspection's end to the last TERMINATION_DT. Agent: the VIOLATOR_IDs cited.
- Assess: from the inspection's end to the last BILL_PRINT_DT. Final order: from that to the last FINAL_ORDER_DT.
- Commodity: PRIMARY_CANVASS; mine type: CURRENT_MINE_TYPE; employees: AVG_EMPLOYEE_CNT.

## Checklist

Status: ✓ shown, ✗ not shown, – not possible here (why), ☐ to do. Each note gives the headline figure; the
tables are in RESULTS.md.

### Mechanics

| Item | Status | Note |
|---|---|---|
| Specification to process mapping | ✓ | An inspection with violations derives abate, assess and final order; without, inspect alone. |
| Extension | ☐ | Violations are added as they are cited: to replay. |
| Contracts and self-selection | – | Offices are assigned their mines. |
| Eligibility, floors and experience | – | Inspector qualifications are not recorded. |
| Accumulation along paths | ✓ | Days, by the time operators. |
| Dependent metrics | – | None defined. |
| Context in the trace | ☐ | |

### Empirical forecasting

| Item | Status | Note |
|---|---|---|
| Calibration | ✓ | Days 0.24 over at r 0.8 (baseline 0.31), on the reimport's sample (0.21 and 0.30 on the sample before); hours forecast too high (0.09). |
| Steps against the whole project | ✗ | Days 16% against 15%; hours 41% against 37%. During progress the steps lead from the second step (14% against 17%). |
| Transfer to sparse project types | ✓ | Coal with 10 of its own: 52% from the other commodities, 62% from its own. |
| Executor-specific forecasts | ✓ | Offices with 100+ past inspections: 35% pooled, 31% own. |
| Context after binding | ☐ | |
| Executor ranking stability | ☐ | Quarter on quarter. |
| Exposure predicting performance | ☐ | |
