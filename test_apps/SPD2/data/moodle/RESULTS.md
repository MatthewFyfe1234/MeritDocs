# Moodle (TAWOS): forecasting results

Turnaround, hours waiting and in progress. Forward folds of six months by filing, 2011 to 2018, 500 issues tested in
all, each forecast from the records ended before its fold began. Typical error: the median of
|actual - forecast| / forecast at r 0.5. Over: the share over the forecast at r, against 1 - r. Three settings:
before (descriptors type and priority), descriptor (the weekday the issue joined integration and testing, as a
descriptor), context (the same weekday as context in the trace). Full output in executor-trends.txt in prospectingclaude/.

## Whole project, against the whole-project baseline

| | Before: model / baseline | Descriptor: model / baseline | Context: model / baseline |
|---|---|---|---|
| Typical error | 60% / 62% | 59% / 56% | 59% / 62% |
| Over at r 0.5 (nominal 0.50) | 0.48 / 0.56 | 0.51 / 0.51 | 0.51 / 0.56 |
| Over at r 0.8 (nominal 0.20) | 0.24 / 0.27 | 0.25 / 0.27 | 0.25 / 0.27 |
| Over at r 0.9 (nominal 0.10) | 0.14 / 0.18 | 0.15 / 0.19 | 0.15 / 0.18 |

The descriptor setting is from before the rerun. Baseline forecast, each step from its own past records alone (no
descriptors or context), accumulated along the process (descriptors-off-turnaround.json, 500 forecast): 60%, over at
r 0.5 / 0.8 / 0.9 0.48 / 0.24 / 0.14; type and priority add nothing.

## Steps, against the plain median of the step's past records

| Step | n | Before: model / plain | Context: model / plain | Context: over at r 0.5 / 0.8 |
|---|---|---|---|---|
| Development | 212 | 96% / 95% | 95% / 95% | 0.45 / 0.19 |
| Peer review | 393 | 99% / 99% | 99% / 99% | 0.52 / 0.27 |
| Integration | 500 | 66% / 65% | 53% / 65% | 0.51 / 0.19 |
| Testing | 500 | 80% / 80% | 55% / 80% | 0.53 / 0.23 |

## Context

The weekday an issue joined integration and testing, read from the record's time, each step forecast from the past
records that became ready on the same weekday: integration 66% to 53%, testing 80% to 55%, calibration held; the same
as the weekday as a descriptor (before the rerun), without adding to the specification.

Placebo (simulation.placebo): a fake weekday, seven values assigned at random, thinning the records as the real one
does: integration 66% (0.15 over at r 0.8), testing 80% (0.21), exactly as without context. The weekday's gain is
information. These are the steps forecast once ready, as the model uses context; the whole issue's gain (60% to 59%)
also reads the later steps' weekdays before they are known.

Further contexts with the fallback (moodle-contexts.txt, rerun): load, the agent's day, time elapsed, the release
cycle (domain-specific: weeks to the next release, under 4 the freeze) and the last 90 days leave the whole issue at
59-62% against 60%. Before the rerun the release cycle and the last 90 days each brought testing from 79% to 75% at
the step, alike, so as likely the drift of time as the freeze. The baseline on the model's information alone
(moodle-fair.txt, rerun): with the weekday 59% against 62%, without 60% against 62%, the baseline's calibration 0.27.

The weekday with and without the descriptors (coupled-turnaround.txt, 497 issues, every descriptor read): none 60%,
the weekday 57%, the descriptors 60%, both 62%; integration 66%, 53%, 67%, 58%; testing 80%, 55%, 77%, 55%. The
weekday is untied to the issue's type and priority (Cramer's V 0.03) and sharpens testing by the same either way, the
release's weekly cycle, which the descriptors do not touch; integration a little less beside them, and the whole
issue, reading later steps' weekdays early, two points worse.

Work and waiting apart (elapsed.txt): review, integration and testing are 96-98% waiting, development all work. Forecast
through the model (500 stages): the wait 99% (0.27 over at r 0.8), the work 95% (0.19), the turnaround 89% (0.21), as
wait and work summed 89%; the turnaround's error follows the wait's (+0.84) more than the work's (+0.47). An agent's
wait persists between the halves of the dates (+0.30, 29 agents; work +0.23); the agent as context sharpens the
turnaround a little (89% to 86%), the wait barely (99% to 98%). Only 189 of 46,733
waits went to an agent already assigned the issue (the change log): reviewers, integrators and testers take work from
a queue, so a wait is not shown to be its agent's own.

