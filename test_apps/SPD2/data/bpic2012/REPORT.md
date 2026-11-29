# Loan applications (BPIC 2012): report

Source: BPI Challenge 2012 (van Dongen, 4TU.ResearchData, 2012, doi 10.4121/uuid:3926db30-f712-4394-aebc-75976070e91f),
the event log of a Dutch financial institute's personal loan applications, October 2011 to March 2012: 13,087
applications, of which 9,606 kept.

## Record quality

From trust-*.txt in data/prospectingclaude/.

- Events timestamped by the workflow system, none typed in.
- No step begun before one feeding it.
- Work never exceeds the time elapsed.
- 13% of a member of staff's sessions overlap another of their own, as if at two items at once (or a session left
  open).

## Preparation

### The cut

Fixed before the model was run on the dataset:

- The steps are the log's work items (W_), the work staff do on an application, each started and completed by a named
  resource. The application (A_) and offer (O_) events are states the system records, not work, and are left out.
- The five main work items always come in the same order; fraud assessment (108 applications) comes at any point in
  it, so it is left out, and the 51 applications with no other work with it.
- The projects are the applications with at least one of those work items started and completed; the 3,430 declined
  or cancelled before any work are left out.
- Chosen as the one candidate found that records when a resource starts and completes each piece of work, so work is
  timed apart from waiting. Not chosen by how well it forecasts.

### The transformation

The importer (importers/import_bpic2012.py) reads the source in data/bpic2012/source/ and writes:

1. master_specification.json: what a loan takes on, each part added as the bank or the customer decides, all
   siblings under the loan (the order they come in is the process's):
   - the loan, with the amount requested as a numerical descriptor;
   - a lead, where it arrived as one (handle leads);
   - the application form, once taken forward (complete application);
   - the offer, once accepted (follow up offers), one node however many were made, as offers after the first are
     made during the follow-up;
   - the returned file, the signed offer and its documents (validate application), with its missing documents where
     they are (follow up incomplete files).
   A declined application is one these decisions never extended.
2. master_process.json: five jobs, five steps, one shared process in the order applications move through it, an arc
   for each move they make.
   - Handle leads, complete application, follow up offers, validate application, follow up incomplete files.
3. resources.json: 56 agents, the resources who started work items, by their anonymised id, each qualified for the
   steps they worked at.
4. selections.json: one per application, the nodes its decisions added (lead 4,755, form 7,366, offer 5,006,
   returned file 3,207, missing documents 1,647); each selection derives exactly the steps its records reach.
5. trace.json: one record per step, agent and metric, dated by when the work item was first scheduled.
   - work: hours between each START and its COMPLETE, summed over the agent's sessions on the item.
   - wait: hours from first scheduled to first started.
   - turnaround: from first scheduled to last completed, accumulating along the process.
6. dataset.json: turnaround accumulates along paths.

Not done: the outcome (approved, declined, cancelled) as a descriptor, being known only at the end; fraud assessment;
the 12 contract changes; the system resource's A_ and O_ events.

### Folds

Forward in time by month of first scheduled work, October 2011 to March 2012, each month tested on the records dated
before it; October is history only.

## Limitations

1. Six months of data: experience accumulates over months, not years, and ranking stability cannot be judged year on
   year.
2. One project type: no case types, so transfer cannot be tested.
3. How work items reach staff is not recorded: START is when a resource takes an item, but whether it was chosen or
   next in a queue is unknown.
4. A START left without its COMPLETE (an item handed back) is not counted as work.
5. Follow-up calls depend on the customer answering, so their work is in sessions spread over days.
6. Activity names are in Dutch; the English step names are translations.
7. Resources are anonymised numbers; one (112) is the system and does no work items.
8. Only finished work is kept, each step completed: the latest applications lean to the quick ones, most in the
   last forward fold, where calibration is then optimistic.
9. No tools or materials.

## Mapping assumptions

- Handle leads: W_Afhandelen leads. Complete application: W_Completeren aanvraag. Follow up offers: W_Nabellen
  offertes. Validate application: W_Valideren aanvraag. Follow up incomplete files: W_Nabellen incomplete dossiers.
  Assess fraud: W_Beoordelen fraude.
- Work session: a START paired with the next COMPLETE of the same work item in the application.
- Agent: the org:resource on the START.

## Checklist

Status: ✓ shown, ✗ not shown, – not possible here (why), ☐ to do. Each note gives the headline figure; the
tables are in RESULTS.md.

### Mechanics

| Item | Status | Note |
|---|---|---|
| Specification to process mapping | ☐ | |
| Extension | ☐ | The selection grows as an application reaches each stage, after the customer and the checks. |
| Contracts and self-selection | ☐ | In simulation only: the log does not record whether staff chose their items. |
| Eligibility, floors and experience | ☐ | |
| Accumulation along paths | ☐ | Turnaround, by the time operators. |
| Dependent metrics | – | No metric depends on another. |
| Context in the trace | ☐ | The executor, after binding. |

### Empirical forecasting

| Item | Status | Note |
|---|---|---|
| Calibration | ✗ | Forward by month, turnaround 0.30 over at r 0.8 (baseline 0.27): the month's past holds only the applications already ended. Leave-one-out 0.24. |
| Steps against the whole project | ✗ | Behind at the start (turnaround 67% against 60%); during progress the steps closer from the second step (115 against 71). |
| Transfer to sparse project types | – | One project type. |
| Executor-specific forecasts | ☐ | Quick test on raw records: work error 77% pooled, 69% from the executor's own records, calibration held. |
| Context after binding | ☐ | The executor; the weekday or hour scheduled. |
| Executor ranking stability | – | Six months: month on month at most. |
| Exposure predicting performance | ☐ | Work per session against the executor's sessions so far at the step. |
