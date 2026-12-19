# Taipei buildings: rationale of the master

How the master is formed and why (importers/import_taipei.py). Basis M2: the steps and their order are those Taiwan's Building Act sets, each between two dates the permits record. Sources in source/SOURCES.md. Where the records depart from the Act, that is a finding, not a reason to change the importer.

## Steps

- Apply for permit: the owner applies, with the drawings of a registered architect (Art 13, 30). Recorded at 0 days on the day the application was first registered: an event, its date known, as the design before it is not dated.
- Approve permit: from that day to the building permit's issue. The office reviews the application, within 10 days, 30 for public use or a complicated structure, returning what fails for the owner to correct within 6 months (Art 30, 33, 35, 36). Median 147 days, 3% within 30, so most of it is the corrections and the other reviews, not the office's own days. The application's date is in the permit's notes (首次掛號日期), on 99.8% of the buildings.
- Start work: from the building permit's issue to the start of work, which the owner must report with the contractor and the supervisor. The Act allows 6 months, extended once by 3 (Art 54): 63% started within 6, 93% within 9.
- Build: from the start to the completion. The permit states the months allowed, counted from the start, extended once by up to a year (Art 53): the median building took 0.74 of them, 33% ran over.
- Approve occupancy: from the completion to the occupancy permit, applied for by the owner with the contractor and the supervisor, the city inspecting within 10 days, 20 for public use (Art 70). Median 102 days, so most of it is the application and its corrections, not the inspection.

## Jobs

- Designer (apply), Owner (start), Contractor (build), Construction Management Office (approve permit, approve occupancy).
- The application is the designer's job, though the owner is its applicant, as it is the designer's drawings that are reviewed and the designer the permit names: 1,158 of them, 178 with 10 buildings or more. 98% of the buildings are in one linked group of designers and contractors, so the effects of the two can be told apart.
- The contractor is the agent of Build, 1,585 of them, 157 with 10 buildings or more. The owner is masked in the source and the office's inspectors not named, so their steps name no agent.

## Specification

- The building as its permit states it: kind (new build, extension, repair, alteration), structure, main use, whether for public use, zoning, district, buildings, homes, building area, site area, cost, plots, months allowed.
- The district from the plots' land sections (臺北市文山區…), by the city's romanisation; the site area the arcade's and the rest of the site's (騎樓基地面積, 其他基地面積).
- Every field is the building permit's, not the occupancy permit's, so as approved. Whether the published permit shows later design changes, making them as amended, is unchecked.
- Structure, main use and zoning are grouped from the source's labels (the importer's STRUCTURE, USES, ZONE); the main use is the one with the most floor area, parking and plant left out.
- Cost is a descriptor, not a metric: set at the permit, and nearly unchanged at completion (71% within 1%), it looks like floor area at a standard rate, not what was spent.
- The months allowed are a plan to compare Build with, read by nothing (2026-12-18), as the parks' planned days; were they read, Build alone, as they are set when the permit is approved.
- Approve permit is forecast in hindsight: the rest describes the building as approved, which the review may have changed from the building applied for, and the source does not hold the application's. The steps after it read what was known by then.
- Its parts, each bringing Build: basement (levels, floor area, parking area), storeys (levels, floor area, the homes' area, the offices' and shops' area) and roof structures (floor area), summed from the permit's list of floors; and minor works (items), the fences, retaining walls and the like the permit lists (雜項工作物), structures of their own beside the building, on 4,607 of the 6,651.
- Special structure, diaphragm wall and hillside, from the permit's notes, only where the note states it of this building.
- The forecasts read all but public use, zoning and the months allowed; public use and zoning follow from the size and the main use; kind, structure and main use already make 100 groups of like buildings, 94% of the buildings in groups of 20 or more.

## Arcs

- Proposed building → Apply for permit → Approve permit → Start work → Build → Approve occupancy → occupancy permit, a single chain, reasoned from the Act, every building taking each arc; each cites its article (Art 13, 30, 33, 53, 54, 70, 71, 73).

## Left out

- The inspections during construction (Art 56), the building's stages floor by floor: the Act requires them, the permits do not record them. So Build is one step, and what stands on each floor describes it without dividing it.
- The design, before the application: no date is given for it.
- Applying for occupancy (Art 70), by the owner with the contractor and the supervisor: it falls between the completion and the occupancy permit and its day is not given, so it is within Approve occupancy.
- The owner's corrections during the review (Art 36), apart from the office's own days: only the first registration and the issue are dated.
- Top-down construction and precast, though the notes name them (535 and 484 times): nearly all are standard conditions, not what is built.
- Buildings occupied in phases (48), as they have no one completion; those with a date missing (235) or out of order (111).

## Proposals

- The permit as a node of the specification, under the building, holding what is the permission's rather than the building's (kind, public use, months allowed, cost, special structure) and bringing Approve permit, Start work and Approve occupancy, the physical parts bringing Build.
- The supervisor, named on 100% of permits and the designer too on 68%: no step with a time of its own, so decide whether to enter as a step beside Build, taking the same days, or be read from the source by the test that needs it. The designer's effect on Build (TBP's separability test) is likewise for the test to read, the designer being the agent of the application alone.
- Green building: 1% of permits' notes in 2001 to 2003, 92% from 2022, but as rules the building must meet, so a measure of the rule spreading, not of firms choosing it. Incentives taken up (the green building label, urban renewal, the rebuilding of unsafe old buildings) may be a choice: to read.
- The months allowed against their formula, Taipei's rule of months a floor: to find, and to see how often it was extended.
- The months allowed as a plan to compare the forecast with.
