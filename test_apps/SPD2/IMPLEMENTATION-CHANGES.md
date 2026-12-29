# Proposed implementation changes

Choices the papers' models leave open, where the tests point to another than the code makes, none made. Delete each once made or turned down. What contradicts a model is in MODEL-CHANGES.md, the trials already run in IMPLEMENTATION.md.

# SPD

The forecast, in business/, which SNN and TBP rest on too.

## Read every record of the step where none is alike

- **Now:** there is no forecast where no past project is like this one.
- **Change:** read every record of the step there, and only there.
- **For:** far more projects forecast, Washington 495 of 500 against 240, Taipei 467 against 352, the courts 491 against 446, the permits 500 against 478, and the rest unchanged (IMPLEMENTATION.md, STEP_FALLBACK).
- **Against:** how good the added forecasts are is not scored apart, and they read no descriptor at that step, so they should be marked as such.

## Mix a few like records with every record, for a step's limit only

- **Now:** a step's limit reads only the past projects like this one, however few.
- **Change:** for a step's own limit, mix their samples with every record's, at h / (h + 20) for h like projects, as `business.project.mix` already does for an agent. Not in the whole project's forecast.
- **For:** better limits at steps, and no harm to ordinary step forecasts in five sources (EVIDENCE-SNN.md, "A new method's risk limits").
- **Against:** on whole projects the limit gains clearly only in Taipei, and the typical forecast leans worse in Washington and is worse where projects are few (IMPLEMENTATION.md, SHRINK_K). So a step and its project would be forecast two ways.

## Read the limit further out for few records

- **Now:** the limit at r is read from the samples as if the few records were the whole spread.
- **Change:** read it at r (h + 1) / h.
- **For:** the one remedy that helps where no descriptor is read, Moodle at 5 records 0.38 over to 0.21 (the same section).
- **Against:** it moves one percentile and not the samples, so it does not carry into a project's total. Second to mixing elsewhere.

## Count running steps

- **Now:** the past holds only the steps that have ended, so it lacks the slowest.
- **Change:** count a running step as at least as long as it has run (simulation/running_bound.py).
- **For:** forward forecasts closer in the permits, the courts, the loans and the outbreaks (IMPLEMENTATION.md, trials of the fit).
- **Against:** Washington's limits for new steps turn too cautious, and every forward figure would be rerun.
- **Or:** leave it and report it as a sensitivity beside the forward figures.

## Keep samples above zero

- **Now:** the fit can give times below zero, 2% to 12% of step samples in most datasets (IMPLEMENTATION.md, negative-samples.txt).
- **Change:** clamp at zero, or use a fit that cannot go below it.
- **Against:** the log fit tried was level in most sources and worse for DSLIB (IMPLEMENTATION.md, LOG_FIT).

# SNN

## A network as each step's fit

- **Now:** a straight-line fit, categories splitting the records.
- **Change:** a small network on the log scale at each step.
- **For:** a step's error 3 to 11 points lower in Washington, the permits and Taipei (EVIDENCE-SNN.md, "A neural network forecasts a step better").
- **Against:** over whole projects the lead stays only in the permits, and a descriptor's weight can no longer be read directly, which the white box relies on.

# TBP

## Correct a claim by the record

- **Now:** the code reads no claims.
- **Change:** where a claim is made, read it corrected by how far past claims ran out.
- **For:** the corrected claim beats the record alone in Washington and Taipei, and how far an agent overruns its claims carries between clients (EVIDENCE-TBP.md, "A claim corrected by the record").
- **Against:** a claim already out of date when filed is worse than the record.
