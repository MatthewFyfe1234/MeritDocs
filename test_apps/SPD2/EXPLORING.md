# Exploring a source for tests

How to find what a source can test, from the LLM sources' review (2026-12-29), where most of the best tests lay in data already downloaded and unread. Read before planning a source's tests; MODELLING.md covers forming its master.

## Start from what is on disk

- List every file the source holds and every field in each, nested ones included (a card's text, a log's events, a system's description). Then mark what the importer reads. The unread fields are the first place to look.
- Look at the source's source: the repository, Space or portal it came from. Its other files, its edit history and its sibling datasets often hold more than the extract taken.
- Count before proposing: how many projects carry a field, and how many of those the forecasts reach. A test planned on all projects may find few in the folds it forecasts.
- Profile with a script, never from memory of the table or file names: for every column, its fill rate, distinct values and commonest values, over every file (or a large sample of a large one). Read the importer to mark what it uses, column by column, not table by table.
- Read the values before naming what a field is. A column that looks like an estimate may be a tool's default ("standard - skewed"); one that looks like a re-forecast may be computed from others; an event may carry a time and no content. Say what the values show.
- Check the cut: how much of the source the importer keeps (one region of 30, one vehicle in 8, 10,000 admissions of hundreds of thousands). The rest is often the first gain.
- Write what the profile found into source/ARCHITECTURE.md: how the tables or files join, one line each on what it holds (rows, years, columns) and what the importer reads of it. Counts from a script, never estimated.
- Cross one field against another: a GPS fix against the stop, a stored time against the time recorded, a scheduled time against the time done, a due date against the finish. These checks find the records' integrity, deviations and deadlines that no single field shows.

## Map the model to the fields

Go through SNN's definitions and claims one by one (the step, products drawn on, context, exposure, the fit, the forecast at risk, accumulation, eligibility, contracts, control, innovation and diffusion, regression immunity, priorities, the learning and discussion claims, the worked example's claims) and, for each, ask which fields could support or refute it. Do it for every field, not only those that look promising.

## What makes a fair test

- **The noise floor first.** Where the same thing is measured more than once (seeds, re-evaluations, re-tests), the spread between measurements bounds every forecast's error. Read score results against it.
- **The work recorded, not inferred.** Prefer steps timed by a system (logs, job records) to spans between dates someone entered. A recipe or settings file describes the product as made; use it.
- **Repetition.** A step done many times, ideally by agents who repeat it, gives like cases and makes agent tests readable.
- **Failures kept.** Look for failed, rejected, deleted or withdrawn records. A source that keeps only successes biases every forecast drawn on it; say so where it does.
- **Rivals.** Set each forecast against the plain baseline and against the simple rule the field uses (copying the input, the parents' mean, the size below). State which, and the measure.
- **Time.** Forecast forward, each case from what came before it. Date cases by when they were first recorded, not last updated.

## Context

Look for all three kinds SNN defines:

- **Primary.** Everything the trace records: time, place, agent, tools, materials and values. Check whether each field the importer drops could be a trace field (a GPU, a software version, a chat template).
- **Control.** In a live project, what its steps already executed recorded: earlier scores, durations, retries, how far a step ran over its forecast. Test whether forecasts of later steps improve when they condition on them, read only from records made by the time the forecast is made.
- **Secondary.** Data about what a record names, on the trace or held elsewhere: the conditions (load on the step, competitive pressure, shocks in the field, the measurement's version, the software stack), the agent (track record, kind, team, habits, training), the tools (age, maintenance), the materials (age, popularity, supplier, batch) and who delivered the products drawn on. Join it by name and date, and use only what was known at the time.

Each is a candidate context; most sources hold more than the importer reads.

Then look for the less obvious, read indirectly from what the records carry:

- **Timing patterns.** Work late at night or at weekends, near holidays, deadlines (a conference's, a quarter's end, a funding round) or a clock change; the time since the agent's last work, and bursts of it.
- **Workload.** How many projects the agent has open at once, or has finished that week; how many others took the same input at the same time.
- **Names and text.** Words in a name or title ("test", "v2", "final", "fix"), version numbers, the length and completeness of a description or card, its language, the locale a timezone in the timestamps suggests.
- **The records' own behaviour.** How complete they are, fields left blank, entries edited or added after the fact, resubmissions and revisions: how something is recorded can say as much as what.
- **Position in the network.** How deep in a lineage, how many siblings, how many built on the same input, whether the input is itself new or widely used.
- **Signals before the work.** Attention an input or agent drew beforehand (likes, reactions, comments, followers), and who asked for the work.
- **Artefacts.** File counts, sizes and formats; what was delivered alongside the main product.
- **The world outside.** Releases, price changes, regulation, outages, weather and local events, dated and joined to the records.

Each may stand in for something the descriptors miss. Test it as context like any other, and drop it where it adds nothing.

## Beyond forecast error

Look for uses the papers make: choosing among options (ranking siblings, frontiers between parties), stopping or screening (compute or evaluations saved against what is missed), the record guiding others (uptake after a result is published), tracing an outcome to the step that set it, and what records' integrity and retention do to the forecasts.

## Writing it up

- Start from the source's SNN.md and RESULTS.md: what is tested for SNN, what only for SPD, and what is open.
- Group the finds by SNN definition (steps timed by a system, the contract and its control, agents, tools and materials, quality and harm, descriptors and context, diffusion, the records' behaviour, upstream), each with the field, its count and the test it allows.
- Say what the source cannot test and why, and how much it is worth for SNN overall; a source of little use is said to be so.
- End with the order to test in, and the largest gain upstream if fetched.

## Before calling anything open

Check the latest outputs and files, not a summary. A test may already have run.
