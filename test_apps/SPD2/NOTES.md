# SPD2 notes (chopping board)

Temporary. Open items only; delete each once resolved or moved into the paper. A dataset's own items are in its data/<id>/NOTES.md, stale results in data/prospectingclaude/reproduce.txt.

## Central data report, to change

- Plan: Moodle's allocation from the trace no longer shown.
- Forecasting & risk: no shared factor for steps running long together; more nodes, more overrun in the machine shop only; performance criteria help in 7 of 11 sources, and in LaDe and Taipei against a forecast that knows the agent; experience criteria in Moodle and the permits.
- Control: the own record no longer shown for the machine shop; a half-way overrun warns of the steps still to come clearly in the machine shop only; the courts during progress level.
- Machine shop: forecast by month 27% against 53%; a floor of five records 37% against 40%.
- Moodle: the floors (r 0.8 and experience shown, level not).
- Sources table: the mines 6 steps and 9,490 agents, the courts 12 and 6,312, the outbreaks 14.
- When their pages are written: the mines' final order is a period set by law; an outbreak's end means different things by country; ETP beside HOT and Moodle for self-selection.
- Project-by-project p-values by block (rescore.txt, IMPLEMENTATION.md per domain): HOT's and the outbreaks' leads, and most per-domain gains, not beyond chance by block.

## To decide

- The forecast at filing: at_filing keeps only the parts whose work had begun at the first record (DSLIB construction 16% of parts, the mines 24%, the machine shop and loans about 60%), so it is no general fix where a plan or routing is known in full. Per dataset (what each source knew up front), or the limit stated in EVIDENCE.md.
- Proposed model changes, where tests contradict a paper's model:
  - SNN: see trouble over several records, not one (EVIDENCE-SNN.md, "Trouble shows over several records").
  - TBP: measure an innovation against work alongside it, not the forecast before (EVIDENCE-TBP.md, "A credit against the forecast held before").
  - TBP: drop the break that gives away a silent adopter (EVIDENCE-TBP.md, "Silent adopters").
- Proposed code changes, where the models leave a choice open:
  - SPD: read every record of the step where none is alike (IMPLEMENTATION.md, STEP_FALLBACK).
  - SPD: for a step's limit only, mix the like records with every record at h / (h + 20) (EVIDENCE-SNN.md, "A new method's risk limits"; IMPLEMENTATION.md, SHRINK_K).
  - SPD: for few records, read the limit at r (h + 1) / h (the same section).
  - SPD: count a running step as at least as long as it has run (simulation/running_bound.py), or report it as a sensitivity.
  - SPD: keep samples above zero (IMPLEMENTATION.md, LOG_FIT; "clamp" in dataset.json's "risk" since 2026-12-23).
  - SNN: a small network as each step's fit (EVIDENCE-SNN.md, "A neural network forecasts a step better").
  - TBP: correct a claim by how far past claims ran out (EVIDENCE-TBP.md, "A claim corrected by the record").
- HOT: in the main set, or kept only for experience counted from a volunteer's first task.
- small_runs' other arms (forecast, below, rivals, priorities) read the end score by distribution alone, no P(s), as before; through offer they would chain the checkpoints' forecasts. Only checkpoint's model reads P(s) now.
- Tests calling distribution directly bypass P(s) (step_forecast and offer read it, 2026-12-29), as they bypass the dataset's combine and like cases: at llm-training's Upload and DataDecide's steps their results are the model without it.
- Exposure in executions (SNN's Executable: a dose at each interval): the trace cannot tell a second execution from a second record of one (llm-training's leaderboard, mimic and dslib-it record one execution at several times), so counted by projects still. Needs an execution marked on records by the importer, as a replicate is.
- DataDecide's end score (small_runs since the 2026-12-29 rebuild, 300M 8.00 points against 3.95): the least-squares fit is linear in the raw parameter count, so from 4M–150M it overshoots 300M by about 10 points (a line through the sizes' means alone gives +8). Before, the checkpoints were projects pooled into the same fit, their flat scores damping the slope. Choose: the parameters' log as the descriptor (importer), or the existing "log" fit in dataset.json; then rerun small_runs and SNN.md's tests 3, 5, 6 and 8.
- Texas's road contracts (data.texas.gov, h3h6-qwdh with de7b-7dna): save a copy each month, as only current contracts are kept.

## To do

- Washington since the 2026-12-29 rerun: the firms-together and apprentices tests read about 7% fewer projects (subcontracts 64,145 to 59,263; apprentices' days 5,899 to 5,504). Find which projects lost their forecast, and why.
- llm-training's `neural metric=IFEval` and `MMLU-PRO` since the 2026-12-29 rebuild: no later step to score ("0 of 0 projects"). Find why, rerun, and replace SNN.md's figures from before.

- Once the LLM tests requeued 2026-12-29 have run (masters changed that day), compare against their outputs before, kept in the scratchpad (llm-outputs-before): MLPerf-only results should match; the scores' move to the making step shows where they differ.
- Hugging Face hub: each upload recorded as the delivery of the model, at its upload time, so the 982 projects whose cards are gone read as complete (completion reads deliveries, SPD's Trace).
- Cross-dataset files with no sections (risk, overlap, attribution, hardening, trust-deliveries, executors-summary, conformal, wellformed and others) are flagged stale on any dataset's rebuild, a new dataset's too, though they read few datasets: have each test state what it read, so reproduce goes by that.

- Tests to save their key figures to one file a dataset, the tables built from it and the figures left in prose checked against it: Moodle first (main evaluation, bounded comparison, floors).
- Allocation simulated with and without the trace: agents given their recorded level and spread, the same projects run twice, contracts taken at random and by the lowest forecast; time and overruns compared. It rests on the agents' differences being real.
- cincinnati-fleet: built 2026-12-21, the masters to review in the UI (data/cincinnati-fleet/RATIONALE.md), and the comeback's definition to decide (52% of visits with a repair as predicted); then its REPORT.md. What each holds is in its source/SOURCES.md.
- nyc-parks: built 2026-12-18, the masters to review in the UI (data/nyc-parks/RATIONALE.md).
- Test code, when each next needs rerunning:
  - iv_preference: resample the agents; unit_did: the adopting unit against each other unit in turn.
  - Tests reading saved evaluations (conformal, plan_paired, where_level and the rest): through saved_runs, which checks their age.
  - plan_mix: draw by project and step, as its draws follow set order; then combined.
  - tally: drop the run with no context.
