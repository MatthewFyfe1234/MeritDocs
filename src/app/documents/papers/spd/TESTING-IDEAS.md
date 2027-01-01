# Testing ideas

Per source, found by test_apps/SPD2/EXPLORING.md: what each could test for SPD.

## bpic2012 (loan applications)

RESULTS.md tests the forecast against the whole application and the steps' medians, calibration, the hour and the staff member as context, experience, forecasting during progress, the selection as known at filing and as it grows, floors, allocation read back, contracts over the eligible, deviations and working time. The importer reads the W_ work items only (source/ARCHITECTURE.md).

- **Self-selection from the queue.** A work item's first start is by someone other than whoever scheduled it on 20,669 of 26,233; the system schedules 9,658 and starts none. With other items of the kind waiting, staff take the oldest on 68% of leads, 44% of completions, 20% of offers and 8% of validations, and an amount above the queue's median about half the time. A second source of agents choosing work, beside Moodle's self-assignment (tested there): test whether the items picked were those the model forecasts quicker, and whether staff who pick out of order beat their forecasts. Not against a contract's forecasts, since none was shown.
- **Extension timed by the decisions.** PREACCEPTED, ACCEPTED and FINALIZED date each decision that adds a part (unread). The at-filing and as-known tests infer the selection from the steps begun; re-forecast at each decision instead, the selection as the bank knew it.
- **The outcome as a categorical metric.** Activated 2,246, declined 7,635, cancelled 2,807. The Scope's "outcomes as well as time and cost": forecast its distribution at each step, and cancellation by the customer against decline by the bank.
- **Agents of two types.** The system makes 4,852 of 7,367 pre-acceptances and 3,429 of 7,635 declines, staff the rest. The Discussion's artificial agents compared to humans, on time to decision only.
- **The customer's step.** 3,454 offers sent back a median 189 hours after sending, now inside the offers' follow-up waiting. An input from outside the process, timed: split out, test whether the follow-up sharpens (87% now).
- **A rare step.** The fraud check (unread): 270 sessions on 108 applications, 124 scheduled. A step added by extension, thin. Changing contract details: 12 scheduled, never started.
- **Methods compared.** Only the whole-application reference class is run here; the critical path of the steps' medians is runnable. No plan, budget or earned value recorded.
- **Upstream: BPIC 2017.** The same bank after a change of system, 31,509 applications in 2016, with loan goal, application type, credit score and the offers' terms (from my knowledge of it, not downloaded or read). The descriptors the amount fails to be, and transfer across the change.
- **Not testable here.** Qualifications, tools and materials (none recorded), contracts against forecasts and their re-issue (none shown to staff), carbon, Monte Carlo against a plan.

First: self-selection from the queue, then extension timed by the decisions, then the outcome.

## cincinnati-fleet (vehicle repairs)

RESULTS.md tests the visit against the baseline and a regression, calibration, the steps, the years, warnings and the visit's own record during it, weekday and shop as context, the master's sensitivity, skills in demand, allocation read back and an experience floor. The importer reads one vehicle in eight and 20 of 37 columns; the SNN ideas in data/cincinnati-fleet/testing-ideas.md cover the same fields (source/ARCHITECTURE.md).

- **The estimate as the shop's plan.** Estimated hours on 70,763 orders with labour, standard times mostly (0.5, 1.0 and 1.4 hours the commonest): the labour booked equals the estimate exactly on 69% of repairs and 44% of maintenance, over it on 16% and 48%. Methods compared, the plan as a rival. The orders booked at the estimate run like the rest (the same $85 median rate, finished the day the vehicle came in on 27% against 36%, a median span of one day), so nothing marks them as copied; whether the booking copies the plan stays open.
- **The due date as a contract.** Set at opening by a fixed allowance per priority; 45% finish after it. The rule's promise against the forecast at r, a contract the records show kept or not; and control once the due date has passed.
- **The maintenance schedule as a plan.** PM scheduled dates on 77,530 orders, a median 3 days after arrival. A plan to compare against the forecast.
- **Forecasting the process.** The chance of a repair (accidents and vandalism aside) within 30 days of a scheduled maintenance's finish runs the reverse of lateness: 46% after maintenance 8 or more days early, 31% on time, 28% 8 to 60 days late, 22% later still (76,917 orders). Early maintenance likely marks a vehicle in heavy use, in already; with the meter and the vehicle's rate of visits held, the Discussion's likelihood of further selections, read on the vehicle (next_nodes found 14 of 16,801 visits growing after the cut).
- **Parts as materials.** Parts cost above 0 on 77%, summed into cost now. A material's quantity forecast on its own, as the master specification's section describes.
- **Outside work.** comml_cost on 38,586 orders, 13,551 at the tire shop: a vendor taking part of a job beside the shop, the contract's holder and who did the work apart.
- **Qualifications.** Over the full data the trades are plain: the tire, body and new equipment shops do no maintenance and serve 8 to 12 departments each; the lubritorium is 83% maintenance; the five police district shops and West Fork serve one or two departments, both kinds. Eligibility by trade and by department, read from the records.
- **Routing, not self-selection.** A vehicle's orders go to its most used shop 74% of the time, a department's 47%; 5,903 of 8,353 vehicles used more than one shop. Who routed each order is not recorded.
- **The selection nested.** Parent equipment on 143,120 orders: an attachment's orders as instances under the vehicle's, the specification as a tree.
- **Choosing a shop.** 7,379 vehicle and reason pairs repaired at two or more general shops: allocation by the forecast against where the work went.
- **Not testable here.** Mechanics (none recorded), tools, the work's content, self-selection (no record of who chose the shop), carbon, a schedule risk analysis.

