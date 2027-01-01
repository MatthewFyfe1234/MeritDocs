# ETP: testing ideas

From the source's profile (source/ARCHITECTURE.md), 2026-12-29, counts checked by script. No SNN testing yet (SNN.md empty); RESULTS.md holds the SPD testing: the work is not forecastable from what is recorded, effort from commits is, contributors choose by kind and module. Three projects (ETP, FLT, PrimeNumberTheorem+): 935 issues, 3,631 pull requests, every issue's timeline. The importer reads the 449 delivered claimed tasks and their delivering pull requests.

## SNN

### Repetition and failures

- **The pull requests outside the claims.** 3,162 merged and 399 closed unmerged; the tasks use about 450. Each a project of draft, review and merge by repeat contributors, its details, reviews and checks on disk for every pull: many times the repetition, and failures kept (the unmerged). Commits and files only for the delivering pulls.
- **Hand-backs.** 110 disclaims (unassigned 109 times): a claim abandoned. The 29 withdrawals at ETP withdraw a proposed pull ("withdraw PR #118"), not the claim. Read as the importer reads holds (a claim until its disclaim): 54 released at ETP, 13 at FLT, 34 at PrimeNumberTheorem+; claimed again 45, 10 and 24 times, by someone else 6, 6 and 20, after a median of 0, 2.8 and 4.8 days; 63 issues released were later completed. Whether a handed-back task then waits or takes longer for the next claimant.
- **Issues closed without delivery.** Only 5 closed as not planned or duplicate; 81 open. Thin beside the 331 never claimed or not done (REPORT.md), which are the real failures to keep.

### Steps timed by a system

- **The build as a machine step.** 1,554 check runs (build, and lint at FLT), the build a median 28 minutes at PrimeNumberTheorem+ (937 runs), 13 at FLT (245), 39 at ETP (67 only); 54 runs failed. A step done by a machine agent, its failures a quality outcome of the draft. Readable at FLT and PrimeNumberTheorem+.
- **The board's moves** (project_v2_item_status_changed, 2,720). Timed, but the API names no column, so no finer steps without fetching the boards' history (upstream). Usable as dated activity on a task.
- **Labels over time.** FLT's awaiting-CI (127), awaiting-review (43) and awaiting-author (18) as dated waits: whose turn it is in review.

### Agents

- **The AI prover and assistants as agents.** PrimeNumberTheorem+ labels pulls aristotle 189, claude 75, cursor 61, gemini 35, gpt 28; Aristotle is named in 61 commit messages, and 112 of 180 Co-authored-by lines are Aristotle or Cursor. Tested so far as AI or not, as context (nothing); as agents beside the human claimants, by name, on the same kinds of task: comparability across agent types.
- **Teams.** About 68 human co-author lines (Kevin Buzzard 36, Pietro Monticone 20): pairs against the same claimant alone. Few.
- **Reviewers and mergers.** 2,606 reviews by about 100 reviewers, 590 with text; merges by two or three people a project (teorth 825 at ETP, kbuzzard 726 at FLT): the merger's load that day against the time to merge.
- **Secondary context on the agent.** author_association (owner, collaborator, contributor, none); the reviewer's own record. Where the work came from: another repository for 1,865 pulls (1,855 flagged as forks), a branch of the project for 1,573, a deleted repository for 193 (standing); 362 commits through the web editor (the tool used to write).

### Tools

