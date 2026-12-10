# SPD2 notes (chopping board)

Temporary. Open items only; delete each once resolved or moved into the paper. A dataset's own items are in its data/<id>/NOTES.md.

## To do

- Cross-dataset files with no sections (risk, overlap, attribution, hardening, trust-deliveries) are flagged stale on any dataset's rebuild, though most read few datasets: decide whether each test should state what it read (a "reads:" line reproduce honours) or leave it.
- mimic-iv-hospital, untried: the selection growing as its tiers are reached (the diagnoses carry no time; a proxy, the first related event); the service holding the patient as a context; acting evidence for Cardiology and Inpatient care in derived_teams (their service and ward doses only); radiology over-brought for psychoses by the generalist's tier.
- reproduce reads EVALUATION, EVIDENCE, RESULTS and REPORT, not IMPLEMENTATION.md, so the trials' figures there went stale unflagged (2026-12-01): add it.
- Running steps counted as at least as long as they had run (simulation/running_bound.py): decide whether the model does this (business/ and the paper's Forecasting), then rerun every forward figure with it, the main and descriptor runs, calibration, contracts and jobs; or keep the forward figures and report the bounded ones beside them as a sensitivity. The unbounded forward figures are known to run over (the permits' jobs 0.60, bounded 0.46).
- Allocation simulated with and without the trace (the one gap left from review): agents whose true level and spread at each step are set from their records around the model's forecast; projects run through simulation/simulator twice, contracts taken at random (policy.self_select, without the trace) and by the lowest forecast in each eligible agent's context (with it); project time and overruns compared on the same projects. The worth shown rests on the agents' differences being real (within-week persistence supports it); state that.
