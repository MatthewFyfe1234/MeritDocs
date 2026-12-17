# SF buildings: rationale of the master

How the master is formed and why (importers/import_sf_buildings.py). Basis M2: the steps are plan review and the construction stages the city's inspections record, in the order the building code sets. Sources in source/SOURCES.md. Where the records depart from the code, that is a finding, not a reason to change the importer.

## Steps

- Plan review: from filing to the permit's issue.
- The construction stages, each reached at its first passed inspection, its time running from the stage before (or the issue): Start work, Foundation, Frame, Close in, Final.
- Failed inspections before a stage passed are its rework, the outcome metric.
- Close in is the code's insulation and lath or gypsum board inspections (108A): Insulation, Sheetrock nailing, Lath exterior, OK to cover, Ceiling inspection.
- Left out, the code's inspections the records hardly hold, so a step would be almost never used (counted 2026-12-15 on the 27,874 permits kept): slab or under-floor (108A.5.3), no inspection of its own; accessibility, 2 permits (Disabled access inspection); special inspections, none recorded (Insp quality control office, 11, the nearest). Not cut: the importer reads only the inspections passing a stage, so they change neither the master nor the forecasts. The trade inspections (Flues/vents/ducts 283, Mechanical 221) and the administrative entries are left out likewise.

## Jobs

- Plan review, the city's; Contractor, every construction stage, the contractor named on the permit (an owner-builder's permit names none).

## Specification

- The permitted works, with what the permit states: permit type, owner builder, estimated cost, stories, units, construction type, occupancy, use, structural notification, ADU.
- What the work is (2026-12-15), as 92% of permits share one type, over-the-counter alterations:
  - Purpose, from the description: to have finished work inspected (888), revise an earlier permit (2,822), answer a notice of violation (1,453), else new work.
  - The kinds of work the description names, 13, each 1 or 0 as a permit may name several: kitchen, bathroom, windows and doors, roof, siding, decks and stairs, signs and awnings (those the city names for over-the-counter permits), soft story (its ordered retrofits), structural, partitions, mechanical and electrical, fire safety, space added. Fixed on the descriptions alone, before any forecast.
  - Whether the use changes and the units added, from the existing and proposed.
  - The building's age, area and lot area, from the assessor's 2016 roll, before any permit here was filed, by block and lot (99% joined).
- Its parts, one per stage: site set-up, foundation, frame, walls and ceilings.

## Arcs

- A single chain, Application → Plan review → Start work → Foundation → Frame → Close in → Final, reasoned: no work beyond an inspection point without its approval (Building Code 108A.4).
- Departures from it: a stage passed before the stage before it is not taken (foundation 146, frame 721, close in 933, final 129 permits), findings.
- No bounds: the code orders the inspections but sets no periods.

## Proposals

- The DBI job card's full order of sign-offs, not found published.
- The 13 kinds of work as nodes rather than the building's descriptors. Permits naming one kind alone do pass different stages: of 1,533 soft story 72% have a foundation sign-off, of 2,191 windows and doors 2%. But a kind makes a stage likelier, not certain (47% of the 787 kitchens frame), where a node brings its steps every time, and the forecasts already read the kinds. It would mean rerunning the main tests.
- Cite 108A from American Legal once its page can be read (it refuses automated fetches).
