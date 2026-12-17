# DSLIB construction: rationale of the master

How the master is formed and why (importers/import_dslib_construction.py). Basis M3: the steps and arcs are the schedules of one contractor's residential buildings.

## Steps

- A step per kind of activity, in its trade's job: the estate's activities are the steps; the single houses' finishing activities taken as the estate's (SYNONYMS), their structural activities as their phase's one step (PHASES).
- The apartment building's activities repeat block by block and floor by floor, and land on the houses' steps.

## Jobs

- The trades: Builder, Roofing, Exterior joinery, Site works, Painting, Ventilation, Sanitary and heating, and the rest. No resources are recorded: the trades do the work, unnamed.

## Specification

- The residential building, with its planned cost and duration; its structure, envelope, plot, services (ventilation, sanitary and heating, electrics, utilities), walls and ceilings, floors, joinery and kitchen, each part bringing its trade's steps.
- A project selects the nodes whose steps its schedule holds: an estate house derives the finishing, a single house the structure and the finishing, the structural work the structure alone.

## Arcs

- The schedules' own links (data), those running backwards against SEQUENCE left out; the rest reasoned.

## Proposals

- No protocol to find: a standard construction sequence and reference durations (RSMeans crew rates) are the nearest check, on the order and on the forecasts' typical values. Not yet read.
