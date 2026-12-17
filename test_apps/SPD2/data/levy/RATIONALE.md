# Machine shop (Levy): rationale of the master

How the master is formed and why (importers/import_levy.py). Basis M4: the steps follow the routing most orders take.

## Steps

- Each operation reported, grouped into a step (STEP_OF): Turning and milling (with its setups and rework), Machining check, Stress relief and nitration, Laser marking, Flat grinding, Lapping, Round grinding, Fixes and changes, Final inspection, Packing.
- A step's records one per report: its hours from start to completion (setup, production and breakdown alike) and the parts rejected.

## Jobs

- The worker's trade: Machining, Quality control (both checks), Heat treatment, Finishing (marking, flat grinding, lapping), Round grinding, Fixes, Packing.
- Agents: the worker named; tools: the machine, where the resource is one.

## Specification

- The ordered parts, with the quantity; the part, with its type (a part made in fewer than RARE orders grouped as "other part"); its machined form, marking, ground faces, hardening, lapped faces, round-ground diameters; a revision.

## Arcs

- The routing (ORDER, reasoned): machining before its check before heat treatment before the finishing, marking, flat grinding and lapping, before round grinding, before final inspection and packing; each step also from the work order where an order starts there. An order reaching a step out of that order keeps the step.

## Proposals

- No protocol to find: a machine shop's routings are private. The master rests on the observed order alone.
