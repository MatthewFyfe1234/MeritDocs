# Avian influenza outbreaks (WAHIS): forecasting results

Days from an outbreak's start to its end, on the master of 14 steps, with the outbreaks within 10 km read. Forward
folds of six months by the outbreak's start, 2017 to 2024, 500 outbreaks tested in all, each forecast from the records
ended before its half-year (so a past holding only the outbreaks resolved by then). Typical error: the median of
|actual - forecast| / forecast at r 0.5. Over: the share over the forecast at r, against 1 - r. Figures are from the
runs of 2026-12-16 and 17. Outputs are in prospectingclaude/, or in data/prospectingclaude/ where one file holds every
source.

## Whole project, against the whole-project baseline

| | Model | Baseline |
|---|---|---|
| Typical error | 52% | 93% |
| Ratio error (over and under alike) | 91% | 133% |
| Over at r 0.5 (nominal 0.50) | 0.55 | 0.68 |
| Over at r 0.8 (nominal 0.20) | 0.39 | 0.56 |
| Over at r 0.9 (nominal 0.10) | 0.33 | 0.51 |

From evaluation-days.json, on the 263 outbreaks both forecast (the model 339 of 500). Pinball loss 1.01 against 1.59, clear of chance
(proper-scores.txt).

- On every outbreak, no sample (evaluation-days-every.json, the 5,246 both forecast, the model 6,984 of 9,366): 77%
  against 103%, ratio error 121% against 182%, over at r 0.8 0.50 against 0.61.
- Leave-one-out (window.txt): both calibrated (0.17 and 0.20 over at r 0.8), the whole outbreak ahead, 24% against
  29%. Its lead is the measures it matches on, decided as the outbreak goes: on the outbreak node alone, what is known
  when it is found, 30% against the model's 31% (wahis-measures.txt, 486 outbreaks).
- A regression on the whole outbreak (flat-baseline.txt, 339 outbreaks): 52% against the model's 56%, level outbreak by
  outbreak (the model closer in 170 against 169).
- The past of finished outbreaks only (finished-only.txt, 287 outbreaks): the model 97%, the same as from every ended
  step, the baseline 117%.
- Descriptors (descriptors-kinds.txt, 339 outbreaks): the categorical alone (country, species, unit) 45% (0.29 over at
  r 0.8), all 56% (0.40), the numerical alone 87%, none 88%. Forward in time the numerical descriptors cost the
  forecast, and the baseline most: read by country, species and unit alone, it is level with the model.

## Steps, against the plain median of the step's past records

| Step | n | Model / plain | Over at r 0.5 / 0.8 |
|---|---|---|---|
| Report the outbreak over, the outbreak's days | 500 | 56% / 88% | 0.54 / 0.40 |
| The measures (cull, dispose, disinfect, zone and the rest) | 69 to 2,546 each | untimed placeholders: no forecast | |

## Context

With and without the descriptors (coupled-days.txt, on the 339 outbreaks every run forecast; typical error, over at
r 0.8):

| | Alone | With the descriptors |
|---|---|---|
| None | 88% (0.26) | 56% (0.40) |
| Month | 89% (0.29) | 71% (0.54) |
| Reporter | 50% (0.24) | 56% (0.40) |

The month makes it worse: too few outbreaks a month. The reporter is fixed by the country (Cramer's V 1.00) and stands
in for it fully. Load, how many outbreaks were open then, is worse too, 64% (0.47) against 55%, and so is a past of the
last 180 days only, which forecasts 228 of 500 outbreaks, at 68% (wahis-contexts.txt). Of the weekday and month each
measure became ready, against a placebo run alike (tally.txt), only the outbreak's end can be scored, and there the
placebos are ahead of both.

## Executors

Not tested: the agent is a country's whole veterinary service.

## Transfer

A country forecast from the other countries' outbreaks, against its own (k of its own, 200 tested;
transfer-country.txt, steps). Typical error (over at r 0.8).

| Country | Outbreaks | k | Other countries | Its own |
|---|---|---|---|---|
| Italy | 487 | 10 / 100 / 287 | 64% (0.00) / 75% / 75% | 56% (0.03) / 44% / 39% |
| Poland | 414 | 10 / 100 / 214 | 82% (0.16) / 74% / 62% | 87% (0.13) / 32% / 28% |
| Canada | 326 | 10 / 100 / 126 | 46% (0.34) / 37% / 36% | 46% (0.34) / 37% / 36% |

