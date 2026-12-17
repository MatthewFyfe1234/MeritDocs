# SPD2 implementation choices

How the code implements what the paper leaves open, chiefly fit(R), the forecast's fit over the past projects' points, and how the tests score it. None of these changes the paper's definitions. Each entry: what the code does by default, what was tried, and the result. Switches are in simulation/fit_trials.py, a copy of the model's forecast swapped in only while a trial runs, so business/ holds the model alone (all switches off, it forecasts exactly as the model does); trials in simulation/, outputs in each dataset's prospectingclaude/. "Open" marks a choice still to make.

## Measures

- Typical error, the median of |actual - forecast| / forecast at r 0.5 (simulation/scoring.py): a forecast above the actual is at most 100% off, one below any amount, so it favours forecasts that run high.
- Ratio error beside it (scoring.ratio_error; 2026-11-29): exp(median |log(actual / forecast)|) - 1, over and under alike. In every main table; rescored from the saved evaluations (simulation/rescore.py, rescore.txt). Verdicts stand; the mines' hours fall further behind (59% against 45%, the model's median above the actual for 73%). Open: which is the headline measure.
- Pinball loss on the log scale, a proper score (scoring.pinball), in proper-scores.txt.
- Whole-project headlines with contexts off: a later step's context is unknown at the start (Moodle, the permits). Open: score contexts at the step, forecast once ready, in evaluation.py and placebo.py.

## The fit, by default

