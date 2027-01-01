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

The words in the issue's description and whether code came with it when filed, read on trial (new-descriptors.txt,
"moodle described"; leave-one-out on 500 issues, work as the metric): no gain, the words 93%, code given 94%, both
94%, against 93% reading nothing; 0.19 to 0.20 over at r 0.8. Not read; the table and the rest of this file are
without them.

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

Placebo (testing.forecasting.placebo): a fake weekday, seven values assigned at random, thinning the records as the real one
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
testing 55%), filtered 58% (52%, 55%; rerun 2026-12-07), its placebo 60% (65%, 80%); the month mixed 61% (testing 84%), the week 61%
(83%), against 60% (80%) without. Mixed or filtered, the weekday pays and the month and week do not.

The ladder of gains, leave-one-out (ladder.txt, 500 issues, rerun 2026-12-29): the whole issue 59%, its steps 64%,
with the descriptors 65%, the weekday 58%, the agent mixed in 63%, the agent only where they have five or more
executions at the step 63%; the whole issue with the descriptors 62%; 0.22-0.26 over at r 0.8. With a 95% interval on
each rung's gain, the issues resampled: the weekday a gain (-11 to -1 points); the agent's cost (-1 to +10), the
steps' loss against the whole issue (-1 to +9) and the descriptors within chance.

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

