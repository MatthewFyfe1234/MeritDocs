# MSHA: testing ideas

From the source's profile (source/ARCHITECTURE.md, its figures checked 2026-12-29 by script). No SNN testing yet (SNN.md empty). RESULTS.md holds the SPD testing: an inspection's six steps, offices as executors, the law's periods kept closely. The importer reads the 39,331 regular inspections (E01) begun in 2017 and 2018 and keeps 36,709, with a few of each table's columns (Violations 12 of 61, AssessedViolations 2 of 58); Conferences and CivilPenaltyDocketsDecisions not at all. Figures below are for those inspections' 181,691 violations unless stated.

## SNN

### The cut

- **Years.** Inspections, violations and quarterly employment run 2000 to 2026 (449,097 regular inspections in all): the same tests at ten times the size, and over long enough for drift, learning and diffusion.
- **Other inspections.** In 2017 and 2018 alone: 103(i) spot inspections of gassy mines 8,962, compliance follow-ups 7,245, spot 6,621, hazard complaints 2,498 (and 754 written), special emphasis 2,493, accident investigations 1,252 (fatal 67). Each a project of its own kind on the same offices: transfer between project types.

### The contract and its breaking

- **The abatement deadline.** The inspector sets each violation's due date. Of the 56,175 given a day or more and terminated, against the latest due date: on the due day 20,216, the day before 5,798, the day after 5,257, ten or more days late 5,558. Parkinson on a deadline the inspector sets, by the days given (1 day the commonest, then 2, 3, 7, 14). The cut does not read it (the abate step runs to the last violation).
- **Extensions.** 12,018 with a latest due date after the original: a contract re-issued, and who gets one; whether those abate later still.
- **Failure to abate.** 104(b) orders 482; citations replaced by an order 695. A contract broken, with its sanction recorded.

### Integrity of records

- **Termination dated by the inspector's return.** Of 83,007 terminated after the issue day, 31,659 fall within another inspection at the mine, 10,118 of them a compliance follow-up. The date records the check, not the repair: a measured gap between the work and its record, and a caution on reading lateness from it.
- **The inspector's ratings revised.** 26,343 contests decided. Of the 24,118 with both ratings, the judge changed negligence on 3,154 (13%), likelihood on 2,326, significant and substantial on 2,249; the penalty was cut on 33%. Conferences, 6,413 on 6,393 violations: upheld 3,994, modified 1,906, denied 431. How far an office's own records stand when checked: a failure at the inspect step, an outcome to rank offices on beside their hours.
- **Days on multiples of 5** (REPORT.md, 33%): the deadlines inspectors set, readable per violation.

### Agents

- **Operator and contractor.** Contractors cited on 11,900: two agent types at the abate step, on the same mines and standards.
- **The controlling company.** CONTROLLER_ID on inspections and violations: the agent above the operator. Does a company's record carry from mine to mine (the commons at company level), and do an office's inspections of one controller's mines differ.
- **The Review Commission's judges.** 18 decided these contests (53 in all years): settlement 24,063, default 1,920, dismissal 301. Their penalty cuts given the case, and stability between halves.
- **Offices.** No inspector ids are published (one inspector on 84% of these inspections), so the office remains the agent; the inspectors' number and supervisor-training hours as context.

### Secondary context

- **The penalty points.** AssessedViolations, on every one of these: the violator's history of violations, repeated violations (77,742 with any), mine and controller size, good faith (not shown on 4,176). MSHA's own scoring of the context, already in the records, against the next inspection's violations and abatement.
- **The mine's features.** Shafts, impoundments, refuse piles, explosive storage, draglines, construction, dust and noise samples taken: what the inspection had to cover, beyond the hours worked.
- **Gas hazard.** The mine's 103(i) listing and methane liberation (Mines, as it stands today): context for underground work.
- **Payment.** Last action Chapter 11 6,167, uncollectable 2,615; late-payment interest on 10,515. An operator's standing.
- **Special assessments.** 125,628 violations in all years (4%): MSHA's own flag of the serious, against the regular formula.

