# Compatibility report: sketch

Whether SPD can stand in for the methods practitioners already use, across domains. Each method's artefact is a
translation of the one model, so each needs showing once, not per source. Some entries are shown on a source; the
rest are argued from the model.

Reader: practitioners and planners deciding whether SPD fits their work.

## Methods and their translations

### Scheduling and planning

- Gantt, CPM, PERT: the derived process with durations at a chosen risk; its critical path. Show on DSLIB against
  the baseline schedule, or with the platform's 3D Gantt.
- Monte Carlo schedule risk: native, as every step carries a distribution.
- Line of balance (repetitive construction, housing): repeated steps across units.
- Critical chain: buffers as the gap between the centre and the tolerated risk.
- Last Planner: weekly commitments as work taken up; constraints as inputs not yet present.

### Control

- Earned value, earned schedule: progress against contracts. Already compared in DSLIB construction.
- S-curves: cost or effort accumulated over time.

### Agile and IT

- Kanban: steps as columns, work items moving between products. Possibly show on Moodle.
- Scrum burndown and velocity: remaining work accumulated; team throughput from the trace.
- Story-point estimation: replaced by forecasts from records; points kept as a descriptor if wanted.

### Manufacturing

- BOM and MRP: the master specification as the bill of materials; materials per step as requirements.
- Routings and standard times: the master process and step forecasts.

### Healthcare

- Clinical pathways: derived processes per presentation, as in the patient worked example.

### Cross-cutting views

- RACI: skillsets and eligible agents per step.
- Risk register: the steps driving the forecast spread.

## Out of scope

- Procurement: materials and tools per step, dated by the schedule.
- Compensation: effort and outcomes attributed to named agents, against each contract's terms.

## Open questions

- Which entries to show on a source, and which to argue from the model.
- What each translation needs that the model does not hold (calendars, real dates, resource limits for Gantt).
- Further domains and methods to cover.
