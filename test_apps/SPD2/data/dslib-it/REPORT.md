# DSLIB IT: report

Source: DSLIB v3.4, the OR&S project database (Batselier and Vanhoucke, 2015), 231 real projects: sixteen IT projects of one client, 2015 (C2015-10 to 24 and C2015-26), each a workbook of activities with planned and actual durations and costs.

## Record quality

From trust-*.txt in data/prospectingclaude/ and dslib-plan.txt.

- Actuals typed into the tracking by the project's staff.
- In 26 of 137 steps every activity's actual equals its plan, and many actuals equal the plan exactly (26 of 60 in the first five), so are partly the plan, not measured.
- Two activities with no actuals (C2015-19) have no record, rather than zero.
- Hours bunch on whole days (multiples of 8 at 18%, against 12% by chance) and tens (16% against 10%).
- A step began before one the derived process puts ahead of it in 31 pairs (dslib-gates.txt, on the master of 2026-11-30; 34 before): 19 against the order the importer reasoned, 5 bridged over a skipped step, 7 against links the schedules themselves record, mostly test and fix cycles overlapping and analysis running into design. Of the reasoned, test preparation begun before test coordination and bug fixing before test execution. Only 2 are within one subsystem. Starts are compared with starts (no product's delivery is recorded), at the tracking's weekly grain (gaps of 7, 14, 49 days).
- The worst now, projects in order against out of order (order-dslib-it.txt): test execution to bug fixing 3 against 3, the records split either way, test preparation to test execution 4 against 2, test coordination to test preparation 3 against 2, technical design to test preparation 3 against 2 (a week apart).
- The actuals being typed in after the fact, their order is kept as a finding, not used to reorder the steps.

## Preparation

### The cut

Fixed before any forecast was run, then recut once on review of the activities, not of any forecast:

- The client's sixteen IT projects of 2015 (C2015-10 to C2015-26, C2015-25 being another client's event) are the one series in DSLIB whose steps repeat across projects, the database being otherwise one project per organisation.
- DSLIB grades all sixteen green for the authenticity of their project and tracking data (Batselier and Vanhoucke, 2015; the release's DSLIB_Analysis_Sheet.xlsx).
- The projects are the sixteen, activities named by phase (analysis, design, development, test), with or without the subsystem worked on.
- C2015-17 and C2015-26 were first left out, C2015-17's design and build named by system ("BPA", "CDM", "classic - auto"), C2015-26 a build on SAP. On review (the left-out mapping, 2 December 2026) their phases place their activities: C2015-17's systems are its subsystems; C2015-26 builds each file or function as a subsystem (technical design, ABAP or Java, unit tests), its governance validations with project management, its service handover (service manual, service level, CMDB, the as-built documents) with the deployment, where the handover lands. The master is unchanged by them. Added then; C2015-26, 214 activities against the others' 11 to 42, is also tested without. The results before are in before-recut/.
- The first five taken (C2015-11, 15, 20, 21, 22) are those whose activities all fall on the steps the series shares; the other eight were added once the subsystems were mapped. Not chosen by how well they forecast.
- C2015-12 was first left out as broken down by function in Dutch; on review it is on the template, in English, only the functions named in Dutch, which are its subsystems as the others' are. Added as the fourteenth on 21 November 2026, before any forecast was compared; the thirteen others' records and the master are unchanged by it.

### The transformation

The importer (importers/import_dslib.py) fetches DSLIB's release, its IT projects into data/dslib-it/source/, and writes:

1. Synonyms: activity names that differ across projects for one kind of work taken as one step (below).
2. Subsystems: an activity done for one subsystem ("design - dwh", "build hp", "test tgl") taken at its phase's step, technical design, coding or test execution, the subsystem an instance of the component node, its design, code and tests beneath it where its own activities are recorded.
3. master_process.json (2026-11-30; recut 2026-12-02): 19 steps in 6 jobs, 64 arcs (60 before the recut, the added projects' schedules linking technical design to test execution, bug fixing to UAT support, and the kick-off to coding and test execution), metrics duration and cost. Each arc has a `basis`: "data" where a schedule links the steps, "reasoned" where the importer adds it: 47 of 60 are reasoned. Project management hands the work the agreed scope and plan at kick-off, then runs alongside it to the handover. The schedules record it as one level-of-effort activity over the whole project (7% to 26% of each project's hours), so an arc from it would put its whole span ahead of the work. What it hands over is taken apart as a kick-off step, which no schedule records: dated at the project's first recorded work, with no duration or cost. The request comes in to the kick-off, which passes the scope and plan to project management's ongoing work, to requirements and business analysis, and, taking over the schedules' links from project management, to conceptual and technical design. Validation and support is the same kind of work: in the schedules' "supporting tasks" phase beside project management, linked from it and recurring through the project (up to seven times in C2015-12, beginning before design there and in C2015-19), not the business's validation of the delivered solution; it too is fed by the kick-off. The products of both leave at closure, ahead of no step. Within a job, each step passes its product to the next in the job's order, a project's skipped step passing it on down the line (one agent works a job's steps in turn), bar the design job, whose documents are each worked from the analysis, the records' order among them varying. Between jobs, set by how the work depends where the schedules leave it open: the test plan, then the cases written to it, from the design; test execution running the cases on the build (fed by coding and the assembly test); the defects test execution and the assembly test find passed to bug fixing, its fixes to the regression tests, the retest. The release leaves the process, and the product of a step that ends some project's work (11 of the 14 run no release, and a product passes only through skipped steps of its receiving step's job): bug fixing, coding, test execution, test preparation and UAT support. Left out as passing no product: C2015-13's link scheduling bug fixing after test preparation.
4. resources.json: 126 agents, one per employee per project, qualified for the jobs each did.
5. master_specification.json: the delivered solution and its parts (the validated solution and the production release named for what they provide, 2026-11-28), each node's steps ones every project selecting it ran; as the projects take or leave nearly every step on its own, each step's product a node of its own beneath what it belongs to (2026-11-28): the component, instanced once per subsystem and once for the work done for none, with its design, code and tests beneath it; the documents; the information system as a whole, with its assembled build, fixes, regression and acceptance tests; and the test documentation beside it, the test plan and test cases (2026-11-30). The arcs carry each step's product where no milestone names it. What is known before the work starts, from each workbook's baseline schedule (its Duration and Total Cost): on the node that brings each step, the planned cost and planned duration of its activities, summed, a subsystem's node its subsystem's; the project's totals on the root, which brings the kick-off, where the costing sits, and project management (added 2026-11-25; on the node bringing the step 2026-11-27, in place of a "… work" node per step, and the second nodes for coding, technical design and test execution dropped).
6. selections.json and trace.json: one selection per project, one record per activity and metric, the kick-off's included (504).
7. dataset.json: duration accumulates along paths.

Two schedule links running backwards across jobs, against the order the reasoned arcs give, are left out, as they would make the process cyclic: analysis to project management (C2015-16), and bug fixing to test execution. Validation's link to design (C2015-19), a supporting step's, is taken as the kick-off's, as project management's are.

Not done: a world.json to Play new projects. The baseline durations stay descriptors, the fit scaling them by past projects: a given forecast is taken only where a step has no records.

### Folds

Leave-one-out: each project tested on the other fifteen's records, as sixteen projects are too few to split in time; the standard tests also run without C2015-26 (prospectingclaude/without-sap/).

## Limitations

1. Employees are lettered per project, so experience cannot build up across projects: no eligibility or floors.
2. The only size descriptors are the plan's (planned cost and duration) and the count of subsystems: nothing
   independent of the planner's estimate scales the work.
3. Sixteen projects; 2 steps occur in only one (ISP design, regression testing). C2015-26, a build on SAP of 214 activities, is unlike the others and forecast badly (149% on duration), though its records bring the others closer.
4. Who could have taken a job, and why one did, is not recorded: self-selection only from the outcome.
5. Jobs are inferred from activity names, and employees span several in one project.
6. An activity named more than once is several employees on it, one row each, not recurring work.
7. The schedules link activities only in part, timing the rest by fixed dates.
8. Products are milestones merging several steps' outputs, some with no producing step.
9. Cost is hours times rate, so adds nothing to duration.
10. Risk profiles are all ProTrack's default, so no expert spread.
11. No tools or materials.
12. One client is inferred from the series' codes, year and kinds of system; DSLIB does not name it.
13. No hidden rule, so new projects can only be simulated from a rule fitted to these sixteen.

## Mapping assumptions

Judged from the names and phases alone (importer, SYNONYMS). Projects in brackets.

- analysis - solution concept → Conceptual design [13, 16, 24]
- analysis - business analysis, analysis - functioneel, analysis - support by code & test, analyse, analyse aia → Business analysis [11, 14, 16, 18, 20, 21, 23]
- C2015-12's analysis function by function (analysis - boeking teruggave, - lay-out brief and five more) → Business
  analysis, several records at the one step, the others having no subsystems at analysis [12]
- design - technical design, design - cdm/process design → Technical design [15, 16, 20]
- design - user interface design, design - sad/interface design, design front → User interface design [16, 21, 23]
- design mapping → Integration mapping [23]
- development - coding, development - build ISP → Coding [11, 15, 20, 21, 22]
- development - technical assembly (test), development - tat testing, build - technical assembly test → Technical assembly test [13, 21, 22, 24]
- development - bugfixing (and support), build - bugfixing, test ICT - build bugfixing, ipad: fixing blocking issues → Bug fixing [11, 13, 14, 16, 19, 22, 23, 24]
- test ICT - test preparation, test ICT - distributiekanaal - prep, test ICT - preparation → Test preparation [12, 13, 15, 21, 22, 23, 24]
- test ICT - test coordination, test ICT - test support → Test coordination [13, 15, 16, 21, 22, 23]
- test ICT - test execution, test ICT - test uitvoering, ICT test → Test execution [13, 15, 16, 21, 22, 23]
- uat - test support, uat - test execution support → UAT support [15, 22, 24]
- implementation - put in production, implementation - preparation, execution → Deploy to production [10, 13, 15]
- Milestones: the siblings' "development … completed", "test … completed", "design completed", "full handover ict > uat" and "go live mf" taken as the shared milestones they stand for.

Subsystems, as the client names them, "corp/aia" as AIA: AIA [10, 14, 18], data [13, 24], DMS [16], DWH [10, 19], ESB [16], extra fields [23], HP [10, 18], iPad [23], ISP [23], MF [18, 19], OMS [16, 23], personal page [23], progress [14, 23], distribution channel [24], stored procedures [24], TGL [10]; C2015-12's thirteen functions, in Dutch (refund booking, letter layout, instalment plan and the like) [12].

## Checklist

Status: ✓ shown, ✗ not shown, – not possible here (why), ☐ to do. Each note gives the headline figure; the tables are in RESULTS.md.

### Mechanics

| Item | Status | Note |
|---|---|---|
| Specification to process mapping | ✓ | Each project derives its steps from its nodes, a subsystem bringing its phase's step. |
| Extension | – | Schedules are fixed at the baseline. |
| Contracts and self-selection | – | Not recorded. |
| Eligibility, floors and experience | – | Employees are lettered per project. |
| Accumulation along paths | ✓ | Duration, by the time operators. |
| Dependent metrics | – | Cost is hours times rate. |
| Context in the trace | – | No context recorded. |

### Empirical forecasting

| Item | Status | Note |
|---|---|---|
| Calibration | ✓ | Whole project 0.13 over at r 0.8, 2 of the 15 forecast against 3 expected, a little wide; without C2015-26 0.21. |
| Steps against the whole project | – | No two projects select the same nodes, so no whole-project baseline; against the plan scaled by past overruns, the model with the planned cost 27% and the plan 31% on the same 13 projects. |
| More projects of one series | ✓ | The first five forecast from the other four: 1 forecast, every actual over; from the other twelve: 4 forecast, calibrated. |
| Transfer to sparse project types | – | One kind of project. |
| Executor-specific forecasts | – | Employees are lettered per project. |
| Context after binding | – | No context recorded. |
| Executor ranking stability | – | As above. |
| Exposure predicting performance | – | As above. |
