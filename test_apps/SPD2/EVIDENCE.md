# SPD2 evidence summary

What the tests show, by how well supported. Each claim is stated with only the numbers it rests on. A dataset's figures are in data/<id>/RESULTS.md, a test's across datasets in the output named beside the claim (data/prospectingclaude/, or data/<id>/prospectingclaude/), unchecked until copied to prospectingverify/.

How every forward test is run: each fold learns only from records whose step had ended before it, every arm is scored on the projects all of them forecast, and a forecast at or below zero counts as a miss. A context is read at the step, forecast once ready, as a whole project's forecast reading its later steps' contexts carries hindsight. Like projects are those alike in what the forecast reads (dataset.json's uses). "Over" is the share of projects over the forecast at r 0.8, nominally 0.20.

## Well supported

**Projects are drawn from an operational domain.** Fourteen datasets across software, finance, courts, health, construction, public works, manufacturing, mining, humanitarian work, logistics, outbreak response and mathematical proof, all expressed in the same objects.

**A forecast scales with numerical descriptors and is separated by categorical ones.** (descriptors.txt, descriptors-kinds.txt) With and without descriptors, on the whole project: the tablets 5% against 44%, the machine shop 34% against 51%, the houses' duration 8% against 30%, LaDe 31% against 47%, Taipei 42% against 50%, the outbreaks 56% against 88%, the permits 91% against 123%. Nothing for Moodle, the loans, the courts and the mines' days, and worse for HOT (145% against 71% on 50 tasks). It holds where the descriptor drives the work. The numerical descriptors carry the machine shop, LaDe and Taipei, the categorical ones the tablets and the outbreaks, where the categorical alone do better than all together (45% against 56%). DSLIB IT reads each step's planned cost (33%), ahead of the plan scaled by the other projects' ratio (39%) but behind a line fitted through their plans (24%; planned.txt). A project whose values match too few past ones has no forecast.

**The forecast is read at the tolerated risk of overrun, 1 - r.** (window.txt) Leave-one-out, near calibrated in every dataset (0.15 to 0.27 over). Forward in time, calibrated for LaDe, the tablets and the mines (0.19 to 0.23), a little over for Moodle (0.24) and the loans (0.30), well over for the courts, the outbreaks, the blueprint proofs, the permits, Taipei and HOT (0.38 to 0.58), the baseline as far over or further. The cause is the window: a fold's past holds only the projects that ended quickly, and the overrun falls as the past fills. How far a headline can move: another 500 projects from the same folds, up to 9 points for the model and 11 for the baseline; another random seed, under a point (seeds.txt, calibration-margin.txt). A lead of a few points needs its interval. Every importer keeps finished work only, so a last block filed too late for its long projects to finish holds only the quick ones (late-blocks.txt): the loans' and LaDe's, both forecasts' errors lower there, the comparison as in earlier blocks; the tablets' and HOT's too few to read.

**Process is derived from the selection, and extends with it during execution.** (wellformed.txt) 1 to 172 distinct processes a dataset; grown node by node in the order work began, every project keeps every step and its order. For most sources the specification was read back from the records, so a project's steps matching its derived steps is circular; DSLIB's selections come from its baseline schedule, and the machine shop's derived steps match its records in 69% of orders, the rest starting or ending outside the export.

**During progress, forecasts updated as steps complete beat one for the whole project.** (unfolding-*-paired.txt, -others) Forward, at every checkpoint for the machine shop (34% against 56% after one operation, 36% against 89% after five), Moodle and the tablets, from the second step for the loans and the mines, project by project for the permits from the first. The courts are level until the fourth step, then ahead. With a long past (leave-one-out) the same, from the second or third step. Most of the gain is knowing which steps remain, so it is largest where processes differ. The outbreaks cannot be read, their measures untimed.

Against earned value with the contractor's plan (housing-evm.txt, housing-periods.txt, dslib-periods.txt): for the houses the plan is best early, the model holds at 3-5% mid-build where the performance index doubles its error (8-10%), and they are level late; for DSLIB IT earned value wins at the first tracking period and is level at the second. What the structure adds is that no project plan or estimate is needed, and calibration.

**A partial trace is useful in proportion to what it records.** Each dataset records different fields, the model forecasts from whichever are there, and each adds where it bears on the work: the time gives contexts and time elapsed, the agent their own forecasts and floors, the tool its own spread.

**A forecast is conditioned on its context in the trace.** Moodle's weekday sharpens integration 66% to 52% and testing 80% to 55%, a fake weekday changing nothing. Others under Context: the time of day.

**A project begins with a provided selection, its descriptors bound.** The tablets: planned size, product and strength forecast production time to 3%, the plain median 52%.

**Work repeated a number of times the selection determines.** The machine shop (hours read as effort): 34% against the baseline's 41%, 0.21 over against 0.31.

**A sparse context borrows from the wider ones it belongs to.** (executors-summary.txt) Mixing an agent's own and everyone's records by experience, at one fixed weight (k = 20), is within two points of the better of the two in 39 of 50 cases and better than both in 18; a weight chosen on the other datasets does nearly as well (hardening-executors-k.txt). Own records help at steps where agents differ and have a record there, hurt agents with five or fewer, and add nothing over the whole project. Agents keep their places between halves (0.5 to 0.9), the signal firming with about ten deliveries (trust-deliveries.txt).

**Each step carries a risk of its own.** (step-spread.txt) Steps differ in their spread around the forecast far beyond chance in all six datasets with enough records, and keep their order between halves (0.83 to 1.00) in five, the machine shop loosely (+0.40). Each forecast already samples it.

**Forecasts specific to each agent: a reading is more reliable for an agent whose trace shows consistent work.** (risk.txt) An agent's spread around their own level persists between halves: LaDe 0.81, the mines' offices 0.54, the courts 0.49, the outbreaks 0.48, the loans and the permits 0.43, Moodle 0.20, the machine shop 0.19. Most of it is the work's descriptors (An agent's own spread, below). Two contractors with the same median finish on one permit (199 and 196 days) commit to 386 and 578 days at r 0.8; the pair was chosen to illustrate (gantt.txt).

