# Loan applications (BPIC 2012): forecasting results

Work and turnaround, hours. Forward folds of one month by first scheduled work, November 2011 to March 2012, 500
applications tested in all, each forecast from the records ended before its month. Typical error:
the median of |actual - forecast| / forecast at r 0.5. Over: the share over the forecast at r, against 1 - r. Full
output in evaluation-work.json, evaluation-turnaround.json, executors-weighted.txt and
executor-trends.txt in prospectingclaude/.

## Whole project, against the whole-project baseline

| | Work: model | Work: baseline | Turnaround: model | Turnaround: baseline |
|---|---|---|---|---|
| Typical error | 49% | 47% | 67% | 60% |
| Ratio error (over and under alike) | 67% | 64% | 99% | 87% |
| Over at r 0.5 (nominal 0.50) | 0.55 | 0.56 | 0.56 | 0.57 |
| Over at r 0.8 (nominal 0.20) | 0.28 | 0.24 | 0.30 | 0.27 |
| Over at r 0.9 (nominal 0.10) | 0.14 | 0.12 | 0.19 | 0.17 |

The 500 are spaced evenly through the applications eligible, so the figures carry the sample's variation: on every
application, no sample (7,801; attribution-loans-every.txt), turnaround 70% against 65%, over at r 0.8 0.31 and
0.27; on 500 shifted half a step, none of them the same, 68% against 66% (attribution-sample-swing.txt).

Baseline forecast, each step from its own past records alone (no descriptors or context), accumulated along the
process (descriptors-off-turnaround.json, 500 forecast): turnaround 65%, over at r 0.5 / 0.8 / 0.9 0.57 / 0.30 /
0.19. With the past only the records ended before each month, both run long, and the model is behind.

## Steps, against the plain median of the step's past records

Work, scaled by the amount requested.

| Step | n | Model / plain | Over at r 0.5 / 0.8 |
|---|---|---|---|
| Handle leads | 242 | 58% / 50% | 0.47 / 0.22 |
| Complete application | 393 | 37% / 38% | 0.54 / 0.25 |
| Follow up offers | 272 | 87% / 71% | 0.56 / 0.23 |
| Validate application | 183 | 49% / 47% | 0.58 / 0.28 |
| Follow up incomplete files | 103 | 92% / 91% | 0.54 / 0.28 |

## Context

The hour a work item was scheduled, read from the record's time, as context for its work, with the fallback
(bpic-context.txt, rerun 2026-11-29 at the main settings, 500 applications): worse, the whole application 56% against
49% without; each hour leaves too few
like items, and the hour does not bear on the work. Left out of dataset.json.

The hour as context with the fallback against four placebos, the hours shuffled among each step's own records
(bpic-hour.txt, 500 applications): the whole application 59% against 67% without and 64-68% for the placebos (0.29-0.33
over at r 0.8); leads 81% against 93-94%; the other steps within a point or two of the placebos. The hour's gain is
beyond chance. Mixed in rather than filtered (mixed-contexts.txt, by h / (h + 20) as for agents): 57%, its placebo
mixed alike 68%, against 59% filtered and 67% without.

The hour within each staff member's own steps (within-agent.txt; the share of a step's log turnaround the hour
explains among one staff member's steps, against shuffles within them, 0.3-0.9%): leads 28.6%, completion 5.8%,
validation 4.0%, offers 0.4% and incomplete files 0.7% (both within chance). Across everyone, leads 32.1%: the hour,
not who works then.

The ladder of gains, leave-one-out (ladder.txt, 500 applications, turnaround, 2026-12-07): the whole application
98%, its steps 59%, with the descriptors 57%, the hour 50%, the staff member mixed in 53%, and only where they have
five or more executions at the step 53%; the whole application with the descriptors 54%; 0.23-0.24 over at r 0.8.
With a 95% interval on each rung's gain, the applications resampled (2026-12-08): the steps a gain (-46 to -31
points), the hour too (-12 to -2); the descriptors and the staff member within chance.

