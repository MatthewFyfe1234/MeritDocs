# Moodle (TAWOS): rationale of the master

How the master is formed and why (importers/import_tawos.py). Basis M1 and M4: the steps are the stages of Moodle's workflow as its tracker records them in statuses, the arcs the moves issues make.

## Steps

- Development, Peer review, Integration review, Testing. Each but development has a "waiting for" status before its "in progress" one, so the wait and the work are recorded apart; their sum, the turnaround, accumulates along the process.
- The first pass through each stage is taken; an issue looping back (rework after review, a failed test) has its later passes left out.
- Who did a stage: the author of the change into its "in progress" status.

## Jobs

- One per stage: Developer, Peer reviewer, Integrator, Tester.

## Specification

- The change, with its type, priority and story points; a patch (its code and review); the component.
- The issue's description as first filed (2026-12-15): its length in words, and whether it quotes code or a trace. As filed, since descriptions are edited later: where one was, the text its first edit replaced. Titles are not sorted into kinds of change: no published list to fix them by, and the tracker's type says it.

## Arcs

- The moves the tracker records (data): an issue into Development, or a patch straight into Peer review or Integration review; Development → Peer review → Integration review → Testing, Development → Integration review where peer review is skipped; the tested change out.

## Proposals

- Moodle's documented integration process (docs.moodle.org: peer review, integration review, testing) as a check: not yet read. It describes the same workflow the tracker enforces, the master's own source (M1), so it confirms rather than triangulates.
- Loops back (rework) are left out by the first-pass rule: their share is a finding to report beside the master.
