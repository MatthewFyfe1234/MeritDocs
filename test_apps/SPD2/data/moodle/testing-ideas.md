# Moodle: testing ideas

From the source's profile (source/ARCHITECTURE.md, its figures checked 2026-12-29 by script). No SNN testing yet (SNN.md empty). RESULTS.md holds the SPD testing: four steps, the weekday as context, testers and integrators ranked, self-assignment read, waits as most of the time. The importer reads Moodle's statuses from 2011, one of the 39 projects in the TAWOS dump, and of its other tables only components.

## SNN

### Outcomes traced back

- **Regressions.** 2,094 links of "is a regression caused by". The cause is one of the 16,400 cut issues in 1,816 of them, and both sides are in the cut in 1,443. A late, rare bad outcome dated after delivery: credit backwards to the developer, peer reviewer, integrator and tester who passed the cause. Tests whether quick reviews and tests carry more regressions (speed against quality). The label "regression" was added to 496 MDL issues (label changes holding the word, distinct issues; the 2,530 in the earlier draft not reproduced by that measure).
- **Discovered while testing.** 2,563 links of a new issue found by testing another, 1,196 with both in the cut: the tester's catch, an outcome of testing beside its hours. Bonfire testing sessions (2,545 links) the exploratory kind, filing new issues from old.
- **Security issues.** 194 changes flagging an issue minor to serious (on 1,553 issues the field changed): rare harm.
- **Resolutions.** Fixed 32,919, Won't Fix 5,838, Duplicate 5,436, Not a bug 4,317, Cannot Reproduce 3,543, Inactive 1,894: what a step's work ends in, not only when. The cut keeps the fixed; development before the rest is a failed project, where Change_Log records it.

### Rework and failures kept

- **The loops.** Back from peer review to development and "Problem during testing": now dropped after the first pass (REPORT.md limitation 1); 509 issues reopened now. As a step with its own records, a failure kept, and its likelihood as a metric depending on who reviewed or tested.

### The contract

