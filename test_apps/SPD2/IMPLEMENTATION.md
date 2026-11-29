# SPD2 implementation choices

How the code implements what the paper leaves open, chiefly fit(R), the forecast's fit over the past projects' points, and how the tests score it. None of these changes the paper's definitions. Each entry: what the code does by default, what was tried, and the result. Switches are in simulation/fit_trials.py, a copy of the model's forecast swapped in only while a trial runs, so business/ holds the model alone (all switches off, it forecasts exactly as the model does); trials in simulation/, outputs in each dataset's prospectingclaude/. "Open" marks a choice still to make.

## Measures

- Typical error, the median of |actual - forecast| / forecast at r 0.5 (simulation/scoring.py): a forecast above the actual is at most 100% off, one below any amount, so it favours forecasts that run high.
- Ratio error beside it (scoring.ratio_error; 2026-11-29): exp(median |log(actual / forecast)|) - 1, over and under alike. In every main table; rescored from the saved evaluations (simulation/rescore.py, rescore.txt). Verdicts stand; MIMIC, level on the typical error, moves two points ahead (50% against 52%), the mines' hours fall further behind (59% against 45%, the model's median above the actual for 73%). Open: which is the headline measure.
- Pinball loss on the log scale, a proper score (scoring.pinball), in proper-scores.txt.
- Whole-project headlines with contexts off: a later step's context is unknown at the start (Moodle, the permits, MIMIC). Open: score contexts at the step, forecast once ready, in evaluation.py and placebo.py.

## The fit, by default