No country is forecast better from the others once it has a few of its own. For Poland the cause is the protocol: left
out (transfer-poland-no-protocol.txt), the others forecast Poland at 29-30% from the start, against 87% on 10 of its
own. The outbreaks nearby matter less (left out, 47-59%; both left out, 28-32%). The protocol matches Poland to the
other countries under the EU's rules alone, and those report an outbreak's end at very different points (Times against
the protocols' periods), so it groups unlike reports.

## Further tests

### Running steps as at least this long

Each step running at a half-year's start entered the model's past at least as long as it had run, and each running
outbreak the baseline's alike; capped, only while it has run no longer than its 90th percentile; or filled by
Kaplan-Meier. On the 263 outbreaks every arm forecast, typical error (over at r 0.8):

| | Model | Baseline | Closer: model / baseline |
|---|---|---|---|
| As is | 52% (0.39) | 93% (0.56) | |
| Bounded (baseline-bound.txt) | 52% (0.32) | 67% (0.39) | 121 / 110 (p 0.51) |
| Capped, the one rule (baseline-bound-cap.txt) | 56% (0.33) | 69% (0.40) | 132 / 99 (p 0.04) |
| Kaplan-Meier (baseline-bound-km.txt) | 56% (0.32) | 68% (0.40) | 124 / 102 (p 0.16) |
| The past settled (settled.txt, 212 outbreaks) | 56% (0.39) | 73% (0.50) | 113 / 85 (p 0.05) |
| Bounded, calibrated and the whole step where nothing matches (per-domain.txt) | 52% (0.23) | 71% (0.30) | 141 / 101 (p 0.01) |

The last forecasts all 500 outbreaks. The model is ahead on the pinball loss bounded and capped (0.75 against 1.18
capped, the interval clear of zero; proper-scores-both.txt).

For the model the bound buys calibration only: its median is further from the actual than as is (73 against 100
bounded, 59 against 99 capped). The start year as a numerical input to the fit (fit-year-bounded.txt): 66%, against
51% for the years shuffled.

### The spread around the forecast

The days' log errors leave-one-out on 400 outbreaks, tested for a second mode holding 5% or more of the records
(modality.txt): the outbreak's end has one mode in every setting.

### Forecasting during progress

Not meaningful here. The measures are untimed, each recorded at 0 days on the outbreak's start, and all its days on
its end, so a checkpoint after k steps is after k zero-length records with every day still to come
(unfolding-days-paired.txt, -others, -bounded). A job's steps added up (jobs-days.txt) and an early warning
(claims.txt, raised on 1% of outbreaks) fail for the same reason. Not to be cited.

### Criteria on performance

Floors set at the cut, everything read through the model (floors.txt; days, 1 step, 4,000 second-half reports against
the model's forecast, which already reads the kind of outbreak, so floors-like.txt is the same). Over at r 0.8,
admitted against excluded:

| Floor | Admitted / excluded | Gap, reporters resampled | Placebos as large, of 50 |
|---|---|---|---|
| r 0.8 | 0.35 / 0.62 | -0.23 to +0.48 | 12 |
| Experience | 0.51 / 0.10 | -0.67 to +0.31 | 47 |

Nothing shown, against the reporter's own forecast or with the running outbreaks counted (floors-bounded.txt) either;
too few reporters for the level floor. A service's level does not persist between halves (-0.13) nor its steadiness
(-0.04), the country being read (risk-model.txt).

### Allocation, contracts and attribution

The top pick by the model's forecast in each eligible reporter's context did 3 of the 911 jobs scored (allocation.txt),
0.07 times the others in the one like-case group, no placebo of 50 as quick: three outbreaks, and the reporter is the
country, so nothing to rest on. Contracts are identical from everyone's records or the eligible reporters'
(contracts-eligible.txt, -floor5). Within the week and like outbreaks no cell has two agents (within-week.txt).

### Drift and the year

Each outbreak against the model's forecast of it (drift.txt, 3,948 outbreaks): the year's rank correlation -0.03
(-0.06 to -0.00), against +0.06 on the median; the yearly swings are the mix of outbreaks.

### Less history needed

The learning curve forward, 200 outbreaks, two draws at each size (learning-curve.txt): the model forecasts far more
than the reference class from any past, and the two are near level on those both forecast. Typical error (over at
r 0.8):

| Past outbreaks | Forecast: model / reference class | Both forecast: model / reference class |
|---|---|---|
| 10 | 103 / 25 of 400 | 100% (0.74) / 100% (0.74) |
| 30 | 223 / 82 | 55% (0.29) / 68% (0.38) |
| 100 | 314 / 120 | 62% (0.54) / 58% (0.48) |
| 300 | 336 / 138 | 58% (0.26) / 61% (0.24) |
| 1,000 | 360 / 155 | 61% (0.41) / 52% (0.35) |
| 3,000 | 371 / 172 | 46% (0.33) / 46% (0.29) |
| All 5,993 | 187 / 89 of 200 | 45% (0.31) / 44% (0.26) |

Every categorical descriptor is read already. With the running steps counted, 50% (0.37) from all; capped, 46% (0.29).

### How far the outbreaks follow each arc

Of the outbreaks holding an arc's source measure, the share holding its target too, with no measure between
(arc-use.txt, all 10,756). The arcs citing EU 2020/687: disposal to cleaning 98%, the zone to surveillance
within it 93% and to movement control 90%, tracing to surveillance 89%, confirmation to culling 75%, culling to
disposal 67%, confirmation to the zone 63%, surveillance within to surveillance outside 61%, confirmation to tracing
59%, to quarantine 34%. Where the target is skipped the product passes on past it, as the master allows (culling's
to cleaning in 2,592 outbreaks, confirmation's past tracing in 1,811). Every arc has 189 outbreaks or more.

Against the order the arcs citing a rule set (order-wahis.txt): not testable, as all of an outbreak's measures are
reported on one day, so no target can begin before its source.

### Times against the protocols' periods

The outbreak's days against the least wait its protocol sets before the zones can be lifted (rule-periods.txt;
countries with 100 outbreaks or more). The days run from the outbreak's start, before the culling and cleaning the wait
counts from, so a shorter outbreak cannot have kept to it.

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

The master with and without each (new-descriptors.txt, leave-one-out on the 489 outbreaks every arm forecast): without
the outbreaks nearby the model 33% against the baseline's 28%; with them 31% against 27%; with them but without the
protocol 32% against 27%; 0.19 over at r 0.8 in each. They gain two points and one, too little to close the baseline's
lead leave-one-out.

### Deviations the records declare

423 outbreaks declare a measure not implemented (deviations-declared.txt). Those declaring disposal, zoning, quarantine
or movement control not implemented (50 to 63 each) run 2.6 times their forecast, 0.83 to 0.96 over r 0.8, against
about 1.0 and 0.20 for those silent on it; within protocols 72 to 90 points more over. Declaring culling, surveillance
outside the zone, screening or wildlife control not implemented makes no difference.

The declaring outbreaks are nearly all Korea's (deviations-countries.txt): 47 or 48 of each 50 to 63, from 17 to 24
reports. Within countries the declaring run 78 to 92 points more over; with Korea left out, one or two outbreaks
remain, the other way. Almost none of the declaring were known at the first report alone (0 to 2 never updated,
deviations-first.txt), so the declaration comes with the outbreak's later reports. This is one country's reporting
of long outbreaks, not yet a deviation read across countries.

### The quantity against its minimum

33 stamping outs with the birds lost under 90% of those at risk (deviations-short.txt): 0.87 times their forecast
against 1.03, too few.

### The arcs

The master varied (master-sensitivity.txt, 2026-12-30, 196 outbreaks scored on their elapsed time): 57% as built, 0.42
over at r 0.8. With 13 of its 26 reasoned arcs dropped, or each job's steps chained at random, the same; with each job
one step, 52% on the 167 forecast. The forecast does not turn on the arcs.

## Reading

- Forward in time the model beats the baseline, and both run under long outbreaks, the past holding only those resolved
  before each half-year. Much of the gap is the baseline's matching: on the country, species and unit alone the two are
  level, and closer than either is now. On what is known when the outbreak is found, they are level leave-one-out too.
- The outbreak's end is forecast far better than by the plain median, mostly from the country, which says what its end
  means as well as how long it takes.
- The measures carry no time of their own: they show the plan each outbreak derives, not its timing.
- An outbreak's end means different things by country: 40% of those under EU rules end sooner than the rules allow,
  nearly all of Hungary's.
