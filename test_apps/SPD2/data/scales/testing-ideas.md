# SCALES: testing ideas

From the source's profile (source/ARCHITECTURE.md, its figures checked 2026-12-29 by script). SNN.md runs ten tests: random assignment, the steps' spread, agents' strengths, no all-rounder, priorities, step-specific strengths, the metric's effect, matching gain, credit backwards, specialists. RESULTS.md holds the SPD testing, answers against their deadline among it. The importer reads the stages' labels, judges and lawyers; firms, the FJC outcome fields, parties and the docket text beyond the stages are unread.

## SNN

### The full data

- **Other districts.** Six case types in one district; SCALES holds every federal district by query (its documentation; not checked here). The same tests across districts give the commons and transfer between courts, and judges' effects with more random draws.
- **Cases filed from 2018.** Left out of testing as the open ones lack their longest; the closed are on disk. Read with running steps counted (RESULTS.md's at-least-this-long), they lengthen the judges' and lawyers' records.

### Contracts, deadlines and control

- **Dates set by the court.** About 19,000 entries set a date ("due by", "on or before"; counts by pattern). Filings against their own deadline at every stage, not only the answer (RESULTS.md): Parkinson, and which side files late.
- **Extensions.** 16,321 motions for more time labelled, an extension named in about 46,000 to 48,000 entries: a contract re-issued, asked by one side and granted by the judge. Who asks, how often, each judge's rate of granting, and what it costs downstream.
- **Hearings stricken and reset.** A hearing, conference or date stricken in about 34,000 to 38,000 entries, a motion in 15,734. Status hearings 91,092: the judge's monitoring, its frequency against the case's duration. The plan revised, as control context.
- **Default judgments.** 1,008 cases labelled with one: a party failing to act at all, the contract broken.
- **Unopposed motions.** 24,638 entries labelled bilateral or unopposed: the two sides agreeing, as context on the step's time.
- **The 2020 general orders.** Deadlines suspended court-wide (about 5,300 to 6,600 entries name one): every deadline extended at once. Not a natural experiment on this sample: about 19 briefs span the suspension, and the sample holds only cases closed by 2021, so nothing after it; the cases filed from 2018 would be needed.

### Agents

- **Firms.** 6,209 named, 11,981 disambiguated, on half the lawyer rows: the team above the lawyer, where one lawyer has few cases (REPORT.md limitation 8). Does a firm's record carry across its lawyers; newcomers to a firm; continuity when a firm's lawyer changes.
- **Repeat parties.** City of Chicago on 607 party rows (two spellings), pension and welfare funds, Portfolio Recovery Associates and Equifax 177 each. A client across many cases and lawyers: the organisation as agent, the repeat player against the one-shot party.
- **Hand-offs between judges.** 480 referred judges in the judges table; reassignment named in 4,748 entries, referral to a magistrate in 8,193, consent to one in 7,378. A step or a case handed to another agent, against those that kept their judge.

### Outcomes

- **Who won and how.** The FJC disposition (codes from the FJC civil codebook): settled 6,532, voluntarily dismissed 3,411, dismissed other 1,601, judgment on motion before trial 796, default 763; judgment for the plaintiff 1,287, for the defendant 772 (the 1988-forward codebook not yet read). With district judges drawn within case type, a judge's effect on settlement is read as theirs: a second outcome beside motions granted, which only 31 agents have enough of. Lawyers' outcomes read as association only, as clients choose them.
- **Appeals.** 1,420 notices: the decision challenged, rework, though the appeal's result is not here.
- **Sanctions and errors.** 3,714 entries mention a sanction; 699 entries labelled error. Faults found in the work, and records corrected, by lawyer or firm.

### Context

- **Pro se and in forma pauperis.** From the FJC record: the plaintiff without counsel, as context on every step's duration.

### The records' behaviour

- **Grants labelled, denials inferred.** SCALES labels grants only (REPORT.md limitation 2): the denials read from text, a check of the inference on a hand sample.

### Beyond forecast error

- **Screening.** Flag cases forecast to run past a judge's typical length at the answer or the motion to dismiss, and count the catch.
- **Choosing counsel.** Among firms with cases before the same judges, whether the forecast picks the quicker without fewer settlements.

### What it cannot test

- Effort: dates only, no hours. Money: the amount received is 0 on 96%, settlements' sums not recorded. Discovery as work: not docketed as stages. Who filed an entry, and clerks' work: in the text only. Tools and materials.

### Order

1. Filings against the court's own dates, and the extensions asked (Parkinson, contracts re-issued).
2. How a case ends, by the drawn judge.
3. Firms as agents, and repeat parties.
4. The 2020 general orders, once the cases filed from 2018 are read.
5. Hand-offs between judges.
6. The rest.

Largest gain upstream (not downloaded): SCALES's other districts, by the same queries; the appeals, the 1,420 notices followed into the Seventh Circuit's dockets (e.g. CourtListener), a reversal as the later outcome of the district judge's ruling; the FJC Integrated Database in full, every federal civil case since the 1970s with dates and dispositions but no judges, for drift and diffusion of practice over decades.

## SPD

RESULTS.md tests the whole and the steps, the running steps counted, the judges (drawn at random), context, transfer between case types, forecasting during progress, the project's own record, criteria and floors, deviations, allocation from the trace, contracts by job (district and magistrate judge, both sides' lawyers), re-issue after extension, the rulings as a categorical metric, and answers against their deadline (the rule's 21 days kept by 65% without more time asked). Where an idea is above, only its SPD reading is given here.

### Contract

- **The court's dates as terms** (above, Dates set by the court): the answer test at every other stage, the term set per contract by the judge rather than by rule.
- **Re-issue recorded** (above, Extensions): RESULTS.md tests re-issue from the grown selection; here the re-issue itself is recorded, with who asked and the judge's rate of granting. Whether a re-issued term is then kept.
- **A term changed for everyone** (above, The 2020 general orders): every open contract re-issued at once; too thin on this sample.
- **Broken** (above, Default judgments): a party not acting at all.

### Control

- **Monitoring and the plan revised** (above, Hearings stricken and reset): status hearings as the Control definition's monitoring, stricken and reset dates as corrective action.

### Eligibility and agents

- **Firms as agents** (above, Firms): the team above the lawyer, carrying exposure and criteria where one lawyer has few cases; contracts over a firm's eligible lawyers against everyone's.
- **A job handed to another agent type** (above, Hand-offs between judges): the district judge's job, or a step of it, offered to a magistrate judge. Comparability between the two on like steps.

### Metrics beyond time

- **The disposition** (above, Who won and how): a categorical outcome of the whole project, forecast at filing and by the drawn judge, where the rulings so far gave little skill.
- **Rework** (above, Appeals): the decision challenged after delivery, its result not here.

### What it cannot test

Self-selection (judges drawn, lawyers chosen by clients), tools, materials, carbon, effort (dates only), discovery (not docketed). Worth to SPD for terms set per contract, re-issue recorded and a court-wide change of terms.

### Order

1. The court's dates and the extensions as contracts kept and re-issued.
2. The disposition as an outcome.
3. Firms as agents, and the hand-off to a magistrate judge.

Largest gain upstream: as for SNN, the other districts, and the appeals followed for the decision's later outcome.

### From EVIDENCE.md, claim by claim (2026-12-30)

Only what the sections above do not hold, in the order to test.

- **A spread still multimodal.** The answer's second mode, with more time asked or service waived as the missing factor: the 16,321 motions for more time as context, and whether the mode goes. If it does, the diagnostic is validated.
- **Holidays.** The court's holidays in a step's span, as dslib-construction's calendar reads them.