Turnaround with the fallback, on the same 500 applications (bpic-contexts.txt, rerun): load 66%, the staff member's
day 59%, the last 30 days 59% (0.27 over at r 0.8), against 67% without; time elapsed 64% reads earlier steps' timing
early, a look-ahead.

The window (window.txt): leave-one-out the model is 58% (0.24 over at r 0.8) against the baseline's 55% (0.19), forward
67% against 60%; forward the error falls by third of the folds (84%, 74%, 47%) as the past fills. Forecasting during
progress leave-one-out (unfolding-turnaround-paired-others.txt): level after one step, the steps closer after two and
three (121 against 86, p 0.02; 72 against 43, p 0.009), though behind on typical error after three (91% against
66%; rerun 2026-12-07).

## Executors

Work at a step one agent did alone (executors-weighted.txt): pooled, the agent's own, and the two mixed with own's
share h / (h + k), best k shown; each arm on the same cases.

| Step | Agent's past records | Pooled | Own | Mixed | n |
|---|---|---|---|---|---|
| Follow up offers | 20-100 | 85% | 31% | 30% (k 5) | 22 |
| Follow up offers | 5-20 | 79% | 74% | 65% (k 20) | 15 |
| Follow up incomplete files | 5-20 | 56% | 71% | 46% (k 20) | 8 |
| Handle leads | 20-100 | 56% | 62% | 52% (k 50) | 140 |
| Handle leads | 100+ | 60% | 78% | 72% (k 50) | 72 |
| Complete application | 20-100 | 34% | 33% | 32% (k 20) | 117 |
| Validate application | 20-100 | 47% | 32% | 33% (k 5) | 33 |
| Validate application | 100+ | 44% | 45% | 44% | 87 |

Development and stability (executor-trends.txt, each month adjusted; each step done by one employee against the
model's forecast of it, 2026-12-07):

| Step | Agents | Per doubling of own experience (95% interval) | Getting quicker | Rank correlation, halves |
|---|---|---|---|---|
| Handle leads | 33 | -5.1% (-9.3% to -1.5%) | 64% | 0.70 |
| Complete application | 34 | -0.6% (-2.5% to +1.5%) | 44% | 0.81 |
| Follow up offers | 10 | +11.6% (+5.1% to +18.6%) | 20% | too few |
| Validate application | 6 | -0.8% (-3.7% to +2.4%) | 50% | 0.90 (5) |
| Follow up incomplete files | 8 | +7.9% (-10.0% to +20.8%) | 38% | too few |

The follow-ups are mostly shared between staff, so few employees remain; the offers' slowing is on 10.

## Transfer

Not tested: one kind of application.

## Further tests

### Running steps as at least this long

Each step running at a month's start entered its past at least as long as it had run, its value drawn from the
step's ended values that long or longer (simulation/running_bound.py, running-bound.txt; per-domain.txt, arms declared
in advance), on all 500 applications: the model 67% to 61% (0.30 to 0.26 over at r 0.8), but the ratio error, over
and under alike, barely moves (99% to 98%) and application by application it is a coin toss (closer in 249 against
247). The baseline stays ahead (60%, ratio error 87%; closer than the bounded model in 282 against 217, p 0.004). The
typical error's gain is the forecasts running less high, not running closer. Given running applications as a lower
bound too (testing/forecasting/baseline_bound.py, baseline-bound.txt), the baseline 57% (ratio error 85%), closer than the
bounded model in 289 applications against 211 (p 0.001; by fold 0.125, the floor four folds allow).

Each scored against itself, the bound changes neither beyond chance (the model closer than as is in 249 against 247,
the baseline in 228 against 211, p 0.45). During progress (testing/forecasting/bound_paired.py, bound-paired-turnaround.txt,
601 checkpoints both forecast), level: after one step 46% to 47% (closer in 162 against 134, p 0.12), after two 49%
to 50% (further in 106 against 80, p 0.07). Proper scores with both arms bounded (proper-scores-both.txt): the
baseline ahead on pinball loss (0.37 against 0.44, the interval clear of zero) and on the error by the actual (56%
against 62%).