The spread around the forecast (simulation/modality.py, modality.txt; each step's log errors, leave-one-out on 400
issues, tested for a second mode holding 5% or more of the records): development has one with nothing accounted for
(40% of issues far longer, 74 hours against 0.7), gone with the descriptors, which tell its records apart (Cramer's V
0.19, shuffles as high 0.03); testing has one with nothing and with the descriptors (8% passing at once, 0.01 hours
against 19), gone with the weekday, a random weekday leaving it, though the weekday does not tell its sides apart
beyond shuffles (Cramer's V 0.12, shuffles as high 0.28). Review and integration unimodal throughout.

## Executors

The person's own past records against everyone's, and the two mixed with own's share h / (h + k), best k shown
(executors-weighted.txt), each arm on the same cases.

| Step | Past records | Pooled | Own | Mixed | n |
|---|---|---|---|---|---|
| Develop | 100+ | 93% | 97% | 96% | 342 |
| Peer review | 20-100 | 96% | 95% | 95% (k 5) | 415 |
| Integrate | 20-100 | 77% | 72% | 74% (k 5) | 149 |
| Integrate | 100+ | 69% | 69% | 69% | 1,911 |
| Test | 5-20 | 77% | 64% | 64% (k 5) | 134 |
| Test | 20-100 | 70% | 67% | 66% (k 20) | 361 |
| Test | 100+ | 85% | 82% | 82% | 1,491 |

Development and stability (executor-trends.txt, each month adjusted):

| Step | People | Per doubling of own experience (95% interval) | Getting quicker | Rank correlation, halves |
|---|---|---|---|---|
| Develop | 70 | -5.0% (-13.1% to +4.2%) | 49% | 0.20 |
| Peer review | 77 | -3.0% (-9.4% to +2.9%) | 52% | 0.61 |
| Integrate | 14 | +4.4% (-1.5% to +8.6%) | 57% | 0.30 |
| Test | 51 | -6.7% (-14.1% to -0.1%) | 65% | 0.53 |

## Transfer

Not tested: one project.

## Further tests

Forecasting during progress: the turnaround still to come after k steps done, 500 issues
(unfolding-turnaround-paired.txt), each checkpoint on the issues every arm forecast. Each cell: typical error (over at
r 0.8).

| Steps done | n | Model | Adjusted by the issue's own record | Baseline | Closer: model / baseline |
|---|---|---|---|---|---|
| 1 | 499 | 53% (0.15) | 96% (0.35) | 63% (0.09) | 341 / 158 |
| 2 | 416 | 61% (0.17) | 90% (0.22) | 79% (0.01) | 358 / 58 |
| 3 | 151 | 65% (0.17) | 86% (0.30) | 86% (0.00) | 146 / 5 |

Sign test p < 0.001 at each.

Effects across the network (downstream.txt): the developer and the review, done by another, measured fairly (each
reviewer's own tendency taken out, developers whose issues reached 3+ reviewers): 5.5% of the review's variation
between developers (no shuffle of 200 as high), rank correlation 0.51 between halves of the dates.

## Reading

- The weekday cuts integration's error from 66% to 53% and testing's from 80% to 55%, calibration held.
- Context gives the same step results as the descriptor, without adding to the specification.
- A random weekday changes nothing, so the gain is the weekday's, not the narrower records'.
- Type and priority add nothing at any step; development and peer review stay near 100% either way.
- The whole issue gains little: its error is dominated by development and peer review, which nothing predicts.
- As a descriptor the weekday reached the baseline too, through the selection; as context it does not, the baseline
  knowing only what is known at the start. The whole-issue forecast reads integration and testing in their context,
  known only once those steps are ready; the step results are the fair test.
- During progress the steps forecast the time still to come far better than the whole issue given the time
  spent (61% against 79% after two steps, 65% against 86% after three); the baseline is too cautious. Issue by
  issue the model is closer in two thirds after one step and nearly all after three (146 of 151).
- A developer's code changes how long its review takes, whoever reviews it.
- The person helps a little where the step forecasts at all: testers (77% to 64% with a handful of past tests),
  integrators (77% to 72%); not development or review, which nothing forecasts.
- Testers get quicker with experience (7% per doubling, interval just clear of no change); developers and
  integrators keep their places less than people elsewhere (0.20, 0.30).