- **Tactics as tools** (the delivering pulls' patches, 2,842 of 2,887 files with diff text). Files adding simp 345, linarith 194, norm_num 163, ring 162, positivity 113, field_simp 87, grind 86, gcongr 81, nlinarith 81, bound 72, omega 71, decide 66, aesop 44, native_decide 25. Generic tools of the draft: does a proof drawing on grind or aesop take less effort than one by hand, within the kind of task? grind's adoption across contributors over time as diffusion. The automated provers are nearly absent (vampire 2, duper 1, egg 1): not testable.
- **The AI tool's take-up.** The tool labels dated: each tool's share of pulls by month, against its record on the earlier ones.

### The product and its specification

- **Renames.** 151 issues renamed 202 times: the statement changed after posting, the need re-specified in execution (beside the 30 misformalisations, RESULTS.md).
- **Work handed on unfinished.** sorry in added lines of 44 files.
- **Difficulty labels.** FLT's straightforward (10) and Big Proof (4): the poster's estimate against the work. Few.
- **Who delivered the lemmas drawn on** (the blueprints' \uses, 110 tasks linked). Secondary context on the products drawn on: whether the lemma's author, or how recently it was proved, bears on the task (NOTES.md). Breakage downstream (later build failures touching it) as regression, readable only where checks run.

### Quality and harm

- **Misformalisation** labelled on 73 pulls and 11 issues (PrimeNumberTheorem+): a categorical outcome forecast at the claim, by kind, tool and claimant.
- **Build failures** (above) as an outcome; reopened (13) too few.

### Context

- **The board as a stigmergic medium.** Comments, mentions and references on an issue before its claim (comments 1,078, 440, 1,138): does activity on a posted task draw a claim sooner, beyond its kind and module (43% already explained)?
- **Control.** In a live task, the time since the claim and any build failed so far: whether the rest is forecast better from them.
- **Secondary.** The contributor's open claims at once (workload); a Lean or Mathlib update that day (the auto-update-lean labels date them).
- **The world outside.** Announcements (Tao's blog posts, Zulip threads, talks) dated and joined: bursts of claims after them. Needs fetching.

### Beyond forecast error

- **Choosing the claimant.** RESULTS.md found the trace's top pick never claimed: read again with failed attempts and hand-backs as outcomes.
- **Screening.** Flag tasks likely to be handed back or misformalised, at posting.

### Upstream (none fetched)

- The ETP repository's record of which method settled each of its 22 million implications (automated provers, search, humans; arXiv 2512.07087): the largest comparison of machine and human agents on like tasks. Not checked here.
- Mathlib: the same workflow at far larger scale, its review-queue labels timing each stage.
- The boards' history with column names (GraphQL); each pull's commits for all pulls; the projects' Zulip archives.

### Not testable here

- The Parkinson effect (no deadlines); payment and contracts as priced; time worked beyond commit sittings; the automated provers (4 files). Contributors mostly few tasks each (28 with one).

### Order

1. The pull requests outside the claims (repetition, failures kept). 2. The AI prover and assistants as agents, by name. 3. Tactics as tools. 4. Hand-backs and the merger's load. 5. The rest. The ETP implications and Mathlib the largest gains if fetched.

## SPD

RESULTS.md tests the task against the baseline, the steps, the modules as specification, effort against elapsed time, contexts on the wait, cold start, quality after delivery, misformalisations, self-selection (what is claimed sooner, the harder work passed over), contributors, dependencies, contracts over the eligible, deviations, forecasting during progress, allocation, floors and working time. Where an idea is above, only its SPD reading is given here.

### Contract

- **Contracts released and taken again** (above, Hand-backs). The claim is the contract taken; a disclaim releases it to the board, offered again to the eligible. Read apart from the re-claims by the same person (39 of 45 at ETP, at a median of 0 days, a reset more than a release): the 32 taken by someone else, whether the second holder's forecast should carry the first's held time (the importer's released metric), and whether released tasks run over. Handed back at least once: 28 of 449 delivered (RESULTS.md), too few alone; with the undelivered kept, more.
- **Delivery offered more than once.** Two or more pulls proposed in "propose #n" comments on 2 of 70 issues at ETP, 1 of 53 at FLT, 23 of 270 at PrimeNumberTheorem+ (the earlier 19 of 290, 3 of 244 and 29 of 401 not reproduced by that measure); 29 proposals withdrawn at ETP; 399 pulls closed unmerged. The contract's output rejected and re-delivered: rework under one contract, timed by the proposals.

### Eligibility and agents

- **Qualifications as write access.** Merges by four people in each project (teorth 825 and pitmonticone 256 of 1,150 at ETP; kbuzzard 726 of 817 at FLT; teorth 683 and AlexKontorovich 468 of 1,195 at PrimeNumberTheorem+), where the authors are mostly contributors (687, 499 and 669). The merger's job open only to holders of write access: eligibility by qualification read from the records, where the claimant's job is open to all (RESULTS.md: nearly every contributor eligible).
- **Agents of two types** (above, The AI prover and assistants). Aristotle on 75 PrimeNumberTheorem+ tasks, tested only as context: as an agent beside the human claimants, the Discussion's artificial agents against humans on like tasks.
- **A machine step** (above, The build). Checks as a step with a machine agent, its failure a quality outcome of the draft.

### Tools

- **Tactics as tools** (above). Generic tools providing a function, as SPD defines them; whether a proof drawing on automation takes less effort within its kind.

### Specification and extension

- **The specification re-stated** (above, Renames: 52, 27 and 72 issues). The need re-specified during execution, beside the misformalisations tested.
- **Who delivered the lemmas drawn on** (above). Products on the arcs with their deliverer, from the blueprints' \uses: 110 tasks linked.

### What it cannot test

Contracts against forecasts (none shown), deadlines and terms, pay, materials, carbon. Work is recorded at the draft alone, so contracts by job read the draft only. Worth most to SPD for self-selection (tested) and for contracts released and re-delivered.

### Order

1. Contracts released and taken again, the undelivered kept.
2. Delivery offered more than once, with the unmerged pulls.
3. The AI prover as an agent.
4. The merger's qualification.
5. Tactics as tools.

Largest gain upstream: as for SNN, Mathlib, the same claim-and-review workflow at far larger scale, with review-queue labels timing each stage and many more handed-back claims.

### From EVIDENCE.md, claim by claim (2026-12-30)

Only what the sections above do not hold, in the order to test.

- **Continuing one's own work.** A contributor revising their own pull request after review, against another revising it.
- **The record guiding others.** After a contributor's quick delivery on a module, do others claim that module's tasks sooner? Uptake following a published result, from the claim times.
- **Names and text as context.** Title words (fix, refactor, WIP, v2) and the issue's length, on the step each describes.
- **Signals before the work.** Reactions and comments before the claim, as context on the wait (count first).
