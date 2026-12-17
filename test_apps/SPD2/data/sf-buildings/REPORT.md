# San Francisco buildings (DBI): report

Source: DataSF, the Department of Building Inspection's Building Permits, Building Permits Contacts and Building
Inspections: permits filed in 2017 and 2018 and inspected through to their final inspection, 27,874 kept.

## Record quality

From trust-*.txt in data/prospectingclaude/.

- Dates of filing, issue and inspection recorded by the department.
- Days unbunched.
- No step begun before one feeding it.
- Permits missing a descriptor in the source are left out: units 1,668, stories 558, estimated cost 66.

## Preparation

### The cut

Fixed before any forecast was run on the dataset:

- The projects are the building permits filed in 2017 and 2018 that passed their final inspection; years late
  enough for most permits filed in them to have finished.
- The steps are plan review and the construction stages the city's inspections record, each reached at its first
  passed inspection of that stage.
- Chosen as construction recorded stage by stage by an authority, across thousands of projects and contractors. Not
  chosen by how well it forecasts.

### The transformation

The importer (importers/import_sf_buildings.py) reads the files in data/sf-buildings/source/ and writes:

1. master_specification.json: the permitted works, with the permit's type, owner-builder or not (categorical),
   estimated cost, stories and units (numerical), and a node for each part of the building it may reach: the site
   set-up (the start-work inspection), the foundation, the frame, the walls and ceilings (close-in). Added 2026-11-27, the rest of what
   the permit states at filing, categorical, "None" where blank: the proposed construction type, occupancy and use,
   whether a structural notification was required, and whether it is an accessory dwelling unit (cached in
   data/sf-buildings/source/permit-fields.json). Added 2026-12-15, what the work is (RATIONALE.md; cached in
   permit-work.json beside it): the permit's purpose and whether the use changes (categorical); 13 kinds of work, each
   1 or 0, read from the description, the units added, and the building's age, area and lot area from the assessor's
   2016 roll (numerical), unbound where the roll gives none (4%, 7% and 13%).
2. master_process.json: six steps: review, then start work, foundation, frame, close in, final; 17 arcs, the moves
   the permits make between stages. Each job's steps are chained in turn (2026-11-22), so a job is held and run as one
   sequence.
3. resources.json: the contractors, numbered; their names are not kept.
4. selections.json: one per permit, the stages it reached as instances.
5. trace.json: one record per step and metric; every date in order, by the cut.
   - days: review from filing to issue; each stage from the stage before (or the issue) to its first passed
     inspection.
   - failed: the inspections of a stage failed before it passed.
6. dataset.json: days accumulate along paths; the forecasts read the first five descriptors and, since 2026-12-16
   (results before it read without them), what the work is, all those added 2026-12-15 (uses); the worth of the fields
   added 2026-11-27 is tested apart (RESULTS.md).

Not done: the inspectors, as agents of the inspections; a permit's revisions; the trades (electrical, plumbing),
under permits of their own.

### Folds

Forward in time by quarter of the permit's filing, 2017 to 2018, each quarter tested on the records dated before it,
up to 300 permits a quarter; the first quarter is history only.

## Limitations

1. Only stages that are inspected are timed: work between inspections is not.
2. A stage is reached at its first passed inspection, so a partial pass counts as reaching it.
3. Most permits are small alterations reaching only the final inspection; few pass through every stage.
4. The contractor named on the permit is taken as doing all of its construction; an owner-builder's permit names
   none.
5. Review is the city's queue, not the permit's work.
6. Only finished work is kept, a final inspection passed: the latest permits lean to the quick ones, most in the
   last forward fold, where calibration is then optimistic.
7. No tools or materials.

## Mapping assumptions

- Review: Filed Date to Issued Date. Stages: the inspection_descriptions in STAGES (importer), each at its first
  PASSED result by scheduled_date; a stage passed before the stage reached before it is left out, counted.
- Agent: the permit's contact with Role contractor, by License1 or else Firm Name, numbered; an owner-builder where
  the firm or name says owner.
- Type: Permit Type Definition; cost: Estimated Cost; stories: Number of Proposed Stories; units: Proposed Units.

## Checklist

Status: ✓ shown, ✗ not shown, – not possible here (why), ☐ to do. Each note gives the headline figure; the
tables are in RESULTS.md.

### Mechanics

| Item | Status | Note |
|---|---|---|
| Specification to process mapping | ✓ | A permit derives the stages its work takes. |
| Extension | – | Stages are known from the permit. |
| Contracts and self-selection | – | Not recorded. |
| Eligibility, floors and experience | – | Licences are not recorded. |
| Accumulation along paths | ✓ | Days, by the time operators. |
| Dependent metrics | – | None defined. |
| Context in the trace | ☐ | |

### Empirical forecasting

| Item | Status | Note |
|---|---|---|
| Calibration | ✗ | Forward 0.53 over at r 0.8 (baseline 0.58): each quarter's past holds only the permits already finished, the quick ones. Leave-one-out 0.22. |
| Steps against the whole project | ✗ | Forward both fail (98% against 107%, on 461 of 500); during progress the steps closer permit by permit after review (281 against 106), level on typical error. |
| Transfer to sparse project types | ✗ | Types are different work: 117% to 268% from the other types, 49% to 62% from their own. |
| Executor-specific forecasts | ✓ | Close in, 5-20 past permits: 61% pooled, 52% own. |
| Context after binding | ☐ | |
| Executor ranking stability | ☐ | Quarter on quarter. |
| Exposure predicting performance | ☐ | |
