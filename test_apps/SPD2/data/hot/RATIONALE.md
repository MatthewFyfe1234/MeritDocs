# Humanitarian mapping (HOT): rationale of the master

How the master is formed and why (importers/import_hot.py). Basis M1: the steps are the Tasking Manager's own states.

## Steps

- Map, then Validate, each by a volunteer who chose the task, locking it while they work; a lock records when it began and how long it was held, so the work is recorded apart from the wait.
- The first pass is taken: a task invalidated and mapped again has its later passes left out (counted).

## Jobs

- Mapper, Validator. Volunteers are numbered, their names not kept.

## Specification

- The mapped area, with its project and its area.

## Arcs

- Task → Map → Validate → validated task out (data).

## Projects

- Chosen by a fixed rule before any forecast: for each year, the first archived project wholly mapped and validated, with enough contributors and no one mapping more than a set share (a bulk import is not volunteers choosing).

## Proposals

- The Tasking Manager's documented map-then-validate workflow is the master's own source (M1), so not an independent check.
- The share of tasks invalidated and remapped, left out by the first-pass rule, is a finding to report beside the master.