The spread around the forecast (testing/forecasting/modality.py, modality.txt; each step's log errors, leave-one-out on 400
issues, tested for a second mode holding 5% or more of the records): development has one with nothing accounted for
(40% of issues far longer, 74 hours against 0.7), gone with the descriptors, which tell its records apart (Cramer's V
0.26, no shuffle as high); testing has one with nothing and with the descriptors (8% passing at once, 0.01 hours
against 19), gone with the weekday, a random weekday leaving it, though the weekday does not tell its sides apart
beyond shuffles (Cramer's V 0.12, shuffles as high 0.28). Review and integration unimodal throughout.

The title's commonest word as context, 16,400 issues (moodle-title-words.txt): 60% against the baseline's 62%, and the
same words dealt at random give 60% too. The title tells nothing. The run without context predates the forecasting
code of 2026-12-29, so it is not compared.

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

Over all tests, whatever the agent's past (executors-weighted.txt, the all-tests row, rerun 2026-12-29): integration
everyone's 67% (0.14 over at r 0.8), own 67% (0.19), mixed at k 20 67% (0.19), on 2,147; testing everyone's 80%
(0.19), own 77% (0.21), mixed 79% (0.20), on 1,987; development and peer review within a point either way. The
agent's own record gains 3 points at testing and nothing at integration, and costs a few points of calibration at
both. As context on the main forward run, mixed in at h / (h + 20) (two-contexts.txt): integration 67% to 68%, 0.16
to 0.23; testing 76% to 73%, 0.21 to 0.24.

Development and stability (executor-trends.txt, each month adjusted; against the model's forecast, 2026-12-07):

| Step | People | Per doubling of own experience (95% interval) | Getting quicker | Rank correlation, halves |
|---|---|---|---|---|
| Develop | 70 | -4.8% (-11.8% to +3.7%) | 53% | 0.19 |
| Peer review | 77 | -4.2% (-10.7% to +1.9%) | 52% | 0.62 |
| Integrate | 14 | +5.5% (+0.2% to +9.0%) | 36% | 0.30 |
| Test | 51 | -7.2% (-14.8% to -0.5%) | 67% | 0.52 |

## Transfer

Not tested: one project.

## Further tests

### Running steps as at least this long

Each step running at a half-year's start entered the model's past at least as long as it had run, and each issue still
open the baseline's alike (simulation/running_bound.py, testing/forecasting/baseline_bound.py, baseline-bound.txt), on all 500
issues: the bound moves neither, the model 60% (ratio error 105%, 0.23 over at r 0.8) against the baseline's 62%
(111%, 0.27), the model closer in 282 issues against 218 (p 0.005). Issues finish quickly against the six-month
blocks, so few are running at a block's start.

Each against itself (2026-12-08): the model's bounded median level with as is (235 against 229), the baseline's
closer (278 against 222, p 0.01) at the same 62%. During progress (testing/forecasting/bound_paired.py,
bound-paired-turnaround.txt, 500 issues), after one step 53% and 0.15 over at r 0.8 either way, but the bounded
median further in 166 against 118 (p 0.005); after two and three unchanged. Proper scores with both bounded
(proper-scores-both.txt): the model ahead on pinball loss (0.34 against 0.35, the interval clear of zero) and
calibration (0.23 against 0.27), level on the rest.

Under the one rule, capped (baseline-bound-cap.txt, 2026-12-09; see EVIDENCE): the model 60% against 62%, closer in
283 against 217 (p 0.004), pinball 0.33 against 0.35; during progress after one step still further than as is (151
against 106, p 0.006), the Kaplan-Meier fill worse again (further than the plain draw in 106 against 62). The past
settled (settled.txt): the model ahead (281 against 208), both further than as is, a fifth to all of the past kept.

The selection as known at filing (simulation/at_filing.py, baseline-bound-cap-filed.txt, 2026-12-09; 13,603 of
16,400 issues grew after it, in instances, not steps): 62% each, the model closer in 277 against 223 (p 0.02),
pinball level (0.35 each). The lead holds.

Re-forecast as the selection grows (testing/forecasting/as_known.py, as-known-turnaround-cap.txt, 2026-12-09): the model
ahead at every checkpoint (279 against 221 at filing, then 350 against 150, 358 against 59, 147 against 5).

### Forecasting during progress

Forecasting during progress: the turnaround still to come after k steps done, 500 issues
(unfolding-turnaround-paired.txt, rerun 2026-12-07), each checkpoint on the issues every arm forecast. Each cell:
typical error (over at r 0.8).

| Steps done | n | Model | Adjusted by the issue's own record | Baseline | Closer: model / baseline |
|---|---|---|---|---|---|
| 1 | 500 | 53% (0.15) | 97% (0.35) | 64% (0.09) | 341 / 159 |
| 2 | 417 | 62% (0.18) | 90% (0.22) | 79% (0.01) | 359 / 58 |
| 3 | 152 | 66% (0.16) | 86% (0.30) | 86% (0.01) | 147 / 5 |

Sign test p < 0.001 at each.

### The project's own record

The issue's own record so far, gentler than the adjustment above (own-record.txt, the same checkpoints): how far its
done steps ran over their forecasts carried into the rest by a share fitted on up to 100 issues finished before its
half-year began. The share is 0.13 after one step, 0.15 after two, 0.06 after three; the error 56%, 65%, 68% against
the model's 53%, 62%, 66%; after one step further from the actual in 268 issues against 217 (p 0.02), though within
chance of a placebo, another issue's record (264 against 221, p 0.06); after two and three level. The same with the
running steps counted (own-record-bounded.txt). A step running over says nothing useful about the steps after it.

### Effects across the network

Effects across the network (downstream.txt): the developer and the review, done by another, measured fairly (each
reviewer's own tendency taken out, developers whose issues reached 3+ reviewers; against the model's forecast of the
review, 2026-12-07): 6.6% of the review's variation between developers (no shuffle of 200 as high), rank correlation
0.39 between halves of the dates. Knowing the developer does not sharpen the review's forecast (99% pooled, 112% with
the developer).

### Self-assigned against assigned work

Self-assigned against assigned development (testing/sources/moodle/self_selection.py, self-selection.txt, 2026-11-30):
the change log records each assignment and who made it, so a development is self-assigned where its developer last
assigned it to themselves before starting (5,188), assigned where another did (382). On the main forward run over
every issue, the self-assigned issues come in under their forecast (median actual 0.85 times the forecast median,
0.19 over at r 0.8), the assigned over it (1.04, 0.30); within like issues (the same type and priority, 14 strata,
299 assigned issues) the self-assigned run over 11 points less. The assigned forecast from the self-assigned
records alone run a little short (actual 1.10 times the forecast, 0.32 over), against the full past (1.04, 0.30) and
a random past as large, drawn from every issue (1.04, 0.29; rerun 2026-12-16, before drawn wrongly): the choosers' records make the work look a little faster than assigned work is,
on 307 assigned issues.

### The time of day

The hour each step became ready, as context at each step against a placebo shuffled among the step's issues
(evaluation-turnaround-tally-hour.json, its placebo; tally.txt, rerun 2026-12-16 on the rebuild, each context against
its own placebo run alike): the hour helps at none of the 4 steps, its placebo at 1; the weekday at 2, its placebo at
none; the month at none, its placebo at 1.

### The queue a step joins

The issues already waiting at a step when an issue joins it (responses-moodle-queue.txt, 2026-11-30; a median of 21
at peer review, 16 at integration, 7 at testing), known then, as a metric the turnaround depends on, against the
issue's type and priority alone, median absolute error in hours on 1,000 issues a step: peer review 68 against 36,
integration 35 against 32, testing 13.0 against 13.3; on a log scale 72, 39, 12.7. Worse at review and integration,
a fraction of an hour at testing. The queue's length does not set the wait; the weekly cycle, which the weekday
carries, does.

### Criteria on performance, newcomers set aside and a placebo

Floors set at the cut, everything read through the model (floors.txt, rerun 2026-12-16 on the rebuild, kept to the
dataset's years; work, 4 steps, 4,000 second-half steps done by one agent, against the model's forecast, which
already reads the issue's type and priority, so floors-like.txt is the same): the r 0.8 floor admits 1.88 times the
forecast and 0.27 over its r 0.8, against the excluded's 4.71 and 0.43; the level floor 2.35 and 0.34 against 3.95
and 0.36. The experience floor admits the quicker (2.82 against 5.82) and fewer overruns (0.34 against 0.43); against
the agents known before the cut, 4.42 and 0.39. The r 0.8 and experience floors hold (0 and 1 of 50 placebos as large), the level
floor does not (18).

### Allocation from the trace, read back

Each second-half job done by one agent alone (work), the eligible agents at the cut (5 or more executions of each of
the job's steps, the model's count) ranked by the model's forecast for the job in each one's context, the jobs the
top pick did against those someone else did (allocation.txt, rerun 2026-12-16 on the rebuild, kept to the dataset's
years; 1,500 jobs drawn, 903 scored). The top pick did 31: 4.05 times the model's forecast (everyone's), typical
error 305%, 0.48 over its r 0.8, against the others' 2.94, 194% and 0.34 (872 jobs). Within like cases, 2 groups have
jobs both ways, the top pick 3.64 times the others, quicker in one, slower in the other. The trace's pick was rarely
the one who did the work (3% of jobs), and an association: who took a job was not set by the trace. The same issues'
other jobs, done by others: none to compare. By who chose the developer: the top pick did 1 development of each kind,
so the split cannot be read.

The pick read at r 0.8, the contract's risk, rather than the median, did 50 jobs, 0.47 times the forecast and 0.34
over its r 0.8, within like cases 0.21 times the others (2 groups, quicker in both).

Against chance (allocation.txt): 50 placebo picks, each a random eligible agent for every job, 48 as quick within like
cases as the trace's top pick; resampling the 30 agents who did the work, the 95% interval is 0.18 to 97 times. It
does not hold. Before the rebuild (2026-12-07) the top pick ran 0.09 times the others, no placebo as quick, on 25
jobs in 2 groups: two groups either way, too few to read.

### Contention under self-selection

A development contested where two or more developers assigned the issue to themselves before it moved into progress
(testing/sources/moodle/contention.py, contention.txt, 2026-12-07; 6,634 developments, 5,118 with the model's forecast and
the developer among the self-assigners, 123 contested). Contested developments take 7.19 times the model's forecast
(leave-one-out), 0.37 over its r 0.8, against 1.09 and 0.22 uncontested; within like issues (same type and priority,
11 groups with 3 or more each way) 3.45 times, slower in 9 groups, quicker in 2 (p 0.07). On 18 contested issues in
the second half where the winner and another claimant both have the model's forecast in their own context, the
winner is the better ranked in 9 (50%, chance): whoever holds the issue last is not the one the model would pick.
Where the better ranked did win, 1.08 times the forecast and 0.11 over; where not, 44 times and 0.56 over, on 9
issues each. The log cannot tell a contest
from an agreed handover, and a hard issue may be handed on because it is hard, so the slowness may be the cause of
the contention rather than its effect.

Whether the issue was hard before the contest (2026-12-05): development is an issue's first job, so no job precedes
the claims; its story points, estimated at planning, are what is known of it before them. Contested issues carry 2.60
times their like issues' story points, uncontested 1.00 (17 contested with points, 502 uncontested; within like issues
2 groups, both higher, too few to test). After the contest, the same issues' other jobs (review, integration,
testing), done by others, run 2.74 times the model's forecast, the uncontested 1.58; within like issues 1.80 times,
slower in 9 of 11 groups (p 0.07). Both point the same way: the contested issues were the larger and harder ones,
estimated so before anyone claimed them and slower for everyone after. Hardness goes with the contention; the contest
is not shown to add to it.

