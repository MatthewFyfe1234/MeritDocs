# Loan applications (BPIC 2012): forecasting results

Work and turnaround, hours. Forward folds of one month by first scheduled work, November 2011 to March 2012, 500
applications tested in all, each forecast from the records ended before its month. Typical error:
the median of |actual - forecast| / forecast at r 0.5. Over: the share over the forecast at r, against 1 - r. Full
output in evaluation-work.txt, evaluation-turnaround.txt, executors.txt, executors-weighted.txt and
executor-trends.txt in prospectingclaude/.

## Whole project, against the whole-project baseline

| | Work: model | Work: baseline | Turnaround: model | Turnaround: baseline |
|---|---|---|---|---|
| Typical error | 49% | 47% | 67% | 60% |
| Over at r 0.5 (nominal 0.50) | 0.55 | 0.56 | 0.56 | 0.57 |
| Over at r 0.8 (nominal 0.20) | 0.28 | 0.24 | 0.30 | 0.27 |
| Over at r 0.9 (nominal 0.10) | 0.14 | 0.12 | 0.19 | 0.17 |

Baseline forecast, each step from its own past records alone (no descriptors or context), accumulated along the
process (descriptors-off-turnaround.json, 500 forecast): turnaround 65%, over at r 0.5 / 0.8 / 0.9 0.57 / 0.30 /
0.19. Before the rerun the model matched the baseline and was near calibrated (61% against 59%, 0.24 over at r 0.8);
with the past only the records ended before each month, both run long more often and the model falls behind.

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

Before the rerun, the hour a work item was scheduled, read from the record's time (evaluation-work-hour.txt): worse, the whole
application 47% to 57% and every step worse (leads 60% to 78%); each hour leaves too few like items, and the hour
does not bear on the work. Left out of dataset.json. The saved runs on the same applications (bpic-context.txt): 45%
without, 47% with the hour.

Turnaround with the fallback, on the same 500 applications (bpic-contexts.txt, rerun): load 66%, the staff member's
day 59%, the last 30 days 59% (0.27 over at r 0.8), against 67% without; time elapsed 64% reads earlier steps' timing
early, a look-ahead.

The window (window.txt): leave-one-out the model is 58% (0.24 over at r 0.8) against the baseline's 55% (0.19), forward
67% against 60%; forward the error falls by third of the folds (85%, 74%, 47%) as the past fills. Forecasting during
progress leave-one-out (unfolding-turnaround-paired-others.txt): level after one step, the steps closer after two and
three (121 against 86, p 0.02; 72 against 43, p 0.009), though behind on typical error after three (89% against
66%).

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

Development and stability (executor-trends.txt, each month adjusted):

| Step | Agents | Per doubling of own experience (95% interval) | Getting quicker | Rank correlation, halves |
|---|---|---|---|---|
| Handle leads | 35 | -3.0% (-6.2% to -0.4%) | 66% | 0.86 |
| Complete application | 44 | +2.4% (-0.1% to +5.1%) | 41% | 0.70 |
| Follow up offers | 45 | +1.2% (-0.3% to +2.8%) | 40% | 0.85 |
| Validate application | 18 | -3.2% (-8.4% to +1.8%) | 50% | 0.83 |
| Follow up incomplete files | 42 | +3.3% (-0.7% to +7.4%) | 45% | 0.82 |

## Transfer

Not tested: one kind of application.

## Further tests

What the completer adds downstream (added-downstream.txt): the incomplete-file follow-up in 14% of applications for
the quarter of completers drawing fewest, 30% for the quarter drawing most (1.0% of the variation, rank correlation
0.17); offers 60% against 78% (1.4%, 0.37). Small.

Effects across the network (downstream.txt): who completed the application and the offer follow-up's work, done by
others: persistent (rank correlation 0.53 between halves of the dates), 4.7% of its variation between completers (no
shuffle of 200 as high), the forecast unchanged (68% to 69%). Who handled the lead and the completion: weak (0.22,
2.1%).

