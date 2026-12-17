# Loans (BPIC 2012): rationale of the master

How the master is formed and why (importers/import_bpic2012.py). Basis M1 and M4: the steps are the loan system's own work items, the arcs the order applications move through them.

## Steps

- The log's work items (W_), each scheduled, then started and completed by a named resource, perhaps over several sessions: Handle leads, Complete application, Follow up offers, Validate application, Follow up incomplete files.
- The time worked is recorded apart from the time waiting; who did a session is the resource that started it.

## Jobs

- One per work item: Lead handler, Application completer, Offer follow-up, Validator, Incomplete-file follow-up.

## Specification

- The loan, with the amount requested; its parts added as the bank and the customer decide: a lead where it arrived as one, the application form once taken forward, the offer once accepted, the returned file to validate, its missing documents where they are.
- The offer is one node however many were made: later offers are made during the follow-up, so their count would hand the forecast its outcome.
- The parts are siblings; the order they come in is the process's arcs.

## Arcs

- The moves the log records (data): an application from outside into Handle leads or straight into Complete application; then each work item into the next, and each out of the process where the application ends there (declined, cancelled).

## Proposals

- Check the order against the EU Consumer Credit Directive (2008/48/EC: creditworthiness check, pre-contract information, 14-day withdrawal) and the Dutch Wft rules: they fix part of the order from application through offer to acceptance. Not yet read.
- The loan system's own workflow configuration would be the strongest check, but it is the master's own source (M1), so not independent.
