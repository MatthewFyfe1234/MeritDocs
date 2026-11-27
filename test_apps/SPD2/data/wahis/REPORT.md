# Avian influenza outbreaks (WAHIS): report

Source: WAHIS, the World Organisation for Animal Health's World Animal Health Information System, through its
public interface's API: outbreaks of high pathogenicity avian influenza in poultry, from events begun 2017 to 2024,
10,756 kept of 11,266 listed.

## Preparation

### The cut

Fixed before any forecast was run on the dataset:

- The projects are the outbreaks of the events of one disease, high pathogenicity avian influenza in poultry, begun
  2017 to 2024: one disease notified the same way across many countries and years.
- An outbreak is kept with a start, an end on or after it, and its animals at risk counted (left out: 318 refused
  by the API, 57 with no start or end, 135 with no animals at risk given).
- Chosen to show a plan mapped before any outbreak, which an outbreak, once found, derives from the measures it
  needs. Not chosen by how well it forecasts.
- Record quality (trust-*.txt in data/prospectingclaude/): start and end dates reported by national authorities,
  days unbunched; no step begun before one feeding it.

### The transformation

The importer (importers/import_wahis.py) fetches the events and outbreaks into data/wahis/source/ and writes:

1. master_specification.json: the outbreak, with its country, kind of unit and species (categorical), animals at
   risk and its event's outbreaks before it (numerical), all known when it is found; a node for each control measure
   it may need.
2. master_process.json: 13 steps in one job, the veterinary service: a step for each group of control measures
   (cull, dispose, disinfect, zone, trace, quarantine, control movement, survey the zone, survey outside it, screen,
   control wildlife, vaccinate), culling, disposal and disinfection in turn and the rest alongside, then resolve; 24
   arcs, each its own product.
3. resources.json: 92 agents, each country's veterinary service.
4. selections.json: one per outbreak, the measures it applied as instances.
5. trace.json: one record per step and metric.
   - days: at each measure 0, a placeholder, not an observation (a project is delivered only once every step has a
     record); at resolve, from the outbreak's start to its end.
   - killed: the animals killed and slaughtered, at resolve, where a count is given; else unrecorded.
6. dataset.json: days accumulate along paths.

Not done: laboratory confirmation, reported for the event, mostly, not for each outbreak; the measures' own times,
which WAHIS does not record.

### Folds

Forward in time by half-year of the outbreak's start, 2017 to 2024, each tested on the records dated before it, up
to 300 outbreaks a half-year; the first is history only.

## Limitations

1. WAHIS dates no measure: each is recorded at 0 days, a placeholder that trains its forecast at 0, the outbreak's
   days all at resolving it.
2. 2,530 outbreaks list no measures: they derive resolve alone.
3. An outbreak's end is when the country reports it ended, which may lag the work.
4. Countries report at different detail; the agent is a country's whole service.
5. The animals killed sum the species counted, slaughter included; unrecorded where no count is given.
6. Only ended outbreaks are kept: the latest lean to the short ones, most in the last forward fold, where
   calibration is then optimistic.
7. No tools or materials.

## Mapping assumptions

- Measures: controlMeasures with status applied, grouped into steps by the importer's MEASURES (23 names to 12
  steps).
- Resolve: outbreak startDate to endDate. Agent: the event's country, as its veterinary service.
- Unit: epiUnitType; species: the species with the most animals at risk; animals at risk: susceptible, summed.

## Checklist

Status: ✓ shown, ✗ not shown, – not possible here (why), ☐ to do. Each note gives the headline figure; the
tables are in RESULTS.md.

### Mechanics

| Item | Status | Note |
|---|---|---|
| Specification to process mapping | ✓ | Each outbreak derives the steps of the measures it applies, from one plan mapped before any. |
| Extension | – | Measures are reported, not timed, so when each was added is unknown. |
| Contracts and self-selection | – | A country's service responds to its own outbreaks. |
| Eligibility, floors and experience | – | Not recorded. |
| Accumulation along paths | ✓ | Days, by the time operators. |
| Dependent metrics | – | None defined. |
| Context in the trace | ☐ | Season. |

### Empirical forecasting

| Item | Status | Note |
|---|---|---|
| Calibration | ✗ | Long outbreaks run over: 0.32 over at r 0.8. |
| Steps against the whole project | ✗ | 47% against 45%. |
| Transfer to sparse project types | ☐ | Countries with few outbreaks, from the others. |
| Executor-specific forecasts | ☐ | A country's own outbreaks against all. |
| Context after binding | ☐ | |
| Executor ranking stability | – | |
| Exposure predicting performance | – | |