- **The weekly integration cycle.** Currently in integration on 17,188 issues (41,159 changes), Integration date on 16,717, set by 13 people. Changes batched into a weekly window: a deadline each week, Parkinson at the cut-off, and control context for the integration step (the weekday already gains, RESULTS.md).
- **Releases.** 353 versions with a release date; Fix Version on 33,266 issues, moved 95,712 times. A fix version moved later is a contract re-issued; work bunched before a release date is Parkinson, and the time left to it context on each step.
- **Priority set ahead.** Sprint candidate (Now 424, Soon 4,304, Later 1,228, on 5,766 issues) and Integration priority (3,028). Sprints themselves: 151, on 3% of issues, enough for sprint end as a deadline on a subset.
- Not usable: Planned End (a Gantt plugin's rescheduling), time estimates (0 on almost all; 42 issues with an estimate and time spent).

### Specification and its drift

- **Changed after estimation.** Title changed after estimation on 9,222 issues, story points on 309: a specification moved during the work, against the steps' hours.
- **Testing Instructions.** On 19,177 issues, by 693 authors (42,362 changes): the tester's spec, written by the developer. Its length and edits as descriptors on testing.
- **Difficulty.** Easy 1,254, Moderate 310, Difficult 109 (on 1,719): a descriptor set by people, against the forecast.

### Agents and context

- **Agents named before the work.** Peer reviewer on 15,632 issues, Integrator 17,176, Tester 16,685, QA Assignee 10,281. Allocation as recorded, against who then did the step; but the values are anonymised to "<USER>" on 92% (Integrator 19,108 of 20,870 changes), so checkable only where named.
- **Partner organisations.** Labels partner, CatalystIT, moodlerooms, and patch for outside contributions: who a developer works for, comparability across organisations within one project. By label changes holding the word: partner on 2,818 issues, patch 3,329, moodlerooms 983, CatalystIT 657 (the earlier draft's 14,626 and 16,936 not reproduced by that measure).
- **Discussion.** 481,606 comments on 63,023 issues: comments before development begins as a signal before the work, and the number of distinct commenters as the network an issue draws.
- **Components across agents.** Each issue's components (366,922 links over all projects): whether an agent's strength holds across components.

### Stigmergy

- **Links between issues.** Relates 8,475, Duplicate 4,856, Dependency 4,124, Blockers 3,124 (1,702 "blocks" with both issues in the cut). Work found and taken up from the tracker's traces; waiting on a blocker as a cause of the wait metric. Duplicates (2,019 an issue outside the cut duplicating one in it) as two agents on one need, and a screening question.

### The cut

- **The other 38 projects.** 391,491 issues (MongoDB, Atlassian, Apache, Hyperledger, Spring and others; story points on 20,664 of LSST's DM). The commons and transfer between organisations, which one project cannot show; none has Moodle's multi-role workflow, so transfer is of the simpler status flows.

### Beyond forecast error

- **Screening.** Flag issues forecast to regress, to fail testing, or to be duplicates, and count the catch.
- **Choosing a tester.** Among testers active that week, whether the forecast picks the quicker without more regressions.

### What it cannot test

- Hours worked: statuses give elapsed time (limitation 2), time spent on 5% of issues, with an estimate on 42. No size of change in the dump (Pull_Request_URL empty on every Moodle issue). Integrators and testers by name in the named fields (anonymised); the change authors are ids. No tools or materials.

### Order

1. Regressions traced back to each step's agent.
2. The weekly integration cut-off and release dates as deadlines (Parkinson).
3. The loops as steps (rework kept).
4. Testing Instructions, Difficulty and discussion as descriptors.
5. The other 38 projects.
6. The rest.

Largest gain upstream (not downloaded): Moodle's git history (public; Pull Master Branch on 19,372 issues), whose commits name the MDL key. It gives the change's size (lines and files), the size descriptor the master lacks (limitation 8), the CI runs as a machine step, and the commit's author beside the Jira status mover. Then the live tracker (TAWOS stops in 2020).

## SPD

RESULTS.md tests the issue against the baseline, the steps, the weekday, month and other contexts, executors, forecasting during progress, the issue's own record, effects across the network, self-assigned against assigned work, the time of day, the queue a step joins, floors, allocation, contention under self-selection, attribution, deviations, contracts over the eligible and working time. Where an idea is above, only its SPD reading is given here.

### Contract

- **Contracts re-issued with a new date** (above, Releases). Fix Version moved 95,712 times on 33,266 issues, against 353 release dates: the contract's term re-set during execution, dated by the change log. Whether a moved version marks an issue running over its forecast, and the forecast re-issued at each move.
- **The weekly cut-off as a term** (above, The weekly integration cycle). The integration step's work offered against a weekly window; the weekday's gain (tested) is this cycle, read as the contract's term, delivery against it.
- **Agents named before the work** (above). Peer reviewer, integrator and tester set ahead: the contract named before execution against who then did the step. Not readable: the named fields hold usernames, the trace's agents are numeric author ids, and the dump's User table holds no names to join them.

### Eligibility and agents

- **Qualifications as roles.** 13 people set the Integration date: the integrator's job open only to a few, eligibility by role read from who acts, against the developer's and tester's jobs open to many.

### Repeated work

- **Rework** (above, The loops). The loops back after a failed review or test, left out by the first-pass rule; 509 reopened. The master section's rework as a metric of its own: review and testing rounds forecast, their likelihood by who reviewed or tested.

### Products and descriptors

- **A product handed on with its description** (above, Testing Instructions). Written by the developer for the tester on 19,177 issues: the product on the arc with a metric (its length, its edits) the tester's step draws on.
- **Descriptors set by people** (above, Difficulty), and story points (2% of MDL issues). The specifier's own estimate as a descriptor, where type and priority add little (RESULTS.md).
- **The specification re-stated** (above, Changed after estimation): the need re-specified during the work.

### Transfer

- **The other 38 projects** (above, The cut): transfer between organisations, untested on one project, each project's own workflow as its master.

### What it cannot test

Effort (time spent on 5% of issues, with an estimate on 42), allocation named before the work against who did it (names not joinable to the trace's ids), materials, tools, carbon. Worth much to SPD for contracts re-issued, self-selection (tested) and roles.

### Order

1. Contracts re-issued with a new date.
2. The other 38 projects, for transfer.
3. Rework as a metric of its own.
4. Testing Instructions as a product's metric.

Largest gain upstream: as for SNN, Moodle's git history, giving each change's size as the descriptor the master lacks.

### From EVIDENCE.md, claim by claim (2026-12-30)

Only what the sections above do not hold, in the order to test.

- **The agent's own wait.** From assignment (the change log's assignee changes) to the start: the wait that is the agent's, not the queue's (count first).
- **Extensions recorded.** Fix Version moves: how often, and the step forecast again from the move's own date.
- **Names as context.** Title words (fix, refactor, WIP, v2) on the step.
- **Signals before the work.** Watchers and votes as context on the wait (count first).
