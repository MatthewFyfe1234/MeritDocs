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
| Ratio error (over and under alike) | 105% / 111% | | 94% / 111% |
| Over at r 0.5 (nominal 0.50) | 0.48 / 0.56 | 0.51 / 0.51 | 0.51 / 0.56 |
| Over at r 0.8 (nominal 0.20) | 0.24 / 0.27 | 0.25 / 0.27 | 0.25 / 0.27 |
| Over at r 0.9 (nominal 0.10) | 0.14 / 0.18 | 0.15 / 0.19 | 0.15 / 0.18 |

On every issue, no sample (evaluation-turnaround-every.json, all 13,614 forecast by both, contexts off): 60%
against 63%, ratio error 102% against 112%, over at r 0.8 0.24 against 0.28; the sample's reading holds.

The whole issue's figure is the one without context (evaluation-turnaround-nocontext.json): the context column
reads integration's and testing's weekdays from when they became ready, unknown when the issue opens. The
descriptor setting is from before the rerun. Baseline forecast, each step from its own past records alone (no
descriptors or context), accumulated along the process (descriptors-off-turnaround.json, 500 forecast): 60%, over at
r 0.5 / 0.8 / 0.9 0.48 / 0.24 / 0.14; type and priority add nothing.

The issue's components and story points, added to the specification 2026-11-27 (new-descriptors.txt; leave-one-out
on 500 issues, dataset.json's uses still reading nothing; rerun 2026-11-30): the components counted, named, the
story points (on the 5% of issues estimated) and the components named with the story points 64% each, as reading
nothing; 0.25 over at r 0.8. The components a node each, carrying their names and, since 2026-11-30, no step:
integration and testing act on the whole change, so the issue brings them, once each (before, each component
instance brought them, though 26% of issues have two or more and the records one of each).

## Steps, against the plain median of the step's past records

| Step | n | Before: model / plain | Context: model / plain | Context: over at r 0.5 / 0.8 |
|---|---|---|---|---|
| Development | 212 | 96% / 95% | 95% / 95% | 0.45 / 0.19 |
| Peer review | 393 | 99% / 99% | 99% / 99% | 0.52 / 0.27 |
| Integration | 500 | 66% / 65% | 52% / 65% | 0.51 / 0.19 |
| Testing | 500 | 80% / 80% | 55% / 80% | 0.53 / 0.23 |

## Context

The weekday an issue joined integration and testing, read from the record's time, each step forecast from the past
records that became ready on the same weekday: integration 66% to 52%, testing 80% to 55%, calibration held; the same
as the weekday as a descriptor (before the rerun), without adding to the specification.

Placebo (simulation.placebo): a fake weekday, seven values assigned at random, thinning the records as the real one
does: integration 66% (0.15 over at r 0.8), testing 80% (0.21), exactly as without context. The weekday's gain is
information. These are the steps forecast once ready, as the model uses context; the whole issue's gain (60% to 59%)
also reads the later steps' weekdays before they are known.

Within each agent's own steps, so who works on which day cannot explain it (within-agent.txt; the share of a step's
log turnaround the context explains among one agent's steps, against 100 shuffles within the agent):

| Step | Weekday | Month | Week of the year | Shuffles | The agent's own share |
|---|---|---|---|---|---|
| Develop | 0.3% | 1.0% | 2.1% | 0.1-0.9% | 14% |
| Integrate | 1.6% | 3.6% | 5.9% | 0.0-0.3% | 9% |
| Peer review | 1.0% | 2.1% | 3.4% | 0.1-0.4% | 13% |
| Test | 9.3% | 4.6% | 6.0% | 0.0-0.3% | 41% |

