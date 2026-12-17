# Tablets (pharmaceutical): rationale of the master

How the master is formed and why (importers/import_pharma.py). Basis M2: the tablet press's two phases.

## Steps

- Start-up: from the batch's first reading until the press counts its first good tablet.
- Production: the rest of the batch's readings.
- Hours: the readings counted, 10 seconds each, stops kept as recorded; waste: the tablets rejected over the step.

## Jobs

- Press operator. The time series name no operator or press, so records name no agents or tools.

## Specification

- The batch, specified before it runs: product code, strength, tablets to make, whether it opens its campaign (the press's changeover), and the lots of material it is made from, with their laboratory results.

## Arcs

- Batch materials → Start-up → Production → tablets out (data).

## Proposals

- Check the steps against GMP (21 CFR 211, EU GMP Annex 15, ICH Q7 and Q10) and the standard tablet route (granulation, compression, coating): the data covers compression only, so the rules would place it, not reorder it. Not yet read.
- The master batch record fixes the order for each product: not public.
