# Tablet batches (pharmaceutical): report

Source: Žagar and Mihelič (2022), Big data collection in pharmaceutical manufacturing, Scientific Data 9, 99
(figshare collection 5645578, CC BY 4.0): 1,005 production batches of a film-coated tablet, made to stock in
campaigns, November 2018 to May 2021, of which 936 kept.

## Preparation

### The cut

Fixed before any forecast was run on the dataset:

- The steps are the tablet press's start-up, from the batch's first reading until the press counts its first good
  tablet, and its production, the rest of the batch's readings.
- Every batch with a laboratory record for each descriptor is kept; 69 lacking one are left out.
- Chosen as the first source made to stock, and the first whose projects are specified before they run: the batch's
  product, strength and size, and the laboratory results of the lots it is made from. Not chosen by how well it
  forecasts.
- Record quality (trust-*.txt in data/prospectingclaude/): the press's own readings every 10 seconds and its
  counters, none typed in; no step begun before one feeding it.

### The transformation

The importer (importers/import_pharma.py) reads the source in data/pharma/source/ and writes:

1. master_specification.json: the batch, with its product code, strength, whether it opens its campaign
   (categorical) and its tablets (numerical); under it a node for each lot of material (active ingredient, lactose,
   microcrystalline cellulose, starch), each with its laboratory results (numerical), all necessitating both steps.
2. master_process.json: one job, the tablet press, with start-up then production.
3. resources.json: none recorded.
4. selections.json: one per batch, the batch and its four lots.
5. trace.json: per batch and step, dated by the batch's first reading:
   - hours: the step's readings counted, 10 seconds each, stops kept as recorded.
   - waste: tablets rejected over the step.
6. dataset.json: hours accumulate along paths; hours forecast from the batch's own descriptors (the lots' results
   tested apart, see RESULTS); folds of three months.

Not done: granulation, drying and coating, not in the time series; the final quality as a metric; the press's
speed and forces, which are measured during the run, not specified before it.

### Folds

Forward in time by blocks of three months of the batch's first reading, November 2018 to May 2021, each tested on the
batches before it; the first block is history only.

## Limitations

1. Two steps, one after the other in every batch: no structure varies between batches.
2. No operator or press is recorded.
3. The time series' stops for shift changes and calibration were removed at source, so the hours omit them.
4. Some readings store day and month swapped; a batch's date is read whichever way is nearer the laboratory's start
   month (all within a month of it after).
5. The lots' laboratory results are few per lot and overlap between batches (a lot serves several).

## Mapping assumptions

- Conventions: the source records the press's readings; the steps are bounded by the first good tablet counted, a
  boundary read from the counter, not recorded as an event.
- Specification: recorded. The batch's product, strength and size are planned, and the lots' results are measured
  before the batch runs: the first specification in the evaluation written before execution.
- Opens campaign: the first batch of a campaign (code and campaign number) by first reading.
- Start-up: readings before "produced" first exceeds zero; production: the rest. Waste: the "waste" counter.

## Checklist

Status: ✓ shown, ✗ not shown, – not possible here (why), ☐ to do. Each note gives the headline figure; the
tables are in RESULTS.md.

### Mechanics

| Item | Status | Note |
|---|---|---|
| Specification to process mapping | ✓ | One process, two steps, every batch. |
| Extension | – | Every batch selects the same steps. |
| Contracts and self-selection | – | No agents. |
| Eligibility, floors and experience | – | No agents. |
| Accumulation along paths | ✓ | Hours over start-up and production. |
| Dependent metrics | ☐ | Waste at the start-up's hours. |
| Context in the trace | ☐ | |

### Empirical forecasting

| Item | Status | Note |
|---|---|---|
| Calibration | ✓ | 0.24 over at r 0.8. |
| Steps against the whole project | ✓ | Level, 5% each: one fixed structure. |
| Transfer to sparse project types | ☐ | Product codes with few batches. |
| Executor-specific forecasts | – | No agents. |
| Context after binding | ☐ | |
| Executor ranking stability | – | No agents. |
| Exposure predicting performance | – | No agents. |
