# Pickups (LaDe): rationale of the master

How the master is formed and why (importers/import_lade.py). Basis M1: the one step the delivery platform records.

## Steps

- Pick up: the courier accepts the task and picks the package up, within the window the customer asked for.
- Times are given as month and day without the year; the year is taken from the dataset's paper (six months of 2022), so the order within those months is kept.

## Jobs

- Courier.

## Specification

- The package, with its area type and the minutes of its window.

## Arcs

- Pickup request → Pick up → package out (data).

## Proposals

- No protocol to find: Chinese express-delivery rules give the pickup little order. The master rests on the platform's record alone.
