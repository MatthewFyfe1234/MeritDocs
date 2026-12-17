# Avian influenza outbreaks (WAHIS): report

Source: WAHIS, the World Organisation for Animal Health's World Animal Health Information System, through its
public interface's API: outbreaks of high pathogenicity avian influenza in poultry, from events begun 2017 to 2024,
10,756 kept of 11,266 listed.

## Record quality

From trust-*.txt in data/prospectingclaude/.

- Start and end dates reported by national authorities.
- Days unbunched.
- No step begun before one feeding it.
- WAHIS dates no measure: each is recorded at 0 days, a placeholder that trains its forecast at 0, the outbreak's
  days all at resolving it.
- The confirmation is not timed per outbreak (laboratory confirmation is reported mostly for the event): its
  records are inferred, one per outbreak.
- The animals killed sum the species counted, slaughter included; unrecorded where no count is given.

## Preparation

### The cut

Fixed before any forecast was run on the dataset:

- The projects are the outbreaks of the events of one disease, high pathogenicity avian influenza in poultry, begun
  2017 to 2024: one disease notified the same way across many countries and years.
- An outbreak is kept with a start, an end on or after it, and its animals at risk counted (left out: 318 refused
  by the API, 57 with no start or end, 135 with no animals at risk given).
- Chosen to show a plan mapped before any outbreak, which an outbreak, once found, derives from the measures it
  needs. Not chosen by how well it forecasts.

### The transformation

The importer (importers/import_wahis.py) fetches the events and outbreaks into data/wahis/source/ and writes:

1. master_specification.json: the outbreak brought under control, with its country, the protocol the country follows
   (RATIONALE.md), kind of unit and species (categorical), animals at
   risk, its event's outbreaks before it and the others open within 10 km of it that day (numerical, the last added
   2026-12-15), all known when it is found; beneath it, what the measures act
   on, each measure applied its own node, as countries apply them one by one:
   - the infected premises (cull, dispose, disinfect), the restricted zone (zone, control movement, survey the zone),
     the contacts (trace, quarantine);
   - the surroundings (survey outside the zone), the inspected animals (screening), wildlife and the population at risk
     (vaccinate), each of one measure, the part its node.
2. master_process.json: 14 steps in five jobs by skillset (containment: quarantine, movement control, zoning;
   surveillance: confirmation, tracing, surveys in and outside the zone, screening; destruction: culling, disposal,
   disinfection; vaccination and wildlife control; resolution: report the outbreak over), every one the
   veterinary service's: the confirmation, from the suspicion, the one product from outside; a step for each group
   of control measures; and the outbreak reported over; 28 arcs, 11 of them citing the protocol article they follow
   (RATIONALE.md, 2026-12-15).
3. resources.json: 92 agents, each country's veterinary service.
4. selections.json: one per outbreak, the parts its measures act on and the measures it applied as instances; each
   selection derives exactly the steps its records reach.
5. trace.json: one record per step and metric.
   - days: at each measure 0, a placeholder, not an observation (a project is delivered only once every step has a
     record); at the report of the end, from the outbreak's start to its end.
   - Confirm: a 0-day record for every outbreak, inferred, as WAHIS does not time an outbreak's confirmation.
   - killed: the animals killed and slaughtered, at the report of the end, where a count is given; else unrecorded.
6. dataset.json: days accumulate along paths.

Not done: laboratory confirmation, reported for the event, mostly, not for each outbreak; the measures' own times,
which WAHIS does not record.

### Folds

Forward in time by half-year of the outbreak's start, 2017 to 2024, each tested on the records dated before it, up
to 300 outbreaks a half-year; the first is history only.

## Limitations

1. 2,530 outbreaks list no measures: they derive the confirmation and the report of the end alone.
2. An outbreak's end is when the country reports it ended, and countries mean different things by it: 40% of the
   outbreaks under EU rules end before the 30 days the rules require (1% of Germany's, 91% of Italy's, all of
   Hungary's), so for some it is not the zones' lifting (RESULTS.md, Times against the protocols' periods). The days do
   not compare countries' speed.
3. Countries report at different detail; the agent is a country's whole service.
4. Only ended outbreaks are kept: the latest lean to the short ones, most in the last forward fold, where
   calibration is then optimistic.
5. No tools or materials.

## Mapping assumptions

- Measures: controlMeasures with status applied, grouped into steps by the importer's MEASURES (23 names to 12
  steps).
- Report the outbreak over: outbreak startDate to endDate. Agent: the event's country, as its veterinary service.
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
| Calibration | ✗ | Forward 0.39 over at r 0.8 (baseline 0.56): each half-year's past holds only the outbreaks already resolved. Leave-one-out 0.17. |
| Steps against the whole project | ✓ | 52% against 93%, on the 263 of 500 both forecast (the model 339). |
| Transfer to sparse project types | ☐ | Countries with few outbreaks, from the others. |
| Executor-specific forecasts | ☐ | A country's own outbreaks against all. |
| Context after binding | ☐ | |
| Executor ranking stability | – | |
| Exposure predicting performance | – | |
