# Avian influenza outbreaks (WAHIS): forecasting results

Days from an outbreak's start to its end. Forward folds of six months by the outbreak's start, 2017 to 2024, 500
outbreaks tested in all, each forecast from the records ended before its half-year (so a past holding only the
outbreaks resolved by then). Typical
error: the median of |actual - forecast| / forecast at r 0.5. Over: the share over the forecast at r, against 1 - r.
Full output in evaluation-days.json in prospectingclaude/.

## Whole project, against the whole-project baseline

| | Model | Baseline |
|---|---|---|
| Typical error | 52% | 93% |
| Ratio error (over and under alike) | 91% | 133% |
| Over at r 0.5 (nominal 0.50) | 0.55 | 0.68 |
| Over at r 0.8 (nominal 0.20) | 0.39 | 0.56 |
| Over at r 0.9 (nominal 0.10) | 0.33 | 0.51 |

Run 2026-12-16 on the master of 14 steps, with the outbreaks within 10 km read. This table, the steps and the figures
in this section are from that run; the sections below are from the master before unless dated 2026-12-16. Model and
baseline on the 263 outbreaks both forecast (the model 339 of 500).

Against the master before, on the 339 outbreaks the model forecasts on both: 56% against 58%, 0.40 over at r 0.8
against 0.42, closer in 156 against 119 (p 0.03). The baseline loses by the change (81% before): it needs past
outbreaks like this one whole, and the outbreaks nearby make fewer alike.

On every outbreak, no sample (evaluation-days-every.json, the 5,246 both forecast, the model 6,984 of 9,366): 77%
against 103%, ratio error 121% against 182%, over at r 0.8 0.50 against 0.61. Both are further off than on the
sample, the model still ahead.

Baseline forecast, each step from its own past records alone (no descriptors or context), accumulated along the
process (descriptors-off-days.json, 500 outbreaks): 88%, over at r 0.8 0.24.

With the past only the outbreaks resolved before each half-year, both run under often, the baseline most.

## Steps, against the plain median of the step's past records

| Step | n | Model / plain | Over at r 0.5 / 0.8 |
|---|---|---|---|
| Report the outbreak over, the outbreak's days | 500 | 56% / 88% | 0.54 / 0.40 |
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

Each against itself, neither bounded median closer beyond chance (the model 88 against 85, the baseline 92 against
78). During progress (simulation/bound_paired.py, bound-paired-days.txt) the bound goes against the forecast: after
one to three steps the bounded median further from the actual in 123 against 78, 121 against 73 and 112 against 64
(each p < 0.002), though the typical error falls after one and two (109% to 100%, 120% to 107%) and the share over
at r 0.8 falls (0.62 to 0.54). The forecasts move long, scoring better on a measure divided by the forecast, further
from what happened. Proper scores with both bounded (proper-scores-both.txt): the model ahead on typical error (50%
against 66%) and calibration (0.33 against 0.39); level on pinball loss, log error and the error by the actual.

Under the one rule, capped (baseline-bound-cap.txt, 2026-12-09; see EVIDENCE): the model 52% (0.32 over at r 0.8)
against the baseline's 70% (0.41), closer in 141 against 91 (p 0.001), pinball 0.68 against 1.00 (the interval
clear of zero). During progress the cap does not take away the harm: further than as is after one to three steps
(123 against 68, 120 against 64, 106 against 60, each p < 0.001), the Kaplan-Meier fill alike. The past settled
(settled.txt, 212 outbreaks): 0.44 to 0.42 over at r 0.8, the model 55% against 71%, closer in 118 against 81.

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

Floors set at the cut, everything read through the model (floors.txt, rerun 2026-12-16, kept to the dataset's
years; days, 1 step, 4,000 second-half reports against the model's forecast, which already reads the kind of
outbreak, so floors-like.txt is the same): the r 0.8 floor admits 1.02 times the forecast and 0.35 over its r 0.8,
against 3.64 and 0.62, within chance (12 placebo draws of 50 as high, -0.23 to +0.48 resampling reporters); too few
reporters for the level floor. The experience floor admits the slower (1.53 and 0.51 against 0.53 and 0.10), within
chance too (47 draws).

### Deviations, the certain overruns set aside

Half an outbreak's steps done (claims.txt, rerun 2026-12-17; 339, 40% overrunning): a flag raised on 1%, every one
already past the whole's r 0.8; the rest raise none.

### Allocation, contracts and attribution

The top pick by the model's forecast in each eligible reporter's context did none of the 879 jobs scored
(allocation.txt, 2026-12-07). Contracts identical either way (contracts-eligible.txt,
-floor5). Within the week and like outbreaks no cell has two agents (within-week.txt).