First: the estimate as plan, then the due date as a contract, then forecasting the process with the vehicle's use held; all on the full data.

## dslib-construction (one contractor's houses)

RESULTS.md tests most of what SPD's Evaluation draws on: the whole and the steps, the plan corrected for bias, earned value and earned schedule at the tracking periods, the reference class, transfer between houses and apartments, re-issue, well-formedness, the master varied, forecasting during progress and the left-out projects mapped onto the master. Agents, eligibility and context are untested, none being recorded (source/ARCHITECTURE.md).

- **Schedule risk analysis.** Each activity's risk profile (ProTrack's standard scenarios, skewed on 393, symmetric on 268) simulated through the baseline, against the model's spread at r. The Discussion's schedule risk analysis, on Vanhoucke's own method; weak, as the profiles were picked from defaults, not estimated.
- **Planned lags.** 52 of the 718 links in the workbooks carry a lag (overlaps of a week on 18, waits of 2 weeks on 9 and 6 weeks on 7), against the gaps recorded on the arcs. Products on arcs with lags of their own; RESULTS.md's lag test could not tell the gaps from the plan without them.
- **Forecasting forward.** Of the 30 residential projects mapped onto the master (2011 to 2023), 22 have tracking periods: a timeline the 24 lack, forecasting each from those finished before it. Their contractors are not named, so how many firms they span is unknown.
- **Control over many periods.** Those 22 have up to 41 tracking periods (C2011-10, C2012-17, C2015-35), 5 to 24 on most, against the 24's two to four. Control and earned value compared period by period, where the 24 give three points.
- **Agents, from the rest of DSLIB.** Of the residential projects with resources, only C2012-17 (10 resources, trades and tools such as a crane and a concrete mixer; 41 periods; 79% of its activities on the master's steps) has tracking; C2016-38 and C2019-19 are baselines only. One project: eligibility and contracts cannot be read from it.
- **Materials.** Consumable resources on 2 of 231 DSLIB projects, neither residential. Not here.
- **The calendar.** The agenda is weekdays only, no holidays; the building industry's summer and winter holidays in 2016 against the activities spanning them.
- **Not testable here.** Self-selection, qualifications, tools, carbon, context beyond the calendar.

First: forecasting forward on the 22 tracked residential projects, with control over their many periods; then the risk analysis, on Vanhoucke's own method.

## dslib-it (one client's IT projects)

RESULTS.md tests most of the Evaluation: the whole and the steps, the plan as descriptor and as rival, the cold start from the plan, the team as planned, re-issue (none: the baseline holds every activity), the project's own record, earned value and earned schedule at the tracking periods (2 to 6 a project), the master varied, deviations, continuity, contracts over the eligible, and DSLIB's other 15 IT projects mapped onto the master (73% of their activities on an existing step). Agents are untested across projects, being lettered within each.

- **Transfer between organisations.** The 15 other IT projects (2011 to 2024, other organisations) are mapped but not forecast. Forecast from the client's sixteen, on the steps they share: the Evaluation's transfer, between firms rather than project types. Six have tracking periods (C2016-08 34, C2011-07 23, C2023-05 12, C2016-09 9, C2011-05 5, C2015-28 4), the rest none.
- **Control over many periods.** Those six against the sixteen's 2 to 6: earned value and the model period by period, where the client's projects give few points.
- **Qualifications as grade.** The rate marks a grade: of the 25 assignments at 90 an hour, 16 are project management, where the 75s spread over every phase. A grade as the qualification a job asks, on the steps both grades do; thin. The other organisations name roles instead (project leader, programmers, senior consultant, key user): qualifications by role, readable across organisations.
- **The contract named in the plan.** The baseline names the employees on each activity before the work (23 of 554 activities with two or more): allocation by the plan, not self-selection. The team as planned is tested as a size; the named team against who recorded the hours is the contract kept or changed.
- **Methods compared.** The workbooks' risk profiles (all ProTrack's symmetric default) for schedule risk analysis, and the cards' sensitivity and criticality indices as a rival for which steps matter (step spread). Both weak, as at dslib-construction.
- **Not testable here.** Self-selection, tools, materials, carbon, context; forward in time (one project finished before the latest third began); extension, the baseline holding every activity.

First: transfer to the other organisations' projects, with control over the six tracked ones; then qualifications by grade and role.

## etp (Lean blueprint proofs)