Forecasting during progress: the turnaround still to come after k steps done, 500 applications
(unfolding-turnaround-paired.txt), each checkpoint on the applications every arm forecast. Each cell: typical error
(over at r 0.8).

| Steps done | n | Model | Adjusted by the application's own record | Baseline | Closer: model / baseline |
|---|---|---|---|---|---|
| 1 | 296 | 47% (0.33) | 96% (0.41) | 45% (0.31) | 142 / 154 (p 0.52) |
| 2 | 184 | 49% (0.25) | 86% (0.27) | 56% (0.20) | 114 / 70 (p 0.001) |
| 3 | 97 | 74% (0.18) | 89% (0.26) | 80% (0.06) | 69 / 28 (p < 0.001) |
| 4 | 18 | 104% (0.22) | 93% (0.11) | 88% (0.11) | 13 / 5 (p 0.10) |

The model is closer more often from two steps on, though after four its typical error is higher; it runs long at the
first checkpoint (0.33 over at r 0.8), as the baseline does.

Staff on a step (bpic-teams.txt): a work item is worked by one member of staff at a time, so several on a step are
handovers. Each adds little work but much elapsed time; completing the application, large amounts: one 0.19 hours of
work and 1 hour elapsed, two 0.26 and 12, four or more 0.43 and 151, the work per person falling (0.19 to 0.08). An
association: a file passes on partly because it waits on the customer.

Time elapsed in forecasting during progress (unfolding-turnaround-dependent-paired.txt, 1,500 applications): each
step still to do forecast as depending on the time spent before it, level for two steps, then a few points better
(after three 79% against the model's 83%, after four 92% against 95%), both behind the baseline's typical error
there (77%, 92%). The same run has the model closer than the whole application from two steps on, 324 against 242,
then 220 against 92, then 50 against 23 (all p < 0.01).

The handovers from the source's sessions (bpic-handovers.txt, each a START and its COMPLETE by one member of staff):
- During a step's progress: the time still to come after the 1st, 2nd or 3rd session, forecast from earlier applications
  at the same session and time elapsed, gains nothing from knowing how many handovers there were so far (offers 51%
  either way after two sessions, completion 99%): the sessions and the time elapsed already carry it.
- Within like sessions (the step, the session's place, the time elapsed, the hour it ended), the next session comes
  far later when someone else takes it up: offers 72 hours against 0.6 when the same person continues, completion 11
  against 0.7, incomplete files 8 against 0.3. A session followed by its own author is the work continuing; one taken
  by someone else is the item gone back to the queue (a customer not reached, called again days later by whoever is
  on), so the handover marks the waiting more than it causes it.

Each context with and without the descriptors (coupled-turnaround.txt, 500 applications): none 65%, the hour 53%,
the staff member 62%; the descriptors 67%, with the hour 59%, with the staff member 65%; all 0.30-0.33 over at r 0.8.
The hour is untied to the amount (Cramer's V 0.05) and sharpens the forecast either way, most at completion (164% to
97%) and leads (91% to 74%); the staff member adds a few points.

Work and waiting apart (elapsed.txt): leads 94% waiting, validation 86%, completion 34% (63% between sessions), the
offers wholly after the work; the work 0-4%. Forecast through the model (500 steps): the wait 100% (0.19 over at r
0.8), the work 50% (0.19), the turnaround 85% (0.17), as wait and work summed 338%. A staff member's wait persists
between the halves of the dates (+0.56, 41 staff; work +0.69); as context they sharpen the wait a little (100% to
96%) and worsen the work (50% to 87%, 0.37 over at r 0.8). Each wait goes to whoever took the item from the queue.

The spread around the forecast (simulation/modality.py, modality.txt; each step's work, log errors leave-one-out on
400 applications, tested for a second mode holding 5% or more of the records): the offers' follow-up has one (a tenth
logged in seconds, 0.004 hours against 0.17), with nothing and with the descriptors, gone with the staff member, who
tells its records apart (Cramer's V 0.64, no shuffle as high): some staff log the call at once. A random label also
removes it, the mode borderline. The other four steps unimodal.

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
