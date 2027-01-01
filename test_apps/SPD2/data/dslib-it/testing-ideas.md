# DSLIB IT: testing ideas

From the source's files, checked 2026-12-29 by script (the workbooks and ProTrack files of the sixteen projects and of DSLIB's other 15 IT projects). No SNN testing and no source/ARCHITECTURE.md; the source is DSLIB, as for dslib-construction (its ARCHITECTURE.md describes the files). The importer reads the sixteen IT projects of one client, 2015 (C2015-10 to C2015-26 without C2015-25), and their activities' plans and actuals.

## SPD

RESULTS.md tests the whole and the steps, the steps' inputs set by how the work depends, the master varied, actuals copied from the plan, the team as planned, planned work, project management as level of effort, the cold start from the plan, a job's steps added up, re-issue (none: the baseline holds every activity), the project's own record, earned value and earned schedule at the tracking periods, the left-out IT projects mapped onto the master, deviations, continuity and contracts over the eligible. Forward in time and executors are untestable (one project finished before the latest third began; employees lettered within each project).

### Transfer and control

- **Transfer between organisations.** DSLIB's 15 other IT projects (2011 to 2024, other organisations) are mapped onto the master but not forecast. Forecast from the client's sixteen, on the steps they share: the Evaluation's transfer, between firms rather than project types. Six have tracking periods (C2016-08 34, C2011-07 23, C2023-05 12, C2016-09 9, C2011-05 5, C2015-28 4), the rest none.
- **Control over many periods.** Those six against the sixteen's 2 to 6: earned value and the model period by period, where the client's projects give few points.

### Agents and qualifications

- **Employees lettered per project.** Every project names its employees (5 to 24, 189 in all), lettered within the project ("Employee A" in all sixteen, at rates of 69.82, 75 and 90), so no one carries across. Contracts over the eligible (tested) find the eligible are everyone.
- **Qualifications as grade and role.** 154 of the 189 at 75 an hour, 16 at 90, the rest 69.82 to 120.45. Of the 25 assignments at 90, 16 are project management, where the 75s spread over every phase: a grade as the qualification a job asks, on the steps both grades do; too thin, no step with 5 or more at each rate. The other organisations name roles instead (project leader, programmers, senior consultant, key user, developer): qualifications by role, readable across organisations.
- **The contract named in the plan.** The baseline names the employees on each activity before the work (on 554 activities, 23 with two or more): allocation by the plan, not self-selection. The team as planned is tested as a size. The named team against who recorded the hours cannot be read: the importer takes the planned employee as the recorder, and the source names no other.

### Methods compared

- **Schedule risk analysis.** Risk profiles on 654 activities, all symmetric (ProTrack's default). The Discussion's schedule risk analysis against the model's spread at r; weaker than at dslib-construction, with no skew set.
- **The network's topology** (unread), as at dslib-construction. The criticality and sensitivity indices are project-level averages, spreads and skews, never per activity, so they cannot rank steps.

### The records' behaviour

- **Actuals copied from the plan** (tested): every activity's actual equals its plan in 26 of 137 steps. A plan the records repeat, where SPD reads the plan as a rival; whether scoring the copied steps apart changes the methods' ranking.

### What it cannot test

Forward in time, executors across projects, self-selection, tools, materials, carbon, context; extension (the baseline holds every activity); due dates (2 activities), lags (2 of 673 links) and the calendar (no holidays) give nothing. Worth most to SPD for transfer to the other organisations and for the plan as rival, the team and earned value being tested.

### Order

1. Transfer to the other organisations' projects, with control over the six tracked ones.
2. Qualifications by role, with the other organisations' projects.
3. Actuals copied from the plan scored apart.
4. The schedule risk analysis.

Largest gain upstream: none outside DSLIB; within it, the 15 other IT projects on disk are the gain, already downloaded.