RESULTS.md tests the task against the baseline, the steps, the modules as specification, effort against elapsed time, contexts on the wait, cold start, quality after delivery, misformalisations, self-selection (what is claimed sooner, and whether contributors pass over the harder work), contributors, dependencies, contracts over the eligible, deviations, forecasting during progress, allocation and floors. The importer reads the delivered claimed tasks and their delivering pull requests (source/ARCHITECTURE.md).

- **Contracts released and offered again.** Claims released by disclaim, as the importer reads holds: 54, 13 and 34 by project. Taken by someone else 6, 6 and 20 times, a median 0, 2.8 and 4.8 days after; most re-claims at ETP are the same person's (39 of 45), a reset more than a release. The contract offered again to the eligible and taken by another: whether the second holder's forecast should carry the first's time, and whether released tasks run over. ETP's withdrawals withdraw a proposed pull, not the claim.
- **Agents of two types.** The AI prover Aristotle on 75 PrimeNumberTheorem+ tasks, tested only as context on the work. As an agent beside the human claimants: the Discussion's artificial agents compared to humans, on like tasks.
- **A machine step.** The build checks (1,554 runs, a median 28 and 39 minutes; 54 failures): a step by a machine agent, timed by the system, its failure a quality outcome of the draft.
- **Tools.** The tactics the delivering patches add (simp, linarith, grind, the automated provers): generic tools providing a function, as SPD defines them. Whether a proof drawing on the automation takes less effort within its kind.
- **Qualifications.** Merging is held by few (teorth 825 and pitmonticone 256 at the Equational Theories Project, kbuzzard 726 at FLT, teorth 683 and AlexKontorovich 468 at PrimeNumberTheorem+): the reviewer's job open only to those with write access, eligibility by qualification read from the records.
- **The specification re-stated.** Issues renamed (52, 27, 72): the need re-specified during execution, beside the misformalisations already tested.
- **The pull requests outside the claims.** 3,162 merged and 399 closed unmerged, against the 449 delivered tasks: the draft, review and merge repeated many times over, failed deliveries kept.
- **Not testable here.** Contracts against forecasts (none shown), deadlines, pay, materials, carbon.

First: contracts released and offered again, then the AI prover as an agent, then the pull requests outside the claims.

## hot (humanitarian mapping)

RESULTS.md tests the task against the baseline, the steps, the hour and the volunteer's day as context, executors, transfer between projects, self-selection (who validates), the validation's outcome, the editor as a tool, exposure, work and waiting apart, floors, deviations, forecasting during progress, allocation, contracts over the eligible, contention and drift. The importer takes each task's first pass (source/ARCHITECTURE.md).

- **Qualifications as recorded.** Validation restricted to teams in three projects (Ulysses, Mogadishu, Uganda), open in three; each volunteer's level (beginner 2,250, advanced 264). Eligibility set by the source itself: whether restricted validation, or validators of higher level, differ in work, wait and invalidation.
- **Rework.** 2,031 invalidations, 2,008 at Ulysses, left out by the first-pass rule. The master's section folds rework into the step's value or a metric of its own: forecast the whole of mapping with its later passes, or rework time apart.
- **Extension by splitting.** 1,448 splits (1,356 at Ulysses): a task divided during execution, its instances multiplied, the selection extended. Whether the split tasks' forecasts hold, and the contract offered again on the parts.
- **Contracts released.** Auto-unlocked locks (2,366 mapping, 116 validation): a contract held and released without an outcome, then taken by another. Contention (tested) reads the tasks with two mappers; the release itself as an outcome of the step is untested.
- **Due dates.** Mogadishu and Uganda carry one and ran past it (to 2 June, to 27 December). Two projects: the rule's promise against the forecast, too few to read.
- **Upstream.** The Tasking Manager's other archived projects (not counted): more with due dates and team-restricted validation, and projects enforcing random task selection (none here), allocation imposed against self-selection.
- **Not testable here.** Contracts against forecasts, pay, materials, carbon.

First: qualifications as recorded, then rework and splitting; random-selection projects upstream as the test of self-selection.

## lade (parcel pickups, Yantai)

RESULTS.md tests the pickup against its median, the hour, the courier's day and load as context, executors, transfer between area types, floors, allocation, contracts over the eligible and attribution. The importer reads one region of 30 (source/ARCHITECTURE.md).

- **The courier's day as a job.** A pickup's minutes are mostly the courier's other pickups: in region 108 a median of 5 others are picked up between a pickup's acceptance and its own, none for 15%; the minutes run from 40 with none between to 100 with five and 233 with ten or more. The model's elapsed time takes a job's steps one at a time, merging those its agent does first (pred(v)); with each pickup its own project, that never applies. As steps of one job, the day's pickups accumulated in the order done, against each forecast alone; and the order performed against one chosen to shorten the day, the Scope's scheduling left to an implementation.
- **The window as the contract's term.** The customer's two-hour window: 31% picked up before it opens, 0.5% after it closes. Delivery against an agreed term, and how much of the window the work fills.
- **Distance as a descriptor.** The courier a median 774 metres from the stop at acceptance (GPS on 64%). The descriptor that should scale the minutes, where the area type and window stand in; Evaluation's descriptors sharpening forecasts, on the descriptor the work is about.
- **Accepted in batches.** Two or more pickups accepted in the same minute 84,301 times across the city: whether the platform dispatches or the courier chooses is not recorded, so self-selection cannot be told from allocation.
- **The whole city.** 30 regions and 2,593 couriers, 991 working in two or more: transfer between regions, and a courier's record carried across them.
- **Not testable here.** Qualifications, tools, materials, quality beyond lateness, carbon (no vehicle recorded).

