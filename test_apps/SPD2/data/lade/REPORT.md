# Parcel pickups (LaDe, Yantai): report

Source: LaDe (Wu et al., KDD 2024), Cainiao Network's last-mile dataset, pickups in Yantai (LaDe-P), May to October
2022: 1,146,781 pickups by 2,593 couriers in 30 regions, of which 31,391 kept, one region's.

## Record quality

From trust-*.txt in data/prospectingclaude/.

- Acceptance and pickup times logged by the couriers' app, none typed in.
- Minutes unbunched (multiples of 5 and 10 at 20% and 10%, as chance gives).
- The source gives month and day without the year; 2022 is taken from the dataset's paper.
- Coordinates are perturbed by the source for privacy; not used.

## Preparation

### The cut

Fixed before any forecast was run on the dataset:

- The step is the pickup: the courier accepts the task and picks the package up, within the window the customer asked
  for.
- The projects are the pickups of one region, the median of Yantai's 30 by number of pickups (region 108), every
  courier's six months kept whole; the city as a whole is too large for the model.
- Yantai is the city the dataset calls small; its full per-city file was taken, the five-city sample covering only
  March and April. Not chosen by how well it forecasts.

### The transformation

The importer (importers/import_lade.py) reads the source in data/lade/source/ and writes:

1. master_specification.json: the package, with its area type (categorical) and the minutes of the window asked for
   (numerical), both known when the task is accepted.
2. master_process.json: one job, one step, pick up.
3. resources.json: 162 couriers, by their anonymised id.
4. selections.json: one per package.
5. trace.json: one record per pickup, dated by its acceptance, naming its courier.
   - minutes: from acceptance to pickup.
6. dataset.json: minutes accumulate along paths; the step is forecast in the context of the hour of acceptance.

Not done: deliveries (LaDe-D), which are other packages, not the same ones picked up; the courier's route within the
day; a late-pickup metric, every pickup falling within its window.

### Folds

Forward in time by month of acceptance, May to October 2022, each month tested on the records dated before it; May
is history only.

## Limitations

1. One step per package: the process has no structure to forecast through.
2. A courier's pickups interleave within a route, so a pickup's minutes include work on others.
3. Most couriers in the region have few pickups (a median of 4); most pickups are by a few couriers.
4. Only pickups made are recorded: the source holds no pickup left undone.
5. No tools or materials.

## Mapping assumptions

- Pick up: from accept_time to pickup_time.
- Window: from accept_time to time_window_end, in minutes; a window already closed when the task was accepted is 0
  minutes left, a judgement: the time left, not a negative.
- Area type: aoi_type. Agent: courier_id.

## Checklist

Status: ✓ shown, ✗ not shown, – not possible here (why), ☐ to do. Each note gives the headline figure; the
tables are in RESULTS.md.

### Mechanics

| Item | Status | Note |
|---|---|---|
| Specification to process mapping | ✓ | One step for every package. |
| Extension | – | One step. |
| Contracts and self-selection | – | Whether couriers choose tasks or are dispatched is not recorded. |
| Eligibility, floors and experience | – | One job, no qualifications to tell apart. |
| Accumulation along paths | – | One step. |
| Dependent metrics | – | One metric. |
| Context in the trace | ✓ | The hour of acceptance, read from the record's time. |

### Empirical forecasting

| Item | Status | Note |
|---|---|---|
| Calibration | ✓ | 0.19 over at r 0.8 (on the rerun; 0.18 before). |
| Steps against the whole project | – | One step: the model and the baseline coincide without context. |
| Transfer to sparse project types | ☐ | Area types as types. |
| Executor-specific forecasts | ✗ | Couriers with 100+ past pickups: 30% pooled and own. |
| Context after binding | ✓ | The hour: 35% to 31%. |
| Executor ranking stability | ☐ | Month on month. |
| Exposure predicting performance | ☐ | |
