# Testing ideas

Per source, found by test_apps/SPD2/EXPLORING.md: what each could test for SNN.

## bpic2012 (loan applications)

No SNN testing yet. The importer reads 4 of the log's 7 fields and 5 of its 24 event types (the W_ work items only).

- **The outcome.** Each application ends activated (2,246), declined (7,635) or cancelled (2,807); 399 open at the log's end. A quality metric beside the time metrics: forecast the chance of cancellation at each step at risk r, and priorities trading speed against activation. Failures kept.
- **The customer as an agent.** 3,454 offers sent and sent back, a median 189 hours with the customer. A step by an agent outside the bank, now hidden in the follow-up's waiting; split out, test whether the follow-ups' forecasts sharpen (87-92% now).
- **System against staff.** User 112, the system, does 58% of the A_ decision events and schedules 9,659 work items but starts none. The same decisions by machine and by people: comparability across agent types, on time only (no ground truth of a right decision).
- **The fraud check.** Dropped by the importer: 108 applications, 270 sessions. A step added to the need mid-project: extension, and the forecast with a rare step. Thin.
- **Repeated offers.** 1,438 applications with two or more offers: the same step again within a project, and control context for re-forecasting once a second offer is made.
- **Decision milestones as control context.** When A_PREACCEPTED, ACCEPTED and FINALIZED came, and whether system or staff made them, known at the time, for forecasting the later steps.
- **Secondary context from the log.** Staff start dates (19 first seen after mid-November: newcomers); each person's open items at the time (workload); a Saturday shift (5,916 work starts) and an evening shift to 21:00; Christmas, New Year and both clock changes within the range.
- **SPD results to re-read for SNN.** RESULTS.md's experience, eligibility floors, allocation, warnings and forecasting during progress bear on SNN claims; rerun as SNN tests and written up in an SNN.md of their own.
- **BPIC 2017, upstream.** The same bank after a change of system, 31,509 applications in 2016 (data.4tu.nl, BPI Challenge 2017), with the loan goal, application type, offered amount, payback terms and initial withdrawal. Transfer and innovation across the change, and perhaps the descriptor that scales the steps where the amount does not. Not downloaded.
- **Not testable here.** Stigmergy and diffusion (one firm, nothing published), the Parkinson effect (no forecast shown to staff), a noise floor (nothing measured twice).

First: the outcome, then the customer's step; BPIC 2017 the largest gain if downloaded.

## cincinnati-fleet (vehicle repairs)

SNN.md runs 10 predictions and 24 tests. The importer reads 20 of the 34 fields, and one vehicle in eight (SAMPLE): 7 in 8 of the 332,420 orders are unused.

