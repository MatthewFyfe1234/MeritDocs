# Avian influenza outbreaks (WAHIS): forecasting results

Days from an outbreak's start to its end. Forward folds of six months by the outbreak's start, 2017 to 2024, 500
outbreaks tested in all, each forecast from the records ended before its half-year (so a past holding only the
outbreaks resolved by then). Typical
error: the median of |actual - forecast| / forecast at r 0.5. Over: the share over the forecast at r, against 1 - r.
Full output in evaluation-days.txt and evaluation-days-month.txt in prospectingclaude/.

## Whole project, against the whole-project baseline

| | Model | Baseline | Model, month as context |
|---|---|---|---|
| Typical error | 56% | 81% | 64% |
| Over at r 0.5 (nominal 0.50) | 0.56 | 0.69 | |
| Over at r 0.8 (nominal 0.20) | 0.41 | 0.56 | 0.49 |
| Over at r 0.9 (nominal 0.10) | 0.33 | 0.49 | |

Model and baseline on the 263 outbreaks both forecast (the model 342 of 500); the month on the 342 the model forecast.
Baseline forecast, each step from its own past records alone (no descriptors or context), accumulated along the
process (descriptors-off-days.json, 500 outbreaks): 88%, over at r 0.8 0.24.

Before the rerun, the model and baseline were level (48% and 47%, 0.32 and 0.38 over at r 0.8), the overrun high in
the first fold and the waves of 2020 H2 and 2022 H1 and near nominal over the last four folds (0.15-0.27). With the
past now only the outbreaks resolved before each half-year, both run under more often, the baseline most.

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
(0.41): both worse. (Before the rerun the last 180 days gained a point.)

The window (window.txt): forecast leave-one-out, both are calibrated (0.17 and 0.20 over at r 0.8) and the whole
outbreak is ahead, 25% against the model's 33%, where forward the model leads (56% against 81%): forward, a past of
the outbreaks resolved quickly misleads the whole-outbreak forecast most. Why it leads leave-one-out
(wahis-measures.txt, 486 outbreaks): the baseline matches each outbreak on its measures (culling, disposal, zoning and
the rest), decided as the outbreak goes; on the outbreak node alone, what is known when it is found, it is 32%
against the model's 33%. Four of its five points were the later measures.

Forecasting during progress leave-one-out (unfolding-days-paired-others.txt): the whole outbreak given the days spent
closer after one and two steps (218 against 153, 212 against 157), level after three, both calibrated; its forecast
reads the measures too.

## Executors

Not tested: the agent is a country's whole veterinary service.

## Transfer

Not tested: countries with few outbreaks, from the others, to do.

## Further tests

None.

Each context with and without the descriptors (coupled-days.txt, on the 342 outbreaks every run forecast): none 89%,
the month 89%, the reporter 50%; the descriptors 59%, with the month 64% (0.49 over at r 0.8), with the reporter 59%.
The reporter is fixed by the country (Cramer's V 1.00): the same information, standing in for it fully, and alone
better than the descriptors here (50% against 59%), likely the descriptors' species and unit splitting the matches
thinner.

The spread around the forecast (simulation/modality.py, modality.txt; days, log errors leave-one-out on 400
outbreaks): resolution, the one step with 150 or more records above zero, unimodal in every setting.

## Reading

- Forward in time the model beats the baseline (56% against 81%); both run under long outbreaks (0.41 and 0.56 over
  at r 0.8), a past holding only the outbreaks resolved before each half-year. Leave-one-out both are calibrated and
  the baseline leads (25% against 33%), almost all of it from matching on the measures decided later.
- Resolving the outbreak is forecast far better than by the plain median (59% against 89%), from what is known when
  it is found: the country, the kind of unit, the species, the animals at risk and the event's outbreaks before it.
- The measures carry no time of their own: they show the plan each outbreak derives, not its timing.
