# BPIC 2012: testing ideas

From the source's profile (source/ARCHITECTURE.md, its figures checked 2026-12-29 by script). No SNN testing (no SNN.md). RESULTS.md holds the SPD testing: the whole application and the steps' medians, calibration, the hour, load and the staff member as context, experience, forecasting during progress, the selection as known at filing and as it grows, floors, allocation read back, contracts over the eligible, deviations, work and waiting apart, and working time on the bank's own clock. The importer reads the five main W_ work items and AMOUNT_REQ; the A_ and O_ events, fraud assessment and changing contract details are unread.

## SPD

### Contract

- **The offer's 30-day term.** The system cancels 560 applications after an offer was sent, all 30 to 31 days after the last one (555 on day 30), one of them returned first: an unreturned offer lapses on a fixed term. Staff cancel 1,080 after an offer, a median 11 days after it. A contract's term the records show enforced: forecast at r whether the offer comes back before it, and the follow-up's calls against the days left.
- **The customer's step.** 3,454 offers sent back a median 189 hours after sending, now inside the offers' follow-up waiting; validation is scheduled after it on all 3,254 applications with both. A product from outside the process, timed: split out, and test whether the follow-up sharpens (87% now).

### Eligibility and agents

- **Self-selection from the queue.** A work item's next START after its SCHEDULE is by someone else on 20,669 of 26,233; the system schedules 9,658 and starts none. With other items of the kind waiting, staff take the oldest on 68% of leads (3,336 picks), 56% of incomplete files (1,774), 44% of completions (6,804), 20% of offers (6,614) and 8% of validations (4,948); the amount is above the queue's median on 42-52%. A second source of agents choosing work, beside Moodle's self-assignment (tested there): test whether the items taken out of order are those the model forecasts quicker, and whether staff who pick out of order beat their forecasts. No contract's forecast was shown, so the choice is on what staff saw.
- **Agents of two types.** The system makes 4,852 of 7,367 pre-acceptances and 3,429 of 7,635 declines, staff the rest; 5,719 declines come at submission. The Discussion's artificial agents against humans, on time to decision and on which decisions each makes.

### Selection and extension

- **Extension timed by the decisions.** Each decision precedes the work it adds: completion scheduled after pre-acceptance on 7,365 of 7,367, offer follow-up after finalisation on 5,015 of 5,015. The steps are dated when scheduled, so the selection as known (RESULTS.md, as_known) is already the bank's at each decision: tested.
- **Offers re-issued.** Two or more offers on 1,438 applications (three or more on 411): the selection extended by a new offer, and whether a second offer marks an application running over its forecast.
- **A rare step.** Fraud assessment: 270 sessions on 108 applications, 124 scheduled (67 by the system), at any point in the process. A step added by extension, thin. Changing contract details: 12 scheduled, never started.

### Risk level and the outcome

- **The outcome as a categorical metric.** Activated 2,246, declined 7,635 (5,719 at submission, 1,114 after pre-acceptance, 802 after finalisation), cancelled 2,807 (1,482 after an offer, unreturned), 399 open. The Scope's outcomes beside time: forecast its distribution at each decision, cancellation by the customer against decline by the bank.
- **Failures kept.** The 3,430 applications declined or cancelled before any work are left out of the projects (REPORT.md); an outcome forecast needs them back.

### Repeated work

- **Calls until the customer is reached.** Completion 23,512 sessions on 7,371 items, offers 22,406 on 6,634, incomplete files 11,400 on 2,383. The master section's repetition until a condition is met: the number of calls as a metric, forecast beside the hours. RESULTS.md's handovers read the sessions as context, not as a count.

### Methods compared

- Only the whole-application reference class is run as a rival; the critical path of the steps' medians is runnable. No plan, budget or earned value recorded.

### What it cannot test

Tools and materials (none recorded), qualifications beyond system against staff (no roles), contracts against forecasts and their re-issue (none shown to staff), carbon, Monte Carlo against a plan. The clock change (30 October 2011) is within the working-time test's clock. A useful source for SPD on agents choosing work and on terms; thin on everything that needs a plan or a product's metrics.

### Order

1. The offer's 30-day term, with the customer's step split out.
2. Self-selection from the queue.
3. Offers re-issued.
4. The outcome, with the 3,430 applications without work restored.
5. Calls until reached; the critical path as a rival.

Largest gain upstream (not downloaded): BPIC 2017, the same bank after a change of system, 31,509 applications in 2016, with loan goal, application type and the offers' terms (from knowledge of it, not read). The descriptors the amount fails to be, the offer's terms as the contract's, and transfer across the change.

### From EVIDENCE.md, claim by claim (2026-12-30)

Only what the sections above do not hold, in the order to test.

- **Self-selection as comparative advantage.** Among the items waiting when a member of staff picked, was the pick the one where their own forecast beat everyone's by most? Built with the dispatch replay (shortest forecast first against oldest first, the recorded queues), as both need each worker's forecast of each waiting item.
- **The agent's own wait.** From an item's scheduling to its start, where the one scheduled starts it: the wait that is theirs, not the queue's.
- **A further offer as a forecast.** The chance of another offer as the work runs, then that chance weighting the at-start mix of courses, where at the start trails.
- **Co-selected nodes interact.** The interaction check by the number of offers.
