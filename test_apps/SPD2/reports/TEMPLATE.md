# <Dataset name>: report

Source: <dataset, version and citation>, <what it records>: <how many projects in all>, of which <how many> kept.

## Preparation

### The cut

Fixed before any forecast was run on the dataset:

- <What the steps are, and where they come from in the source.>
- <Which projects are kept, and which left out and why.>
- <Why this dataset, or this part of it, was chosen. Not by how well it forecasts.>

### The transformation

The importer (importers/<importer>.py) reads the source in data/<id>/source/ and writes:

1. master_specification.json: <nodes and descriptors>.
2. master_process.json: <jobs, steps, arcs and their basis>.
3. resources.json: <agents, tools and materials, and how they are identified>.
4. selections.json: <one per project, what it selects>.
5. trace.json: <what a record is, how it is dated, what each metric measures>.
6. dataset.json: <operators, uses, contexts, preparation>.

Not done: <what was considered and left out>.

### Folds

<How the projects are split for testing: forward in time by blocks of n months or days, each tested on the records
dated before it, or leave-one-out where dates are not real; the years kept.>

## Limitations

1. <One line each: what the data cannot show, and what that costs.>

## Mapping assumptions

- Conventions: <how far the source follows the model's step conventions: steps bounded by the products they hand
  on, named in the record or implied by the activity boundaries. No dataset in the evaluation follows them: each
  records activities, its products named only where it names an output (a milestone, an inspection passed).>
- Specification: <what its nodes were built from, and how far they are recorded or reconstructed. Where nodes are
  inferred from the activities recorded, in the absence of the specification and of domain expertise, the mapping
  to the process is partly circular: it shows the master objects can hold the domain, not that a specification
  written beforehand would select the right process.>
- <Each step or field: the source's field or status it is read from.>

## Checklist

Status: ✓ shown, ✗ not shown, – not possible here (why), ☐ to do. Each note gives the headline figure; the
tables are in RESULTS.md.

### Mechanics

| Item | Status | Note |
|---|---|---|
| Specification to process mapping | | <Coherent derivations for every project; any dropped, and why.> |
| Extension | | <The selection growing during execution.> |
| Contracts and self-selection | | <In simulation; on real data, if the source records who chose.> |
| Eligibility, floors and experience | | <Floors set, experience counted, eligible pools.> |
| Accumulation along paths | | <Which metrics accumulate, with which operators.> |
| Dependent metrics | | <A metric read at another's value at the step.> |
| Context in the trace | | <Which contexts, read from which record fields.> |

### Empirical forecasting

| Item | Status | Note |
|---|---|---|
| Calibration | | <Forward in time, or leave-one-out where dates are not real: share over at r against 1 - r.> |
| Steps against the whole project | | <Typical error, model against the whole-project baseline, and against the floor.> |
| Transfer to sparse project types | | <Steps pooled against the type's own cases, at small k.> |
| Executor-specific forecasts | | <The executor's own records against pooled, on the same steps.> |
| Context after binding | | <Error with the context against without, by step.> |
| Executor ranking stability | | <Ranks by speed and risk, year against year.> |
| Exposure predicting performance | | <Premise check: change per doubling of exposure, share of variation explained.> |