### Checks on chance (2026-12-05)

Criteria (floors.txt, rerun 2026-12-16): the r 0.8 floor +0.27 in overruns, 12 placebo draws of 50 as high, -0.23 to
+0.48 resampling reporters, not shown; the experience floor -0.41 (47 draws), none. Against the model's forecast,
which reads the kind of outbreak, the gap before (+0.20 and +0.18) is gone: the floor picked the kind of outbreak.
Against the reporter's own forecast the same (+0.27 and -0.41), the reporter being the country, already a
descriptor.

### Running steps counted in the other forward tests

The outbreaks running at each cut counted at least as long as they had run (simulation/running_bound.py, 2026-12-08):

- During progress (unfolding-days-paired-bounded.txt): after one measure 126% to 106%, 0.67 to 0.56 over at r 0.8;
  after two 131% to 118% (0.67 to 0.57); after three 150% to 154% (0.64 to 0.59).
- The learning curve forward, at the full past (learning-curve-bounded.txt): 52% to 48%, 0.33 to 0.35.
- Floors (floors-bounded.txt): the experience floor -0.12 (from -0.30), the r 0.8 floor +0.03; none beyond chance.

### Drift and the year

Each outbreak against the model's forecast of it, leave-one-out with its descriptors (drift.txt "forecast", 3,948
outbreaks): the year's rank correlation -0.02 (-0.06 to +0.02), against +0.06 on the median; the yearly swings are
the mix of outbreaks. The start year as a numerical input to the fit, with the running outbreaks counted
(fit-year-bounded.txt, 263 outbreaks): 50% to 66%, 0.33 to 0.36 over at r 0.8; its placebo, the years shuffled, 50%
and 0.32. The year makes the forecast worse.

### Less history needed, with every categorical descriptor

Country, species and unit are read already (learning-curve-bounded-cap-categorical.txt, 2026-12-09), so the run is
the forward learning curve with the running steps capped. From 10: the model forecasts 103 of 400, the reference
class 25; on the 25, both 100% (0.74 over at r 0.8), as before. From all: the model 192 of 200, the reference class
89; on the 89, 47% (0.28) against 53% (0.26).

### Supporting tests run 2026-12-16

On the master of 14 steps with the outbreaks nearby read; these replace the figures for the same tests above.

| Test | Before | After |
|---|---|---|
| Leave-one-out, model / baseline (window.txt) | 33% / 25% | 29% / 24%, calibrated (0.17, 0.20) |
| Both with running steps counted (baseline-bound.txt) | 50% / 66% | 52% / 67%; closer in 121 against 110, level outbreak by outbreak |
| The same, capped (baseline-bound-cap.txt) | 52% / 70%; closer in 141 against 91 | 56% / 69%; 132 against 99 (p 0.04) |
| Against a regression on the whole outbreak (flat-baseline.txt) | 59% / 52%, behind | 56% / 52%; closer in 170 against 169, level |
| Past of finished outbreaks only (finished-only.txt) | 96% / 118% | 97% / 117% |
| Numerical descriptors only (descriptors-kinds.txt) | 88% | 90%: the country and species carry the forecast |
| Load (wahis-contexts.txt, 339 outbreaks; rerun 2026-12-17) | 60% | 64%, worse than none (55%) |
| The year as a context, steps bounded (fit-year-bounded.txt) | 66% against 50% without | 66% against 52% |
| History needed, 1,000 past outbreaks (learning-curve.txt) | 36% / 28% | 35% / 31% |
| A service's level between halves (risk-model.txt) | -0.17 | -0.13: none, the country being read |
| Italy from other countries (transfer-country.txt) | pooled steps 60-76% | 64-75%, its own cases better from 10 on |
| Poland from other countries | 28-32%, better than its own 70% at 10 | 62-82%, no better than its own at 10 (87%) and far worse after (28-43%): the gain from others is lost |
| Canada from other countries | 37% each | 36-46%, the same as its own throughout |
| Running steps counted, uncapped (running-bound.txt) | model 56% to 50%, 0.41 to 0.33 over at r 0.8 | 52% either way, 0.39 to 0.32: calibration only |
| With calibration and the fallback (per-domain.txt), model / baseline calibrated | 53% / 67%; closer in 142 against 99 | 52% / 71%; 141 against 101 (p 0.01) |
| The past settled (settled.txt) | 55% / 71%; 118 against 81 (p 0.01) | 56% / 73%; 113 against 85 (p 0.05) |
| Pinball loss as is, model / baseline (proper-scores.txt) | 0.96 / 1.13 | 1.01 / 1.59, clear of chance |
| During progress, leave-one-out (unfolding-days-paired-others.txt) | baseline closer after one and two steps, level after three | baseline closer after each of the first three (p 0.002 to 0.03) |
| The baseline on the outbreak node alone (wahis-measures.txt) | 32% against the model's 33% | 30% against 31%: level, so its lead is the measures decided later |
| Every categorical descriptor, capped, forward from the whole past (learning-curve-bounded-cap-categorical.txt) | 47% / 53% | 46% / 44%, on 89 outbreaks |
| Each outbreak against its forecast, by year (drift.txt) | rank correlation -0.02 | -0.03 (-0.06 to +0.00): no drift to speak of |

