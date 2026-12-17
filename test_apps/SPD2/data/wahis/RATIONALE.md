# WAHIS: rationale of the master

How the master is formed and why (importers/import_wahis.py). Basis M2: the steps and order reasoned from the protocols the work follows, sources in source/SOURCES.md. Where the records depart from a protocol, that is a finding, not a reason to change the importer.

## Steps

- Confirm: investigating the suspicion and confirming the outbreak (EU 2020/687 Art 6, 11), diagnosis, finding what the outbreak needs. Which measures it needs is its selection, not an order: no step hands out the work. Brought by the outbreak; WAHIS reports laboratory confirmation mostly for the event, so its records are inferred (REPORT.md), though every outbreak reported was confirmed.
- One step per control measure WAHIS reports applied, its names grouped (MEASURES): Cull (stamping out, selective killing and disposal, slaughter), Dispose (three disposal and inactivation measures), Disinfect, Zone, Trace, Quarantine, Control movement, Survey the zone, Survey outside the zone, Screen (screening, ante and post-mortem inspections), Control wildlife, Vaccinate.
- Report the outbreak over: WAHIS's end date, the country's report that the outbreak ended, and no more than that. Under the protocol an outbreak ends when its last zone is lifted (Art 55), and the times fit that for Germany, the United Kingdom, France and the USA; Hungary, Italy and most of Bulgaria report an end too soon for it (RESULTS.md, Times against the protocols' periods). Named Resolve, as the zones' lifting, until 2026-12-16; not split by how long it took, as a step is the same whoever does it.
- Untimed but that: WAHIS dates no measure, so each is a 0-day record; the outbreak's days and the animals killed are recorded on Report the outbreak over.

## Jobs

- The importer's skillsets, WAHIS having none: Containment (zone, quarantine, movement), Surveillance (confirm, trace, the surveys, screening), Destruction (cull, dispose, disinfect), Vaccination and wildlife, Resolution (report the outbreak over).
- Every step's agent is the reporting country's veterinary service, the source's agent.

## Specification

- The outbreak, with what is known when it is found: country, protocol, kind of unit, species, animals at risk, outbreaks before it in its event, outbreaks near it.
- Outbreaks near (2026-12-15): the others open within 10 km when it started, the EU's surveillance zone (2020/687, Annex V), whatever the event or country, known that day; 50% have none, 10% have 14 or more.
- Its measures under what they act on (PARTS): infected premises (cull, dispose, disinfect), restricted zone (zone, movement, survey the zone), contacts (trace, quarantine), surroundings, inspected animals, wildlife, population at risk. Each measure applied is its own node, as countries apply them one by one.
- Protocol: the one the reporting country follows (EU and UK, USA, Canada, Korea to 2021, Korea from 2022, Philippines, other), split by period where it changed (Korea's culling radius, 3 km to 2021, 500 m to 1 km from 2022). South Africa and Nigeria stamp out and fall under other.

## Arcs from the sources

Each carries its article in master_process.json (source), its basis reasoned, so the departure counts can tell these from the rest: 11 of 28.

- The suspicion, the one product from ★, into Confirm (Art 6, 11).
- The confirmation, from Confirm into Cull, Zone, Quarantine and Trace (Art 7, 8, 12, 21: on confirmation, at once; the infected premises culled and quarantined at once); and the outbreak report into Report the outbreak over.
- Cull → Dispose → Disinfect (Art 12(1)(c), 15, Annex IV).
- Zone → Control movement (Art 21, 27) and Zone → Survey the zone: the zone's premises are visited (Art 26).
- Trace → Survey the zone (Art 14: sampling from the enquiry) and Survey the zone → Survey outside the zone (Art 26, 41; the Philippines widening from 1 km to 7 km).
- Zone, Disinfect and Survey the zone → Report the outbreak over: reasoned, without a citation. The protocol sets when the zones may be lifted, the premises cleaned and the visits clear (Art 39, 55; Canada's surveillance starting at decontamination, its zone revoked after 28 days), not when a country reports the end, and 40% of the EU's are reported sooner.

## Arcs reasoned without a source

- Surveillance in turn, one team working through it, the confirmation entering it only at Trace, a product passing the steps an outbreak skips: Survey outside the zone → Screen, Screen last as no source places it.
- Each other measure also into Report the outbreak over, as what else takes its product may not run: a product passes skipped steps only within the receiving step's job.
- Confirm → Control wildlife and Confirm → Vaccinate: responses to the confirmed outbreak, no source placing them (before, orders of their own from ★).

## Left out

- Lifting the protection zone (Art 39), a step the source requires and the records do not hold (in for part of 2026-12-15): WAHIS reports no lifting, so every record was inferred, at 0 days against the weeks the protocol sets, and in 976 outbreaks no zone was reported to lift. Its waiting period is held against the outbreak's days in RESULTS.md instead.
- Radius culling in the specification: it kills on other farms, not the outbreak's premises, so the outbreak's Cull is one step; the protocol descriptor carries the difference.
- Containment in turn: the infected premises are quarantined on confirmation, contacts after tracing, so no single order holds.
- Trace → Cull and Trace → Quarantine (in until 2026-12-15, after review): tracing finds contacts to cull or quarantine (Art 17–18), but a step waits for all its inputs, so the arcs held up the infected premises' culling and quarantine, done at once (Art 7, 12); WAHIS records no contact's measure apart.

## Proposals

- Departure counts per arc: here only which measures are reported together, WAHIS dating none.
- The USA's 14 days, used as its least wait in RESULTS.md, come from a search summary: confirm in the APHIS document.
- Findings only, never a cut: the outbreaks under EU rules (50.4%) against all; the radius-culling countries (6.8%) against the rest; each with the protocol descriptor in place.
- The Philippines' earlier 10 km quarantine zone: split by period once its dates are found.
- To read: the APHIS Red Book (over the fetch limit), Defra, AUSVETPLAN, Nigeria's emergency plan.