Under the one rule, capped (baseline-bound-cap.txt, 2026-12-09; see EVIDENCE): the model 61% (0.28 over at r 0.8)
against the baseline's 58% (0.24), the baseline closer in 286 against 213 (p 0.001), pinball 0.38 against 0.46.
The Kaplan-Meier fill (-km) and the past settled (settled.txt: 63% against 57%, 288 against 212) alike: an honest
loss. Where it sits (testing/forecasting/where_level.py, where-level.txt): in the 62 applications whose process is
completion alone, the model 1420% against 135%, the baseline closer in 47; elsewhere level.
With contexts on (baseline-bound-cap-contexts.txt, 2026-12-09) the same to the application: dataset.json sets no
context for the loans (the hour left out), so the hour's gain (bpic-hour.txt) is not in it. With no descriptors in
either arm (baseline-bound-cap-nodesc.txt): the model 61% against the baseline's 99%, closer in 350 against 150,
pinball 0.44 against 0.60. The baseline's lead is its descriptors: on the application as a whole they are worth 40
points to it, on the steps nothing.

Which of them (baseline-bound-cap-only-*.txt, where-level-cap-only-*.txt, 2026-12-09): the amount alone leaves the
baseline at 98%, the model 61% and closer in 343 against 157; the counts of the application's parts alone (leads,
forms, offers, files, missing items) give the baseline its lead back, 57% against 61%, closer in 297 against 203, and
in the completion-only applications 143% against 967%, closer in 49 of 62. The baseline matches on which parts an
application came to have: one with a completion and no offer is one that stopped there, a part known only at the
end. The selection is read as it ended, in both arms (see the module's limit), and the whole application's class
turns the hindsight into its forecast more directly than the steps do.

The selection as known at filing (simulation/at_filing.py, baseline-bound-cap-filed.txt, 2026-12-09; the instances
whose steps had begun by the application's first record, 6,145 of 9,606 applications grew after it), both arms under
the rule, the baseline's class read at filing too: the model 5597% against the baseline's 93%, closer in 120 against
380; pinball 1.63 against 0.58. The model forecasts the steps of the parts it is given, at filing mostly completion
alone; the baseline's class, applications alike at filing, carries what they grew into. Both read the final
selection before, and the model gained most from it.

Re-forecast as the selection grows (testing/forecasting/as_known.py, as-known-turnaround-cap.txt, 2026-12-09; both arms from
the selection known after k steps, the baseline's class past applications as they were after as many, the rule in
both): the baseline ahead at filing and after one step (closer in 303 against 197, 194 against 102), level after
two, the model ahead after three and four (73 against 26, 16 against 4).

### Agents on a step

Staff on a step (bpic-teams.txt): a work item is worked by one member of staff at a time, so several on a step are
handovers. Each adds little work but much elapsed time; completing the application, large amounts: one 0.19 hours of
work and 1 hour elapsed, two 0.26 and 12, four or more 0.43 and 151, the work per person falling (0.19 to 0.08). An
association: a file passes on partly because it waits on the customer.

### The handovers from the source's sessions

The handovers from the source's sessions (bpic-handovers.txt, each a START and its COMPLETE by one member of staff):
- During a step's progress: the time still to come after the 1st, 2nd or 3rd session, forecast from earlier applications
  at the same session and time elapsed, gains nothing from knowing how many handovers there were so far (offers 51%
  either way after two sessions, completion 99%): the sessions and the time elapsed already carry it.
- Within like sessions (the step, the session's place, the time elapsed, the hour it ended), the next session comes
  far later when someone else takes it up: offers 72 hours against 0.6 when the same person continues, completion 11
  against 0.7, incomplete files 8 against 0.3. A session followed by its own author is the work continuing; one taken
  by someone else is the item gone back to the queue (a customer not reached, called again days later by whoever is
  on), so the handover marks the waiting more than it causes it.

### Each context with and without the descriptors

Each context with and without the descriptors (coupled-turnaround.txt, 500 applications): none 65%, the hour 53%,
the staff member 62%; the descriptors 67%, with the hour 59%, with the staff member 65%; all 0.30-0.33 over at r 0.8.
The hour is untied to the amount (Cramer's V 0.05) and sharpens the forecast either way, most at completion (164% to
97%) and leads (91% to 74%); the staff member adds a few points.

### The spread around the forecast

The spread around the forecast (testing/forecasting/modality.py, modality.txt; each step's work, log errors leave-one-out on
400 applications, tested for a second mode holding 5% or more of the records; rerun 2026-12-17): the offers'
follow-up has one (a tenth logged in seconds, 0.004 hours against 0.14), with nothing and with the descriptors, gone
with the staff member, who tells its records apart (Cramer's V 0.67, no shuffle as high): some staff log the call at
once. A random label leaves it; the hour removes it too but does not tell its sides apart (0.19, shuffles to 0.35). The other four steps unimodal.

### Work and waiting apart

Work and waiting apart (elapsed.txt): leads 94% waiting, validation 86%, completion 34% (63% between sessions), the
offers wholly after the work; the work 0-4%. Forecast through the model (500 steps, rerun 2026-12-17): the wait 100%
(0.18 over at r 0.8), the work 51% (0.22), the turnaround 86% (0.19), as wait and work summed 373% (0.47). A staff
member's wait persists between the halves of the dates (+0.56, 41 staff; work +0.69); as context they barely sharpen
the wait (100% to 99%) and worsen the work (51% to 98%, 0.44 over at r 0.8). Each wait goes to
whoever took the item from the queue.

### What the upstream agent adds downstream

What the completer adds downstream (added-downstream.txt): the incomplete-file follow-up in 14% of applications for
the quarter of completers drawing fewest, 30% for the quarter drawing most (1.0% of the variation, rank correlation
0.16); offers 60% against 78% (1.4%, 0.38). Small.

### Forecasting during progress

Forecasting during progress: the turnaround still to come after k steps done, 500 applications
(unfolding-turnaround-paired.txt, rerun 2026-12-07), each checkpoint on the applications every arm forecast. Each
cell: typical error (over at r 0.8).

| Steps done | n | Model | Adjusted by the application's own record | Baseline | Closer: model / baseline |
|---|---|---|---|---|---|
| 1 | 296 | 46% (0.33) | 95% (0.42) | 45% (0.31) | 145 / 151 (p 0.77) |
| 2 | 186 | 49% (0.25) | 86% (0.27) | 56% (0.20) | 111 / 75 (p 0.01) |
| 3 | 99 | 75% (0.17) | 88% (0.25) | 81% (0.08) | 71 / 28 (p < 0.001) |
| 4 | 20 | 132% (0.30) | 96% (0.20) | 92% (0.20) | 15 / 5 (p 0.04) |

The model is closer more often from two steps on. After four its typical error as a share of the forecast is higher,
on 20 applications, but in hours it is 46 against the baseline's 128: the model forecasts little time left, and a
share of a small forecast reads large;
it runs long at the first checkpoint (0.33 over at r 0.8), as the baseline does.

### Time elapsed in forecasting during progress

Time elapsed in forecasting during progress (unfolding-turnaround-dependent-paired.txt, rerun 2026-12-07, 1,500
applications): each step still to do forecast as depending on the time spent before it, level for two steps, then a
few points better (after three 79% against the model's 81%, after four 91% against 96%), both behind the baseline's
typical error after three (77%) and level with it after four (92%). The same run has the model closer than the whole
application from two steps on, 334 against 237, then 222 against 95, then 55 against 23 (all p < 0.001).

### The project's own record

The application's own record so far, gentler than the adjustment above (own-record.txt): how far its done steps ran
over their forecasts carried into the rest by a share fitted on up to 100 applications finished before its month
began. After one step a share of 0.11, level with the model (closer in 102, further in 110); after two 0.23 and worse,
56% against 49%, further in 113 against 73 (p 0.004), as against a placebo (another application's record); after
three 0.06, too few to read. With the running steps counted (own-record-bounded.txt) the same. The record does not
carry.

### Effects across the network

Effects across the network (downstream.txt, against the model's forecast of the later steps, 2026-12-07): who
completed the application and the offer follow-up's work, done by others: 4.3% of its variation between completers
(no shuffle of 200 as high), weakly persistent (rank correlation 0.24 between halves of the dates), the forecast
unchanged (the second half from the first, 73% to 72%). Measured fairly, 1.2% (12 shuffles as high), not persistent
(0.06). Who handled the lead and the completion: weak (0.23, 2.1%).

### Criteria on performance, newcomers set aside and placebos

Floors set at the cut, everything read through the model (floors.txt, 2026-12-07; work, 5 steps, 4,000 second-half
steps done by one employee, against the model's forecast, which already reads the application, so floors-like.txt
is the same): the level floor admits 0.71 times the forecast and 0.09 over its r 0.8, against 0.90 and 0.17; the r
0.8 floor the same. The experience floor a little better (0.80 and 0.13 against 0.88 and 0.18), level among those
known before the cut (0.80 and 0.14): the newcomers'.

### Deviations, the certain overruns set aside

With half an application's steps done, turnaround (claims.txt; 331 applications, 26% overrunning): the summed flag
followed by an overrun 45%, a single step's 35%; leaving out the 5 already past the whole's r 0.8, 40% and 30% (25%
overrunning). A modest warning. Earlier, at a third of the steps (214 applications, 20% overrunning): a flag
followed by an overrun 16% of the time, none.

### Allocation from the trace, read back

Each second-half job done by one employee alone (work), the eligible at the cut (5 or more executions, the model's
count) ranked by the model's forecast in each one's context (allocation.txt, 2026-12-07; 1,500 jobs drawn, 1,390
scored): the top pick did 42, 0.71 times the model's forecast and 0.05 over its r 0.8, against the others' 0.81 and
0.12; within like applications 0.84 times, quicker in 2 of 4 groups; 5 of 50 placebo picks as quick, the interval
resampling 40 employees 0.50 to 1.15. The pick read at r 0.8 did 57 jobs, 0.62 times the forecast and 0.02 over,
within like applications 0.70 times, quicker in all 4 groups (p 0.13). Suggestive only.

### Contracts over the eligible agents

Rerun 2026-12-17 (contracts-eligible.txt; 666 jobs): with no floor every agent at a job is eligible, so the pooled
forecast is everyone's, 89% each. With a floor of five, 89% against 90%, closer on 290,
further on 376, the application completer's worse (188% against 165%).

### Attribution within the week and like applications

Each step done by one employee, as a ratio to the model's forecast of it, against its cell's median, the same ISO
week and kind of application (within-week.txt, 2026-12-07; about 40 employees a job): 8-56% of the variation between
employees at each job, beyond every shuffle; their order holding across the halves at completing the application
(+0.79 on 21) and handling the lead (+0.62 on 19), shuffled about 0; the offer and incomplete-file follow-ups too few
in both halves.

### Checks on chance (2026-12-05)

- Deviations, clean (claims.txt): the outcome the steps still to come over their own r 0.8; half done, the summed flag
  followed 40% of the time against a 33% base; a third done, 16% against 22%. Weak.
- Criteria (floors.txt, 2026-12-07): the level and r 0.8 floors +0.09 each, no placebo draw of 50 as high, +0.04 to
  +0.13 resampling about 58 employee-steps each side; the experience floor +0.05 (2 draws; -0.02 to +0.13).
  Against the agent's own forecast (2026-12-08): the level and r 0.8 floors -0.06 and -0.08, -0.13 to -0.01 and
  -0.14 to -0.03, the admitted over their own forecast more often; the experience floor +0.00. Nothing beyond a
  forecast that knows the employee.
- Persistence within the week (within-week.txt, 2026-12-07): completers +0.79 on 21 and lead handlers +0.62 on 19,
  none of 200 shuffles as high; the validators' +0.90 on 5, 11 of 200, not shown.

### Working time against elapsed time

Each step's turnaround read as working time, Monday to Friday 09:00-17:00, fitted and forecast by the model in
working time, carried back from the step's actual start and scored against the elapsed record
(testing/forecasting/working_time.py, working-time.txt, 2026-12-08; 1,000 steps with one record, 38% starting outside the
calendar): the whole 87% to 79%, calibration kept (0.23, 0.22 over at r 0.8); leads 94% to 81%, the incomplete
files 96% to 92%, the rest level. Records over five times their step's median working time trimmed (10%): on those
kept 79% elapsed, 70% working, 66% trimmed. On the clock the work keeps (working-time-clocks.txt): the steps' clocks
within 0 to 4 hours of the records', so the bank keeps one; each agent's own clock 75% on the whole and leads 67%,
but the step's clock takes leads to 96%, and an agent's clock is fitted on as few as 10 of their records, the one
scored among them. Fitted on the records begun before the median start alone and scored after it, against three
placebos each giving every agent another agent's clock at the step (working-time-clocks-past-placebo3.txt,
rerun 2026-12-29, 968 steps): the whole 83% elapsed, 74% on the records' clock, 72% on each agent's own, the placebos
73-81%; leads 98%, 84%, 81%, the placebos 98%, 87% and 73%. The gain is working time itself; an agent's own clock adds
no more than another agent's can.

### Running steps counted in the other forward tests

The steps running at each cut counted at least as long as they had run (2026-12-08): during progress
(unfolding-turnaround-paired-bounded.txt), after one step 46% to 47%, 0.33 to 0.25 over at r 0.8, after four 132% to
107% (20 applications); the learning curve forward at the full past (learning-curve-bounded.txt) 58% to 54%, 0.25 to
0.21; floors (floors-bounded.txt) unchanged.

### Less history needed, with every categorical descriptor

No categorical descriptor to add (learning-curve-bounded-cap-categorical.txt, 2026-12-09), so the run is the forward
learning curve with the running steps capped. From 10: the model forecasts 400 of 400, the reference class 245; on
the 245, 65% (0.29 over at r 0.8) against 74% (0.47), as before. From all: 57% (0.23) against 51% (0.20).

### Self-selection from the queue

Items taken out of order, an older item of the step still waiting, sit slightly lower among those waiting by their
forecast work (queue-choice-quicker-work.txt): 0.46 against 0.50 in order at leads, complete and offers, alike at
validate, the other way at incomplete (0.53 against 0.46). Picks from one queue at one time are not independent, so
the intervals are too narrow. Staff who pick out of order do no better against the forecast
(queue-choice-beat-work.txt): 0.96 times within 40 staff (23 quicker, 17 slower, p 0.43), across staff −0.11.

Staff do not pick to their own advantage (queue-choice-advantage-work.txt, 1,500 picks): the picked item's place among
those waiting by the starter's own forecast work is 0.51 to 0.56 at every step, where 0.5 means it plays no part.

Items scheduled by one member of staff and started by them wait, by member, as they did before (rank correlation +0.35
across halves, 35 staff); started by another, +0.73 (42) (queue-choice-own-wait-work.txt). Waits belong to the
starter more than to who scheduled.

The recorded queues replayed under other rules (queue-choice-dispatch-work.txt): the mean wait is the same under any
rule, so only the median and the tail move. Shortest forecast work first takes the offers' median from 0.1 hours as
recorded to 0.5 (oldest first 71.9) and validation's from 52.6 to 4.2 (oldest 52.0, share over a day 0.76 to 0.31).
At offers the recorded order already does better than shortest first; at validation it is close to oldest first.
At random the medians are the same as shortest forecast first (offers 0.5, validation 4.2), and so with each item's
actual work known: the forecast's order adds nothing a random order does not. With the start times as recorded a rule
only reorders who waits; whether one saves time needs a simulation of the staff, which the log does not give.

### Offers re-issued

Against the forecast of the follow-up (offers-turnaround.txt, 5,006 applications): one offer 0.96 times, over r 0.8
0.17; two 1.33, 0.31; three or more 1.35, 0.32; within quarters of the amount, two or more 13.8 points more over. A
later offer is made during the follow-up, so part of this is mechanical.

The chance of a further offer, read as the follow-up runs (offers-chance.txt): at its start no better than the overall
rate (Brier 0.205 both); at half the median follow-up 0.121 against 0.143, at the median 0.123 against 0.144. Mixing
the forecast by that chance leaves the over at r 0.8 where it was (0.196 to 0.202 against 0.200).

Forecast again when the second offer is made (reforecast.txt, 600 follow-ups): 48% at the start (0.35 over r 0.8),
34% (0.25) knowing only the time elapsed, 34% (0.19) knowing the offer, closer 327 against 273 (p 0.03). The offer
mostly corrects the calibration.

### The whole application's value

The application's turnaround against the model's whole-project forecast and the critical path of the steps' medians
(converging-turnaround-whole.txt, 7,801 applications): typical error 70% against 82%, the model over r 0.5, 0.8, 0.9
0.59, 0.31, 0.20, the medians over their single forecast 0.65. By steps taken: alike on one step (134%), the model
ahead on two (91% against 143%) and five (34% against 46%), alike on three and four (36%).

### Agents of two types

The first decision after submission (decision-agents.txt, 13,086 applications): the system (resource 112) makes 64% to
68% of pre-acceptances and 59% to 61% of declines in each quarter of the amount, at submission (0.01 hours), staff a
median of about an hour (90th percentile 17 to 18). The system's pre-acceptances end activated more often (28% to 40%
by quarter, staff's 15% to 31%) and declined less (17% to 22%, staff's 30% to 45%).

Who pre-accepted, as a context (bpic-preaccepted-by.txt, 500 applications): 67% with and without, 0.30 over r 0.8 both.

### Nodes chosen together

500 applications (claims.txt): the steps' errors go together a little within an application (intraclass +0.15). An
application with more distinct nodes runs shorter against its forecast (−0.26), 0.18 over r 0.8 in the quarter with
most nodes against 0.30 in the rarest. No node is chosen more than once, so instances add nothing here.

### The arcs

The master varied (master-sensitivity.txt, 2026-12-30): its arcs are the moves the applications make, none reasoned,
and no job has more than one step, so there is nothing to vary. As built 62% on 300 applications, scored on their
elapsed time.

## Reading

- Both forecasts run long (0.27-0.30 over at r 0.8 for the whole application, 0.22-0.28 at the steps), a past holding
  only the records ended before each month.
- The loan amount does not scale work: fitted on it, leads and offer follow-up forecast worse than the plain median.
- The model trails the whole-application baseline at the start (67% against 60% turnaround, 49% against 47% work);
  the steps add nothing without a descriptor that scales them.
- The agent cuts the follow-up calls' error most (offers, 85% to 30%); the desk steps forecast about as well pooled.
- The hour a work item was scheduled sharpens the turnaround (65% to 53%), the staff member a little.
- Agents keep their places (rank correlation 0.70-0.86); their own speed changes little with experience.
- During progress the steps lead after two and three steps (49% against 56%, 74% against 80%), level after one.
  Application by application the lead is beyond chance from two steps on (closer in 114 of 184, then 69 of 97).