Unchanged, nothing shown: floors, allocation (the top pick never did the job), contracts over the eligible agents. A
steadier service at the cut is no steadier after it (risk-model.txt, rerun 2026-12-16, -0.04).

### How far the outbreaks follow each arc

Of the outbreaks holding an arc's source measure, the share holding its target too, with no measure between
(arc-use.txt, 2026-12-16, all 10,756). The arcs citing EU 2020/687: disposal to cleaning 98%, the zone to surveillance
within it 93% and to movement control 90%, tracing to surveillance 89%, confirmation to culling 75%, culling to
disposal 67%, confirmation to the zone 63%, surveillance within to surveillance outside 61%, confirmation to tracing
59%, to quarantine 34%. Where the target is skipped the product passes on past it, as the master allows (culling's
to cleaning in 2,592 outbreaks, confirmation's past tracing in 1,811). Every arc has 189 outbreaks or more.

Against the order the arcs citing a rule set (order-wahis.txt, 2026-12-16): not testable, as all of an outbreak's
measures are reported on one day, so no target can begin before its source.

### Times against the protocols' periods

The outbreak's days against the least wait its protocol sets before the zones can be lifted (rule-periods.txt, run
2026-12-16; countries with 100 outbreaks or more). The days run from the outbreak's start, before the culling and
cleaning the wait counts from, so a shorter outbreak cannot have kept to it.

| Protocol, least days | Country | Outbreaks | Closed sooner | Median days |
|---|---|---|---|---|
| EU, 30 | all | 5,419 | 40% | 38 |
| | Germany | 435 | 1% | 37 |
| | United Kingdom | 308 | 2% | 87 |
| | France | 2,037 | 9% | 103 |
| | Netherlands | 115 | 11% | 46 |
| | Poland | 499 | 36% | 36 |
| | Czechia | 101 | 44% | 34 |
| | Bulgaria | 110 | 70% | 12 |
| | Italy | 508 | 91% | 12 |
| | Hungary | 1,076 | 100% | 4 |
| Canada, 28 | | 445 | 34% | 34 |
| USA, 14 | | 1,388 | 4% | 80 |

So the end a country reports is not one event: near the zones' lifting for Germany, the United Kingdom, France and
the USA, and something earlier, perhaps the culling done, for Hungary, Italy and most of Bulgaria; Poland and Czechia
report both. The model reads the country, so a forecast is made among like reports, but the days do not compare
countries' speed.

### The outbreaks nearby and the protocol, as descriptors

The master with and without the outbreaks nearby, and without the protocol (new-descriptors.txt, 2026-12-17,
leave-one-out on 500, the 489 every arm forecast): without the outbreaks nearby the model 33% against the baseline's
28%; with them 31% against 27%; with them but without the protocol 32% against 27%; 0.19 over at r 0.8 in each. The
outbreaks nearby gain two points and the protocol one, too little to close the baseline's lead leave-one-out.

### The time of day

The weekday and month each measure became ready, as context against a placebo run alike (tally.txt, 2026-12-17):
only the outbreak's end scored, the other measures reported on the outbreak's first day; there the placebos ahead of
both. Nothing shown.

## Reading

- Forward in time the model beats the baseline (52% against 93%); both run under long outbreaks (0.39 and 0.56 over
  at r 0.8), a past holding only the outbreaks resolved before each half-year. Leave-one-out both are calibrated and
  the baseline leads (24% against 29%), from matching on the measures decided later: on what is known when the outbreak
  is found, level (30% against 31%).
- Resolving the outbreak is forecast far better than by the plain median (56% against 88%), from what is known when
  it is found: the country, the kind of unit, the species, the animals at risk, the event's outbreaks before it and
  the outbreaks near it.
- The measures carry no time of their own: they show the plan each outbreak derives, not its timing.
- An outbreak's end means different things by country: 40% of those under EU rules end sooner than the rules allow,
  all of Hungary's.