First: the courier's day as a job, then distance as a descriptor, then the window as the contract's term.

## levy (machine shop)

RESULTS.md tests the order against the baseline, forward by month, the steps, contexts at the order and the step, executors, machines as agents, transfer between parts, setup against production, rejects, steps running long together, re-issue after extension, forecasting during progress, the order's own record, deviations, floors, allocation and contracts over the eligible. The one source with machines as tools (source/ARCHITECTURE.md).

- **Products in lots.** Of 987 consecutive step pairs in an order, the next step began before the previous one ended on 465 (machining to its check 114 of 170, final inspection to packing 109 of 172); Qty Completed on each report says how many parts each lot carried (unread). The master's elapsed time lets a step start once its last input arrives; here it starts on the first lot. Products granularity-relative: a lot as the product on the arc, and elapsed time accumulated by lot against by order.
- **The tool against none.** Round grinding by hand (84 reports) and on machines 2, 3, 12, 19 and 23, on like orders: a tool providing the step's function, its effect where the same work runs without it.
- **The tool's state.** Breakdowns (53 reports, 15 on machine 8): the tool's exposure as its wear, and a breakdown's effect on the step and those after.
- **Rework.** Grinding and turning rework as operations of their own, the Rework flag on 32 reports; folded into their step now. The master's section lets rework be a metric of its own: rework hours forecast apart.
- **The planned routing.** In the presentation, as an image: the shop's own route against the master's reasoned order and what the orders did, and a plan to compare.
- **Not testable here.** Self-selection (no record of who chose), qualifications, materials, carbon, learning over three months.

First: products in lots, then the tool against none and the tool's state.

## llm (llm-training, with datadecide and modded-nanogpt)

llm-training/RESULTS.md tests MLPerf's runs and the hub's models against the baseline, the descriptors and backing off to like cases, calibration, the scores against copying the base, days and CO2, contexts, the master varied, the outcome, the methods' spread, demand and drift, and agents (firm size, learning, contracts by job, floors, the commons). datadecide and modded-nanogpt hold SNN tests only (llm-training/source/ARCHITECTURE.md).

- **Repeated until a condition is met.** MLPerf's Train alternates blocks and evaluations until the target quality, each evaluation's accuracy logged (eval_accuracy); the master folds them into one step. The master section's second kind of repetition, as the logs time it: control during the run, Train's time left forecast from the evaluations so far against the step's forecast at the start (only the first evaluation's loss is read now, by no metric).
- **The evaluation step, timed by the system.** leaderboard-results: 10,509 evaluations with start, end and total time (a median 1,941 seconds), parameters, dtype and batch size, unread; the importer reads the step's CO2 alone. A clean step for the descriptors to scale, timed to the second.
- **Failed work kept.** 1,401 failed requests of 6,002: a step's failure and the resubmission as rework, at the evaluation step.
- **Carbon.** The Discussion's carbon accounting: MLPerf's power on 86 runs (energy per step on none, the measurement starting late), and the leaderboard's CO2 per evaluation (forecast now, 55%). Energy as a metric beside time, where measured.
- **A tool shared across agents.** Framework releases (NeMo 25.09 and the rest) run by many organisations, where each system is its organisation's own: the tool's effect apart from the agent.
- **A noise floor.** About ten runs to an MLPerf submission, differing by seed: the forecast's spread at r against the spread of runs nothing distinguishes.
- **DataDecide: descriptors extrapolated.** Recipes at many sizes and seeds, every checkpoint scored: a large model's result forecast from small ones (size as a scaling descriptor, as the Evaluation's descriptors claim), and the final score from early checkpoints (control).
- **modded-nanogpt's pull requests.** 341 opened, closed and merged, with 1,206 comments: draft, review and merge as at etp, on a speed record.
- **Not testable here.** Self-selection, qualifications, contracts against forecasts.

First: the evaluation step timed by the system, then Train repeated until its target with control during the run; then DataDecide's extrapolation.

## mimic-iv-hospital

RESULTS.md tests every recorded step against its median, the descriptors (categorical against numerical), transfer across case types, the hour, what the steps use, decisions and a dose's effect, the material chosen, ventilation with its machine as the tool, infusions as telemetry, outcomes, the derived teams against who acts, order, floors, forecasting during progress, forward between year groups, well-formedness and re-issue. Allocation and anything across admissions in time are untestable, the dates shifted per patient (source/ARCHITECTURE.md).