- **The full data.** Several tests were too thin on the sample (credit backwards dropped, new step and rare harm at few records). Eight times the orders on the same shops; the shops stay 30, so firm size stays unreadable.
- **The due date** (datetime_due, unread). Set at opening by priority (3 days for priority 3). Finishes fall smoothly around it (the day before 20,804, the day 15,590, the day after 11,354), with no pile-up at the deadline: a direct test of the Parkinson effect, and of deadlines as context.
- **The maintenance schedule** (datetime_pm_sched, 77,527 maintenance orders, 43% opened after their date). The city's own plan as a rival to the forecast; and late maintenance traced to later breakdowns and comebacks (an outcome traced to its step).
- **Outside work** (comml_cost, 38,586 orders, most at the tire shop). A vendor working on the step beside the shop: comparability across agent types, and the outside work as a context of its own.
- **Parts as materials** (parts_cost, labour and parts cost apart). The materials the work used, now summed into cost; and delay_hours (14,211 orders with a delay), probably waiting for parts, splitting the wait.
- **Two measures of downtime** (downtime_hrs_user beside the shop's, differing on 142,012 orders). The department's view against the shop's: a check on the measure, a near noise floor.
- **Parent equipment** (eq_parent_equip_no, 143,120 orders on 3,414 parents). Attachments on a vehicle: the selection nested, and a vehicle's visit read with its parts' orders.
- **The reference order** (ref_work_order_no, 303). An explicit rework link: a check on the 30-day comeback definition. Thin.
- **The records' own behaviour.** Bulk clean-ups: 7,515 orders finished and 8,633 closed on 2011-09-29, thousands closed on a few days in early 2015; closed a median 4 days after finishing, 28% over 30. The finish dates the importer reads include the clean-up: integrity of records, forecasts with and without the bulk days. Meter life total differs from the reading on 8,091 (a replaced meter).
- **Secondary context from the log.** Orders opened at the shop that day or week (workload); the labour rate, one per shop and year, two in 2023 ($104 and $110 an hour, perhaps grades); winter, road salt and snow days (weather joined by date); the year's budget.
- **Upstream.** No fleet inventory (make, model, year) found on the city's portal; Fleet Services cites 3,450 units and an audit an "Equipment Out-of-Lifecycle Report", not published. Weather from NOAA by date.
- **Not testable here.** Mechanics (none recorded), the commons by department (the forecast already groups by it), firm size (30 shops).

First: the due date (Parkinson) and the maintenance schedule against the forecast; then the full data for the thin tests, and the bulk clean-up days.

## dslib-construction (one contractor's houses)

No SNN testing yet. 24 projects of one contractor from 2016: 16 houses (11 of them one estate's finishing works) and an apartment building in 8 packages, all run in parallel from March 2016. Every column of the 24 workbooks, the analysis sheet and the ProTrack files profiled 2026-12-29. The importer reads the baseline schedule (activities, links, planned cost and hours) and the last tracking period's actual start, hours and cost. Limited for SNN: no agents, one contractor, no timeline across projects, plans already accurate to about 2%.

- **The risk sheet is ProTrack's standard scenarios** ("standard - skewed" on 393 activities, "standard - symmetric" on 268, 99/100/101 on the rest), not the contractor's own estimates. Which scenario each activity got was chosen by the submitter: a weak rival to the forecast at r, the skew as a descriptor at most.
- **The tracking periods are mechanical.** At each period an activity is finished or not started (percentage complete 1 or 0 on 99%); remaining cost and duration are the baseline's or zero; relative actual duration and cost per activity (120%, 125%, 97%) restate the overrun. The earlier periods add dates to the control context, not a re-forecast.
- **Planned lags on the links** (ProTrack: lag 8 hours on 105 links, -40 overlaps on 23, 80 on 10; lag types). The plan's own product lags, the drying time RESULTS.md's lag test could not tell from the plan: set against the lag recorded.
- **The estate as repetition.** 11 houses of one design, the same activities in fixed five-day slots: the spread of one activity's cost across them is the nearest this source has to a noise floor.
- **Within the estate, by activity date.** Each house's later activities forecast from the other houses' same activities finished by then: learning and stigmergy within one contractor. On 11 houses that ran to plan, mostly a test of the plan.
- **Outcomes at the project** (analysis sheet: early/late and under/over budget per project; time sensitivity from simulation). Restate what the trace holds; nothing new.
- **The agenda.** Monday to Friday, 8-hour days, no holidays recorded. The building industry's holidays (bouwverlof) and Belgian weather in 2016 joined by date, against activities spanning them.
- **The rest of DSLIB on disk.** 163 projects; transfer to the residential and institutional ones (about 80% of their work on existing steps), the master unchanged.
- **Not testable here.** Agents, eligibility and contracts over agents (no resources in any workbook), the commons and diffusion (one contractor), forecasting forward across projects, due dates (none in ProTrack).

Low value for SNN. If anything: the planned lags against those recorded, and transfer to the rest of DSLIB.

## etp (Lean blueprint proofs)

No SNN testing yet; RESULTS.md holds the SPD testing. Three projects (ETP, FLT, PrimeNumberTheorem+): 935 issues, 3,631 pull requests, and every issue's timeline. The importer reads the 449 delivered claimed tasks and their delivering pull requests.

- **The pull requests outside the claims.** 3,162 merged and 399 closed unmerged; the tasks use about 450. Each a project of draft, review and merge by repeat contributors: many times the repetition, and failures kept (the unmerged).
- **The board's moves** (project_v2_item_status_changed, 2,720 events). Timed, but the API gives no column names, so not finer steps without fetching the project boards themselves. A task renamed (202) is its statement changed, the need re-specified in execution (with the misformalisations).
- **Tactics as tools** (the delivering pull requests' patches, 2,842 of 2,887 files with diff text). The tactics a proof adds: simp, linarith, norm_num, ring, positivity, field_simp, nlinarith, grind, gcongr, bound, omega, decide, native_decide, aesop, and the automated provers vampire, duper and egg. Generic tools of the draft, as SNN defines them: does a proof drawing on grind or the automation take less effort than one by hand, within the kind of task? Adoption of grind (new in Lean) across contributors over time as diffusion. sorry left in added lines (44 files) as work handed on unfinished.
- **Where the work came from** (pull request head: a fork in 1,865 of 3,631, a branch of the project in the rest; commits through the web editor, 362). A contributor's standing (fork or branch) and the tool used to write (browser or local), as context.
- **Issues closed without delivery** (state_reason not planned, duplicate; 80 open). Failures kept beside the 331 never claimed.
- **The build as a machine step** (check runs: Build project, Lint style; 1,554 runs, median 28 minutes at PrimeNumberTheorem+, 39 at ETP; 54 failures). Timed by the system: a step done by a machine agent, and its failures a quality outcome of the draft.
- **The AI prover as an agent.** Aristotle labels 75 PrimeNumberTheorem+ tasks and is named in 61 commit messages. Tested so far as context on the work (nothing); as an agent beside the human claimants it tests comparability across agent types, on the same kinds of task.
- **Teams.** Co-authored-by in 150 commits: tasks done by pairs, against the same claimant alone.
- **Who delivered the lemmas drawn on** (the blueprints' \uses, 110 tasks linked). SNN's secondary context on the products drawn on: does the upstream lemma's author, or how recently it was proved, bear on the task? And breakage downstream (later build failures touching it) as regression.
- **The board as a stigmergic medium.** Comments, mentions and references on an issue before its claim (1,138 comments at PrimeNumberTheorem+ alone): does activity on a posted task draw a claim sooner, beyond its kind and module (self-selection already explains 43%)?
- **Secondary context on the agent.** author_association (owner, collaborator, contributor, none); review text (590 non-empty) and approvals; the reviewer's own record.
- **The world outside.** Announcements (Tao's blog posts, Zulip threads, talks) dated and joined: bursts of claims after them.
- **Upstream.** The ETP repository holds which method settled each of its 22 million implications (automated provers, search, humans; arXiv 2512.07087): the largest comparison of machine and human agents on like tasks we have. Mathlib, the same workflow at far larger scale (its review-queue labels timing each stage). The projects' Zulip archives for the discussion before a claim. None fetched.
- **Not testable here.** The Parkinson effect (no deadlines), payment and contracts as priced.

First: the pull requests outside the claims (repetition, failures kept), tactics as tools, then the AI prover as an agent; the ETP implications and Mathlib the largest gains if fetched.

## hot (humanitarian mapping)

No SNN testing yet; RESULTS.md holds the SPD testing. Six Tasking Manager projects, one a year by a fixed rule, 2,486 tasks, 2,614 volunteers. The importer reads the locks, the outcomes, each task's outline and project; the volunteers' histories and changesets were fetched for single tests.

- **Eligibility in the source.** Validation is open to anyone in three projects and to a team only in three (validationPermission TEAMS); each volunteer has a mapping level (2,250 beginner, 94 intermediate, 264 advanced, 6 super). SNN's eligibility and certification as recorded: do the team-restricted validations, or the higher levels, differ in work, wait and invalidation?
- **Abandoned locks** (AUTO_UNLOCKED, 2,366 mapping and 116 validation). A volunteer taking a task and leaving it without an outcome: failures kept, an outcome of the step beside mapped and invalidated.
- **Deadlines** (dueDate on 2 of the 6 projects). Too few to read the Parkinson effect here; many projects upstream carry one.
- **Project settings as context.** Priority (urgent, high), difficulty, imagery, mapping types (buildings, roads), the organisation, campaigns, the instructions' length. Six projects are too few to read them; upstream, thousands.
- **Volunteers' histories** (fetched, 2,614; median 7 tasks before 2024, the most 90,287). Experience across every project, not only these six: exposure as SNN counts it, and the volunteer's other projects as their record elsewhere.
- **The changesets** (each mapper's OpenStreetMap edits, timed to the second, with the editor and its version). Work timed inside a lock, the edits' rhythm; the editor tested once as a tool, unreadable within a mapper.
- **Position on the grid** (taskX, taskY). Neighbouring tasks: done by the same mapper, or after a neighbour was invalidated. The grid as a stigmergic medium: does a neighbour's state draw or deter the next lock?
- **Upstream.** The Tasking Manager API's thousands of archived projects, by the same rule widened: repeat volunteers across projects, deadlines, permission levels, and projects that enforce random task selection (self-selection switched off: a natural experiment against choosing). The ohsome API for what each task delivered (buildings and roads mapped) and what was later changed or deleted (quality after delivery). OSMCha's flags on changesets as a review outcome. Disaster dates (GDACS) and mapathon events as the world outside.
- **Not testable here.** Pay and contracts as priced; the commons between organisations on six projects.

First: fetch more projects by the rule widened, then eligibility (team-restricted validation, mapping level) and the abandoned locks; random-selection projects as the test of self-selection.

## lade (parcel pickups, Yantai)

No SNN testing yet; RESULTS.md holds the SPD testing. The file holds 1,146,781 pickups in 30 regions by 2,593 couriers over six months; the importer reads one region (108), and of each pickup its courier, accept and pickup times, window end and area type.

- **The whole city.** 30 regions instead of one: the commons with the region as the party, transfer between regions, and couriers working in more than one.
- **Distance** (the courier's GPS at accept, 64% filled, and the stop's coordinates, unread). How far the courier was from the stop when accepting: the descriptor that should scale the minutes, which the area type and window only stand in for.
- **The window as a deadline** (time_window_start unread, the end read). The window's length already cuts the error by a third: does the work fill the window? At like distance, a longer window and a longer pickup is the Parkinson effect, directly.
- **Notice given** (accept time against window start: every pickup accepted before its window opens). The lead time the courier had, a term of the contract beside the window's length.
- **Marked picked up away from the stop** (pickup GPS against the stop's coordinates, 907,069 with both: median 81 m, 11% over 500 m). Pickups recorded before arriving or in batches afterwards: the integrity of records, per courier, and whether those couriers' minutes forecast worse.
- **Late pickups** (after the window's end, 5,398, 0.5%). A rare bad outcome: SNN's rare harm, each region's own rate against everyone's.
- **The courier's day as a project** (a median 12 pickups a courier-day, 38 at the 90th percentile). The pickups in the order done, a chain of steps: accumulation over the day, forecasting during progress, and the order the courier chooses against the nearest-first rule (route choice as self-selection).
- **Repeated places** (aoi_id, 6,024 areas, the busiest 6,513 pickups). A courier back at an area they know: familiarity as context.
- **The world outside.** Yantai in 2022: weather, and China's COVID restrictions by date (local lockdowns, closed areas), joined by day.
- **Upstream** (Hugging Face, Cainiao-AI/LaDe). The four other cities' pickups (Shanghai, Hangzhou, Chongqing, Jilin), the deliveries (LaDe-D), couriers' GPS trajectories every 20 seconds and the road network: travel apart from waiting at the stop, and transfer between cities. Not downloaded.
- **Not testable here.** Quality beyond lateness (no damage or complaint recorded), tools and materials.

First: distance as a descriptor and the window as a deadline (Parkinson), then the whole city for the commons and late pickups as rare harm.

## levy (machine shop)

No SNN testing yet; RESULTS.md holds the SPD testing. One ERP export: 4,543 reports on 225 work orders, January to March 2012, 49 workers, 31 resources. The importer reads every report's step, times, worker, machine and rejects; small, but the one source with machines as tools.

- **Parts completed per report** (Qty Completed, unread). An order's parts pass between operations in lots, not all at once: the products as SNN counts them, each lot delivered to the next step, and a step starting on part of its input.
- **Lots in practice** (212 of 225 orders report completed quantities on several reports). Nearly every order moves in lots: the product flow is the norm here, not an exception.
- **Breakdowns** (report type B, 53 reports, 27 on machine 8 alone). A machine down during the work: each machine's reliability as the tool's state, and the breakdown's effect on the step and the steps after. No breakdown reason is in the export (the presentation shows reasons, from another table).
- **The same operation by hand or by machine** (round grinding manual, 84 reports, against machines 2, 3, 12, 19 and 23). A tool against none on like orders: the tool's effect, SNN's tool as a function provided.
- **Rework as its own operations** (grinding rework on machines 27, 12 and 2, 86 reports; turning and milling rework; the Rework flag on 32 reports across checks, turning, lapping and packing). The importer folds them into their step (NOTES open item); kept apart, rework is a quality outcome of the step before it.
- **The review board** (Qty for MRB, 10 reports, one of 76 parts at the machining check). Parts held for review: thin.
- **Machines as tools.** Machine 4 against machine 5 is level within like orders; with breakdowns and lots, the tool tests SNN has nowhere else.
- **The planned routing** (in the source's presentation, as an image). The shop's own route against the one the master reasons, and against what orders did.
- **Not testable here.** Learning, persistence and the commons: three months, few workers doing a step alone, one shop. The subcontractor transfers the presentation mentions are not in the export.

Small. First: the lots (products between steps) and the breakdowns (the tool's state).

## llm (llm-training, ugi, datadecide, modded-nanogpt, mlperf)

SNN testing run through test 73 (the field audit of 2026-12-29 is the basis here). Supported so far as process and record infrastructure (time, warnings, evaluation order, behaviour inherited along the lineage, failures kept, the commons on MMLU-PRO); not as a better score predictor than copying the base.

- **A noise floor.** Repeat measurements: DataDecide's seeds (5 variants, about 20 checkpoints each), re-evaluations of one model at the leaderboard, its standard errors per subtask. Every score result read against it.
- **The evaluation as a system-timed step.** The leaderboard's result files (10,509): start and end, evaluation time (median about 1,926 s), GPUs, dtype, revision, chat template, n-samples. A production step timed by telemetry, its cost from n-samples.
- **Failures kept.** The requests' status (FINISHED, FAILED, PENDING, DELETED; 5,996) and models taken down after falling short of forecast (tests 68 and 72): the record pruned, to be modelled.
- **Merge recipes and training settings.** mergekit configs (1,483 listed), merge method, weights and densities on cards (1,101, 412, 266); learning rate, epochs, training-results tables; datasets named (922). The work as recorded, not only its name.
- **Inherited against work-set, every UGI measure.** 58 of UGI's 71 columns unread (hazardous, sensitive information, political lean, writing style, NSFW and dark scores): which the work sets and which pass down the lineage, as for NatInt and W/10.
- **Agents.** Quantisers and mergers as repeat agents (authors on the hub, 3.37 million models in hub-stats), their track record, team and kind as context; trainer_state files (176) as records of the work.
- **Diffusion and stigmergy.** The publication event (the leaderboard bot's "Adding Evaluation Results" commits) dated; uptake after it (models built on a base after its scores appeared); technique adoption by hub tags over time.
- **MLPerf.** Preview against available systems, software stack versions, interconnect and CPU (dropped by the importer): the tools as context, and versions as innovation.
- **Revisions as variants.** The revision sha per evaluation: the same model re-evaluated after a change.
- **Secondary context.** Load on the evaluation queue, competitive pressure (rivals released that week), the base's age, popularity and owner, the measurement's version, likes before evaluation, DataDecide's seed type.
- **Not on disk.** hub-stats' datasets, spaces and papers tables (not downloaded); DataDecide's per-question archives (deleted, macro_avg kept).

First: the noise floor, the evaluation step as telemetry, and failures kept; then merge recipes and the UGI inherited-against-work-set sweep.

## mimic-iv-hospital

SNN.md runs 32 tests, the most of any source. The cut is about 10,000 admissions of ten case types. Every column of the 31 tables on disk (data/mimic-source) profiled 2026-12-29. The importer reads admissions, patients, transfers, diagnoses, icustays, omr, and parts of prescriptions, poe, emar, labevents, inputevents and procedureevents; unread whole: chartevents (3.3 GB), datetimeevents, outputevents, ingredientevents, microbiologyevents, pharmacy, emar_detail, poe_detail, services, drgcodes, hcpcsevents.

**Scale**
- **The whole hospital** (test 25, open). Every admission instead of 10,000, and all 94,458 ICU stays: the tests thin per caregiver (outcome effects, diffusion through shared stays, test 21's instrument on 36 caregivers, test 32's units) become readable.

**Steps timed by the systems** (each a step the master lacks, done thousands of times)
- **The lab.** Order (poe ordertime), specimen drawn (labevents charttime), result filed (storetime), with STAT or ROUTINE priority on 96%: a production step with its contract's priority, STAT against routine turnaround.
- **Microbiology.** Specimen to result, in days (charttime to storedate), preliminary and final by test sequence.
- **Pharmacy verification.** Order entered to verified (pharmacy entertime, verifiedtime), and dispensing (Omnicell against floor stock).
- **Administration.** Dose scheduled against given (emar scheduletime, charttime) and stored (storetime).

**The contract and its control**
- **Doses due against given** (emar event_txt: Administered, Not Given 6%, Flushed and 44 more; emar_detail dose_due against dose_given, complete_dose_not_given, will remainder be given). Delivery against the contract dose by dose; missed and partial doses as failures; lateness bunching just inside the allowed window as the Parkinson effect.
- **Titration** (inputevents and ingredientevents statusdescription: ChangeDose/Rate on about 29%, Stopped, Paused; originalamount and originalrate against what ran; orderid and linkorderid chaining the changes). Control as recorded: each adjustment a correction of the delivery.
- **Orders changed and stopped** (poe transaction_type New, Change, D/C, with links between the orders; pharmacy status Discontinued, Expired). The need re-specified in execution; consult orders (poe order_type) as handovers to another team.

**Agents**
- **Caregivers across every ICU table** (caregiver_id in chartevents, inputevents, outputevents, ingredientevents, datetimeevents, procedureevents; 17,984 caregivers). Far more records per nurse than the importer's; patients per caregiver per hour as workload.
- **Providers** (admit_provider_id, order_provider_id in poe, labevents, microbiology, prescriptions; enter_provider_id in emar; 42,244 providers). Physicians as the ones deciding, each decision timed.

**Tools and materials**
- **The material's maker** (prescriptions ndc, whose labeller code names the manufacturer; formulary code; emar_detail product code). SNN's example of a material's supplier as context, on every dose.
- **Tools at the bedside** (emar_detail barcode_type and reason_for_no_barcode: scanner hardware failures, damaged barcodes; infusion pump rates; dispensing cabinet against floor stock). A tool failing during the step, and its effect.
- **Lines and devices** (procedureevents location and locationcategory: invasive venous, arterial; datetimeevents insertion and dressing-change dates). Days a device was in, as exposure to harm.

**Quality and harm acquired in care** (beside tests 29 to 32's kidney injury)
- **Infection acquired in care** (microbiologyevents: a positive culture 48 hours or more after admission; organism, isolate, resistance S, I or R). Line infection where a blood culture follows an invasive line; C. difficile after antibiotics; resistance emerging during the stay.
- **Kidney injury by urine output** (outputevents, urine in mL by hour). KDIGO's second criterion, which creatinine alone misses.
- **Pressure injury and safety checks** (d_items categories: Skin - Impairment, 412 items; hand cleansing before procedure, barrier precautions, patient identified correctly). Harm in care, and the checks done against it, per caregiver.
- **Death after discharge** (patients dod, 11%). The late outcome beyond readmission, for the surrogate chain (test 7).

**Descriptors and secondary context**
- **Severity as the hospital codes it** (drgcodes APR severity and mortality, 1 to 4, on about half). The descriptor that may scale the steps where age and arrival labs do not.
- **Where the patient goes next** (admissions discharge_location: home, home health care, skilled nursing, 13 values). A bed waiting on a place elsewhere: the Release bed step's driver beside the hour (test 5).
- **Emergency department boarding** (edregtime, edouttime on 69%; transfers). Time waiting for a bed, before the stay's steps.
- **Observation status** (hcpcsevents: observation hours; admission_type observation). A different contract for the same patient.
- **Service changes** (services prev and curr). A stay handed between services.
- **The patient's language, insurance and marital status.** Context on the delivery (an interpreter's wait, a payer's rules); and whether like cases are treated alike across them, as SNN's priorities would make visible.
- **Nutrition delivered** (ingredientevents calories and water against rate ordered). A second dose-against-order series.

**Diffusion beyond fluids and transfusion** (each a known-answer practice, read by year band)
- **Antibiotic narrowing** after sensitivities come back (microbiology S against the drug given, then a change within 72 hours).
- **Sliding-scale insulin** (pharmacy sliding_scale) falling out of use.
- **Barcode scanning** (emar_detail barcode_type) taken up across units.

**Records' own behaviour**
- **Stored after the fact** (storetime against charttime in every ICU table, labevents and emar). Batched charting at shift end, entries hours late: the integrity of records, measured.
- **Flags and voids** (chartevents warning, labevents flag abnormal; Delete and Voided Specimen lab items). How records are corrected.

**Upstream, the same PhysioNet credential** (not downloaded)
- **eICU** (over 200 US hospitals, 2014-2015): the commons, transfer and diffusion between organisations, which one hospital cannot show.
- **MIMIC-IV-ED**: triage acuity (ESI), the department's vitals and drugs, the steps before admission.
- **MIMIC-IV-Note** and **MIMIC-CXR**: what the notes and imaging reports record, the radiologist's report as a timed step.

**Not testable here.** Price and pay; anything needing real dates (shifted, only year bands, weekday and hour survive).

First: the whole hospital; then the lab and pharmacy as system-timed steps with priorities, doses due against given (Parkinson), and infection acquired in care; eICU the largest gain if fetched.

## moodle (software changes)

No SNN testing yet; RESULTS.md is SPD testing (self-assigned issues, testers' stable differences, waits as most of the time). The importer reads Moodle's statuses from 2011, one of the 39 projects in the TAWOS dump, and of its other tables only components (test_apps/SPD2/data/moodle/source/ARCHITECTURE.md).

**The cut**
- **The other 38 projects** (392,000 issues; MongoDB, Atlassian, Apache, Hyperledger, Spring and others; story points on 20,664 of LSST's DM). The commons and transfer between organisations, and agent types across them, which one project cannot show.

**Contracts, deadlines and control**
- **The weekly integration cycle** (Currently in integration on 17,188 issues, Integration date on 16,717, set by 13 integrators). Changes batched into a weekly window: a deadline each week, Parkinson at the cut-off, and control context for the integration step.
- **Releases** (Version: 353 release dates; Fix Version on 33,266 issues, moved 95,712 times). A fix version moved later is a contract re-issued; work bunched before a release date is Parkinson.
- **Agents named before the work** (Peer reviewer 15,632 issues, Integrator 17,176, Tester 16,685, QA Assignee). Allocation as recorded, against who then did the step.
- **Sprint candidate** (Now, Soon, Later on 5,766) and **Integration priority** (3,028). A priority set ahead of the work.
- Not usable: Planned End (a Gantt plugin's rescheduling), time estimates (0 on almost all; 42 issues with an estimate and time spent).

**Regression immunity and rare harm**
- **Regressions** (Regression links 2,094; label regression 2,530). A change that broke an earlier one, with the link to it: harm traced to the change and its agents.
- **Security issues** (194 flagged minor to serious). Rare harm.
- **Reopened and looped back** (509 reopened now; the loops the first-pass rule leaves out). Rework as failure at a step.

**Agents and secondary context**
- **Partner organisations** (labels partner 14,626, CatalystIT, moodlerooms; patch 16,936 from outside). Who a developer works for: comparability across organisations within one project.
- **Difficulty** (Easy, Moderate, Difficult on 1,719). A descriptor set by people, against the forecast.
- **Testing Instructions** (on 19,177 issues, by 693 authors). The tester's spec, written by the developer; its length and edits as context for testing.
- **Comments** (481,606 on 63,023 issues). Discussion during the work, and who joined it.

**Stigmergy**
- **Links between issues** (Dependency 4,124, Blockers 3,124, Duplicate 4,856, Relates 8,475). Work found and taken up from the tracker's traces; duplicates as two agents on one need.
- **Bonfire testing sessions** (2,545 links). Exploratory testing that files new issues from old.

**Outcomes**
- **Resolution** (Fixed 32,919, Won't Fix 5,838, Duplicate 5,436, Not a bug 4,317, Cannot Reproduce 3,543, Inactive 1,894). Failures kept: what a step's work ends in, not only when.

**Upstream** (not downloaded)
- **Moodle's git repository** (Pull Master Branch on 19,372 issues). Commits, diff size and the CI runs: the work's own product and a machine step.
- **The live tracker** (TAWOS stops in 2020).

**Not testable here.** Effort (time spent on 5%); individual integrators and testers by name (anonymised in the named fields, though the change authors are ids).

**Value for SNN.** Good: one of few sources with allocation recorded before the work, a weekly deadline, regressions linked to their cause and 38 more organisations on the same tracker.

First: regressions linked to the change that caused them, and the weekly integration cut-off (Parkinson); then the 38 other projects; the git repository the largest gain upstream.

## msha (mine inspections)

No SNN testing yet; RESULTS.md is SPD testing. The importer reads regular inspections (E01) begun in 2017-2018, 39,331 of them, of tables running 2000 to 2026, and a few of each table's columns (Violations 12 of 61, AssessedViolations 2 of 58); Conferences and CivilPenaltyDocketsDecisions not at all (test_apps/SPD2/data/msha/source/ARCHITECTURE.md).

**The cut**
- **Years.** Inspections, violations and quarterly employment run 2000 to 2026, so the same tests at ten times the size, and over long enough for drift, learning and diffusion.
- **Other inspections.** In 2017-2018 alone, beside the 39,331 regular ones: 103(i) spot inspections of gassy mines 8,962, compliance follow-ups 7,245, spot 6,621, hazard complaints 2,498, special emphasis 2,493, accident investigations 1,256 (67 fatal). Each a project of its own kind on the same agents.

**Contracts and deviation**
- **The abatement deadline kept** (Violations ORIG_TERM_DUE_DT, LATEST_TERM_DUE_DT against TERMINATION_DT; 181,691 violations). Of those given time, terminations pile on the due date (19,045 that day, 5,476 the day before, 4,787 the day after), and 9,144 come ten or more days late. Parkinson on a deadline the inspector sets.
- **Extensions** (12,018 with a later due date than the first). A contract re-issued, and who gets one.
- **Failure to abate** (104(b) orders 482; citations replaced by an order 695). A contract broken, with its sanction recorded.

**Integrity of records**
- **Termination dated by the inspector's return.** 30,599 of the terminations after the issue day fall within another inspection at the mine, 9,752 of them a compliance follow-up. The date records the check, not the repair: a measured gap between the work and its record.
- **The inspector's ratings revised.** On the 24,118 contested violations decided, the judge changed negligence on 3,154 (13%), likelihood on 2,326, significant and substantial on 2,249; the penalty was cut on a third. Conferences (5,783 requested): upheld 3,994, modified 1,906. How far an agent's own records stand when checked.

**Agents**
- **Operator and contractor** (VIOLATOR_TYPE_CD: contractors cited on 11,900). Two agent types on the same mines and standards: comparability.
- **The controlling company** (CONTROLLER_ID on inspections and violations). The agent above the operator, across mines: does a company's record carry from mine to mine.
- **Inspectors per inspection** (NBR_INSPECTOR, one on 84%). No inspector ids are published; the office remains the agent.
- **The Review Commission's judges** (52 named, with decision types: settlement 24,063 of the 2017-2018 contests, default 1,920, dismissal 301).

**Secondary context**
- **The penalty points** (AssessedViolations, on 99% here): the violator's history of violations, repeated violations (77,742 with any), mine and controller size, good faith (refused on 4,176). MSHA's own scoring of the context, already in the records.
- **The mine's features** (Inspections: shafts, impoundments, refuse piles, explosive storage, draglines, construction, dust and noise samples taken). What the inspection had to cover, beyond the hours worked.
- **The mine's status and 103(i) listing** (Mines: CURRENT_103I, methane liberation). Gas hazard as context for underground work.
- **Payment** (LAST_ACTION_CD: Chapter 11 6,167, uncollectable 2,615; interest charged on 10,515). An operator's standing.

**Rare harm**
- **Accident investigations after an inspection** (E06 fatal 67, E07 non-fatal 365, E08 non-injury 820 in 2017-2018). Harm at a mine after its inspection, against the violations cited and abated: the rare-harm claim with harm recorded.

**Upstream, MSHA open data** (not downloaded)
- **Accidents**: every reported injury and illness, with date, mine, contractor, narrative. Harm by mine and quarter, far more than the investigations.
- **Personal health samples** (respirable dust, noise) and **controller and operator history** (who ran the mine when).

**Not testable here.** Inspectors as agents (no ids); the inspection's own internal steps.

**Value for SNN.** High for contracts, deviation and the integrity of records: deadlines set and kept, re-issued, broken and sanctioned, and records checked by a judge. Rare harm once Accidents is fetched.

First: the abatement deadline (Parkinson) and the termination dated by the return visit; then the years beyond 2017-2018 and the ratings revised on contest; Accidents the largest gain.

## nyc-parks (capital projects)

SNN.md runs three tests on the capital projects: the steps' spread, the years, and the boroughs' commons (unread). No agent is named, so the agent tests could not run. The importer uses the inspections only as the works' outcome (test_apps/SPD2/data/nyc-parks/source/ARCHITECTURE.md).

**The inspections as a process of their own**
- **154,388 inspections, timed, by 51 numbered inspectors, 1999-2026** (inspections.csv: begin and end, median 19 minutes, 10% under 5 and 10% over 53; six rounds a year). A step with an agent, a time and a quality, in numbers the capital projects lack: the agent tests SNN.md could not run.
- **Careers.** Inspectors 4 and 31 span 1999 or 2002 to 2026, 30 others have 500 inspections or more. Learning, stability and newcomers over decades.
- **What the inspection covers** (inspected-features: 53,649 features, 20 kinds, per park or zone; properties' acres and type). The descriptors of the inspection step, known before it.
- **Workload and context.** Inspections an inspector does that day, the season, snow (541 comments of N ratings for snow), visitors counted (46%), closure.

**Integrity of records**
- **Raters disagree.** The share rated unacceptable runs from 4% to 27% between inspectors with 500 or more. Sites re-inspected within 14 days agree 75% of the time with a different inspector (253 of 336), 90% with the same (57 of 63). A measure of how far a record depends on who made it, and two-inspector visits (2,615) as a check.
- **Entered after the visit** (inspaddeddate on 73%: median 0.6 days, 29 over a week). Little to find.

**Contracts on the capital projects**
- **Projected against actual completion.** Construction ends in its projected month on 450 projects, more than either side, but the tracker keeps only the latest projection, revised to the actual on many (RATIONALE.md): a deadline kept or a forecast rewritten, which this file cannot tell apart.
- **Adjusted completions** (design 655, procurement 930, construction 479 with both): a re-issued contract, but dated late (equal to the actual on half).
- **One budget line, many sites** (fmsid shared by 38 groups, 132 projects; one roofing contract over 27 parks). A contract held across projects.

**Outcomes and harm**
- **The park's ratings over time** (overall, cleanliness; safety and structural on 1%). Already read as the outcome; the safety rating is too thin for rare harm.

**Not testable here.** Agents of the capital projects (none named but the liaison); contracts from the tracker's latest-only projections.

**Upstream** (not downloaded)
- **Earlier copies of the tracker** (archived snapshots, if any): the projections as first set, which would make the deadline test clean.
- **311 service requests on parks**: complaints by park and date, a signal before the inspection and harm between them.

**Value for SNN.** Low for the capital projects, as RESULTS.md and SNN.md found. Good for the inspections, which are a different process: many timed steps by numbered agents over 28 years, with raters checkable against each other.

First: the inspections as a process (duration forecast by inspector and park, careers, rater agreement); the tracker's first projections the gain upstream.

## nyc-trees (street tree work)

SNN.md runs 26 tests, mostly on contracts, as crew ids last a day (39,305 of 42,280). The importer keeps one planting space in ten and orders made 2017-2019, about 4% of the closed orders (test_apps/SPD2/data/nyc-trees/source/ARCHITECTURE.md).

**The cut**
- **Ten times the sample, and 2015-2026** (938,659 closed orders; tasks to 2026, contract items to 2026). SNN.md's agent tests were thin on 1,424 outcomes; the full data gives up to 25 times as many, fewer in the recent years that lack three years' follow-up. Labour hours stay 2017-2019 only.

**Agents**
- **The task entity** (tasks taskentity, unread: "the group responsible for performing work", 18 values, e.g. a utility-line unit doing wire clearance, a horticulture unit watering and planting). A standing identity above the day's crew: the agent SNN.md looked for, coarse but stable across years. To check how many groups 0 covers.
- **The sanitation department as a second agency** (work orders: wood flagged for its pickup on 61%; its removal dated in August 2020 only). A hand-off between agencies, timed only in one storm.
- **The public as an agent** (service requests: 311, Tree Map, Parks staff; parent request on 27%, duplicates grouped). How many people report one tree, and whether their reports are borne out (condition not found 95,071).

**Contracts and control**
- **Cancelled orders and why** (117,269 with a reason: previously pruned, voided, overwritten). Failures kept: work planned and not done.
- **Pending and alternate orders** (69,500 and 32,271). Work deferred or replaced.
- **Recommended against planted species** (5%). A specification set ahead, against what was delivered.
- **Request priority** (Commitment 6,054, ASAP 3,654). A promise made to a caller, against the days to the work.

**Integrity of records**
- **Reinspections** (2,784, each naming the inspection that triggered it). An inspection checked by another.
- **Inspection depth** (Level 1 visual 584,930, Level 2 basic 1,175,179, Level 3 advanced 1,977). The same tree read with more or less care: does the deeper inspection find what the shallower missed.

**Rare harm and the outside**
- **Storms** (work order project Storm 22,593; tasks peak in August 2020, Tropical Storm Isaias). A surge of harm: forecasts during and after, and whether recent pruning spared trees.
- **Emerald ash borer** (60,740 orders). A pest arriving: treatment spreading, and ash losses against it.

**Secondary context**
- **Tree guards, helpful or harmful** (planting spaces, 2%), sidewalk damage and ratings, jurisdiction (Green Thumb gardens 5,154). The site as the work finds it.

**Upstream** (not downloaded)
- **The 2015 street tree census** (TreesCount): volunteers' readings of every street tree, with stewardship signs and guards. Volunteer care as the commons, against the city's work.
- **311 in full**, with the callers' descriptions.

**Not testable here.** Labour after 2019; individual staff (counts by grade only).

**Value for SNN.** Good, and under-used: the full data, the task entity as a standing agent, the public as reporters, storms and a pest as external shocks.

First: rerun SNN.md's agent tests on the full data with the task entity as the agent; then the storm of 2020 and cancelled orders; the 2015 census the gain upstream.

## pharma (tablet batches)

No SNN testing yet; RESULTS.md is SPD testing (hours at the press, 5% typical error). The importer reads the press's tablet counts and the lots' tests; the batch's quality results, the press's signals and Process.csv are unread (test_apps/SPD2/data/pharma/source/ARCHITECTURE.md).

**Outcomes**
- **Quality of each batch** (Laboratory.csv, all 1,005): dissolution average and minimum, impurities, residual solvent, yields, the tablets' hardness, weight spread and strength. A second metric beside time, at risk r. Dissolution minimum under 80% on 50 batches, under 75% on 3; yield under 95% on 14: rare failures, forecast from the lots and the press.
- **Coating as a step.** The coated tablets are tested apart from the cores (harder in every batch), so a coating step follows the press, with its outcome but no time.

**Materials**
- **Lots shared across batches** (api lot 238, 203 used by two or more; 18 to 22 lots of each excipient). The material as the agent-like unit: does a lot's past batches forecast the next batch's quality, and a supplier's lots carry from one to the next.

**Control and deviation**
- **The operator's interventions** (Process.csv tbl_speed_change: 1 to 14 speed changes a batch; fom_change; stop time). Control recorded as it happened: a deviation the operator corrects, and whether early corrections foretell the quality result.
- **The press's signals during the step** (main and pre-compression force, fill depth, ejection force, stiffness, every 10 seconds). Telemetry of the work, read for early warning of a batch failing its tests.

**Secondary context**
- **Start-up readings** (Startup_tbl_fill_maxDifference, start-up compression), weekend (55 batches), the campaign's position. Already partly tested (weekday, campaign).

**Not testable here.** Agents (no operator or press named), contracts, stigmergy, the commons: one press, one firm.

**Value for SNN.** Low for agents and coordination. Useful for one claim: forecasting quality from the materials and the work's own signals, with failures recorded.

First: dissolution forecast from the lots and the press's signals, at risk r; then the operator's corrections against the result.

## scales (federal civil cases)

SNN.md runs ten tests: random assignment, the steps' spread, agents' strengths, no all-rounder, priorities, step-specific strengths, the metric's effect, matching gain, credit backwards, specialists. The importer reads the stages' labels, judges and lawyers; firms, the FJC outcome fields, parties and the docket text beyond the stages are unread (test_apps/SPD2/data/scales/source/ARCHITECTURE.md).

**The cut**
- **Six case types in one district.** SCALES holds every federal district by query; the same tests across districts give the commons and transfer between courts, and judges' agent effects with more random draws.

**Contracts, deadlines and control**
- **Dates set by the court** (about 19,000 entries setting a date: "due by", "on or before"). Filings against their own deadline, at every stage, not only the answer: Parkinson, and which side files late.
- **Extensions** (16,321 labelled; 46,171 entries mention one). A contract re-issued, asked by one side and granted by the judge: who asks, how often, and what it costs downstream.
- **Hearings stricken and reset** (a hearing, conference or date stricken in 33,874 entries, a motion in 15,734; status hearings 91,092). The plan revised, as control context.
- **Default judgments** (1,008 cases). A party failing to act at all: the contract broken.
- **The 2020 general orders** (5,333 entries). Every deadline in the court extended at once: a natural experiment on deadlines and the time work takes.

**Agents**
- **Firms** (6,209 named, 11,981 disambiguated, on half the lawyer rows). The team above the lawyer: does a firm's record carry across its lawyers; newcomers to a firm.
- **Repeat parties** (City of Chicago 444 cases, debt collectors and credit bureaus 177 each). A client across many cases and lawyers: the organisation as agent.
- **Referred judges** (480 referrals). A step handed to another agent.

**Outcomes**
- **Who won and how** (FJC disposition, codes read from the FJC civil codebook: settled 6,532, voluntarily dismissed 3,411, judgment on motion before trial 796, default 763; judgment for plaintiff 1,287, for defendant 772, codes as the 1988-forward codebook is described, not yet read). A second outcome beside motions granted.
- **Appeals** (1,420 notices). The decision challenged: rework, though the appeal's result is not here.
- **Sanctions** (3,714 entries mentioning one) and entries labelled error (699). Faults found in the work, and records corrected.

**Upstream** (not downloaded)
- **Other districts in SCALES**, by the same queries.
- **The FJC Integrated Database** in full: every federal civil case since the 1970s, with dates and dispositions, no judges. Drift and diffusion of practice over decades.

**Not testable here.** Effort (dates only, no hours); who filed an entry as data (in the text only).

**Value for SNN.** Good: named agents at every level (judge, lawyer, firm, client), random assignment, court-set deadlines and their extensions, and a natural experiment in 2020.

First: filings against the court's own dates and the extensions asked (Parkinson, contracts re-issued); then firms as agents and the 2020 orders; other districts the largest gain.

## sf-buildings (building permits)

SNN.md runs nine tests on the contractor: strengths hold (days +0.60, failed inspections +0.47 between halves), caseload, no all-rounder and others. The importer keeps permits filed 2017-2018 that passed a final, 27,874 of about 69,000; the inspectors, the other contacts, the request dates and the revised cost are unread (test_apps/SPD2/data/sf-buildings/source/ARCHITECTURE.md).

**The cut**
- **Forty years of permits** (958,441, filed from the 1980s). Drift, learning over careers, and the rules changing.
- **Permits never finished** (2017-2018: cancelled 2,930, expired 1,520, withdrawn 921, still issued 24,334). Failures kept: which contractors and kinds of work leave permits unfinished.

**Agents and teams**
- **Inspectors** (79 named; the 52 with 2,000 inspections or more fail from 1.4% to 29.2% of theirs). The importer reads the name and does not use it. The rater of the outcome: how far a failed inspection is the contractor's work and how far the inspector's, the integrity of the outcome metric itself.
- **The permit's whole team** (contacts: architect 98,356, engineer 72,517, expediter 26,357, authorised agent 150,025, designer). Several firms on each project: teams that recur, and whether an architect's or expediter's effect shows at plan review, where SNN.md found contractors differ though the city does the review.
- **Contractors replaced** (9,675 contractor rows with an end date). A hand-off mid-project.

**Contracts and control**
- **Revised cost** (74% filled; more than 10% from the estimate on 13,256 of 46,942 permits in 2017-2018). The specification re-stated, as a contract re-issued.
- **Priority review** (ADU, premium, clean energy, legalisation, on about 1%). The city's priorities set per permit: priorities reordering the queue at plan review.
- **Inspection requested, scheduled, rescheduled** (median 0 days, 90% within 2; rescheduled 18,378). The city's own response, by inspector and district.

**Secondary context**
- **Complaints** (69,832 complaint inspections): a building's record of complaints before a permit, and enforcement as a second process on the same buildings.
- **How the request came** (IVR, website, staff), plansets, site permit, the building's use and occupancy changes.

**Not testable here.** Hours (dates only); the work between inspections.

**Value for SNN.** Good, with a large unused part: inspectors as raters, the full team of firms, unfinished permits and forty years.

First: inspectors' effect on failed inspections (the outcome's integrity); then the team of firms at plan review; the full years for drift and careers.

## taipei (buildings)

SNN.md runs eleven tests, among them deadlines (work bunching at the extended start limit) and incentives spreading through firms that have worked together. The importer reads both series whole; the supervisor, the design changes, the floors as built and most of the notes are unread (test_apps/SPD2/data/taipei/source/ARCHITECTURE.md).

**Agent types**
- **Delegated review** (notes: 委託協審). From 2010 the architects' association reviews permits for the office, on nearly every permit from 2012 to 2020 and about half after 2021. The same step, Approve permit, by two kinds of agent, switched by a rule rather than by choice: comparability, and a natural experiment on the review's time.
- **The supervisor** (監造人, on 99% of occupancy permits). A third firm on every building beside designer and contractor: its effect on Build and on the occupancy approval, and whether the three together form teams that hold.

**Contracts and deviation**
- **Design changes approved** (occupancy permits 變更概要: 999 buildings, 1,780 approvals). The specification re-issued during construction, with its approval: what it costs Build, and which firms change most.
- **Built against permitted.** Floor area as built differs from the permit's by more than 5% on 900 of 6,881 buildings. Deviation from the specification, measured.

**Diffusion**
- **The seismic code of 2011** (applicable law: 建築物耐震設計, 1,520 occupancy permits) and other rules named in the applicable law. A rule taking effect on a date: its spread and its cost in time.

**Secondary context**
- **Conditions in the notes** (fire equipment review before setting out 8,517, demolition combined 3,223, lifts, sewage, greening). What each building must also satisfy, known at the permit.
- **Parking, refuge areas, height** (occupancy permits). Descriptors as built.

**Upstream** (not checked)
- **Other Taiwanese cities' permits** (New Taipei and others, if published alike on data.gov.tw): transfer between cities and the commons of firms working in several.

**Not testable here.** The inspections during construction (not recorded); the owner (masked); the office's staff.

**Value for SNN.** Good, and already well used. The new gains: delegated review as a switch of agent type, design changes as re-issued specifications, and the supervisor.

First: delegated review against the office's own (before 2010 and after 2021); then design changes against Build.

## wahis (avian influenza outbreaks)

SNN.md runs two tests, practices spreading and trends, and finds the measures' shares look like changes in reporting, not practice. The importer reads the outbreaks' dates, units, quantities and measures; the laboratories, the reports, the virus, the sources of infection and the measures not implemented are unread (test_apps/SPD2/data/wahis/source/ARCHITECTURE.md).

**Agents**
- **Laboratories** (224 named on the events' tests; national 677, WOAH reference 191, regional, local). The agent of Confirm, which WAHIS otherwise leaves undated: a reference laboratory serving several countries is a shared resource, the commons across services.

**Integrity of records**
- **How fast a country reports.** Each outbreak names the report that first listed it, each report has a date: the lag from an outbreak's start to its report, by country. The timeliness of the records themselves, and whether late reporters are also those whose ends come too soon (RESULTS.md). Report dates beyond each event's latest to be fetched.
- **Totals against each report's new numbers** (newQuantities on 62%). Figures revised between reports.

**Contracts and deviation**
- **Measures not implemented** (4%: stamping out 130, zoning 66, screening 66). A measure the protocol requires, reported as not done: deviation recorded by the agent itself.

**Secondary context**
- **The virus** (clade and lineage on 54%; subtype on the event). The same work against a different strain.
- **Source of infection** (wild species 71 events, new live animals, fomites; unknown 528). Context the response could act on.
- **Wild birds** (measures on wild species 1,441; wild species tested). Signals before the farm outbreak.

**Upstream** (not downloaded)
- **Other diseases in WAHIS** (African swine fever, foot and mouth), by the same API: the same services under other protocols, transfer between processes.
- **Wild bird detections** (EFSA, FAO EMPRES-i): the signal before a farm's outbreak.

**Not testable here.** Any measure's time (none dated); agents within a service.

**Value for SNN.** Low to moderate. One agent per country and undated measures limit it; the laboratories and the reporting lag are its best untested parts.

First: the reporting lag by country, against its other records; then laboratories as a shared resource.

## washington (public works)

SNN.md runs thirteen tests on the firms (strengths hold, partners, departures, learning, hard cases and others); RESULTS.md adds firms that worked together, the trades' order and the apprentices' share. The importer keeps buildings awarded 2019-2024 with two or more firms, 13,018 of 362,790 projects; wages, bonds, retainage and the apprentice penalties are unread (test_apps/SPD2/data/washington/source/ARCHITECTURE.md).

**The cut**
- **Roads and water mains** (left out, needing a breakdown of their own; the state transport department files the most intents). A second process on many of the same firms: transfer between processes, and firms' strengths carried across them.
- **One-firm projects** (302,466) and **2025-2026** (about 102,000). Firms' records on small jobs, and a later fold for the forward tests.

**Agents**
- **Pay** (hourly rate and fringe on every trade line, intent and affidavit). What a firm pays its workers for the same trade and county: whether better-paid crews work faster, and pay as secondary context on the agent.
- **The hiring chain** (who hired whom on 46% of intents; in the extract, read by SNN.md's test of the trade's firm and the prime). Its depth not yet: does a firm's work slow the further down the chain it sits.

**Contracts**
- **Bonds and retainage waived** (bond waived on 9,729; retainage waived on 19,173). Contract terms set before the work: whether waived terms go with quicker or slower firms and closings.
- **Apprentice penalties and incentives** (34 and 86 projects). A requirement enforced with money: thin, but a contract with a sanction recorded.

**Records' own behaviour**
- **Planned against reported** (intent trades against affidavit trades, workers planned against hours worked). Already partly read; the wages planned against paid are not.

**Not testable here.** Quality (no outcome recorded); individual workers.

**Value for SNN.** Already the most tested for firms. The new gains are pay as context and roads as a second process for the same firms.

First: roads and water mains as a second process (transfer, firms' strengths across processes); then pay against the firms' effects.