### Attribution within the week and like issues

No weekly rota shows in the records: each week a pool of about three integrators shares the integrations (the
busiest a median 46%), close to evenly by issue, leaning a little by component (an integrator's issues overlap the
others' components 0.045 against 0.052 shuffled). Within one week and one kind of issue, who took an issue is near
chance, a stand-in for random assignment. Each job's work as a ratio to the model's forecast of it, against its
cell's median, cells of the same ISO week, type, priority and components (testing/sources/moodle/integrators.py,
integrators.txt, 2026-12-07; 200 shuffles of the agents within cells):

- Integrators (2,459 records in 879 cells, 16 integrators): 2.5% of the variation lies between them, beyond every
  shuffle; their medians 0.97-1.18 times their cells' (quartiles). By week, type and priority alone, 2.1%, and their
  order across the two halves of the dates does not hold (rank correlation -0.29, few integrators). Integrators
  differ a little, not stably.
- Testers (2,978 records in 1,121 cells, 55 testers): 9.7% between them, beyond every shuffle; medians 0.86-1.15
  times their cells'; their order holds across the halves (+0.52, shuffled +0.00). By week, type and priority alone,
  11.2% and +0.75. Testers differ, stably, with the week and the kind of issue held.

The nearest the verified sources come to random assignment: who tests an issue matters beyond the issue, who
integrates it hardly.