![One permit staffed three ways](data/sf-buildings/prospectingclaude/gantt.svg)

**History accumulates because operations recur across projects.** (transfer.txt and its variants) A sparse type is forecast from the others where the work is alike: the mines' commodities in inspection hours, court case types, the machine shop's parts until about ten of their own. It fails where it is not: tablet products, HOT's projects, additions and wood-frame construction from over-the-counter permits. A descriptor can also match unlike work, as the protocol did for Poland's outbreaks. How alike types are, measured beforehand, predicts the gain only loosely (-0.11 over 13 types, hardening-transfer-alike.txt).

**Forecasts hold as the history thins.** (partial.txt) With 90% of past step records dropped, the machine shop's whole order goes from 34% to 46%, the tablets from 4% to 7%, the permits stay level. The whole-project baseline, needing complete past projects, fails sooner: one machine shop order of 155 forecast once half are dropped.

**Forecasts built from steps need fewer past projects.** (learning-curve.txt) From 10 past projects the model forecasts more than the baseline wherever processes differ: the machine shop 138 against 61 of 310, the loans 400 against 234, the courts 94 against 34; about as many for the mines, LaDe, HOT, the tablets and Taipei. Where both forecast, from 30 it is closer for the machine shop, the loans, the courts, the permits and the mines. With all the past the baseline catches up. Forward in time the same shape.

**Where paths converge, the step waits on the latest, read over distributions.** (converging-*.txt) Sampling each path against the critical path of medians: better calibrated for DSLIB IT (0.21 over against 0.34) and the houses (0.14 against 0.41), a little more accurate for the courts (46% against 49%), where both are too early, the more so the more paths converge.

**A percentile of a sum is not a sum of percentiles.** (claims.txt) Summing the steps' r 0.8 values is too cautious where a project has many steps (0.04 over for the houses, 0.18 for the machine shop, the values about 1.1 times the accumulated r 0.8), and the same with few. Within a job the same holds: added as unrelated, a job's steps are calibrated leave-one-out (the permits 0.16) and run over forward only by the window (0.59).