- **Consults as contracts between teams, with a term.** 98,208 consults with an urgency and an accepted time: routine (within 24 hours) accepted a median 1.1 hours after ordering, 95% within the term; urgent (within 2 hours) a median 0.8 hours, 63% within it; immediate a median 1.0 hours. A job offered to another team with its term stated: the term against the forecast, and whether urgency changes delivery at all. The status time is the acceptance, not the consult done.
- **The material's quantity against its minimum.** emar_detail's dose due and dose given (both on 29.3 million of 42.8 million administrations; in one unit, the dose given below the dose due on 311,324, 1.1%): the master section's material quantity, forecast whole against what is ordered, a quantity below it a tell; a drug titrated to response its own example, minimum zero.
- **Repeated until a condition is met.** Reassessing a patient until stable, the master section's own example: charted vitals (chartevents, 433 million) and ventilator weaning, folded into the step's value or counted.
- **The lab's priority as a term.** STAT 81.5 million against routine 69.2 million lab events, order to drawn to stored: the same step under two terms, its contracts' priority.
- **The need re-specified.** Orders changed (5.7 million) and discontinued (5.0 million) in poe: the selection extended and cut during the stay, timed, where re-issue found nothing scorable on the cut.
- **Tools failing.** emar_detail's barcode type and reason for none (scanner failures, damaged barcodes), infusion rate changes: a tool's failure during the step.
- **Guidelines as plans.** The Surviving Sepsis bundles' hours (lactate, cultures before antibiotics, antibiotics, fluids) as maximums: the plan's promise against the forecast, as in RATIONALE.md's proposals.
- **Not testable here.** Allocation, self-selection and anything ordered across admissions (dates shifted); qualifications (provider ids carry no role); carbon.

First: consults as contracts with a term, then the material's quantity against its minimum, then the guidelines as plans.

## moodle (software changes)

RESULTS.md tests the issue against the baseline, the steps, the weekday, month and other contexts, executors, forecasting during progress, the issue's own record, effects across the network, self-assigned against assigned work, the queue, floors, allocation, contention under self-selection, attribution, deviations and contracts over the eligible. The importer reads Moodle's statuses and components, one of 39 TAWOS projects (source/ARCHITECTURE.md).

- **Contracts re-issued with a new date.** Fix Version moved 95,712 times on 33,266 issues, against 353 release dates: the contract's term re-set during execution, dated by the change log. Whether a moved version marks an issue running over its forecast, and the forecast re-issued at each move.
- **The weekly cut-off as a term.** Currently in integration on 17,188 issues, Integration date on 16,717: a weekly window the integration step's work is offered against. The weekday's gain (tested) is this cycle; read as the contract's term, delivery against it.
- **Qualifications as roles.** 13 people set the Integration date: the Integrator job open only to a few, eligibility by role read from who acts.
- **Rework.** The loops back after a failed review or test, left out by the first-pass rule (their count not yet made); 509 reopened. The master section's rework as a metric of its own: review and testing rounds forecast.
- **A product handed on with its description.** Testing Instructions on 19,177 issues, written by the developer for the tester: the product on the arc with a metric (its length, its edits) the tester's step draws on.
- **Descriptors set by people.** Difficulty on 1,719 issues and story points on 5%: the specifier's own estimate as a descriptor, where the type and priority add nothing.
- **The other 38 projects.** 392,000 issues on the same tracker (MongoDB, Atlassian, Apache, Hyperledger, Spring): transfer between organisations, untested on one project, and each project's own workflow as its master.
- **Not testable here.** Effort (time spent on 5%), allocation named before the work against who did it (the named fields anonymised), materials, carbon.

First: contracts re-issued with a new date, then the other 38 projects for transfer, then rework.

## msha (mine inspections)

RESULTS.md tests the inspection against the baseline, the steps, context, executors (the office), transfer, the selection as known, forecasting during progress, floors, deviations, allocation, contracts and re-issue, attribution, drift, the learning curve, the violations' descriptors and the times against the law's periods. The importer reads regular inspections begun 2017-2018 and few columns of each table (source/ARCHITECTURE.md, every row profiled).

- **The abatement deadline as a contract's term.** The inspector sets the days to abate (ORIG_TERM_DUE_DT, read as a descriptor, its effect on Abate untested). Of those given time in 2017-2018, terminations pile on the due date (19,045 that day, 5,476 the day before, 4,787 after) and 9,144 come ten or more days late. Delivery against a term the contract states, and the term against the forecast.
- **Re-issued and broken.** Extensions on 12,018 violations (a later due date): the contract re-issued with a new term, and who is granted one. 104(b) orders for failure to abate (482) and citations replaced by an order (695): a contract broken, with its sanction.
- **Complete once the output is recorded.** 31,659 of the 83,007 terminated after the issue day fall within another inspection at the mine (10,118 a compliance follow-up): the repair recorded when the inspector returns. The paper's Execution counts a step complete once its outputs, or the soonest outputs that depend on them, are recorded; the abatement's time is the record's, and the follow-up inspection is that soonest output.
- **The regulator's criteria on exposure.** The penalty points score each violator's history, repeated violations (77,742 with any), size and good faith: a criterion on exposure and performance set by the regulator, with its consequence in money. The model's criteria read from the trace against MSHA's own.
- **Two agent types on one job.** Operators and contractors cited on the same mines and standards (contractor id on 7% of violations): the Operator job held by either, comparability between them.
- **The assessment disputed before contest.** Conferences (162,606 rows: upheld, modified, vacated): a step between the bill and the hearing request the master lacks, and the record revised.
- **The years and the other inspections.** 1,165,199 inspections 2000-2026 against the 39,331 read; spot, follow-up, hazard complaint and accident investigations as projects of their own on the same offices; forward in time across the decades.
- **Not testable here.** Inspectors (no ids), self-selection, tools, materials, carbon.

