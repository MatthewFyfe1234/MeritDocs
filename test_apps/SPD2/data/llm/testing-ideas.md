# LLM sources: testing ideas

From llm-training's source (source/ARCHITECTURE.md, its counts checked 2026-12-29 by script) and the five datasets built from the same downloads. SNN's claims against these sources are in CLAIMS.md and each dataset's SNN.md. Only llm-training holds SPD testing (RESULTS.md: MLPerf's runs and the hub's models against the baseline, the descriptors and backing off to like cases, calibration, the scores, days and CO2, contexts, the master varied, the outcome, the methods' spread, demand and drift, and agents: firm size, learning, contracts by job, floors, the commons).

## SPD

### llm-training

- **Repeated until a condition is met.** MLPerf's Train alternates blocks and evaluations until the target quality: eval_accuracy logged in 2,331 of 2,332 result logs, a median 6 evaluations a run (up to 29). The master folds them into one step. The master section's second kind of repetition, as the logs time it: control during the run, Train's time left forecast from the evaluations so far against the step's forecast at the start: tested (SNN.md 73, curves mlperf, at the 2nd, 3rd and 4th evaluation).
- **Carbon.** The Discussion's carbon accounting: MLPerf's power where measured (86 runs, power folders beside the logs, from v4.0, a few systems), and the leaderboard's CO2 per evaluation (forecast now, 55%). Energy as a metric beside time, where measured.
- **A tool shared across agents.** Framework releases run by many organisations, where each system is its organisation's own: the tool's effect apart from the agent.
- **A noise floor.** About ten runs to an MLPerf submission, differing by seed: the forecast's spread at r against the spread of runs nothing distinguishes. Read for SNN (SNN.md 75): on minutes the forecast misses by 5.2 times the seeds' floor.

### lb-evaluation (the leaderboard's evaluation as its own process)

- **A step timed by the system.** 10,509 evaluations with start, end and total time (a median 1,941 seconds, 90th percentile 7,012), parameters, dtype (bfloat16 7,951, float16 2,558) and batch size: a clean step for the descriptors to scale, timed to the second. SNN.md tests the step from the need, failure and the pipeline accumulated; SPD's evaluation, descriptors and contexts have run on it (lb-evaluation/RESULTS.md).
- **Failed work kept.** 1,401 failed requests of 6,002 (4,565 finished): a step's failure and the resubmission as rework.
- **Tools by version.** The harness's transformers version on every result, 22 versions (4.48.0 on 1,901): the tool's version as context on the step's time, dated. Read for SNN (lb-evaluation 5): it adds nothing, nor do the GPUs.
- **Repeated result files.** Their run times agree exactly on most of the 3,634 jobs with more than one (lb-evaluation 2): copies, not re-runs, so no floor for the step's time (CLAIMS.md's checked fact to be corrected).

### nanogpt-curves (the speedrun's runs)

- **Repeated until a condition is met, on a step timed by the block.** Each run's Train repeated in blocks of 125 training steps until 3.28 validation loss, each block's minutes and the checkpoint's loss recorded. Built, and curves forecast and stop written for it (SNN.md 70, 71), not yet run (no outputs): the same control during the run as MLPerf's, on runs nothing distinguishes but the record and seed.

### datadecide

- **Descriptors extrapolated.** Recipes at 14 sizes and 3 seeds, every checkpoint scored: a large model's result forecast from small ones (size as a scaling descriptor, as the Evaluation's descriptors claim), and the final score from early checkpoints (control). SNN.md's tests read both; SPD's evaluation has run on all ten scores, and small_runs reads both extrapolations.

### modded-nanogpt

- **Draft, review and merge.** 341 pull requests opened, closed and merged, with 1,206 comments: the review as a step as at etp, on a speed record, rejected attempts kept as projects (SNN.md 7).

### ugi

- **The method as options.** Fine-tuning 535, merge 281, foundation 198: the master specification's options, with the bases as products drawn on. Willingness to answer (W/10) and safeguards removed (259 cards) as quality and harm outcomes of the method chosen.

### What they cannot test

Self-selection, qualifications, contracts against forecasts; agents below the organisation in MLPerf (none named). The hub's owners are named, read for SNN (llm-training SNN.md 87 to 92). Worth most to SPD for repeated work until a condition (MLPerf, nanogpt-curves), steps timed by a system (lb-evaluation), carbon and noise floors.

### Order

1. lb-evaluation's step timed by the system, with SPD's step tests.
2. Train repeated until its target, with control during the run (MLPerf, then nanogpt-curves).
3. DataDecide's extrapolation.
4. Carbon where measured.

Largest gain upstream: hub-stats' datasets table (490 MB, not downloaded), the materials' creator, size and age; the hub's model statistics, on disk, are read for SNN (llm-training SNN.md 87 to 95).

### From EVIDENCE.md, claim by claim (2026-12-30)

Only what the sections above do not hold, in the order to test.

- **Progress within a step.** MLPerf's eval_accuracy during Train (2,331 of 2,332 logs) and DataDecide's checkpoints, read as the inputs worked through.
- **Stopping and screening.** A run stopped once the forecast of its time to the target passes a bound: the compute saved against the runs wrongly stopped. MLPerf, then DataDecide.
- **Agent and tool apart.** MLPerf: the accelerator as the tool, the organisation as the agent.
- **A tool's own risk.** Each accelerator type's spread across submissions, held between halves.
- **Failures kept.** 1,401 failed evaluation requests of 6,002: their share by fold first; as a metric, through MODELLING.md.