**One rule for running steps.** (2026-12-09, fixed before the runs it reports; running_bound.py, baseline_bound.py, baseline-bound[-turnaround]-cap.txt) A step, or for the baseline a project, running at a fold's start is counted at least as long as it had run, its value drawn from the ended values that long or longer, and only while it has run no longer than their 90th percentile; one running longer is taken as a backlog and left out.

- It brings forecasts closer where long steps are open at the cut (the permits, the courts, HOT), leaves most others level, and moves the outbreaks and, during progress, Moodle the wrong way. The forward overrun falls but remains (the permits 0.48, the courts and the outbreaks about 0.33).
- Uncapped it helps the permits more (63% against 72% from all the past), as their long stages are real, but overshoots HOT's backlog.
- Model against baseline under the rule: ahead for the outbreaks, the blueprint proofs, Moodle, HOT and the mines, and on the pinball loss the permits and narrowly the courts; level for LaDe, the tablets and Taipei; behind for the loans, whose loss sits in 62 applications that are completion alone (where-level.txt).
- A Kaplan-Meier fill and a past settled back to projects that had time to end (settled.txt) do no better overall. Recency and the filing year add nothing once the running steps are counted, and the later projects' longer times are their kinds of work, which the descriptors read (drift.txt).

**The selection as known.** (baseline-bound-cap-filed.txt, as-known-*-cap.txt) The comparisons above give both arms each project's selection as it ended. With the selection as it stood at filing, the model falls behind wherever projects grow in the work: the loans, the mines, the courts and the permits. It forecasts the steps of the selection it is given, while the baseline's class carries what like projects grew into. Re-forecast as parts are added, the model is ahead or level from the first step in the permits and the mines, the second in the courts and the third in the loans, and throughout in Moodle.

**Deviations are better read at the job or project level than the step.** (claims.txt) With half the steps done, a summed overrun is followed by a final overrun more often than a single step's: the machine shop 78% against 45%, Moodle 81% against 68%, the mines 54% against 35%, the loans 45% against 35%; the same either way for the courts and the permits. Much of that is the overrun already in the total. Scored only on the steps still to come, the flag beats the base in the machine shop (34% against 18%) and a little in the blueprint proofs, the loans and Taipei, and not in Moodle, the mines, the courts or the permits.

**A metric depends on another set during execution.** (responses.py, responses-levy.txt) The tablets' start-up waste at the hours the step took, calibrated. The machine shop's rejects: nothing to forecast, the median order rejecting none. The hospital's doses and responses are in its RESULTS.

**Separating the effects of agent, tool and material.** (scales-district.txt) District judges are assigned at random, so differences between them are theirs: whether a settlement conference is held (4.0% of the variation, persistent 0.72) and how long dismissal rulings take (19.8%, 0.60), not the defendant's answer. Too small to sharpen a forecast. The tablets' lots, the one material named, show no effect (material-context.txt).

**The results hang on the master as inferred only where its arcs order elapsed time.** (master-sensitivity.txt) Dropping half the reasoned arcs or chaining each job's steps at random moves the error by a few points at most everywhere: the permits 83% to 86-90%, DSLIB IT 31% to 28-38%, the mines 15% to 15-18%, the machine shop and the courts not at all. Merging each job into one step costs DSLIB IT (60%) and the houses (23% against 7%), where jobs hold several steps, and little elsewhere.

**The context factors tested are not one another in disguise.** (overlap.txt) The agent, hour, weekday and month are weakly associated (Cramer's V 0.05 to 0.35), but where volunteers or couriers are active in some months only (HOT's validators 0.66) and one machine shop worker keeps set hours (0.47).

**A context with and without the descriptors: it stands apart, stands in, or adds within them.** (coupled-*.txt; whole-project figures, so with hindsight) Untied to the descriptors, it adds the same either way: Moodle's weekday, the loans' hour. Tied, it stands in: the outbreaks' reporter for the country, the mines' office for the mine's kind. For forecasting a tie does not matter; for attribution only an untied context, or one adding within the descriptors, shows the agent's or the time's own effect.

