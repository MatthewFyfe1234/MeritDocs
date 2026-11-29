# Humanitarian mapping (HOT): report

Source: HOT Tasking Manager, the Humanitarian OpenStreetMap Team's public API: six archived projects, one a year
2018 to 2023, 2,486 tasks, all kept (Laos dam collapse 208, Goma 233, Typhoon Ulysses 1,547, Mogadishu 246, Uganda
Ebola 197, Hurricane Otis 55).

## Record quality

From trust-*.txt in data/prospectingclaude/.

- Locks logged by the Tasking Manager, none typed in.
- No step begun before one feeding it.
- Work exceeds the time elapsed in 5 of 4,972 steps.

## Preparation

### The cut

Fixed before any forecast was run on the dataset:

- The steps are the Tasking Manager's own: a task is mapped, then validated, each by a volunteer who locks it while
  working, so the time worked is recorded apart from the time the task waits.
- The projects (here, tasks) are those of six HOT projects chosen by a rule: for each year 2018 to 2023, the first in
  the API's listing of archived projects created that year that is wholly mapped and validated, has at least 50
  contributors, and has no one who mapped more than a quarter of its tasks.
- A first rule (the five latest archived projects) picked one urgent 2026 campaign worked mostly by one account in a
  bulk import, its mapping locks near zero minutes; it was replaced by the rule above before any forecast.
- Chosen as the one candidate found where workers choose their tasks themselves, random task selection being off in
  every project. Not chosen by how well it forecasts.

### The transformation

The importer (importers/import_hot.py) fetches the projects into data/hot/source/ and writes:

1. master_specification.json: the mapped area a task delivers, with its HOT project (categorical) and area in
   square kilometres, computed from its outline (numerical); one node, as the source records no parts.
2. master_process.json: two jobs, two steps, map then validate.
3. resources.json: 1,063 agents, the volunteers who locked a task in its first pass, numbered; their names are not
   kept.
4. selections.json: one per task.
5. trace.json: per step, dated by when it became ready (the first lock for mapping, the mapping's end for validation).
   - work: hours locked, one record per volunteer who locked it.
   - turnaround: hours from ready to the step's outcome.
   - wait: hours from ready to the first lock.
6. dataset.json: turnaround accumulates along paths.

Not done: the volunteers' mapping level (beginner to advanced) from the API, for eligibility; what each project maps
(buildings, roads, land use) as a descriptor; a self-selection test.

### Folds

Forward in time by seven days of the task's first lock, each week tested on the records dated before it, so a project
is forecast from its own earlier weeks as well as the projects before it.

## Limitations

1. The first pass is taken: a task invalidated and mapped again has its later passes left out (8,611 locks).
2. A lock is the time held, not the time worked: a volunteer may hold a task while away.
3. Each project maps different features, so projects do not share a typical task.
4. Most volunteers map a handful of tasks: few have enough past to forecast from their own records.
5. Validators are few per project (6 to 55), one doing a third or more of the validation in most.
6. Projects run in bursts of a day to four months, so most of a project's past is its own first days.
7. Usernames are public OpenStreetMap names; the source is kept out of the model and out of git.
8. Only finished work is kept, archived projects wholly mapped and validated: within a project's weeks, the latest
   tasks lean to the quick ones.
9. Mapping's wait is 0 by construction, mapping being ready at its first lock: it adds nothing to the step.
10. No tools or materials.

## Mapping assumptions

- Map: the LOCKED_FOR_MAPPING actions until the task is first MAPPED (or marked bad imagery).
- Validate: the LOCKED_FOR_VALIDATION actions after it is mapped, until first VALIDATED or INVALIDATED.
- Lock duration: the action's text, "H:MM:SS"; the action's date is when the lock began.
- Agent: the action's user.

## Checklist

Status: ✓ shown, ✗ not shown, – not possible here (why), ☐ to do. Each note gives the headline figure; the
tables are in RESULTS.md.

### Mechanics

| Item | Status | Note |
|---|---|---|
| Specification to process mapping | ✓ | Every task derives map then validate. |
| Extension | – | Every task has both steps from the start. |
| Contracts and self-selection | ✓ | The validator who chose a task was faster than the others active that day in 67% of validations (hours 0.31 of theirs); who looked at a task is not recorded. |
| Eligibility, floors and experience | ☐ | Validation needs a mapping level the API gives. |
| Accumulation along paths | ✓ | Turnaround, by the time operators. |
| Dependent metrics | – | No metric depends on another. |
| Context in the trace | ☐ | |

### Empirical forecasting

| Item | Status | Note |
|---|---|---|
| Calibration | ✗ | Forward, each week learning only from steps already ended, 0.58 over at r 0.8 on the 50 of 500 tasks the model forecasts (the baseline 0.78): a project's first week has no past of its own. Leave-one-out 0.19. Before the folds' leak was fixed, 0.20. |
| Steps against the whole project | ✗ | Forward both fail (147% against 1,034%, on 50 tasks); leave-one-out level (68% against 67%). |
| Transfer to sparse project types | ✗ | Projects map different things: a project's own tasks forecast it better (44-71% against 68-91%). |
| Executor-specific forecasts | ☐ | Too few validations come before each week to say; before the leak was fixed, validators 71% pooled, 57% own (20-100 past records). |
| Context after binding | ☐ | |
| Executor ranking stability | – | Projects too short and volunteers too transient. |
| Exposure predicting performance | ☐ | |
