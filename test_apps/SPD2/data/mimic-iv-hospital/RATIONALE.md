# MIMIC-IV hospital: rationale of the master

How the master is formed and why (importers/import_mimic_hospital.py). Basis M2: the viewer's hospital model, distilled with as little reshaping as it allows, cut to what the commonest case types need.

## The cut

- Fixed before any forecast (testing/sources/mimic_iv/roles_scope.py): the five commonest billing groups first under a service the hospital model has the team for (sepsis, digestive disorders, heart failure, stroke, psychoses), five more added for descriptors that should drive what a stay uses; at most 1,000 admissions of each, evenly spread.

## Steps

- Every step the specification's nodes bring: each tier's job and a procedure's by the hospital model's node-to-step links, in the source's jobs and teams.
- A step's record is its span in the admission, where the data times both its ends.

## Jobs

- The hospital model's roles, each in its service (Critical care nurse (Critical care), Bed manager (Patient access & bed management), and so on): 50 jobs.

## Specification

- The patient (age, sex, admission route, arrival labs, case type, comorbidities, year band and more), the body area, the body system diagnosed, the malady (the principal diagnoses), the procedures on it, as the hospital model's own builder places them; maladies and procedures kept where enough of a type's admissions reach them.

## Arcs

- The hospital model's product edges between the kept steps, and each job's steps in their order (data); across a step of its own job no node brings, carried on to a kept step of the same job (bridged); only within a team or between teams its network contracts, never to an earlier generation.

## Proposals

- Check the arcs against timed clinical guidelines: the Surviving Sepsis Campaign bundles and CMS SEP-1 (lactate, blood cultures before antibiotics, antibiotics, fluids, vasopressors, within set hours), NICE pathways. Probably the strongest candidate for triangulation. Not yet read.
- The bundles' hours as maximums: the share of sepsis admissions missing each a finding.