The weekday after like issues taken out: testing 8.9%, integration 1.6% (the same type and priority); rerun with
the components among the descriptors, 8.8% and 2.1%, though 37% of integration's and testing's records then fall in
like-issue groups too small to use. The month and
week with each agent's years apart, so growing experience is not read as the season. May and November
are fastest at every step (0.5-0.7 times the agent's usual; testing in November 0.49), July to September and December
to February slowest (1.2-1.6): Moodle's release months against summer and the year's end.

The month and the week as context, with the fallback, each against a placebo of the same values shuffled across the
steps (moodle-month.txt, 500 issues): the whole issue 61% for both, 60% without, placebos 61-62%; integration 68%
and 71% against 65%; testing 84% and 83% against 80%. A real seasonal effect within agents that does not sharpen the
forecast: its 4-6% of the spread is less than splitting the past records 12 or 53 ways costs.

Each context mixed in rather than filtered (mixed-contexts.txt): each step forecast from everyone's records mixed
with those sharing its value by h / (h + 20), against a placebo mixed alike. The weekday mixed 58% (integration 51%,
testing 55%), filtered 58% (53%, 55%), its placebo 60% (65%, 80%); the month mixed 61% (testing 84%), the week 61%
(83%), against 60% (80%) without. Mixed or filtered, the weekday pays and the month and week do not.

The ladder of gains, leave-one-out (ladder.txt, 500 issues): the whole issue 60%, its steps 64%, with the descriptors
64%, the weekday 58%, the agent mixed in 65%, the agent only where they have five or more records at the step 65%;
the whole issue with the descriptors 64%; 0.22-0.25 over at r 0.8.

Further contexts with the fallback (moodle-contexts.txt, rerun): load, the agent's day, time elapsed, the release
cycle (domain-specific: weeks to the next release, under 4 the freeze) and the last 90 days leave the whole issue at
59-62% against 60%. The baseline on the model's information alone
(moodle-fair.txt, rerun): with the weekday 59% against 62%, without 60% against 62%, the baseline's calibration 0.27.

The weekday with and without the descriptors (coupled-turnaround.txt, 493 issues, the descriptors the issue's type
and priority; rerun 2026-11-30 with the story points on the issue): none 61%, the weekday 58%, the descriptors 61%,
both 62%; integration 66%, 52%, 67%, 59%; testing 80%, 55%, 76%, 55%. The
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
0.26, no shuffle as high); testing has one with nothing and with the descriptors (8% passing at once, 0.01 hours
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

Over at r 0.8, at integration and testing (rerun 2026-11-30): own records run over more often where they are closer,
integration with 100+ past records 0.20 against everyone's 0.15, 20-100 0.30 against 0.23; testing 0.20-0.22 own
against 0.19-0.24 everyone's, level. The tester's own record sharpens testing, a few points to thirteen, at little
cost to calibration; the integrator's barely, and runs over more.

Over all tests, whatever the agent's past (executors-weighted.txt, the all-tests row, 2026-11-30): integration
everyone's 69% (0.15 over at r 0.8), own 70% (0.20), mixed at k 20 69% (0.20), on 2,129; testing everyone's 82%
(0.19), own 77% (0.22), mixed 78% (0.21), on 2,000; development and peer review within two points either way. The
agent's own record gains 4-5 points at testing and nothing at integration, and costs a few points of calibration at
both. As context on the main forward run, mixed in at h / (h + 20) (two-contexts.txt): integration 67% to 68%, 0.16
to 0.23; testing 76% to 73%, 0.21 to 0.24.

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

### Running steps as at least this long

Each step running at a half-year's start entered the model's past at least as long as it had run, and each issue still
open the baseline's alike (simulation/running_bound.py, simulation/baseline_bound.py, baseline-bound.txt), on all 500
issues: the bound moves neither, the model 60% (ratio error 105%, 0.23 over at r 0.8) against the baseline's 62%
(111%, 0.27), the model closer in 282 issues against 218 (p 0.005). Issues finish quickly against the six-month
blocks, so few are running at a block's start.

### Forecasting during progress

Forecasting during progress: the turnaround still to come after k steps done, 500 issues
(unfolding-turnaround-paired.txt), each checkpoint on the issues every arm forecast. Each cell: typical error (over at
r 0.8).

| Steps done | n | Model | Adjusted by the issue's own record | Baseline | Closer: model / baseline |
|---|---|---|---|---|---|
| 1 | 500 | 53% (0.15) | 97% (0.35) | 64% (0.09) | 342 / 158 |
| 2 | 417 | 62% (0.17) | 90% (0.22) | 79% (0.01) | 359 / 58 |
| 3 | 152 | 65% (0.17) | 86% (0.30) | 86% (0.01) | 147 / 5 |

Sign test p < 0.001 at each.

### The project's own record

The issue's own record so far, gentler than the adjustment above (own-record.txt, the same checkpoints): how far its
done steps ran over their forecasts carried into the rest by a share fitted on the issues begun before it (20 or
more). The share fitted is 0.13 after one step, 0.16 after two, 0.22 after three; the error 57%, 64%, 70% against the
model's 53%, 62%, 65%; after one step the record is further from the actual than the model in 269 issues against 211
(p 0.009), and than a placebo (another issue's record) in 273 against 207. A step running over says nothing useful
about the steps after it; carried in, it does slight harm.

### Effects across the network

Effects across the network (downstream.txt): the developer and the review, done by another, measured fairly (each
reviewer's own tendency taken out, developers whose issues reached 3+ reviewers): 5.5% of the review's variation
between developers (no shuffle of 200 as high), rank correlation 0.51 between halves of the dates.

### Self-assigned against assigned work

Self-assigned against assigned development (simulation/moodle/self_selection.py, self-selection.txt, 2026-11-30):
the change log records each assignment and who made it, so a development is self-assigned where its developer last
assigned it to themselves before starting (5,188), assigned where another did (382). On the main forward run over
every issue, the self-assigned issues come in under their forecast (median actual 0.85 times the forecast median,
0.19 over at r 0.8), the assigned over it (1.04, 0.30); within like issues (the same type and priority, 14 strata,
299 assigned issues) the self-assigned run over 11 points less. The assigned forecast from the self-assigned
records alone run a little short (actual 1.10 times the forecast, 0.32 over), against the full past (1.04, 0.30) and
a random past as large (1.04, 0.28): the choosers' records make the work look a little faster than assigned work is,
on 307 assigned issues.

### The time of day

The hour each step became ready, as context at each step against a placebo shuffled among the step's issues
(evaluation-turnaround-tally-hour.json, its placebo; tally.txt, rerun 2026-11-30): the hour helps at none of the 4
steps, nor its placebo; the weekday at 3, its placebo at none.

### The queue a step joins

The issues already waiting at a step when an issue joins it (responses-moodle-queue.txt, 2026-11-30; a median of 21
at peer review, 16 at integration, 7 at testing), known then, as a metric the turnaround depends on, against the
issue's type and priority alone, median absolute error in hours on 1,000 issues a step: peer review 68 against 36,
integration 35 against 32, testing 13.0 against 13.3; on a log scale 72, 39, 12.7. Worse at review and integration,
a fraction of an hour at testing. The queue's length does not set the wait; the weekly cycle, which the weekday
carries, does.

## Reading

- The weekday cuts integration's error from 66% to 52% and testing's from 80% to 55%, calibration held.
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
