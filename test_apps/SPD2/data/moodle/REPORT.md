# Moodle (TAWOS): report

Source: TAWOS v1.1 (Tawosi et al., MSR 2022), the Moodle project's tracker (MDL): 66,741 issues, of which 16,400
created from 2011 pass through integration and testing, the workflow every change to Moodle's code follows.

## Record quality

From trust-*.txt in data/prospectingclaude/.

- Status changes timestamped by Jira, none typed in.
- Hours unbunched.
- No step begun before one feeding it, the process built from the order observed.

## Preparation

### The cut

Fixed before any forecast was run on the dataset:

- The steps are Moodle's own workflow, as its tracker records it in statuses: development, peer review, integration
  review and testing. Each has a "waiting for" status and an "in progress" status, so waiting and work are timed apart.
- The projects are the issues that reached both integration and testing, the workflow's required stages; the rest
  (closed without a code change, or before the workflow began in 2011) are left out.
- Moodle was chosen as the one TAWOS project whose statuses form a shared multi-role workflow; the others mostly go
  open, in progress, resolved. Not chosen by how well it forecasts.

### The transformation

The importer (importers/import_tawos.py) reads the source in data/moodle/source/ and writes:

1. master_specification.json: the change an issue asks for, with its type and priority as categorical descriptors
   and its story points, bound where it was estimated (901 issues) and unbound elsewhere, read at integration and
   testing; added 2026-12-15, its description's words and whether it quotes code, as first filed (numerical). The
   change brings integration review and testing, once each, acting on the whole change (2026-11-30;
   before, each component brought them). Beneath it:
   - the patch, every issue's, with two optional parts, its code (development) and its review (peer review), each
     where the tracker records it (a patch reached review without development logged in 6,867 issues; where
     development is not selected, the patch enters at peer review from outside the tracked work, as a patch);
   - a component node for each Moodle component the issue is filed against (every issue has one), named as a
     categorical descriptor, bringing no step.
2. master_process.json: four jobs, four steps, one shared process in the workflow's order.
   - Developer: development. Peer reviewer: peer review. Integrator: integration review. Tester: testing.
3. resources.json: 236 agents, those who moved an issue into each "in progress" status, by their anonymised TAWOS
   id: 192 developers, 162 peer reviewers, 16 integrators, 75 testers.
4. selections.json: one per issue, the parts it holds (development in the tracker 6,736, peer review 12,083, the
   code change, integration and testing 16,400); each selection derives exactly the steps its records reach.
5. trace.json: one record per stage and metric, dated by its first entry into the stage, naming the agent.
   - work: hours in the "in progress" status.
   - wait: hours in the "waiting for" status before it.
   - turnaround: wait plus work, accumulating along the process.
6. dataset.json: turnaround accumulates along paths; integration and testing are forecast in the context of the
   weekday they became ready, read from the record's time; no descriptor is used (the components, the story points,
   the description's words and whether it quotes code add nothing, RESULTS.md).

The rows read from the dump are cached in data/moodle/source/moodle-extract.json, and the components and story points
in data/moodle/moodle-parts.json, so a re-import takes seconds, not minutes.

Not done: the other TAWOS projects.

### Folds

Forward in time by six months of filing, 2011 to 2018, each block tested on the records dated before it; the first
block is history only.

## Limitations

1. Issues loop: back from peer review to development, or failing testing. The first pass of each stage is taken and
   later passes are left out, so rework is not a step. A stage first in progress only after a later stage began is
   rework, its first pass not logged: 4,578 developments (logged only after review) and 67 peer reviews are left out.
2. Time in a status is elapsed, nights and weekends included; "in progress" is closer to work than waiting, not hours worked.
3. An issue left "in progress" while its agent works on others counts the whole time.
4. Agents are anonymised per project, so experience is followed within Moodle only.
5. Who moved an issue into a status is taken as who did the stage; a lead may move it for someone else.
6. Of the developments with a recorded assignment to their developer, 5,188 are self-assigned and 382 assigned by
   another, the comparison self-selection's outcome and bias are read against (RESULTS, Self-assigned against
   assigned work); few assigned, so those figures rest on some 300 issues.
7. Integration is done by 16 people, so its experience varies little between agents.
8. No size descriptor for most issues: story points on 5% of them; otherwise type, priority and component only.
9. Only finished work is kept, stages still in progress dropped: the latest issues lean to the quick ones, most in
   the last forward fold, where calibration is then optimistic.
10. No tools or materials.

## Mapping assumptions

- Development: "Development in progress", from entering it to the next status.
- Peer review: "Waiting for peer review", then "Peer review in progress", to the next status.
- Integration review: "Waiting for integration review", then "Integration review in progress", to the next status.
- Testing: "Waiting for testing", then "Testing in progress", to "Tested" or "Problem during testing".
- Agent: the author of the change into the "in progress" status.

## Checklist

Status: ✓ shown, ✗ not shown, – not possible here (why), ☐ to do. Each note gives the headline figure; the
tables are in RESULTS.md.

### Mechanics

| Item | Status | Note |
|---|---|---|
| Specification to process mapping | ✓ | 4 distinct processes, each issue's recorded steps its derived steps. |
| Extension | ✓ | Every step and order kept in 16,400 of 16,400. |
| Contracts and self-selection | ✓ | A step after the same person's previous step in the issue takes 0.40 times as long, faster for 70%. Self-assigned development runs over 11 points less than assigned, within like issues (0.19 against 0.30 over at r 0.8); forecasts from the self-assigned alone run assigned work a little short (1.10 against 1.04). Choice by speed not shown (51%). |
| Eligibility, floors and experience | ✓ | A floor on performance with its risk admits steadier people (spread 30 against 125 times). |
| Accumulation along paths | ✓ | Turnaround, by the time operators; the steps run in turn. |
| Dependent metrics | – | Turnaround, work and wait measured apart; none set during the work. |
| Context in the trace | ✓ | The weekday: integration 66% to 54%, testing 79% to 55%, calibration held. |

### Empirical forecasting

| Item | Status | Note |
|---|---|---|
| Calibration | ✓ | Whole issue 0.24 over at r 0.8 (baseline 0.27), forward. |
| Steps against the whole project | ✓ | Level at the start (60% against 62%); during progress 62% against 79% after two steps. |
| More projects of one series | – | One tracker, forecast forward throughout. |
| Transfer to sparse project types | – | One project. |
| Executor-specific forecasts | ✓ | Testers 75% to 60% with a handful of past tests; integrators 78% to 72%; not development or review. |
| Context after binding | ✓ | The weekday, as above; a random weekday changes nothing. |
| Executor ranking stability | ✓ | Rank correlation between halves 0.20-0.61 by step. |
| Exposure predicting performance | ✓ | Testers quicker with experience (7% per doubling); not the others. |
