# SF buildings: testing ideas

From the source's profile (source/ARCHITECTURE.md, its figures checked 2026-12-29 by script). SNN.md runs 9 tests with the permit's contractor as the one agent and a failed inspection as the outcome (strengths hold, days +0.60 and failed inspections +0.47 between halves; caseload; no all-rounder); it set aside the tests on several agents per project and on year bands. The importer keeps permits filed 2017-2018 that passed a final, 27,874 of 69,466; the inspectors, the other contacts, the request dates and the revised cost are unread. The ideas below are those not yet covered.

## SNN

### The inspector in the outcome

- **Inspectors as raters.** 79 inspectors named; among the 62 with 1,000 or more passes and fails (52 with 2,000 or more), the share failed runs from 1.4% to 29.2% (median 10%). SNN.md's contractor outcome effects are read from whoever inspected: how far a failed inspection is the contractor's work and how far the inspector's, the integrity of the outcome metric itself. Inspectors work in 19 districts, a median 7 each, so a contractor meets several.
- **Inspectors as agents.** The inspection as a step with its own agent: their fail rates between halves, and whether a strict inspector's passes last (fewer later failures at the next stage).

### Several agents per project

- **The permit's whole team.** Contacts over all years: authorised agent 150,025, architect 98,356, engineer 72,517, expediter 26,357, designer 16,256. Of the 2017-2018 permits with contacts (49,420): an architect on 8,472, an engineer on 7,220, an authorised agent on 6,516, an expediter on 1,866 (2,365 expediters, 1,680 firms). The review step's agents: SNN.md found contractors differ at review, which the city does, and asked whether it is their caseload or their drawings; the architect or expediter answers it. Teams that recur, and the continuity and diffusion tests SNN.md set aside.
- **Contractors replaced.** 9,675 contractor rows carry an end date: a hand-off mid-project, if the end date falls before the permit's close (to check, since it may only mark the close).

### The full years

- **Every filing year** (958,441 permits, 113,635 filed in the 1980s; a few dated 1901 to 1979, mis-entered). The cut reads 2017 and 2018; all years give year bands for drift, exposure and departures, contractors over their careers, and the rules changing.

### The contract

