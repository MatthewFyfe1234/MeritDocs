# SPD2 implementation choices

How the code implements what the paper leaves open, chiefly fit(R), the forecast's fit over the past projects' points, and how the tests score it. None of these changes the paper's definitions. Each entry: what the code does by default, what was tried, and the result. Switches are in simulation/fit_trials.py, a copy of the model's forecast swapped in only while a trial runs, so business/ holds the model alone (all switches off, it forecasts exactly as the model does); trials in simulation/, outputs in each dataset's prospectingclaude/. "Open" marks a choice still to make.

## Measures

- Typical error, the median of |actual - forecast| / forecast at r 0.5 (simulation/scoring.py): a forecast above the actual is at most 100% off, one below any amount, so it favours forecasts that run high.
- Ratio error beside it (scoring.ratio_error; 2026-11-29): exp(median |log(actual / forecast)|) - 1, over and under alike. In every main table; rescored from the saved evaluations (testing/checks/rescore.py, rescore.txt). Verdicts stand; the mines' hours fall further behind (59% against 45%, the model's median above the actual for 73%). Open: which is the headline measure.
- Pinball loss on the log scale, a proper score (scoring.pinball), in proper-scores.txt.
- Whole-project headlines with contexts off: a later step's context is unknown at the start (Moodle, the permits). Open: score contexts at the step, forecast once ready, in evaluation.py and placebo.py.

## The fit, by default