First: the abatement deadline as a contract's term, with extensions and failure to abate; then completion dated by the follow-up, then the regulator's criteria.

## nyc-parks (capital projects)

RESULTS.md tests the whole project and its four phases against the baseline, the descriptors, fallback, funding, the length of the past and the kinds of work. Every project has the same four phases and no agent is named, so a derived process and the agent tests are untestable on the capital projects (source/ARCHITECTURE.md).

- **The agency's plan as a rival.** Planned design, procurement and construction days, mostly standard lengths (a year's design on 26%, nine months' procurement on 63%, a year's construction on 40%): methods compared, the plan against the forecast. The tracker keeps only the latest plan, revised to the actual on many (construction 26%), so the test reads the plan as it stood, not as first set.
- **The inspections as a second process.** 154,388 inspections by 51 numbered inspectors, 1999-2026, each timed (a median 19 minutes): a step with agents, where the capital projects have none. Exposure, floors, contracts over the eligible and attribution, all untestable on the projects, on the inspection step; its descriptors the features inspected (53,649).
- **A contract across projects.** One budget line (fmsid) shared by 38 groups of 132 projects, one roofing contract over 27 parks: a job held across several projects, where a contract is a job within one. Whether the shared contract's projects run together.
- **Phases begun out of order.** Construction starting before procurement's actual completion on 113 of 2,218 projects, work orders under a contract already running perhaps: departures from the master's order, a finding.
- **Not testable here.** Agents of the capital projects, a process derived from the selection, self-selection, materials, carbon.

First: the inspections as a second process with agents, then the plan as a rival.

## nyc-trees (street tree work)

RESULTS.md tests the whole order against the baseline, the descriptors and fallback, Close order, labour hours and cost, and the length of the past; the work steps too few in the test to read. The importer keeps one planting space in ten and orders made 2017-2019, about 4% of closed orders (source/ARCHITECTURE.md).

- **Two kinds of agent on one skillset.** City crews and contractors do the same steps (pruning, removal, planting), the order's funding saying which: the job held by either, comparability between them on like orders, as the master's skillset lanes intend.
- **Qualifications as recorded.** A crew's task records its staff by grade (climbers, pruners, foresters, gardeners): the skillsets present on the crew, read against the steps it took. Eligibility by grade from the records.
- **Forecasting the process.** An inspection nobody requested extends the selection, and a defect it finds begins the next order (502,403 of 845,915 closed orders on a planting space are followed by a later inspection of it, 120,588 within a year, 48,438 of those rating the tree poor, critical, dead or unknown). The Discussion's likelihood of further selections, by the work done, its agent and the time since.
- **A contract across projects.** Block pruning: one contract's orders closed on one day on one street (a median 3, 25,116 blocks in 2017-2019); a contract held by one firm for a borough and year. A job's contract spanning projects, its size a scale descriptor (read at closing now, so not yet in the forecasts).
- **Failures and the need cut.** Cancelled orders with a reason (117,269), pending (69,500) and alternate (32,271): work planned and not done, the selection cut during execution.
- **A term promised.** Request priority Commitment (6,054) and ASAP (3,654): the days to the work against a promise made to a caller.
- **The specification against what was delivered.** Recommended species against the species planted (recommended on 5%): a material specified and the material used.
- **The full data.** 938,659 closed orders 2015-2026 against the 4% read; the work steps too few to read in the test now.
- **Not testable here.** Individual staff (counts by grade), labour after 2019, self-selection, carbon.

First: the full data, so the work steps can be read; then two kinds of agent on one skillset, and forecasting the process from the later inspections.

## pharma (tablet batches)

RESULTS.md tests the batch against the baseline, the steps, the weekday and the campaign, transfer between products, the lots' results and the lot as context, waste, the changeover, forecasting during progress, the press's own count, the material's quantity against its minimum and deviations. No operator or press is named (source/ARCHITECTURE.md).

- **Quality as a metric.** Dissolution (minimum under 80% on 50 batches, under 75% on 3), yield (under 95% on 14), impurities, hardness on all 1,005 batches, unread: the Scope's outcomes beside time, forecast at r, rare failures included.
- **The material's certificate.** Each lot's laboratory tests (238 API lots, 203 used by two or more batches): a step's qualification includes a material's certificate. Whether lots near their limits forecast worse quality, the certificate read as eligibility for the batch.
- **Control as corrective action.** The operator's speed changes (1 to 14 a batch) and stops in Process.csv: the Control definition's corrective action, recorded. Whether early corrections follow a deviation the forecast flagged, and foretell the quality result.
- **A step with an outcome and no time.** The coated tablets tested apart from the cores, harder in every batch: a coating step after the press, its product's metrics recorded, its time not. The press's product not the terminal one, products granularity-relative.
- **Not testable here.** Agents, eligibility of agents, contracts, self-selection, carbon.