- **Priority review bought or granted** (on 0.7% of permits, 2% of those filed 2017-2018). Premium 1,782 (a fee for faster review), state ADU 2,784 (a statutory review period), clean energy 702, unit legalisation 646. Review against its promised term: Parkinson at the deadline, priorities reordering the queue at plan review, and whether premium permits gain at review only.
- **Cost revised** (filled on 74%). On 2017-2018 permits with both costs above zero, the revised cost differs from the estimate by more than 10% on 12,849 of 51,819 (the earlier draft's 13,256 of 46,942 not reproduced by that measure); above on 17% of all permits, below on 4%. The specification re-stated, a contract re-issued, an outcome beside days and failures.
- **The city's response.** From the inspection's request to its scheduled date: median 0 days, 90% within 2; rescheduled 18,693 (the earlier draft's 18,378 not reproduced). By inspector and district.

### Failures kept

- **Permits that never finish.** Expired 165,514, cancelled 35,269, withdrawn 8,448 over all years; of those filed 2017 and 2018, cancelled 2,930, expired 1,520, withdrawn 921, still issued 24,334. Failure as an outcome by contractor and architect, where the cut keeps only those passing a final.
- **Complaints and violations.** 69,832 complaint inspections (investigations 38,696, notices of violation issued 408): a building's record before a permit, enforcement as a second process on the same blocks and lots, rare harm traced to the permits and contractors before it.

### Records and channels

- **Online submission spreading.** Website applications rise from 0.5% of permits in 2020 to 8.5% in 2025: an innovation's uptake, by contractor and expediter.
- **Inspection requests.** By phone line (248,338), website (147,770), online (37,210), or staff: the request channel as context on the stage's days.
- **The building.** Plansets, site permit, use and occupancy changes: descriptors.

### Beyond forecast error

- **Screening.** Flag permits forecast to fail a stage, or to expire, at filing.
- **Choosing.** A contractor and architect pair among those used for like permits.

### What it cannot test

- Hours and the work between inspections: dates only. The trades (electrical, plumbing) under their own permits, not on disk. Tools and materials. The assessor's roll is 2016's only.

### Order

1. The inspector held in the failed-inspection outcome, and inspectors as agents.
2. The permit's team (architects, engineers, expediters) as the review step's agents.
3. All years: year bands, drift and careers.
4. Priority review as a contract (Parkinson).
5. Permits that never finish.
6. The rest.

Largest gain upstream (DataSF, not downloaded): the electrical and plumbing permits, the trades on the same addresses, more agents and stages per project; DBI's complaints and notices of violation in full. Then the state licence board's records (licence status, discipline) for the contractors.

## SPD

RESULTS.md tests the whole and the steps (review, then the inspected construction stages), the running stages counted, context, the contractor as executor, transfer between permit types, forecasting during progress, the project's own record, criteria and floors, deviations, allocation from the trace and contracts (no gain shown). A stage is reached at its first passed inspection. Where an idea is above, only its SPD reading is given here.

### Rework and quality

- **Rework as its own metric.** Of 446,521 permit-stage pairs with a pass or fail, 57,685 have a failed inspection and 30,573 a pass after the first failure (30,221 on a later day). The failures before a stage passed are already a metric of their own (failed); the rework's days are folded into the stage's now; read apart, the failures and their days by contractor, the definition's second choice.
- **The failed inspection as quality** (above, Inspectors as raters): 68,141 failed of 599,955 permit inspections with a result, a categorical metric of the stage forecast at r beside its days, the inspector held as the control's agent.

### Contract

- **The specification changed** (above, Cost revised): the need re-specified during the work, a contract re-issued. Whether revised permits run longer than forecast, and whether the re-issued contract forecasts them better.
- **A term bought** (above, Priority review bought or granted): a contract's term set by price or by law, at review, against the queue.

### Eligibility and agents

- **Several jobs per project** (above, The permit's whole team): the review step's agents (architect, engineer, expediter), where the contractor holds construction. Qualifications by licence (License1 on the contacts), eligibility for the construction jobs.
- **Hand-offs** (above, Contractors replaced): a job's contract ending before the project, once the end dates are checked.

### Failures kept

- **Projects not delivered** (above, Permits that never finish): the failed project as an outcome, by contractor and architect, where the cut keeps only the finished.

### What it cannot test

Self-selection (the owner chooses the contractor), tools, materials, carbon, effort between inspections, subcontractors (175 named). Worth to SPD for rework recorded apart from first-time work, and several jobs per project.

### Order

1. Rework and the failed inspection as outcomes, the inspector held.
2. The revised cost as re-issue.
3. The permit's team as agents of review.
4. Projects not delivered.

Largest gain upstream: as for SNN, the electrical and plumbing permits, more jobs per project.

### From EVIDENCE.md, claim by claim (2026-12-30)

Only what the sections above do not hold, in the order to test.

- **A control event as context.** The failed inspections at an earlier stage, known when the next begins, as context on the later stages; and a stage's days given those failed so far, a metric depending on another set during execution.
- **Portfolio risk.** A contractor's permits running at the same time: do their overruns move together beyond chance, and the contractor's summed overrun at r 0.8 assuming them independent against allowing a shared factor. The claim at the level of a firm's book of work.
- **Choosing by the forecast.** The contractor chosen by the forecast among those who did like permits, scored on what the chosen then delivered.
- **Tracing an outcome.** Which stage's failed inspections account for the final overrun.
- **The client as context.** Owners and developers named among the contacts, repeat clients across permits (count first).
- **COVID.** Stages open in 2020 against those before and after.