- Categorical descriptors separate the points (only matching past projects count); numerical ones and node counts scale them by least squares; inputs that add nothing are left out (independent).
- The spread: the fit's residuals, resampled. Too few points for the fit: the matching values resampled unscaled. No matching point: no forecast, or the given forecast where there is one.
- Each step and metric draws from its own seed, so like-sized steps' samples do not move together when summed.
- A categorical metric: the matching values mixed with the step's base rate at h / (h + 20) (BASE_RATE_K).
- Samples below zero: 2-12% of step samples on most datasets, up to half at some steps (DSLIB IT's kick-off 52% and test preparation 32% on the recut, 18.5% of its step samples overall; MSHA's abatement 34%, the permits' review 25%); medians below zero scored as misses (MSHA 38 of 590 steps, the permits 30 of 539); no project total below zero (negative-samples.txt). The change proposed is in IMPLEMENTATION-CHANGES.md.

## Trials of the fit

| Trial | Switch | Result |
|---|---|---|
| Log fit | LOG_FIT | On the evaluation's own sample (rerun 2026-12-01; before, 300 projects): level on the mines' days (16%), tablets (5%), blueprint proofs (96%), Moodle (60%); the loans 67% to 64%, the machine shop 35% to 37%; DSLIB construction's duration worse, 8% to 10%, and DSLIB IT's 31% to 33% (both rerun on the recut of 2026-12-02); does not reach the mines' negatives (log-fit-trial.txt) |
| Widen the spread where few points fit | WIDEN | No gain on the model anywhere (DSLIB construction level); DSLIB IT worse, 31% to 33% (recut); the blueprint proofs' baseline worse, 418% to 473% ratio error (fit-variants.txt) |
| Mix in the whole step, h / (h + 20) | SHRINK_K | Outbreaks 56% to 50%, all 500 forecast, 0.41 to 0.27 over at r 0.8; tablets 5% to 7%, DSLIB IT 31% to 59%, DSLIB construction 4% to 27% (recut), machine shop 33% to 35%, blueprint proofs' ratio error 394% to 410%; loans, mines, Moodle unchanged (fit-variants.txt). On the larger sources (2026-12-20, fit-mixed.txt), ratio error, in points, and the limit's pinball score against the model as it is: Washington +14.4 (−0.7 to +30.8), limit level, 0.29 to 0.20 over; permits +4.6 (−0.5 to +10.2), limit level, 0.52 over either way; courts −0.3 (−5.3 to +6.5), limit level; Taipei +2.0 (−2.0 to +8.7), limit better (−0.104, −0.196 to −0.040), 0.63 to 0.59 over |
| The whole step only where nothing matches | STEP_FALLBACK | All or nearly all projects forecast (outbreaks 500 not 342, tablets 500 not 468; of 500, Washington 495 not 240, Taipei 467 not 352, courts 491 not 446, permits 500 not 478); no change on those forecast before, DSLIB IT and the blueprint proofs included (fit-fallback.txt, fit-mixed.txt) |
| Ratio scaling where too few points fit | RATIO_FALLBACK | DSLIB IT 31% to 36% (ratio error 43% to 41%, 0.13 over at r 0.8 either way; recut of 2026-12-02; on the fourteen before, 29% to 27%); DSLIB construction, machine shop, outbreaks, blueprint proofs, Moodle unchanged (fit-ratio.txt) |
| Robust fit (Huber) | ROBUST | Outbreaks 56% to 53%, machine shop 33% to 32%; DSLIB IT level (31%, ratio error 43% to 46%; recut); rest unchanged, DSLIB construction (4% to 5%), blueprint proofs and Moodle included (fit-robust.txt) |
| Recent projects weighted, half-life two fold blocks | RECENCY | Worse or mixed: permits 98% to 117%, courts 57% to 60%, outbreaks 56% to 63% (ratio error 97% to 87%); blueprint proofs' ratio error 394% to 377%, typical level; loans, Moodle, mines level (fit-recency.txt) |
| Ridge, each input shrunk in units of its spread (lambda 1) | RIDGE | DSLIB IT 31% to 30% (ratio error 43% to 41%; recut), with the plan 30%; DSLIB construction 5% to 7%, with the plan 7%, behind ratio scaling with the plan (3%) (combined-graph.txt); machine shop and Moodle level (33%, 60%; fit-ridge.txt) |
| Bagging, the fit refitted on 50 resamples | BAG | DSLIB IT 31% to 32% (ratio error 43% to 48%, 0.07 over at r 0.8, too wide; recut; on the fourteen before, 29% to 20%); DSLIB construction 5% to 4% (0.38 to 0.21 over at r 0.8); with ridge or the plan no better than ratio with the plan (combined-graph.txt); machine shop 33% to 32% (0.21 to 0.19 over at r 0.8), Moodle level (fit-bagging.txt) |
| A project's steps drawn together: a shared factor at the steps' fitted correlation (0.12 DSLIB IT, 0.05 houses), or each sample's deviations from one past project | CORRELATE | The factor changes nothing, so small a correlation; one past project moves DSLIB construction's median, 5% to 3%, not DSLIB IT's (31% to 32%), nor the overrun (0.13, 0.38 over at r 0.8), and adds little to ratio scaling with the plan (3% to 2% on construction) (combined-corr.txt; recut of 2026-12-02) |
| The plan mixed in, the model's share h / (h + M) | testing/forecasting/plan_mix.py | DSLIB IT's typical error level (31% to 31-33%), all 16 forecast, 0.13 over at r 0.8 throughout (recut; on the fourteen before, 0.23 to 0.15); DSLIB construction 5% to 3% at M 2, 2% at M 5 (plan-mix.txt) |
| Running steps at least as long as they had run | simulation/running_bound.py | Forward folds: permits 98% to 75%, courts 57% to 47% (ahead of the baseline's 53%), loans 67% to 61%, outbreaks 56% to 50%, calibration better on each; mines' days 16% to 17%, Moodle level (running-bound.txt) |
| Spread calibrated on earlier folds (conformal) | testing/forecasting/conformal.py | Model and baseline alike, from the saved forward runs: over at r 0.8 nearer nominal (outbreaks 0.41 to 0.28, permits 0.53 to 0.42, courts 0.40 to 0.31, loans 0.30 to 0.23, mines' hours 0.05 to 0.16; the permits and mines rerun 2026-12-05 on their current runs), typical error a few points better on most; the baseline gains as much, so the gap moves little (conformal.txt). Leave-one-out on the machine shop, on the other orders' errors: the model 33% to 30% (already calibrated, 0.20), the baseline 41% to 42% with 0.31 to 0.21 (conformal-levy.txt) |

Combined on DSLIB IT (testing/sources/dslib_it/combined.py, ten arms declared in advance): ratio scaling with the plan mixed in at M 2, 31% to 34% on the sixteen (ratio error 43% to 39%), closer on 8 of 15 (p 1.00); the gain on the fourteen before the recut (29% to 20%) does not hold. On DSLIB construction, 5% to 3% on all 24, closer on 17 of 24 (p 0.06); the scaled plan still ahead (2%, 18 of 24).

Projects forecast in one forward block share its past, so they are not independent: from 2026-12-21 each project-by-project comparison also gives the sign test with the blocks as the units (scoring.fold_sign_test, "by fold"). With k blocks it cannot fall below 2^(1-k): 0.125 for the loans' 4, 0.0625 for the courts' 5, 0.016 for 7. Leave-one-out, each project is its own fold and the two tests agree.

Combined on the courts and the permits (testing/forecasting/forward_combined.py, arms declared in advance; rerun 2026-12-21): the bound carries it, calibration on top adds nothing (courts 64% ratio error bounded, 63% calibrated too; permits 101%, 107%), the fallback nothing (every project matched). Against the baseline calibrated alike, project by project on ratio error: the courts closer on 191 against 153 (p 0.046, by fold 0.25 over 5 blocks; ratio error 63% against 70%), the permits 254 against 195 (p 0.006, by fold 0.34 over 7; 107% against 120%). Given running projects as a lower bound too (testing/forecasting/baseline_bound.py), the baseline overtakes on the courts (66% against the bounded model's 64% ratio error, but closer in 183 cases against 153, p 0.11, by fold 0.38) and closes most of the permits' gap (134% against 101%, the model closer in 255 against 192, p 0.003, by fold 0.11); the outbreaks level (99% against 82%, closer in 121 against 110, p 0.51, by fold 0.75). None of these is beyond chance by fold.

These are chosen per domain on implementation, by what the domain has rather than by which scored best on a small sample: a plan, the plan mixed in; few projects, ratio scaling; long-running work forecast forward, the bound; calibration where the spread runs off nominal; the whole step where nothing matches.

Chosen per domain (testing/forecasting/per_domain.py, per-domain.txt; the baseline calibrated wherever the model is). Each combination was fixed before per_domain ran, but after the trials above had been seen on the same evaluation sample, so its gain there is partly the choice. The offset runs (per-domain-offset1.txt, 2026-12-21) test each on 500 other projects of the same folds, none seen by the trials; a dataset of fewer than 1,000 projects has none to offer. Where the bound is chosen, the model's past holds the steps still running and the baseline's does not, so the column against the baseline favours the model; with both bounded, see the paragraph above. Forward rows rerun 2026-12-21. Ratio error, model as is / chosen / baseline; project by project on ratio error, the chosen model against the model as it is and against the baseline, the sign test's p and by fold, on the sample and on the other projects:

| Dataset | Chosen | Ratio error | Against as is | Against baseline | Other projects: as is; baseline |
|---|---|---|---|---|---|
| Permits | bound, calibrate, fallback | 136% / 107% / 120% | 275-174, p < 0.001, by fold 0.047 | 254-195, p 0.006, by fold 0.34 | 286-173, by fold 0.016; 251-208, by fold 0.39 |
| Taipei | bound, calibrate, fallback | 47% / 39% / 38% | 216-134, p < 0.001, by fold 0.004 | 178-172, p 0.79 | 206-132, by fold < 0.001; 193-145, by fold 0.006 |
| Courts | bound, calibrate, fallback | 72% / 63% / 70% | 202-143, p 0.002, by fold 0.25 | 191-153, p 0.046, by fold 0.25 | 207-140, by fold 0.125; 183-165, by fold 0.50 |
| Outbreaks | bound, calibrate, fallback | 91% / 81% / 151%; all 500 forecast, not 339 | 123-113, p 0.56 | 141-101, p 0.012, by fold 0.31 | 121-128, by fold 0.88; 149-108, by fold 0.21 |
| Mines' hours | calibrate | 41% / 41% / 38% | 190-166, p 0.22 | 231-264, p 0.15 (behind) | 170-184; 230-266 (behind), by fold 0.22 |
| Loans | bound | 99% / 98% / 87% | 249-247 | 217-282, p 0.004, by fold 0.25 (behind) | 277-221, by fold 0.125; 224-276 (behind), by fold 0.125 |
| Moodle | bound | 105% / 105% / 111% | 235-229, p 0.82 | 284-216, p 0.003, by fold 0.014 | 242-211, by fold 0.26; 296-204, by fold 0.015 |
| Mines' days | bound | 16% / 17% / 19% | 226-238, p 0.61 | 275-208, p 0.003, by fold 0.016 | 204-248 (behind), by fold 0.25; 253-231, by fold 0.63 |
| HOT | calibrate, fallback | 177% / 172% / 1775%; all 500 forecast, not 50 | 7-9 | 46-4, p < 0.001 | 11-8; 47-5, by fold 0.062 |
| Tablets | fallback | level, every project forecast | | | 0-0; 143-151 |
| DSLIB IT | ratio, plan, fallback | 43% / 40% / none | 8-7, p 1.00 | | |
| DSLIB construction | ratio, plan | 5% / 3% / 14% | 10-5, p 0.30 | 10-5, p 0.30 | |
| Blueprint proofs | bound, calibrate | 394% / 369% / 459% | 157-187, p 0.12 | 178-166, p 0.55 | |
| Machine shop | fallback | level, every project forecast | | | |

By fold, the chosen combination beats the model as it is only on the permits and Taipei, on both samples. Against the baseline it is ahead by fold only where the model as it is already was (Moodle, both samples; the mines' days on the sample alone) and on Taipei's other projects, so on Moodle the lead is the model's, not the choice's. Elsewhere the gains the sign test shows project by project, the courts' and the outbreaks' among them, are within what the blocks' shared pasts allow.

Running steps bound below, conformal calibration and the plan mix gain most; ratio scaling with the plan for DSLIB IT, neither alone (on the master of 2026-11-30); the whole step where nothing matches costs nothing. Decided (2026-11-29): the model stays as it is; these are examples of conventional techniques an implementation can choose per domain, chiefly the combination on DSLIB IT.

## Contexts and agents

- A context with fewer than `least` past projects sharing its value falls back to the wider one, and to it wherever none matches (business.project.in_context_or_wider; a dataset's `least`, 1 by default; 2026-12-07, before, done by hand in prospecting and no forecast where none matched).
- Contexts read from the trace at a step (load, the agent's day) are passed to an offer, filtered with that fallback or weighted against the wider context at h / (h + k) (business.project.weighted, mix); an agent's own forecast and a contract's in Elig(j) are the same weighting.
- Mixed rather than filtered (mixed-contexts.txt: everyone's records mixed with those sharing the value at
  h / (h + 20)): a strong context gains as filtered (Moodle's weekday 58% either way, the loans' hour 57% mixed, 59% filtered, 67% without), a weak one still loses.
- A categorical descriptor whose value has no past: forecast without it (simulation/hooks.descriptor_fallback), used by the blueprint proofs and new_descriptors.

## Gaps the tests report

What the model does not do, and the tests that stand in for it, each saying so in its docstring:

- Progress within a step (telemetry.py, bpic2012's handovers): the model reads no progress inside a step; the press's rate, the infusions' volume and the time still to come after a session are comparators built in the test.
- The plan scaled step by step (dslib_construction earned_schedule, "the plan inside the model"): each step's ratio of actual to planned drawn from the other projects, as the model's resampling would draw a ratio metric, but no ratio is a metric of the trace, so it is computed in the test.
- The project's own record carried forward as a performance factor (own_record.py, unfolding's "adjusted"): a comparator applied after the model, as earned value scales a plan; the model's own way is the record as a context (own_record_context.py).
- Steps running long together (correlated.py, jobs.py's "together"): an extension the model does not make.
- Teams (teams.py): a contract binds one agent, so the team-size forecast is a comparator.
- An earlier step's agent as a context for later steps (downstream.py's forecast): the weighting mirrors the model's by hand.
- Forecasting extensions (next_nodes.py, added_downstream.py): the model forecasts no further selection, so like projects' mean stands in.
- A step scaled to other steps' work (dslib_it level_of_effort): the model's metric dependencies are within a step.
- Product lags (lags.py): a product's own time between steps (a screed drying) is not accumulated; the other houses' median gap is a comparator.
- Criteria (floors.py, floors_known.py, allocation.py, contracts.py's floor): the thresholds are the tests', an implementation's choice; exposure, the agents' forecasts and their weighting are the model's (simulation/agent_view.py).

The descriptive tests (workers, within_week, integrators, executor_trends, within_agent's described, contention, risk, risk_context, step_spread, downstream) measure against the model's forecast of each project step, leave-one-out (simulation/agent_view.py expected), not a step's median or like cases', so what they find is beyond what the model forecasts. Their unit is the model's, a project step done by one agent; like-case and week cells stay where they are the design (near-random assignment), not the expected value.

## The baseline

- The whole project matched on its descriptors and scaled by its numerical ones, as the steps are; no forecast where no past project matches.
- A floor of 20 matching projects and a widened spread (evaluation.baseline least and widen; baseline-floor.txt): the machine shop 41% to 33%, tablets 5% to 9%, HOT worse. Off.
