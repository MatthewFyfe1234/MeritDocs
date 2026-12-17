# Domain dataset: proposal sketch

A multi-project dataset in a single domain, gathered to serve both Vanhoucke's forecasting methods and SPD, without the gaps the existing sources carry. The ultimate aim: domain testing of the platform.

## Pitch for the meeting

- Brief: what the data reports found in DSLIB, offered as useful, not as criticism.
- The shared problem: both methods hit the same limits in existing data.
- The offer: I write a proposal, including the method; he reviews it, introduces a source and has oversight.
- Ask what his methods need from the data, so the draft reflects his input from the start.

## Aim

A dataset supporting both his methods and SPD, recorded so that the quality issues found in existing sources do not arise.

## What to record

- Effort and times by step and named agent.
- Order of steps, timed by the system rather than typed in.
- What was specified, against what was done.
- What his methods need: baselines, progress snapshots, activity distributions (to fill in with him).

## Method

- Gathered through my broader platform, whose data structure is already defined: the dataset's structure is the platform's, not designed from scratch.
- The source runs its projects through the platform, so records are system-timed and attributed by construction.
- Anonymisation and consent at the source.
- Quality checks building on those in the data reports.

### Building the master, before the projects

- Elicit per role: each job or skillset describes its steps, what each takes in, makes and passes on.
- Assemble the master process; infer the master specification from the products.
- Check well-formedness (each product made by one step, every path reaching the terminal, nothing orphaned or
  circular); each failure points to a role and a question.
- Return to those roles, resolve, reassemble; repeat until the checks pass.
- The roles confirm the inferred master specification.
- Record the master's cost: time, rounds, gaps found per check.
- Once projects run, deviations from the derived process show where the master is still wrong.

## Live source

Ideally the domain gives a live source rather than a historic set: forecasts made before outcomes exist and checked as they arrive. This also allows testing self-selection and contracts in use.

### The case: what the existing sources cannot test

The data reports already test forecasting, accumulation, control (against earned value and earned schedule), contracts and specification changes. What remains cannot be tested on the 14 sources:

- Derivation: each master is distilled from the same records, so checking derived order against them is circular. Needs a master built before the projects it derives.
- Self-selection choice: no source records work taken up by choice against forecasts. Needs a live trial.
- Coordination through the trace: work flowing without central assignment. Needs a live trial.
- Progress from telemetry: no source pairs steps with system-recorded progress. Needs a live feed.
- Eligibility floors, exposure as a predictor, allocation on experience: need named agents repeating steps, which no source records well. A better historic set could do these; a live one does them prospectively.
- Deviations from the derived process: need the process fixed before execution, so departures can be seen.

Candidate domains: frequent projects, repeated steps, a system already recording who did what and when.

- Telemetry: machine shops and fabrication (machine logs), construction with plant and sensor data.
- Academic review: a journal or conference pipeline; submissions as projects, steps from screening to decision. OpenReview publishes much of this openly.
- Public sources: open-source repositories (issues, pull requests), public procurement, trial registries.

## Outputs

- A dataset paper.
- A comparison of the methods on it.

## Roles

- Me: the proposal, the platform, the gathering and the analysis.
- Vanhoucke: review of the design, an introduction to a source, oversight. Co-authorship follows the contribution.

## Before the proposal

- Review the platform against the paper: master specification and process, mapping, selection and derivation, the terminal (including steps passing nothing on), accumulation, contracts, eligibility floors, execution. The paper simplifies some parts and extends others.

## Open questions

- Which domain, and which source within it.
- Whether a live source is reachable in the first study, or follows a historic one.
