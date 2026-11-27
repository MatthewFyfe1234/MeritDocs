# SPD2 notes (chopping board)

Temporary. Open items only; delete each once resolved or moved into the paper. A dataset's own items are in its
data/<id>/NOTES.md.

## Issues in the definitions

- Metric: a categorical metric cannot be summed, run along a path, or read at a percentile, so Accumulation and
  Forecast (Q_r) apply only to numerical metrics as written. The code now forecasts one at a step (distribution:
  the matching records' values, their shares the forecast; records combined as the most common value), but
  project() still skips categorical metrics. To decide: mixing in the step's base rate where few records match
  (the courts' rulings worse than the base rate without it, categorical.txt).
- Within-job products (main concern on the horizon). Accumulation assumes an order between a job's steps, the one
  performed or one ordering of all the project's steps, with the assumed order left open in Scope. Still to decide:
  whether products passed within a job must be stated (on the platform they are implicit, as a floor plan passing to
  the sections), since leaving them implicit may hide steps with no real dependency.
- Forecast: the code lets a given forecast be a function of descriptors (an estimate that scales with size); the
  definition or Scope could say "possibly a function of descriptors".

## Evaluation (to run or finish)

- In the write-up, state as limits: the mines' forecasting during progress covers only inspections whose steps did
  not overlap; unfolding's coverage (projects the model cannot forecast, checkpoints past every baseline sample);
  added_downstream counts nodes the selection held before the upstream step; the machine shop's rejected parts pair
  a step's last reports, not its totals (responses levy); forward folds over a short window learn only from the
  projects already ended, so long-running projects run long against both forecasts (window.txt shows it).
- simulation.placebo forecasts nothing for LaDe and the permits since the fold fix (0 of 500; Moodle's works): find
  why, then rerun their placebos, sf-context, sf-coarse, sf-steps and lade-placebo.
- Still mixing saved runs from before the fix: lade-contexts (its "none" the old 3,000-pickup run) and bpic-context
  (the old work runs); rerun the inputs they read (evaluation lade minutes 500 nocontext is now fresh; bpic2012 work
  300 nocontext and the hour run) and then the two tasks.
- executors.py on MIMIC: an agent's past is the records ended before the tested step, which across patients orders
  shifted dates; give MIMIC (folds of others with dates shifted) the agent's other admissions, as before the rerun.
- Not yet rerun: simulation.categorical, transfer (msha, sf-buildings, hot, wahis, lade; their descriptor arguments
  in each transfer.txt), added_downstream msha, MIMIC's forecasting during progress, transfer and reference class.
- The ladder's agent rung mixes the agent in at every step; rerun it with the agent only where they have five or more
  records at the step, where the executor tests show it helping.
- The permits' jobs run (simulation.jobs sf-buildings days) was started uncapped; let it finish, then write it up.
- Blueprint proofs (data/etp): rebuild once the pull-request details and the unlinked tasks' timelines are fetched;
  then the evaluation and the self-selection tests (claims, disclaims, the wait on the board). Second pass: the
  blueprints' lemma dependencies, for products between tasks and tracing a misformalisation back. Revoke the GitHub
  token once the fetch is done.
- partial.py: the whole order is now scored only where the baseline also forecasts, so the machine shop's is read on
  one order at half dropped; score the model's rates on their own shared projects, the baseline apart.
- scales added-downstream.txt now holds the judges' run (scales-district wrote over it); the plaintiff's lawyer
  results cited in the courts' RESULTS are from an earlier run, to rerun under their own file.

- Build into simulation/evaluation.py and placebo.py what prospecting does by hand: the fallback to no context
  where fewer than 20 past projects share the value, and runs compared on the projects all of them forecast; and
  score contexts at the step (forecast once ready), as whole-project forecasts read later steps' contexts early.
- Assumed order elsewhere: records' order is evidence only where a system timed the work as it happened (MIMIC's
  charting and transfers, Moodle, the loans' sessions); typed in afterwards (DSLIB, the machine shop's reports, MSHA's
  dates), conflicts are reported as findings; the inputs themselves are set by how the work depends (DSLIB IT and
  the machine shop redone so, and MIMIC's ward split into before and after intensive care, 1,476 stays; out of
  order, MIMIC 1,480 stays to 6; derivations.txt rerun).
- Tablets' start-up waste depending on hours (responses-pharma.txt): rerun 2026-11-22 tests 930 batches, not 936,
  and the plain median moved too, so more changed than the cache leak; find what (trace.json dated 11-18).
- When those runs finish: risk_model.py to write through simulation.across, gather the
  per-dataset descriptors, descriptors-kinds, claims and risk-model files into data/prospectingclaude/ and remove
  them (levy's risk-model.txt rerun with relative()), and point EVIDENCE and the RESULTS files there.
- EVALUATION.md: the paper's citation keys in place of the placeholders.
- Permits, courts, MIMIC and outbreaks chained within each job and reimported (2026-11-22); courts reproduce
  exactly, permits 65.0% to 65.1% (646 of 1,825 differ: a fitted step's sampled days can fall below zero, so a
  dropped jump was sometimes the longer way). Note the chains in their REPORTs.
- DSLIB IT: products named after merged milestones ("Validated design") rather than each step's own; check whether
  to give each step's product its own arc, so a project lacking a step loses only that step's product.

## Simulation (to build)

A world outside business/ that runs projects through the model: it supplies everything the model leaves open. For
illustration and verification of the model, not evaluation (its hidden rule is ours).

Principles:

- Projects run one at a time: finite resources and overlap stay outside, as in the paper's Scope.
- Trace and selections kept in the dataset, one per operational domain (data/<id>/trace.json, selections.json).
- Fixed seed, so runs are reproducible.
- The dialog shows the current state only: the dataset's when no project is shown, the project's alone while one is
  selected or run, each change replacing it. A run's events in order make up its story, a separate account. Each
  item adds its state lines.

In build order:

1. Run one project, still to do:
   - A replayed project shows one agent per step: simulation/simulator/replay.py keeps the least of the first record's agents
     and one holder per job, so a step recorded with several (DSLIB's activities) collapses to one. To decide: keep
     every recorded agent, a job held by a team, or one holder with the others shown as having worked on the step.
2. Forecasts run optimistic early: over 12 Autoplay projects from the two seeds, 34% of steps exceeded the forecast
   at r 0.8, against the 20% allowed (chance alone, about 9%). With few points per step, resampling the fit's
   residuals understates the spread, and a fit too short of points for its descriptors falls back to past values,
   so p2 at d 9 was forecast as at d 3 or 4. To weigh: widen the spread for small samples (a prediction interval
   rather than bare residuals).
3. Hidden rule, richer: learning (agents improve with experience at a step, so eligibility affects outcomes), a
   categorical split, agent differences (speed in world.json), product formulas, and a second pass on the
   self-selection policy (simulation/simulator/policy.py, random for now).
4. Selection builder, fuller: several instances of one node, each with its own values.
5. Policy comparison: the same world with and without floors, and at different r.
6. Measures and story count only projects run since the ledger began (data/<id>/ledger.json): the seeds and earlier
   runs have no forecasts noted.

## Presentation (to build, once the panels draw from the model)

- Mapping lines animated as a selection is built or played: each instance added draws its lines in, then its steps
  join the project's process (hover lines and the faded project view are built).