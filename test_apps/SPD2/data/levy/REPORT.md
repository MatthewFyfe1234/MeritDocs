# Machine shop (Levy): report

Source: Production Analysis with Process Mining Technology (Levy 2014, 4TU.ResearchData), a machine shop's
production reports exported from its ERP, January to March 2012: 225 work orders and 4,543 reports, all kept, 155
orders whole within the export.

## Record quality

From trust-*.txt in data/prospectingclaude/.

- Production reports entered in the ERP at the machine, start and completion to the minute.
- Hours unbunched.
- Of the 209 orders with two or more steps, 103 had a step begun before one the derived process puts ahead of it
  (191 of 2,317 pairs, 8%, by the steps' start times; trust-gates.txt), most of them the finisher's laser marking
  against the grinding (17 orders each against flat and round grinding, many more the same day) and laser marking
  before final inspection (118 against 9; order-levy.txt). By day, as the order check reads them, 99 pairs against
  and 329 begun the same day (5% of those not the same day; order-levy.txt): the two counts differ in grain, a step
  begun hours earlier the same day counting against in the first and level in the second.
- The reports typed in at the machine, the order a finding, not used to reorder the steps.
- 49% of a worker's reports overlap another of their own, nearly all on another order (a machine or station holding
  two orders, or a worker minding two machines, each order's time real).
- Reports nested or repeated on the same order and step count 1.5% of the hours twice, and merging them leaves the
  forecasts as they were (36%; levy-merged.txt).

## Preparation

What any use of the data would need, before the model.

### The cut

Fixed before any forecast was run on the dataset:

- Chosen as the first source of batch production of repeat parts, made in fixed batches as make-to-stock work is,
  and the first naming both the worker and the machine on each report. Not chosen by how well it forecasts.
- Every work order is kept: each a batch of one standard part in a given quantity. 175 reached packing by the
  export's end; the 50 whose reports stop before it (most at the machining check, laser marking, machining or round
  grinding) were in progress when it ended. 41 orders' reports begin after machining, the export beginning in
  January.

### Cleaning

The importer (importers/import_levy.py) reads Production_Data.csv in data/levy/source/:

- Activity: the machine number taken off the name ("Turning & Milling - Machine 4" as "Turning & Milling").
- Resource: kept as a machine where it names one or the oven; the quality check, packing and manual stations name
  none.
- Times: each report's hours from its start to its completion, to the minute; the rejected quantity as given.
- Report type: S read as setup (63% complete no part, first within an operation), D as production, B as breakdown
  (the source's slides analyse breakdowns); all count toward the operation's hours.
- Columns: part from "Part Desc.", quantity from "Work Order Qty", worker from "Worker ID".
- Checks: no report completed before it started, and every activity name maps to an operation, so none is dropped.

## Configuration

The data expressed in the model's objects, by judgment where the source is silent.

### Steps and jobs

- Steps: the activities grouped by operation, ten steps: turning and milling (with its setups, rework and
  deburring), its check, heat treatment, laser marking, flat grinding, lapping, round grinding (with its rework and
  check), fixes and changes, final inspection, packing. Setup and production stay within the step.
- Jobs: seven, each what one worker does for an order. The inspectors check the machining and make the final
  inspection (the same worker in 95% of orders with both); the finishers mark, flat grind and lap (61-78% for each
  pair); every other step its own job (any other pair shares a worker in 5% of orders or fewer).

### Process

master_process.json: 35 arcs (26 between steps, 8 bringing the work order in, 1 out), an arc for each move between operations the orders make along a route reasoned from
how the work depends and the order the records mostly take, the source recording which operations an order took, not
what each needed, so every arc's basis is reasoned: machining, its check, heat treatment (before marking in 6 of 7
orders with both), the finisher's marking, flat grinding and lapping in turn (marked first in 94 of 124 orders with
lapping), round grinding, fixes, final inspection, packing. Within a job each step passes its product to the next, an
order's skipped step passing it on down the line. The work order comes in at an order's first recorded step; the
packed parts alone leave. Each product is named after the operation that makes it (machined parts, checked parts).

### Specification and selections

- master_specification.json: what a work order specifies. The ordered parts, with their quantity, necessitating
  final inspection and packing; the part, its type a categorical descriptor (13 types, a type made in fewer than 3
  orders grouped as "other part", 44 orders), necessitating nothing itself; the part's features, each necessitating
  the operation that makes it: its machined form (machining and its check), laser marking, flat-ground faces,
  hardening, lapped faces, round-ground diameters; and a revision of the part's version, necessitating the fixes.
- selections.json: one per order, its quantity, its part and type, and each feature any of whose operations its
  records hold. The source records the operations, not the features, so the features are read back from the
  operations and the mapping is partly circular. An order whose records lack an operation its selection brings,
  stopping before packing at the export's end or begun after machining before it, derives a step not recorded and
  is delivered as far as executed, not scored: 155 orders scored, 31 distinct processes.

### Agents, tools and the trace

- resources.json: 49 workers, by their ids, as agents; 27 tools (26 machines and the oven).
- trace.json: one record per report and metric, dated by its start, naming its worker and its machine: hours (all
  report types) and parts rejected.
- dataset.json: hours accumulate along paths.

Not done: idle time between operations (the order's lead time); the reports for review (MRB) and rework flags as
metrics; setup and production as separate steps.

### Folds

Leave-one-out: each finished order forecast from every other order's records, three months being too short for
blocks in time.

## Limitations

1. 225 orders over three months: few orders per part, most parts made once or twice.
2. The parts are described only by their kind and quantity: no material, dimensions or tolerances.
3. Whether an order went to stock or to a customer is not recorded.
4. The hours are time on the operation, not the order's elapsed time: waiting between operations is left out.
5. An operation's reports may name several workers and machines over its course; each report keeps its own.
6. Fabrication only: the parts' design is outside the source.
7. No materials.

## Checklist

Status: ✓ shown, ✗ not shown, – not possible here (why), ☐ to do. Each note gives the headline figure; the
tables are in RESULTS.md.

### Mechanics

| Item | Status | Note |
|---|---|---|
| Specification to process mapping | ✓ | 31 distinct processes over 225 orders, from the part's features. |
| Extension | ☐ | |
| Contracts and self-selection | – | Whether workers choose orders is not recorded. |
| Eligibility, floors and experience | ☐ | Workers and machines both named. |
| Accumulation along paths | ✓ | Hours along the routing. |
| Dependent metrics | – | |
| Context in the trace | ☐ | The shift (hour). |

### Empirical forecasting

| Item | Status | Note |
|---|---|---|
| Calibration | ✓ | 0.21 over at r 0.8 on the 125 orders both forecast (the model 150); the baseline 0.31. |
| Steps against the whole project | ✓ | 33% against 41%, on the 125 orders both forecast. |
| Transfer to sparse project types | ☐ | Rare parts from the others. |
| Executor-specific forecasts | ☐ | Workers, and machines as tools. |
| Context after binding | ☐ | |
| Executor ranking stability | – | Three months. |
| Exposure predicting performance | – | Three months. |