### Deviations, the certain overruns set aside

With half an issue's steps done (claims.txt, 2026-12-05; 500 issues, 24% overrunning): the summed flag followed by
an overrun 81% of the time, a single step's 68%. Leaving out the 78 whose time so far already passed the whole
issue's r 0.8 (422, 9% overrunning): the summed flag 45%, catching 48% of overruns; a single step's 31%, catching 55%.
Weaker than first read, still five times the base. Earlier, at a third of the steps (the 54 already past left out;
384 issues, 13% overrunning): a flag followed by an overrun 34% of the time, catching 34%: still useful early.

### Contracts over the eligible agents

Each job's contract, turnaround, forecast from the pooled records of the agents eligible for it, against everyone's
(contracts-eligible.txt; 300 second-half projects, 1,016 jobs): 85% either way, 0.19 over at r 0.8 either way, job by
job identical (developer 99%, integrator 63%, peer reviewer 135%, tester 68%). With no floor, every agent who has done
a job is eligible for it, so their records are everyone's. With a floor of five first-half records at the job
(contracts-eligible-floor5.txt): 85% either way, 0.19 over either way, job by job within two points; the eligible
agents' forecast closer on 589 jobs, further on 427 (p < 0.001), by too little to move the typical error.

The general form across sources (within-week.txt, testing.forecasting.within_week, the week with type and priority; rerun
2026-12-07, each issue step against the model's forecast first): developers 10.2% between them (+0.30 across halves),
peer reviewers 11.0% (+0.56), testers 11.2% (+0.75), integrators 2.1% (-0.29), each beyond every shuffle.

### Checks on chance (2026-12-05)

- Deviations, clean (claims.txt): with the outcome the steps still to come over their own r 0.8, the flag follows the
  base (half done: 18% against 17%; a third done: 23% against 18%). The 45% against 31% before counted the flagged
  steps in their own outcome: no warning ahead of time shown.
- Criteria (floors.txt, rerun 2026-12-16; gap in overruns at r 0.8, excluded less admitted): the r 0.8 floor +0.16,
  no placebo draw of 50 as high, +0.07 to +0.24 resampling agents (37 and 34); the experience floor +0.09 (1 draw;
  +0.00 to +0.16); the level floor +0.02 (18 draws), not beyond chance. Against the agent's own forecast: the
  experience floor +0.07 (1 draw; +0.01 to +0.15), the r 0.8 floor +0.00 (22 draws), the level floor -0.10 (48): only
  experience adds to a forecast that knows the agent. Before the rebuild (2026-12-07) the level and r 0.8 floors
  showed (+0.11), experience not (+0.02).
- Persistence within the week and like issues (within-week.txt, 2026-12-07; integrators.txt): testers +0.75 on 15, 1
  of 199 shuffles as high (with components, +0.52 on 13, 7 of 200); peer reviewers +0.56 on 20, none of 200;
  developers +0.30 on 14, 23 of 199, not shown; integrators -0.29 on 5, not shown.

### Working time against elapsed time

Each step's turnaround read as working time, Monday to Friday 09:00-17:00 on the records' clock, fitted and forecast
by the model in working time, carried back from the step's actual start and scored against the elapsed record
(testing/forecasting/working_time.py, working-time.txt, 2026-12-08; 1,000 steps with one record, 64% starting outside the
calendar): the whole level (89% elapsed, 91% working). Integration review 85% to 69%; Testing worse, 74% to 87%; the
rest level. The weekday as context at Testing gains either way (74% to 44% elapsed, 87% to 62% working), so it is
not the weekend. When the work starts (working-time-starts.txt): integration 39% between 00:00 and 06:00, its 14
integrators alike (23-33% inside the calendar); Testing spread evenly over the day, 44 of 51 testers under half
inside; almost nothing at weekends at either. On the clock the work keeps (working-time-clocks.txt), the calendar
offset to put most starts inside: integration's clock 10 hours ahead (its integrators 7 to 10), 65%; Testing's 2
hours ahead (its testers -1 to +5), 83%, still worse than elapsed; each agent's own clock 66% and 84%. A calendar
fits integration, a team keeping one clock, and not Testing, whose testers keep their own. Fitted on the records begun
before the median start alone and scored after it, against three placebos each giving every agent another agent's
clock (working-time-clocks-past-placebo3.txt, 2026-12-08, 1,000 steps): integration 66% elapsed, 63% on the records'
clock, 62% on the step's (7 hours ahead), 64% on each agent's, the placebos 63%; Testing 74%, 83%, 68% on the step's
(4 hours ahead), 78% on each agent's, the placebos 68-72%. Agents' own clocks add nothing; on these later issues
integration gains little from any calendar.

### Running steps counted in the other forward tests

The steps running at each cut counted at least as long as they had run (2026-12-08): progress, the learning curve
forward and floors (unfolding-turnaround-paired-bounded.txt, learning-curve-bounded.txt, floors-bounded.txt) within a
point, few steps running at a cut.

### Less history needed, with type and priority

The learning curve forward, the running steps capped, with the issue's type and priority read by the model and the
reference class alike (learning-curve-bounded-cap-type-priority.txt, 2026-12-09; 200 issues of the latest third, two
draws of 10 past issues each, against all 9,330). The descriptors were never read before: the dataset sets none for
turnaround.

- From 10: the model forecasts 243 of 400, the reference class 304 (both 400 without the descriptors). On the 243:
  the model 125% (0.53 over at r 0.8), the reference class 223% (0.49).
- From all: both forecast all 200; the model 68% (0.26), the reference class 70% (0.31).
- Without the descriptors (learning-curve-bounded.txt): from 10, 85% (0.41) against 95% (0.37); from all, 69% (0.28)
  against 71% (0.34).

Type and priority split 10 issues too thin: fewer forecast, and those worse. From all they change nothing.

Capped without them (learning-curve-bounded-cap.txt): as uncapped, 85% against 95% from 10, 69% against 71% from all.
With them and the fallback, each dropped where its value has no past, the reference class's where fewer than 20
match (learning-curve-bounded-cap-type-priority-fallback.txt): all 400 forecast from 10, the model 93% (0.44) against
95% (0.37); from all 68% (0.26) against 71% (0.32). The fallback restores every forecast; the model stays worse from
10 than without the descriptors.

### The specification re-stated

On 901 estimated issues (marked-restated-turnaround.txt): those with a title, description or story points changed after
estimation (400) 1.12 times their forecast, 0.55 over the median, against 1.01 and 0.51; within type and priority no
difference (0.000, 352 issues).

### Contracts re-issued with a new date

16,400 issues by their fix version (marked-fix-version-turnaround.txt): taken off and replaced during the work on 7,040,
before it on 200, after it on 935, never on 8,214. Against the forecast all alike (0.93 to 0.98 times, 0.46 to 0.49
over the median); within type and priority −0.04 to +0.04.

### Rework as a likelihood

Failed as a 0 or 1 (categorical.txt): at peer review, 370 forecast, 66% failed, the model's chance 0.76, Brier 0.231
against the base rate's 0.225 (skill −0.02); at test, 490, 3% failed, 0.031 against 0.032 (+0.03).

### The arcs

The master varied (master-sensitivity.txt, 2026-12-30): its arcs are the moves the issues make, none reasoned, and no
job has more than one step, so there is nothing to vary. As built 82% on 300 issues, scored on their elapsed time.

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
- Testers get quicker with experience (7% per doubling, interval just clear of no change), integrators slower (6%,
  just clear too, on 14); developers and integrators keep their places less than people elsewhere (0.19, 0.30).