First: quality as a metric, then the material's certificate, then control as corrective action.

## scales (federal civil cases, Northern District of Illinois)

RESULTS.md tests the whole and the steps, the running steps counted, the judges (assigned at random), context, transfer between case types, forecasting during progress, the project's own record, criteria and floors, deviations, allocation from the trace, contracts by job (district and magistrate judge, both sides' lawyers), re-issue after extension, the rulings as a categorical metric, and answers against their deadline (the rule's 21 days kept by 65% without more time asked). Firms, the FJC outcomes, parties and most of the docket text are unread (source/ARCHITECTURE.md).

- **The court's dates as contracts' terms.** About 19,000 entries set a date ("due by", "on or before"; by pattern). The answer test at every other stage: responses, replies and rulings against the date the judge set, the term set per contract rather than by rule.
- **Extensions as re-issue, asked and granted.** 16,321 motions for more time labelled. Re-issue is tested from the grown selection; here the re-issue itself is recorded, who asked, and the judge's rate of granting. Whether a re-issued term is then kept.
- **A term changed for everyone.** The 2020 general orders suspended deadlines court-wide (5,333 entries name one): every open contract re-issued at once. The time work takes against the term, on the cases open then against those before and after.
- **Outcomes as well as time.** The FJC disposition (settled 6,532, voluntarily dismissed 3,411, judgment for the plaintiff 1,287, for the defendant 772): a categorical outcome of the whole project, forecast at filing and by the drawn judge, where the rulings so far gave little skill.
- **Firms as agents.** Firms on half the lawyer rows: the team above the lawyer, carrying exposure and criteria where one lawyer has few cases. Contracts over a firm's eligible lawyers against everyone's.
- **A job handed to another agent type.** Referrals to a magistrate judge (480 referred judges; consent named in about 7,400 entries): the district judge's job, or a step of it, offered to a second kind of agent. Comparability between them on like steps.
- **Rework.** 1,420 appeal notices: the decision challenged after delivery; the appeal's result is not here.
- **Not testable here.** Self-selection (judges drawn, lawyers chosen by clients), tools, materials, carbon, effort (dates only), discovery (not docketed).

First: the court's dates and the extensions as contracts kept and re-issued, with the 2020 orders as a natural experiment; then the disposition as an outcome.

## sf-buildings (building permits, San Francisco)

RESULTS.md tests the whole and the steps (review, then the inspected construction stages), the running stages counted, context, the contractor as executor, transfer between permit types, forecasting during progress, the project's own record, criteria and floors, deviations, allocation from the trace and contracts (no gain shown). A stage is reached at its first passed inspection; the inspectors, the other contacts, the revised cost and the priority flags are unread (source/ARCHITECTURE.md).

- **Rework as its own metric.** Of 446,521 permit-stage pairs with a pass or fail, 57,685 have a failed inspection and 30,573 a pass after the first failure. The stage's reinspections as rework, folded into the stage's days now; read apart, the failures and their days by contractor, the definition's second choice.
- **Quality as an outcome.** The failed inspection (68,141 of 599,955 permit inspections with a result) as a categorical metric of the stage, forecast at r beside its days. The inspectors differ widely in failing (1.4% to 29.2%), so held as the control's agent.
- **The specification changed.** The revised cost differs from the estimate by more than 10% on 12,849 of 51,819 permits of 2017-2018: the need re-specified during the work, a contract re-issued. Whether revised permits run longer than forecast, and whether the extension's re-issued contract forecasts them better.
- **A term bought.** Priority review (premium 1,782, a fee for faster review; state ADU 2,784, a statutory period): a contract's term set by price or by law, at review, against the queue.
- **Several jobs per project.** Contacts name architects (98,356), engineers (72,517), expediters (26,357) and designers beside the contractor (587,630): the review step's agents, where the contractor holds construction. Qualifications by licence (License1 on the contacts), eligibility for the construction jobs.
- **Projects not delivered.** Expired 165,514, cancelled 35,269, withdrawn 8,448 over all years: the failed project as an outcome, by contractor and architect, where the cut keeps only the finished.
- **Not testable here.** Self-selection (the owner chooses the contractor), tools, materials, carbon, effort between inspections, subcontractors (175 named).

First: rework and the failed inspection as outcomes, with the inspector held; then the revised cost as re-issue.

## taipei (building and occupancy permits)

RESULTS.md tests the whole and the steps (apply, approve, start work, build, approve occupancy), forward year by year, the running steps counted, forecasting during progress and at the start, the contractors at Build (floors and allocation too thin), early warning, and the times against the Act's periods (started within six months in 63%, built within the months allowed in 67%). The supervisor, the floors as built, the changes of use and most notes are unread (source/ARCHITECTURE.md).

- **Two agent types on one step, switched by rule.** From 2010 the architects' association reviews the permit for the office (delegated review, on nearly every permit 2012 to 2020, about half after 2021). Approve permit by two kinds of agent, the rule deciding which: comparability across agent types, before and after and within the same years.
- **The product against its specification.** Floor area as built differs from the permit's by more than 5% on 900 of 6,881 buildings joined: the delivered product against the specification, a quality outcome beside the days, by designer and contractor.
- **Three jobs, often one agent.** Designer, supervisor and contractor on each building; the supervisor is the designer's own firm on 93%. One agent holding two skillsets, against the 7% where a third firm supervises.
- **The contract's term.** The months allowed to build are set per permit (Art 53), the extensions unrecorded: the term against the time taken, and whether the forecast at the permit says which will overrun it.
- **A rule changing the step.** The seismic design code cited from 2012: a criterion added to Approve permit and Build, its cost in time against permits just before.
- **Projects not delivered.** 2,139 building permits with no occupancy permit (once the join's misses are set apart): the failed project as an outcome, by designer.
- **Not testable here.** Self-selection, tools, carbon, effort, cost incurred (the declared cost to be read in the documents first); the Act's extensions, not recorded.

First: delegated review as two agent types on one step; then the floors as built against the permit, as quality.

## wahis (avian influenza outbreaks)

RESULTS.md tests the outbreak's days against the baseline and the plain median, context, transfer between countries, criteria, allocation and contracts (the agent being the country's whole service, nothing to read), the learning curve, the arcs followed (the protocol's measures, skipped ones passing the product on), the times against the protocols' periods (the end reported at different points by country) and the outbreaks nearby. No measure is dated, so the steps are untimed (source/ARCHITECTURE.md).

- **A skip against a failure.** Measures not implemented, reported on 4% of outbreaks (stamping out 130, screening 66, zoning 66): a step the protocol requires, declared not done. Derivation passes the product past a skipped step; here the record says whether the skip was the need's or a deviation. Whether outbreaks declaring one run longer than those silent on it.
- **The quantity against its minimum.** Stamping out applied with the flock's numbers on 7,961 outbreaks: deaths, killed and slaughtered reach the susceptible on 7,913, fall under 90% of it on 37. The protocol's minimum is the whole flock; the 37 as tells, few.
- **Outcomes beyond time.** The birds lost (deaths, killed, slaughtered) as a metric of the outbreak, forecast at r beside its days; 5,909 outbreaks updated by a later report than the one creating them.
- **An agent outside the service.** Laboratories on the event's tests (219 named, WOAH reference on 191 tests): Confirm done by another organisation, a reference laboratory serving several countries. Dated on 236 tests only: thin as time, readable as who confirmed.
- **The contract's term upstream.** WOAH's 24-hour rule for immediate notification, against each report's submission date, which the API gives by report id (not fetched; dated here for 159 of 10,948).
- **Not testable here.** Agents within a service, the measures' times, self-selection, tools, materials beyond the flock, carbon, cost.

First: measures not implemented as deviation against skip; then the birds lost as an outcome.

## washington (public works, prevailing wage filings)

RESULTS.md tests the whole by what was known, the steps, forward year by year, the descriptors, the length of the past, early warning, the firms (floors and allocation: nothing shown; levels persist +0.35), the process, firms that worked together, the last affidavit, the trades' order, the legal limits and the apprentices' share. Wages, bonds, retainage and the apprentice penalties are unread (source/ARCHITECTURE.md).

- **The intent as the contract.** Each firm files an intent before its work (amount, expected start, trades, classifications, workers) and an affidavit after (1,192,704 joined): the contract's terms and what was delivered, firm by firm. The start later than expected on 29%, the amount above by more than 5% on 16%, more workers on 37%: the contract kept or changed, and whether the forecast at the intent tells which. The intent is filed after its expected start on 58%, so the copied dates are read first.
- **Qualifications on the contract.** Each trade line names its job classification (journey-level, apprentice and the like): the qualifications a contract asks, recorded. The apprentice share required (33,084 projects) and the women- and minority-owned share (4,674) as the project's criteria on who is eligible.
- **The contract's form.** Time and materials (274,593 intents) against fixed (991,962): the same work under a term with no reason to finish early, the firm held.
- **Contracts down a chain.** The hirer is named on 46% of intents (the prime on 474,254, another subcontractor on 147,680); 61,242 intents subcontract all their work. Contracts offered by an agent who holds one: the chain's depth against the days.
- **Cost as a second metric.** Hours, workers and the hourly rate and fringe on every affidavit trade line: labour cost per step beside its days and hours, the rate planned against paid.
- **Security on the contract.** Bond waived on 9,729 of 70,753 filled, retainage waived on 19,173: terms set before the work, against how it went.
- **Transfer between project types.** Roads and water mains, left out of the cut, on many of the same firms: a firm's record carried between processes.
- **Not testable here.** Quality and harm (no defects, claims or injuries), tools, materials, carbon, self-selection (firms are hired, the rival bids unrecorded).

First: the intent as the contract, after the copied dates; then qualifications and criteria from the trade lines and the requirements.