- Categorical descriptors separate the points (only matching past projects count); numerical ones and node counts scale them by least squares; inputs that add nothing are left out (independent).
- The spread: the fit's residuals, resampled. Too few points for the fit: the matching values resampled unscaled. No matching point: no forecast, or the given forecast where there is one.
- Each step and metric draws from its own seed, so like-sized steps' samples do not move together when summed.
- A categorical metric: the matching values mixed with the step's base rate at h / (h + 20) (BASE_RATE_K).
- Samples below zero: 2-12% of step samples on most datasets, up to a third at some steps (MSHA's abatement 34%, the permits' review 25%, DSLIB IT's test execution 27%); medians below zero scored as misses (MSHA 38 of 590 steps, the permits 30 of 539); no project total below zero (negative-samples.txt). Open: clamp at zero, or a fit that cannot go below it.

## Trials of the fit

| Trial | Switch | Result |
|---|---|---|
| Log fit | LOG_FIT | Level on five datasets (the loans 63% against 62%, the mines, the machine shop, tablets, houses); does not reach the mines' negatives (log-fit-trial.txt) |
| Widen the spread where few points fit | WIDEN | No gain on the model anywhere; DSLIB IT worse, 28% to 39% (fit-variants.txt) |
| Mix in the whole step, h / (h + 20) | SHRINK_K | Outbreaks 56% to 50%, all 500 forecast, 0.41 to 0.27 over at r 0.8; tablets 5% to 7%, DSLIB IT 28% to 47%, machine shop 33% to 35%; loans, mines, Moodle unchanged (fit-variants.txt) |
| The whole step only where nothing matches | STEP_FALLBACK | Every project forecast (outbreaks 500 not 342, tablets 500 not 468); no change on those forecast before (fit-fallback.txt) |
| Ratio scaling where too few points fit | RATIO_FALLBACK | DSLIB IT 28% to 20% (ratio error 40% to 26%, 0.23 to 0.15 over at r 0.8); houses, machine shop, outbreaks, blueprint proofs unchanged (fit-ratio.txt) |
| Robust fit (Huber) | ROBUST | Outbreaks 56% to 53%, machine shop 33% to 32%; DSLIB IT's ratio error 40% to 35% but 0.31 over at r 0.8; rest unchanged (fit-robust.txt) |
| Recent projects weighted, half-life two fold blocks | RECENCY | Worse or mixed: permits 98% to 117%, courts 57% to 60%, outbreaks 56% to 63% (ratio error 97% to 87%); loans, Moodle, mines level (fit-recency.txt) |
| Ridge, each input shrunk in units of its spread (lambda 1) | RIDGE | DSLIB IT 28% to 32% (ratio error 40% to 33%, 0.31 over at r 0.8); houses level; with the plan 25% and 4%, behind ratio scaling with the plan (combined-graph.txt) |
| Bagging, the fit refitted on 50 resamples | BAG | DSLIB IT 28% to 20% (ratio error 40% to 20%) but 0.08 over at r 0.8, too wide, and 34% once calibrated; houses 5% to 6%; with ridge or the plan no better than ratio with the plan (combined-graph.txt) |
| A project's steps drawn together: a shared factor at the steps' fitted correlation (0.12 DSLIB IT, 0.05 houses), or each sample's deviations from one past project | CORRELATE | The factor changes nothing, so small a correlation; one past project moves the median, DSLIB IT 28% to 26% (ratio error 40% to 35%), houses 5% to 3%, but not the overrun (0.23, 0.31 over at r 0.8), and adds nothing to ratio scaling with the plan (combined-corr.txt) |
| The plan mixed in, the model's share h / (h + M) | simulation/plan_mix.py | DSLIB IT 28% to 25% at M 2 (all 14 forecast; 0.15 over at r 0.8, 0.08 at M 5); houses 5% to 3% at M 5 (plan-mix.txt) |
| Running steps at least as long as they had run | simulation/running_bound.py | Forward folds: permits 98% to 75%, courts 57% to 47% (ahead of the baseline's 53%), loans 67% to 61%, outbreaks 56% to 50%, calibration better on each; mines' days 16% to 17%, Moodle level (running-bound.txt) |
| Spread calibrated on earlier folds (conformal) | simulation/conformal.py | Model and baseline alike, from the saved forward runs: over at r 0.8 nearer nominal (outbreaks 0.41 to 0.28, permits 0.54 to 0.41, courts 0.40 to 0.31, loans 0.30 to 0.23, mines' hours 0.09 to 0.15), typical error a few points better on most; the baseline gains as much, so the gap moves little (conformal.txt). Leave-one-out on the machine shop, on the other orders' errors: the model 33% to 30% (already calibrated, 0.20), the baseline 41% to 42% with 0.31 to 0.21 (conformal-levy.txt) |

Combined on DSLIB IT (simulation/dslib_it/combined.py, ten arms declared in advance): ratio scaling with the plan mixed in at M 2, 28% to 19% (ratio error 40% to 23%); project by project closer on 7 of 13, so not yet clear. On the houses, 5% to 4%, closer on 12 of 16 (p 0.08); the scaled plan still ahead (2%) until the forecast is calibrated on the other houses' errors (2%).

Combined on the courts and the permits (simulation/forward_combined.py, arms declared in advance): the bound carries it, calibration on top adds nothing (courts 47% bounded, 48% calibrated too; permits 75%, 78%), the fallback nothing (every project matched). Against the baseline calibrated alike, project by project on ratio error: the courts closer on 209 of 377 (p 0.04, ratio error level, 64% against 63%), the permits 261 of 460 (p 0.004, 117% against 145%). The baseline learns from finished projects only, so it cannot take running ones as a lower bound; part of the lead is the steps' use of partial records.

These are chosen per domain on implementation, by what the domain has rather than by which scored best on a small sample: a plan, the plan mixed in; few projects, ratio scaling; long-running work forecast forward, the bound; calibration where the spread runs off nominal; the whole step where nothing matches.

Chosen per domain, each dataset's combination fixed before any ran (simulation/per_domain.py, per-domain.txt; the baseline calibrated wherever the model is). Ratio error, model as is / chosen / baseline; project by project, the chosen model against the model as it is and against the baseline:

| Dataset | Chosen | Ratio error | Against as is | Against baseline |
|---|---|---|---|---|
| Permits | bound, calibrate, fallback | 164% / 117% / 145% | 309-151, p < 0.001 | 261-199, p 0.004 |
| Courts | bound, calibrate, fallback | 77% / 64% / 63% | 225-153, p < 0.001 | 209-168, p 0.04 |
| Outbreaks | bound, calibrate, fallback | 97% / 77% / 143%; all 500 forecast, not 342 | 131-105, p 0.10 | 142-99, p 0.007 |
| Mines' hours | calibrate | 59% / 51% / 47% | 266-156, p < 0.001 | 236-258, p 0.35 |
| DSLIB IT | ratio, plan, fallback | 40% / 23% / none | 7-6, p 1.00 | |
| Houses | ratio, plan | 5% / 4% / 7% | 8-3, p 0.23 | 5-6, p 1.00 |
| HOT | calibrate, fallback | 177% / 172% / 1775%; all 500 forecast, not 50 | 7-9 | 46-4, p < 0.001 |
| Blueprint proofs | bound, calibrate | 394% / 369% / 459% | 157-187, p 0.12 | 178-166, p 0.55 |
| Loans | bound | 99% / 98% / 87% (typical 67% to 61%) | 249-247 | 217-282, p 0.004 (behind) |
| Moodle, mines' days | bound | level | level | Moodle ahead, mines level |
| Machine shop, tablets | fallback | level, every project forecast | | |

Running steps bound below, conformal calibration and the plan mix gain most; ratio scaling for DSLIB IT; the whole step where nothing matches costs nothing. Decided (2026-11-29): the model stays as it is; these are examples of conventional techniques an implementation can choose per domain, chiefly the combination on DSLIB IT.

## Contexts and agents

- A context with fewer than 20 past projects sharing its value falls back to none: done by hand in prospecting. Open: build into evaluation.py and placebo.py, with runs compared on the projects all of them forecast.
- Mixed rather than filtered (mixed-contexts.txt: everyone's records mixed with those sharing the value at
  h / (h + 20)): a strong context gains as filtered (Moodle's weekday 58% either way, the loans' hour 57% mixed, 59% filtered, 67% without), a weak one still loses.
- A categorical descriptor whose value has no past: forecast without it (simulation/hooks.descriptor_fallback), used by the blueprint proofs and new_descriptors.

## The baseline

- The whole project matched on its descriptors and scaled by its numerical ones, as the steps are; no forecast where no past project matches.
- A floor of 20 matching projects and a widened spread (evaluation.baseline least and widen; baseline-floor.txt): the machine shop 41% to 33%, tablets 5% to 9%, HOT worse. Off.