### Rare harm

- **Accident investigations after an inspection.** Fatal 67, non-fatal 365, non-injury 820 in 2017 and 2018: harm at a mine after its inspection, against the violations cited and abated. The rare-harm claim with harm recorded.

### Beyond forecast error

- **Screening.** Flag violations forecast to miss their deadline, or to be contested, and count the catch against the flagged.
- **Tracing an outcome.** A violation later vacated or modified, traced to the office and standard that issued it.

### What it cannot test

- Inspectors as agents (no ids). The inspection's own internal steps. The work of abatement itself: only its termination is dated, often at the return visit. Tools and materials.

### Order

1. The abatement deadline (Parkinson, extensions), with the termination dated by the return visit read first, as it decides what lateness means.
2. The inspector's ratings revised on contest and conference, as an outcome.
3. The years beyond 2017 and 2018, and the other inspection types.
4. The penalty points as the violator's history.
5. The rest.

Largest gain upstream, MSHA's open data (not downloaded): Accidents, every reported injury and illness with date, mine, contractor and narrative, keyed by MINE_ID. Harm by mine and quarter, far more than the investigations, traced back to the inspections and abatements before it. Then personal health samples (respirable dust, noise) and controller and operator history (who ran the mine when).

## SPD

RESULTS.md tests the inspection against the baseline, the steps, context, executors (the office), transfer, the selection as known, forecasting during progress, floors, deviations, allocation, contracts and re-issue, attribution, drift, the learning curve, the violations' descriptors and the times against the law's periods. Where an idea is above, only its SPD reading is given here.

### Contract

- **The abatement deadline as a contract's term** (above). The inspector sets the days to abate (read as a descriptor, its effect on Abate untested); terminations pile on the due day. Delivery against a term the contract states, and the term against the forecast at r.
- **Re-issued and broken** (above, Extensions and Failure to abate): the contract re-issued with a new term on 12,018, and who is granted one; broken, with its sanction, on 482 orders and 695 replaced citations.

### Execution

- **Complete once the output is recorded** (above, Termination dated by the inspector's return). The Execution definition counts a step complete once its outputs, or the soonest outputs that depend on them, are recorded: the abatement's time is the record's, and the return inspection is that soonest output (31,659 of 83,007).

### Eligibility and agents

- **The regulator's criteria on exposure** (above, The penalty points). The violator's history, repeated violations, size and good faith scored by the regulator, with its consequence in money: the model's criteria read from the trace against MSHA's own.
- **Two agent types on one job** (above, Operator and contractor): the operator's job held by either, comparability between them, once the importer names contractors as agents (the abatement records name operators only).

### Selection and extension

- **The assessment disputed** (above, conferences and contests): a step between the bill and the hearing the master lacks, the record revised.

### Transfer

- **The years and the other inspections** (above, The cut; 1,165,199 inspections of every kind 2000 to 2026, against the 39,331 read): forward in time across the decades, and the other inspection types as projects on the same offices.

### What it cannot test

Inspectors (no ids), self-selection, tools, materials, carbon. Worth much to SPD for contracts with stated terms, re-issued and broken, and for completion dated by the record.

### Order

1. The abatement deadline as a term, with extensions and failure to abate.
2. Completion dated by the return inspection.
3. The regulator's criteria against the model's.
4. The years and the other inspections.

Largest gain upstream: as for SNN, MSHA's accidents, harm by mine traced back to the contracts before it.

### From EVIDENCE.md, claim by claim (2026-12-30)

Only what the sections above do not hold, in the order to test.

- **An extension as a control event.** The abatement forecast again from the date the extension was granted, the event known then, against the forecast at the start.
- **A spread still multimodal.** The final order's second mode, with its receipt as the missing factor: check AssessedViolations for a date the assessment was delivered or received; if one, as context, and whether the mode goes.
- **Paths converging, nodes interacting.** The convergence run, whole and by step, and the interaction check by the number of violations.