- Categorical descriptors separate the points (only matching past projects count); numerical ones and node counts scale them by least squares; inputs that add nothing are left out (independent).
- The spread: the fit's residuals, resampled. Too few points for the fit: the matching values resampled unscaled. No matching point: no forecast, or the given forecast where there is one.
- Each step and metric draws from its own seed, so like-sized steps' samples do not move together when summed.
- A categorical metric: the matching values mixed with the step's base rate at h / (h + 20) (BASE_RATE_K).
- Samples below zero: 2-12% of step samples on most datasets, up to half at some steps (DSLIB IT's kick-off 52% and test preparation 32% on the recut, 18.5% of its step samples overall; MSHA's abatement 34%, the permits' review 25%); medians below zero scored as misses (MSHA 38 of 590 steps, the permits 30 of 539); no project total below zero (negative-samples.txt). Open: clamp at zero, or a fit that cannot go below it.

## Trials of the fit

| Trial | Switch | Result |
|---|---|---|
| Log fit | LOG_FIT | On the evaluation's own sample (rerun 2026-12-01; before, 300 projects): level on the mines' days (16%), tablets (5%), blueprint proofs (96%), Moodle (60%); the loans 67% to 64%, the machine shop 35% to 37%; DSLIB construction's duration worse, 8% to 10%, and DSLIB IT's 31% to 33% (both rerun on the recut of 2026-12-02); does not reach the mines' negatives (log-fit-trial.txt) |
| Widen the spread where few points fit | WIDEN | No gain on the model anywhere (DSLIB construction level); DSLIB IT worse, 31% to 33% (recut); the blueprint proofs' baseline worse, 418% to 473% ratio error (fit-variants.txt) |
| Mix in the whole step, h / (h + 20) | SHRINK_K | Outbreaks 56% to 50%, all 500 forecast, 0.41 to 0.27 over at r 0.8; tablets 5% to 7%, DSLIB IT 31% to 59%, DSLIB construction 4% to 27% (recut), machine shop 33% to 35%, blueprint proofs' ratio error 394% to 410%; loans, mines, Moodle unchanged (fit-variants.txt) |
| The whole step only where nothing matches | STEP_FALLBACK | Every project forecast (outbreaks 500 not 342, tablets 500 not 468); no change on those forecast before, DSLIB IT and the blueprint proofs included (fit-fallback.txt) |
| Ratio scaling where too few points fit | RATIO_FALLBACK | DSLIB IT 31% to 36% (ratio error 43% to 41%, 0.13 over at r 0.8 either way; recut of 2026-12-02; on the fourteen before, 29% to 27%); DSLIB construction, machine shop, outbreaks, blueprint proofs, Moodle unchanged (fit-ratio.txt) |
| Robust fit (Huber) | ROBUST | Outbreaks 56% to 53%, machine shop 33% to 32%; DSLIB IT level (31%, ratio error 43% to 46%; recut); rest unchanged, DSLIB construction (4% to 5%), blueprint proofs and Moodle included (fit-robust.txt) |
| Recent projects weighted, half-life two fold blocks | RECENCY | Worse or mixed: permits 98% to 117%, courts 57% to 60%, outbreaks 56% to 63% (ratio error 97% to 87%); blueprint proofs' ratio error 394% to 377%, typical level; loans, Moodle, mines level (fit-recency.txt) |
| Ridge, each input shrunk in units of its spread (lambda 1) | RIDGE | DSLIB IT 31% to 30% (ratio error 43% to 41%; recut), with the plan 30%; DSLIB construction 5% to 7%, with the plan 7%, behind ratio scaling with the plan (3%) (combined-graph.txt); machine shop and Moodle level (33%, 60%; fit-ridge.txt) |
| Bagging, the fit refitted on 50 resamples | BAG | DSLIB IT 31% to 32% (ratio error 43% to 48%, 0.07 over at r 0.8, too wide; recut; on the fourteen before, 29% to 20%); DSLIB construction 5% to 4% (0.38 to 0.21 over at r 0.8); with ridge or the plan no better than ratio with the plan (combined-graph.txt); machine shop 33% to 32% (0.21 to 0.19 over at r 0.8), Moodle level (fit-bagging.txt) |
| A project's steps drawn together: a shared factor at the steps' fitted correlation (0.12 DSLIB IT, 0.05 houses), or each sample's deviations from one past project | CORRELATE | The factor changes nothing, so small a correlation; one past project moves DSLIB construction's median, 5% to 3%, not DSLIB IT's (31% to 32%), nor the overrun (0.13, 0.38 over at r 0.8), and adds little to ratio scaling with the plan (3% to 2% on construction) (combined-corr.txt; recut of 2026-12-02) |
| The plan mixed in, the model's share h / (h + M) | simulation/plan_mix.py | DSLIB IT's typical error level (31% to 31-33%), all 16 forecast, 0.13 over at r 0.8 throughout (recut; on the fourteen before, 0.23 to 0.15); DSLIB construction 5% to 3% at M 2, 2% at M 5 (plan-mix.txt) |
| Running steps at least as long as they had run | simulation/running_bound.py | Forward folds: permits 98% to 75%, courts 57% to 47% (ahead of the baseline's 53%), loans 67% to 61%, outbreaks 56% to 50%, calibration better on each; mines' days 16% to 17%, Moodle level (running-bound.txt) |
| Spread calibrated on earlier folds (conformal) | simulation/conformal.py | Model and baseline alike, from the saved forward runs: over at r 0.8 nearer nominal (outbreaks 0.41 to 0.28, permits 0.53 to 0.42, courts 0.40 to 0.31, loans 0.30 to 0.23, mines' hours 0.05 to 0.16; the permits and mines rerun 2026-12-05 on their current runs), typical error a few points better on most; the baseline gains as much, so the gap moves little (conformal.txt). Leave-one-out on the machine shop, on the other orders' errors: the model 33% to 30% (already calibrated, 0.20), the baseline 41% to 42% with 0.31 to 0.21 (conformal-levy.txt) |

Combined on DSLIB IT (simulation/dslib_it/combined.py, ten arms declared in advance): ratio scaling with the plan mixed in at M 2, 31% to 34% on the sixteen (ratio error 43% to 39%), closer on 8 of 15 (p 1.00); the gain on the fourteen before the recut (29% to 20%) does not hold. On DSLIB construction, 5% to 3% on all 24, closer on 17 of 24 (p 0.06); the scaled plan still ahead (2%, 18 of 24).

Combined on the courts and the permits (simulation/forward_combined.py, arms declared in advance): the bound carries it, calibration on top adds nothing (courts 47% bounded, 48% calibrated too; permits 75%, 78%), the fallback nothing (every project matched). Against the baseline calibrated alike, project by project on ratio error: the courts closer on 209 of 377 (p 0.04, ratio error level, 64% against 63%), the permits 261 of 460 (p 0.004, 117% against 145%). Given running projects as a lower bound too (simulation/baseline_bound.py), the baseline closes the courts' gap (50% against the bounded model's 47%, closer in 186 cases against 172, p 0.49) but not the permits' (80% against 68%, the model closer in 255 against 192, p 0.003; rerun 2026-12-16), and the outbreaks' too (67% against 52% typical, but closer in only 121 against 110, p 0.51: level outbreak by outbreak); the mines level, the loans' baseline ahead, Moodle unmoved by the bound.

These are chosen per domain on implementation, by what the domain has rather than by which scored best on a small sample: a plan, the plan mixed in; few projects, ratio scaling; long-running work forecast forward, the bound; calibration where the spread runs off nominal; the whole step where nothing matches.

Chosen per domain, each dataset's combination fixed before any ran (simulation/per_domain.py, per-domain.txt; the baseline calibrated wherever the model is). Where the bound is chosen, the model's past holds the steps still running and the baseline's does not, so the column against the baseline favours the model; with both bounded, see the paragraph above and each dataset's baseline-bound.txt (the outbreaks then level, closer in 121 against 110, p 0.51; the permits still ahead, 255 against 192, p 0.003). Ratio error, model as is / chosen / baseline; project by project, the chosen model against the model as it is and against the baseline:

| Dataset | Chosen | Ratio error | Against as is | Against baseline |
|---|---|---|---|---|
| Permits | bound, calibrate, fallback | 164% / 117% / 145% | 309-151, p < 0.001 | 261-199, p 0.004 |
| Courts | bound, calibrate, fallback | 77% / 64% / 63% | 225-153, p < 0.001 | 209-168, p 0.04 |
| Outbreaks | bound, calibrate, fallback | 97% / 77% / 143%; all 500 forecast, not 342 | 131-105, p 0.10 | 142-99, p 0.007 |
| Mines' hours | calibrate | 59% / 51% / 47% | 266-156, p < 0.001 | 236-258, p 0.35 |
| DSLIB IT | ratio, plan, fallback | 43% / 40% / none | 8-7, p 1.00 | |
| DSLIB construction | ratio, plan | 5% / 3% / 14% | 10-5, p 0.30 | 10-5, p 0.30 |
| HOT | calibrate, fallback | 177% / 172% / 1775%; all 500 forecast, not 50 | 7-9 | 46-4, p < 0.001 |
| Blueprint proofs | bound, calibrate | 394% / 369% / 459% | 157-187, p 0.12 | 178-166, p 0.55 |
| Loans | bound | 99% / 98% / 87% (typical 67% to 61%) | 249-247 | 217-282, p 0.004 (behind) |
| Moodle, mines' days | bound | level (Moodle 105% / 105% / 111%) | level (Moodle 235-229, p 0.82) | Moodle ahead (284-216, p 0.003), mines level |
| Machine shop, tablets | fallback | level, every project forecast | | |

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