## Supported, with caveats

**A step's forecast draws on each context its records share, each weighted by what its records tell.** (two-contexts.txt) The agent and the time, each mixed with everyone's records: the two add where each adds, together are the one where only one does, and nothing where neither does. Pooling dilutes a context that sharpens only some steps: Moodle's weekday, mixed at every step, gains nothing.

**Once a step's descriptors and context are accounted for, its spread around the forecast is unimodal; a spread still multimodal marks one missing.** (modality.txt) Of 43 steps with 150 or more records, 10 have a second mode with nothing accounted for and 5 with the descriptors. What accounts for the others: a descriptor (Moodle's development, the tablets' production, the permits' review) or a context (Moodle's testing, the weekday; the loans' offer calls, the staff member). What is left points to something unrecorded or unread: the courts' answer, whether more time was given or service waived; the mines' final order, likely its receipt. Only this half can be shown: a missing factor with a smooth effect leaves no second mode.

**Work and elapsed time apart, and an agent's tardiness.** (elapsed.txt, calendar-span.txt, working-time.txt) Most sources record one time, work or elapsed, and the findings on each are about that time. Where Moodle, the loans and HOT record both, waiting fills most of the turnaround (86-98% at most steps) and the forecast's error follows the wait. An agent's wait persists between halves (the loans +0.56, Moodle +0.30), but is recorded against whoever took the work from a queue, so it is not shown to be their tardiness. Reading times through a working calendar helps where a team keeps one clock (the loans 87% to 79%, Moodle's integration 85% to 69%), hurts where agents keep their own hours or work outside office hours (Moodle's testing, the hospital, the machine shop), and changes nothing at day scale.

**A contract is re-issued when the selection grows.** (reissue.txt) Re-offered from the grown selection, an overrunning contract comes back near calibration: the machine shop's finishing job 0.69 to 0.22 over, the courts 0.77 to 0.24, the mines 0.51 to 0.28. The known selection is read from when each node's work began, so the original is short partly by construction; DSLIB read from its plan shows no extension at all. It does not show how often real projects extend.

**The trend in an agent's own records, as an agent gains experience.** (exposure-history.txt, executor-trends.txt, newcomers.txt) Where exposure is counted from an agent's first task, speed comes with it: HOT's mappers 17.5% faster per doubling of tasks mapped (3% to 29%), within each volunteer and project. Their quality and steadiness do not follow. Elsewhere exposure starts mid-career at the data's first day, and only loan staff on leads and Moodle's testers quicken, in two of twenty-one steps; the permits' contractors no longer do once the kind of work is read.

**A contract's forecast holds for whoever takes the job.** (contracts.txt, -bounded) Each job's contract from everyone's records in the first half of the dates, against what its holder did in the second: calibrated for the machine shop and Moodle overall (0.19 over), near it for the mines (0.24) and the courts (0.26), the permits running long (0.52; 0.39 with the running steps counted). No source records who may take a job, and the holders were not chosen by contract, so this shows the forecast, not how self-selection under contracts would behave.

**A step with no history starts from a given forecast, and learns as records come.** (cold-start.txt) The houses' planned cost alone is closest (11%) but optimistic (0.57 over); mixed with the first few houses' records it keeps the error and nears calibration (0.27 over from 5). DSLIB IT's plan is not improved, its projects too unlike.

**During progress, telemetry within a step reads its progress from the work itself, where it counts toward a known end.** (telemetry.txt) The tablet press's count against the batch size: 3% against 5% at a quarter done, 5% against 14% at three quarters, calibrated. The hospital's infusions likewise against their ordered volume. The machine shop's reported parts, mostly entered at a step's end, do not help.

**Order is inherited from what one operation passes to another.** (claims.txt) Where steps overlap, the elapsed value along the derived process beats their plain sum: the houses 8% against 35%, DSLIB IT 31% against 36%. Elsewhere the steps rarely overlap and the two are the same.

**Recorded times keep the periods the rules set, where a master rests on rules.** (rule-periods.txt) The mines' contested penalties become final the day after the law's 40 in 98%; the courts' answers come by their due date in 65% where no more time is asked; the outbreaks end after the EU's least wait in Germany, the United Kingdom and France, not in Italy or Hungary, so the end those report is another event. Checking a master against its records found what the records mean.

**A context carries a risk of its own, not only a level.** (risk-context.txt) The spread within a value of a time context persists between halves for LaDe's hour (0.92), the mines' and the tablets' month (0.61 each) and the weekday in the tablets, the loans and the courts (0.37 to 0.49); not for the rest tried. The step's own risk is larger and taken out first.

**Context may include the records of earlier steps in the same project.** (own-record.txt, own-record-context.txt, unfolding with dependent) Time elapsed helps a little late in a loan application and nowhere else. The project's own record so far, carried into the steps still to do by a share fitted on projects finished before, against another project's record as placebo: a gain only for the permits after review, without a lower typical error; worse for Moodle after one step and the loans after two; level elsewhere. As a context it adds nothing beyond chance but at the machine shop's packing. A project's own record tells next to nothing about its next steps.

**Context: a batch's place in its campaign.** The opening batch of a campaign is where the tablets' forecasts miss most (6% against 4%), its start-up and waste the changeover's.

**Context includes who did earlier steps: what an earlier decision adds.** (added-downstream.txt) Where a decision adds work, agents differ widely and persistently: the mines' offices in violations cited (0.85 between halves, each about 5 days more downstream), plaintiffs' lawyers in motions and conferences drawn (0.27 to 0.42). Associations, but for the courts' judges, assigned at random.

**Context includes who did earlier steps, measured fairly.** (downstream.txt) With each downstream agent's own tendency taken out, the effect survives where the later work is on the earlier agent's output: Moodle's developer on the review (6.6%, persistent 0.39), HOT's mapper on the validator (17%). The loan completer's, the plaintiff's lawyer's and the machinist's shrink to little or chance.

**Context includes who did earlier steps, such as who designed what is being fabricated.** Such links are persistent but slight, and forecasts gain a point at most. When an earlier step happened barely carries on: context bears on the step where it applies.

**A job is offered and taken whole, by one agent: several agents on a step.** (teams.py) Where the team is planned (DSLIB IT), knowing it sharpens the steps that scale with people (technical design 98% to 58%) and worsens coordination (project management 39% to 57%), on few projects. Elsewhere several agents are handovers, which mark waiting more than they cause it. Crews working a step at once barely occur.

**A job is offered and taken whole, by one agent: continuing one's own work.** (handover.txt, handover-like.txt) A step after the agent's own is quicker than after another's in all five datasets that can show it: Moodle 0.41 times, the hospital 0.36, the machine shop 0.72, the courts 0.78, the loans 0.88; the same within like cases.

**Floors on performance improve allocation.** (floors.txt) A floor on the agent's forecast, set at the cut, admits agents with fewer overruns afterwards, beyond chance, in the mines, the loans, LaDe, the permits, the courts, Moodle and Taipei, on the median, r 0.8 or both. HOT and the hospital go the other way. Scored against a forecast that knows the agent, as SPD's does, the gain goes in all but LaDe (+0.11, 1 of 50 placebos) and Taipei (+0.21, 1 of 50). Counting the running steps changes none of this.

**Floors on experience improving allocation.** (floors.txt, floors-known.txt, floors-history.txt) Fewer overruns among the experienced, beyond the forecast that knows the agent, for the permits (+0.05, none of 50 placebos as high) and Moodle (+0.07, 1), nearly for Taipei (+0.05, 4); none elsewhere. A job's contract from the experienced agents' records alone is no better than from everyone's, but for the machine shop's at five records (37% against 40%), and worse in the courts. Where experience is known from the first task, HOT's mappers: a modest floor admits better work (10 tasks, less invalidated, 27% against 31%), a high one does not, the experienced taking larger work. The floors are ones we set. Experience counted in the descriptor's quantity separates agents no better than a plain count (exposure-quantity.txt).

**The likelihood of a further selection, given the current selection and its descriptors.** (next-nodes.txt) Brier skill against the base rate: Moodle 0.65, the mines 0.12, the loans 0.11, the courts 0.10, the permits 0.04, the machine shop and DSLIB none. A tally from the trace, not a forecast the model makes yet.

**A node the step does not serve, as context.** (node-presence.txt) Mostly within a point or two. Where it gains, it shows what the master leaves out: a node to hang beneath another or a descriptor to carry, rather than a context to add.

**Authoring: where a descriptor makes a step worse, its values show how.** (authoring.txt) DSLIB IT's technical design fails where no subsystem is named, the fit reading a count of 0 as no work where it means the design was not split. The loans' amount fails at the largest amounts, scaling work that does not follow it. So the check points to the form a descriptor should take, or that it should not scale the step.

**A metric of category, not amount.** (categorical.txt) With the step's base rate mixed in where few cases match, the courts' rulings are forecast level with the base rate (+0.03, +0.02) and HOT's invalidation a little better (+0.08, 4% invalidated). Unmixed, small groups give shares of 0 or 1 and do worse.

**Context: the time of day.** (tally.txt, within-agent.txt, mixed-contexts.txt) The hour, weekday or month is 2 points or more ahead of its own placebo at 54 of 131 steps in fifteen datasets, the placebo ahead at 28: the loans, the courts, the mines, HOT, the LLM runs and the permits' month; nothing in the tablets or the outbreaks, and no more than the placebos in ETP, Taipei and the machine shop. The strongest, clear of several placebos, are Moodle's weekday and the loans' hour at the leads (82% against 93-94%). It holds within each agent's own records and beyond like cases (the hour 28.6% of the loans' leads, the weekday 9.3% of Moodle's testing, shuffles 0.0-1.3%), so it is the time's, not who works then. Mixed in by its records rather than filtered, a strong context gains as much; a weak one still loses.

**The model's lead over the baseline lies in the unusual cases.** (slices.txt) Whole projects split by each descriptor's values, numerical ones at the median, and by the steps taken, in groups of 30 or more. On routine cases the model is level with the baseline; its lead is in the rarer, harder ones: the mines' contested citations (29% against 141%) and nonmetal mines (12% against 27%), the trees' risk mitigation (342% against 591%), Washington's large power subcontracts (44% against 109%) and jobs with carpentry (62% against 106%). It loses in no group in 14 of 16 sources: the courts' answered cases (71% against 63%) and one tree contract (BP-Q18, 233% against 229%, closer on 9 of 39) are the exceptions. Where the baseline leads overall (the loans; UGI's W/10 and NatInt, NatInt's foundation models 15.2 points against 9.2), it leads in most groups. On llm-training's IFEval and MMLU-PRO the model leads in every group but MMLU-PRO's 38 models without a base, where the two are level (4.57 against 4.28 points).

**A group the past has not seen.** (group-out.txt) Each project forecast with every project of its group (district, permit use, agency, department, kind of mine, case type, product, issue type, contract) taken out of the past. The model stays ahead of the baseline in Taipei (39% against 43%, closer on 195 of 283) and the permits (126% against 147%, 229 of 393). It leads without a clear margin for Washington, the mines and llm-training's architectures, and is level for the courts, the trees, the fleet and Moodle, the tablets' baseline a little ahead. LaDe, the outbreaks and UGI's owners have no forecast or no group large enough. In Taipei, the fleet and the courts both errors fall with the group unseen, and the model's in the permits and Washington, but the matching does not cut too narrowly there (points.txt, ratio): with the descriptor never matched on and the whole past kept, the model is lower in none of the five with its interval (Taipei −6%, −12% to +1%; the fleet −21%, −85% to +57%; the courts −3%; the permits unchanged, the use not read for days; Washington +6%), so the falls are the smaller past's.

## Not supported, and stated as such

**The model against a neural network on a single step.** The network forecasts a single step better in all three sources tried, by 4 to 11 points; whole projects only in the permits (neural.txt, neural-projects.txt; EVIDENCE-SNN.md, Conflicting evidence).

**A specification written beforehand.** For most sources the specification is the steps that ran, read back from the log. Only the machine shop, DSLIB, the tablets and the hospital carry one apart from the steps, and parts of those are read back too. So the tests do not test a specification written before the work, only what one read from the records gives.

**A product carries time of its own between steps (a lag).** (lags.txt) The houses alone record when each activity started, and their gaps repeat the contractor's schedule, most of them other trades' work. No source separates a product's own time from the plan or the queue. Untested as stated.

**A step's fit on the logarithms, so its spread scales with its size.** (log-fit-trial.txt) No gain anywhere, and worse for the machine shop's quantity-driven steps, whose work grows with the batch in a straight line. Kept as it is; a fitted step's samples can fall below zero.

**During progress, the outputs delivered show which inputs a step fed by several paths still waits on.** (delivered-inputs.txt) The gain over the start is the time elapsed's; knowing which inputs finished adds nothing. No source records a product passing between steps, so what a delivered output carries is untested.

**The trend in an agent's own records, as an agent tires.** The steps an agent had begun earlier that day sharpen LaDe's pickups (27% against 30-31%) and the loans (59% against 67%), but a busy day may as well be a round of easy work.

**Context: a domain's own cycles, and recency.** (moodle-month.txt) Moodle's release months are faster within each agent, 4-6% of the spread, less than it costs to split the past 12 or 53 ways: no gain in the forecast.

**The client as context.** (client-context.txt) A mine's inspections are almost all by one office, which carries what there is. The courts' repeat defendants add nothing.

**An agent's own spread, around the model's forecast, sharpens their forecast.** (risk-model.txt) With the size and kind of work taken out, an agent's spread persists a little in Moodle (0.36) and the loans (0.28) and hardly elsewhere, and forecasting from it does better for none and worse for some.

**Claims not yet tested.** Progress within a step read from inputs worked through, beyond the tablet press and the infusions; a tool's own risk (too few machines).

**Independence of forecasts understates the risk where steps share a source.** (claims.txt, correlated.txt, jobs-*.txt) Steps' errors within a project correlate a little (Taipei 0.17, the loans 0.15, the machine shop 0.13, the permits 0.11) or not at all. A shared factor fitted on the projects finished before each began is small (0.00 to 0.10) and changes nothing. Within a job, added as unrelated is too narrow for the houses' trades (0.28 over) and DSLIB IT (0.33), and as if running long together fits the houses (0.20). Shown only there.

**Co-selected nodes interact, and the additive forecast under-predicts them.** (claims.txt) The machine shop's orders with more distinct steps run over more (rank correlation 0.38). Flat elsewhere, the loans the reverse (-0.26). Shown in one dataset.

**Step forecasts beating the whole project's from the start.** (proper-scores.txt, window.txt, finished-only.txt, flat-baseline.txt, ladder.txt) Every project's selection as it ended, no contexts.

- Forward, on the pinball loss, the model is ahead beyond chance for the machine shop, HOT, the outbreaks, the mines, the courts, the permits, the blueprint proofs and, by a little, Moodle; level for LaDe, the tablets and the houses; behind for the loans. On the typical error the lead is clear for the machine shop, the outbreaks, HOT, the mines and the permits.
- With a long past the lead mostly goes: leave-one-out the two are within a few points everywhere, and the baseline ahead for the outbreaks (24% against 29%), Moodle and the loans.
- Where the forward lead comes from: the permits' and HOT's from the records of projects still running, which only steps can use; the outbreaks' from what the baseline has to match whole.
- Against a regression on the whole project's information, the model is ahead for the tablets, LaDe, the mines and HOT, and project by project for Moodle and the permits; level for the courts, the machine shop, the houses and the outbreaks; behind for the loans.
- The ladder of gains, leave-one-out: structure alone gains in the loans (98% to 59%), the permits (78% to 68%) and the mines (21% to 16%); the descriptors in LaDe and the permits; context in Moodle and the loans; the agent nowhere (Moodle's 5-point cost within chance).
- Some of the baseline's strength is hindsight: matching on nodes known only as the work unfolds (the courts 72% at filing, 53% with them; the permits 154% and 107%).

**Forecasting at the start, before the course of work is known.** (at-start.txt) Each project from its root's values alone, as a mix of the courses like projects took, against the baseline: ahead for the permits (127% against 139%) and the houses (14% against 20%, few); level for Moodle and the machine shop; behind for the courts (69% against 64%), Taipei (47% against 43%), the mines (90% against 76%) and far behind for the loans, fast and slow courses mixed. As the selection grows (at_filing washington days compare): Washington's public buildings, the same 335 at each day, 121% at award, 56% at the start of work, 49% after 30 days, 46% after 90, 42% as they ended; behind the baseline until the work starts, ahead from 90 days in (49% against 56%).

**Exposure predicting performance.** (exposure.txt) The time since an agent last did the step: flat in most datasets. Not shown beyond Moodle (0.96 times the same day, 1.19 after 90 days).

**Self-selection on real data.** (selection.txt, self-selection.txt, etp-selection.txt, etp-chosen.txt, etp-specialise.txt)

- Shown: agents choose by what the work is and return to kinds they have done. In the blueprint proofs the task's kind tells how soon it is claimed (42.8% of the wait, shuffles at most 16.7%), and 63% of a contributor's later tasks share a kind with an earlier one (43% shuffled).
- Not shown: that they pick what they are faster at (Moodle 51%).
- Outcome and bias, in Moodle, where the log records who made each assignment: self-assigned work runs over less (0.19 against 0.30, 11 points less within like issues), and its records alone forecast assigned work a little short (1.10 times, against 1.04).

**The trend in a tool's own records, as a tool wears.** A single tool's failure is too rare to forecast.

**Each finer context also holds fewer matching records.** A context that splits few projects, or does not bear on the work, makes the forecast worse: the machine shop's shift (36% to 69%).

**Context: load, recency and holidays.** Load helps in none of eight datasets and is far worse for the courts and the permits. A past of the last 30 to 180 days is worse for the outbreaks and the tablets, level for the courts, the mines and Moodle, and better for the loans and the permits, where it makes up in part for the steps still running. Holidays: nothing.

**Descriptors selected by hand as influencing the metric.** (new-descriptors.txt) The tablets' laboratory results overfit. Of the details the specifications had left out, most add nothing: Moodle's components and story points, the courts' parties and amount demanded, the mines' violations. The permits' kinds of work (64% to 57%) and use do, and the outbreaks nearby a little. Richer specifications sharpen the forecast only where the detail drives the work and the existing descriptors miss it.

**Forecasts specific to each agent and tool.** (levy-executors_.txt) In the machine shop everyone's records are level with or better than the worker's own almost everywhere, and machines level.

## Record quality and the mechanisms of trust

What the sources show of the mechanisms the model rests trust on (trust.py; each dataset's REPORT.md, Record quality). Incentive neutrality and visibility are properties of who holds and sees the data, not testable in it.

**What each step should receive is known before work starts (stage-gating).** (order-*.txt) Steps begun before one the derived process puts ahead of them, what a gate on products would stop or flag: none where systems time each step, 1.1% of the mines' inspections, 4 of 16 houses, 103 of 209 machine shop orders, 10 of 14 DSLIB IT projects, whose typed-in order is itself unreliable. Partly by construction, some processes being built from the order observed. Records typed in after the fact do not reorder the process; how the work depends does.

**Reconciliation needs records independent of the agent's own account (source integrity).** Values read by tools or systems are unbunched; typed or planned ones bunch (the houses 67% on multiples of 5, the mines' abatement deadlines 33%, against chance's 20%). DSLIB IT's actuals copy the plan in 19 of 113 steps.

**The readings must reconcile across the step's records.** The nearest to triangulation is an agent's own timeline: 49% of a machine shop worker's reports overlap another of theirs, and 13% of loan staff's sessions. Independent records of the same work are not in these sources.

**A reading is more reliable where the forecast is narrow, for an agent whose trace shows consistent work.** An agent's signal firms with deliveries, about ten to a reliable reading in most datasets (A sparse context, above).
