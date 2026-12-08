# Avian influenza outbreaks (WAHIS): forecasting results

Days from an outbreak's start to its end. Forward folds of six months by the outbreak's start, 2017 to 2024, 500
outbreaks tested in all, each forecast from the records ended before its half-year (so a past holding only the
outbreaks resolved by then). Typical
error: the median of |actual - forecast| / forecast at r 0.5. Over: the share over the forecast at r, against 1 - r.
Full output in evaluation-days.json in prospectingclaude/.

## Whole project, against the whole-project baseline

| | Model | Baseline |
|---|---|---|
| Typical error | 56% | 81% |
| Ratio error (over and under alike) | 97% | 115% |
| Over at r 0.5 (nominal 0.50) | 0.56 | 0.69 |
| Over at r 0.8 (nominal 0.20) | 0.41 | 0.56 |
| Over at r 0.9 (nominal 0.10) | 0.33 | 0.49 |

Model and baseline on the 263 outbreaks both forecast (the model 342 of 500).

On every outbreak, no sample (evaluation-days-every.json, the 5,247 both forecast, the model 7,088 of 9,366): 76%
against 100%, ratio error 123% against 163%, over at r 0.8 0.50 against 0.61. Both are further off than on the
sample, the model's lead the same.

Baseline forecast, each step from its own past records alone (no descriptors or context), accumulated along the
process (descriptors-off-days.json, 500 outbreaks): 88%, over at r 0.8 0.24.

With the past only the outbreaks resolved before each half-year, both run under often, the baseline most.

## Steps, against the plain median of the step's past records

| Step | n | Model / plain | Over at r 0.5 / 0.8 |
|---|---|---|---|
| Resolve, the outbreak's days | 500 | 59% / 89% | 0.56 / 0.42 |
| The measures (cull, dispose, disinfect, zone and the rest) | 69 to 2,546 each | untimed placeholders: no forecast | |

## Context

The month an outbreak began, for resolving it: worse, 64% against 59% without and 0.49 over at r 0.8 against 0.42,
on the same 342 outbreaks; too few outbreaks a month, the country and species matching lost. Left out of
dataset.json.

Load (how many outbreaks were open then) and the last 180 days only, with the fallback (wahis-contexts.txt, rerun),
on the 258 outbreaks every run forecast: load 64% (0.45 over at r 0.8), the last 180 days 70% (0.42), against 54%
(0.41): both worse.

The window (window.txt): forecast leave-one-out, both are calibrated (0.17 and 0.20 over at r 0.8) and the whole
outbreak is ahead, 25% against the model's 33%, where forward the model leads (56% against 81%): forward, a past of
the outbreaks resolved quickly misleads the whole-outbreak forecast most. Why it leads leave-one-out
(wahis-measures.txt, 486 outbreaks): the baseline matches each outbreak on its measures (culling, disposal, zoning and
the rest), decided as the outbreak goes; on the outbreak node alone, what is known when it is found, it is 32%
against the model's 33%. Four of its five points were the later measures.

Forecasting during progress (unfolding-days-paired.txt, unfolding-days-paired-others.txt, rerun 2026-11-27): not
meaningful here. The measures are untimed, each recorded at 0 days on the outbreak's start, and all its days on
resolving it, so a checkpoint "after k steps" is after k zero-length records, ordered by name, with every day still to
come; forward the checks flag it (the model infinitely off once its remaining steps are zero-length measures, the
whole outbreak never exceeded). Leave-one-out the whole outbreak given the days spent is closer after one and two
steps (221 against 154, 216 against 157), but on the same artefact. Not to be cited.

A job's steps added up (jobs-days.txt, rerun 2026-11-27 with the jobs reworked): not meaningful for the same reason.
Every measure's days are 0 and only resolving is timed, so a job of measures totals 0 against forecasts of 0; the
scores read 0.50 over at every r and an unbounded error.

## Executors

Not tested: the agent is a country's whole veterinary service.

## Transfer

A country forecast from the other countries' outbreaks, against its own (k of its own, 200 tested;
transfer-country.txt, rerun 2026-11-27, steps). Typical error (over at r 0.8).

| Country | Outbreaks | k | Other countries | Its own |
|---|---|---|---|---|
| Italy | 487 | 10 / 100 / 287 | 60% (0.00) / 76% / 75% | 36% (0.04) / 48% / 45% |
| Poland | 414 | 10 / 100 / 214 | 32% (0.06) / 28% / 30% | 70% (0.11) / 30% / 28% |
| Canada | 326 | 10 / 100 / 126 | 37% (0.01) / 39% / 38% | 37% (0.29) / 37% / 36% |

Mixed: Poland is forecast better from the others with few of its own, Italy worse, Canada level; the others' forecasts
are too wide (0.00-0.06 over at r 0.8).

## Further tests

### Running steps as at least this long

Each step running at a half-year's start entered its past at least as long as it had run, its value drawn from the
step's ended values that long or longer (simulation/running_bound.py, running-bound.txt), on the 263 outbreaks both
forecast: the model 56% to 50% (ratio error 97% to 83%, 0.41 to 0.33 over at r 0.8) against the baseline's 81%.
With calibration on earlier folds and the whole step where nothing matches as well (per-domain.txt, arms declared in
advance): all 500 outbreaks forecast, 53% (ratio error 77%, 0.22 over at r 0.8) against the baseline calibrated
alike, 67% (143%, 0.25); closer than it in 142 outbreaks against 99 (p 0.007). Given running outbreaks as a lower bound
too (simulation/baseline_bound.py, baseline-bound.txt), the baseline reaches 66% (ratio error 103%, 0.39 over at r
0.8) against the bounded model's 50% (83%, 0.33), the model closer in 130 outbreaks against 101 (p 0.07): the lead
mostly holds on equal terms.

### Each context with and without the descriptors

Each context with and without the descriptors (coupled-days.txt, on the 342 outbreaks every run forecast): none 89%,
the month 89%, the reporter 50%; the descriptors 59%, with the month 64% (0.49 over at r 0.8), with the reporter 59%.
The reporter is fixed by the country (Cramer's V 1.00): the same information, standing in for it fully, and alone
better than the descriptors here (50% against 59%), likely the descriptors' species and unit splitting the matches
thinner.

### The spread around the forecast

The spread around the forecast (simulation/modality.py, modality.txt; days, log errors leave-one-out on 400
outbreaks): resolution, the one step with 150 or more records above zero, unimodal in every setting.

### Criteria on performance, newcomers set aside and placebos

Floors set at the cut, everything read through the model (floors.txt, 2026-12-07; days, 1 step, 4,000 second-half
reports against the model's forecast, which already reads the kind of outbreak, so floors-like.txt is the same): the
r 0.8 floor admits 1.03 times the forecast and 0.36 over its r 0.8, against 1.85 and 0.47, within chance (18 placebo
draws of 50 as high, -0.33 to +0.40 resampling 14 and 13 reporters); too few reporters for the level floor. The
experience floor admits the slower (1.28 and 0.42 against 0.60 and 0.11), within chance too (47 draws).

### Deviations, the certain overruns set aside

Half an outbreak's steps done (claims.txt; 224, 45% overrunning): a flag raised on 6%, every one already past the
whole's r 0.8; the rest raise none.

### Allocation, contracts and attribution

The top pick by the model's forecast in each eligible reporter's context did none of the 879 jobs scored
(allocation.txt, 2026-12-07). Contracts identical either way (contracts-eligible.txt,
-floor5). Within the week and like outbreaks no cell has two agents (within-week.txt).

### Checks on chance (2026-12-05)

Criteria (floors.txt, 2026-12-07): the r 0.8 floor +0.10 in overruns, 18 placebo draws of 50 as high, -0.33 to +0.40
resampling 14 and 13 reporters, not shown; the experience floor -0.30 (47 draws), none. Against the model's forecast,
which reads the kind of outbreak, the gap before (+0.20 and +0.18) is gone: the floor picked the kind of outbreak.

## Reading

- Forward in time the model beats the baseline (56% against 81%); both run under long outbreaks (0.41 and 0.56 over
  at r 0.8), a past holding only the outbreaks resolved before each half-year. Leave-one-out both are calibrated and
  the baseline leads (25% against 33%), almost all of it from matching on the measures decided later.
- Resolving the outbreak is forecast far better than by the plain median (59% against 89%), from what is known when
  it is found: the country, the kind of unit, the species, the animals at risk and the event's outbreaks before it.
- The measures carry no time of their own: they show the plan each outbreak derives, not its timing.
