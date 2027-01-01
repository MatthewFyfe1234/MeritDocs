# Machine shop (Levy): forecasting results

Hours on the operations, read as effort: an order's hours are the sum over its operations (rerun so 2026-12-08; read
before as time, added along paths, the figures within two points of these). Leave-one-out over the 155 orders whose records hold every operation their features and
the order bring (finished by the export's end, begun within it), each forecast from every other order's records. Typical error: the median of |actual - forecast| /
forecast at r 0.5. Over: the share over the forecast at r, against 1 - r. Full output in evaluation-hours.json and
levy-*.txt (simulation/prospecting.py) in prospectingclaude/.

## Whole project, against the whole-project baseline

| | Model | Baseline |
|---|---|---|
| Typical error | 34% | 41% |
| Ratio error (over and under alike) | 40% | 51% |
| Over at r 0.5 (nominal 0.50) | 0.43 | 0.50 |
| Over at r 0.8 (nominal 0.20) | 0.21 | 0.31 |
| Over at r 0.9 (nominal 0.10) | 0.12 | 0.27 |

Scored on the 125 orders both forecast (the model 150, the baseline 125). Baseline forecast, each step from its own
past records alone (no descriptors or context), accumulated along the process (descriptors-off-hours.json, 155
forecast): 52%, over at r 0.5 / 0.8 / 0.9 0.38 / 0.19 / 0.14.

Forward by month (levy-forward.txt), February's orders from January's and March's from both: 59 of 69 orders forecast,
the model 27% (0.14 over at r 0.8) against the baseline's 53% (0.45).

## Steps, against the plain median of the step's past records

| Step | n | Model / plain | Over at r 0.5 / 0.8 |
|---|---|---|---|
| Machining | 136 | 36% / 55% | 0.53 / 0.23 |
| Machining check | 136 | 63% / 53% | 0.48 / 0.22 |
| Laser marking | 134 | 57% / 56% | 0.50 / 0.26 |
| Flat grinding | 52 | 63% / 66% | 0.48 / 0.26 |
| Lapping | 108 | 47% / 58% | 0.52 / 0.25 |
| Round grinding | 93 | 44% / 70% | 0.54 / 0.26 |
| Final inspection | 155 | 64% / 69% | 0.53 / 0.18 |
| Packing | 155 | 10% / 0% | 0.50 / 0.21 |
| Heat treatment, fixes | 6 and 4 | too few | |

## Context

Each context of a step, read where its first report began, for the whole order on the 150 orders every run forecast,
with the fallback to everyone's records where fewer than 20 past orders share the value (coupled-hours.txt, rerun as
effort 2026-12-08): none 34% (over at r 0.8 0.23); the worker 36% (0.27); the machine 35% (0.23); the shift 38%
(0.21); the weekday 38% (0.26). No context sharpens the order. Load, time elapsed and the worker's day, with the
fallback (levy-contexts.txt, rerun 2026-12-17, the 150 orders): 41%, 34%, 36% against 34% without (0.23-0.26 over at
r 0.8): not supported.

Each context without the descriptors (coupled-hours.txt, the 155 orders): none 52%; the worker 50%; the machine 51%;
the shift 53%; the weekday 53%; all 0.17-0.19 over at r 0.8. The worker stands in a little for the part and quantity
(tied to them, Cramer's V 0.21 each; the machine 0.16 and 0.14, the shift and weekday 0.04-0.10), and adds nothing
once they are known. The descriptors are worth 17 points, no context near it.
The worker's own records pooled with everyone's (coupled-hours-pooled.txt, own's share h / (h + 20)) behave as the
worker as context: 52% to 49% without the descriptors, 34% to 33% beside them (0.24 over at r 0.8).

The hour within each worker's own steps (within-agent.txt): too few workers with ten or more reports at a step (2 to
10) for shuffles within them to tell; only laser marking beyond them (20.6% against 10.2%, two workers).

The hours are worked hours, not elapsed time: an order's hours are a median 0.12 of its span from first start to last
end (calendar-span.txt, 2026-12-08; 10th to 90th percentile 0.05 to 0.32), the rest waiting between operations. So
the forecast is of the order's work, not its duration (against the span 750%).

The reasoned arcs between steps, each dropped alone (master-sensitivity-arcs.txt, 2026-12-08): every one leaves the
order's forecast at 34% (0.23 over at r 0.8). Half the arcs dropped, or each job's steps chained at random
(master-sensitivity.txt), 34% too; each job taken as one step 36% (0.27). As effort the forecast does not rest on
the order reasoned. Read as time, added along paths, the arc from final inspection to packing had carried it (35% to
92%). That arc against the records, on the 172 orders with both: packing began after the final inspection began in
122 (71%), before it in 49, on the same day in 50, and after the inspection had ended in only 63 (37%), the two
steps mostly overlapping (order-levy.txt, to the minute, 2026-12-08: 63 / 60 / 49).

## Executors

The worker's own records against everyone's, and the two mixed, own's share h / (h + k) at k 5, 20 and 50
(levy-executors_.txt), on steps one worker did alone, by the worker's past records at the step, each arm on the same
cases: everyone's level or better almost everywhere, final inspection with 5-20 past records 53% against own 87%
(mixed at k 20 75%, n 33), laser marking with 0-5 60% against 74% (n 35); own better only at laser marking with 5-20
(59% against 64%, n 49) and the machining check with 0-5 (68% against 87%, n 27). No case has a worker with 100 or
more past records at the step, so the earlier machining-check result for such workers is not reproduced.

The machine as the agent (levy-machines.txt, rerun 2026-12-17): no difference (laser 57% each, lapping 49% each); each
step runs on one machine or a few.

Who did an earlier operation, at a later one done by another (downstream.txt, fair: the later worker's own tendency
taken out, upstream workers whose work passed to several; against the model's forecast of the later operation,
2026-12-07): nothing. The machinist at the final inspection 8.4% of its variation, 46 shuffles of 200 as high (13.6%
and 5 before), its forecast 68% to 66%; the laser marker at the final inspection 72% either way, too few markers to
test; the machinist at the machining check (2.7%, 157 as high), the lapper and the grinder at the final inspection,
nothing. Three months: too few workers in both halves to test persistence.

## Transfer

Parts with few orders forecast from the other parts (levy-transfer.txt), k of the part's own orders in training, each
k scored on the orders every arm forecast:

| Part (orders) | k | Scored | Steps, all parts | Steps, own part | Whole, own part | Whole, all parts (part dropped) |
|---|---|---|---|---|---|---|
| Ballnut (44) | 2 / 10 | 10 / 28 | 24% / 36% | 41% / 26% | 41% / 40% | 19% / 26% |
| Cable Head (28) | 2 / 10 | 13 / 14 | 61% / 47% | 69% / 23% | 68% / 25% | 50% / 45% |
| Spur Gear (21) | 2 / 10 | 2 / 4 | 8% / 23% | 36% / 15% | 290% / 48% | 44% / 38% |

The steps fitted on all parts are the better from the first orders; the part's own orders catch up by about ten (the
cable head 23% from its own ten against 47% pooled, the ballnut 26% against 36%). The whole order on quantity alone,
part dropped, does better for the ballnut, worse for the cable head once ten of its own are known (45% against 25%).
The spur gear too few to read.

## Further tests

### Setup against production

Setup against production (levy-setup.txt, from the source's report types): setup is 2,424 of 13,923 hours (17%), at
machining and round grinding. Setup does not grow with the order's quantity (R2 0.02), production does (machining 22
hours per 100 parts, R2 0.41): a fixed part and a part per unit, which the fit's intercept and slope already take.

### Agents on a step

Workers on a step (levy-teams.txt): mostly handovers between shifts (290 steps), some overlapping reports (90), not
crews. Each worker adds a similar share of the hours and the elapsed time grows: machining, large orders, one worker 5
hours and 5 elapsed, two 25 and 65, four or more 55 and 197. The number of workers stands for how long the job ran,
across shifts, more than it shapes it.

### Whether the gain is the decomposition

Whether the gain is the decomposition (levy-pooling.txt): each step still to do forecast from orders on the same
route only, against the model, each step pooled over every order that ran it (rerun as effort 2026-12-08, 155
orders). Level after one and two operations (35% against 35%, 36% against 35%), pooled a few points better from three
to five (after four 38% against 42%, after five 37% against 42%), level after six (43% against 42%), closer about as
often (65 against 67 after one, 38 against 39 after six, no difference beyond chance), and calibrated where
same-route overruns early (0.17-0.20 over at r 0.8 against 0.23-0.31 through four operations). Knowing the route
carries most of the gain over the whole order; pooling across routes adds the calibration and a few points.

### Rejected parts

Rejected parts (levy-rejected.txt, rerun 2026-12-08, unchanged): calibrated, model 0.19 over at r 0.8 against the baseline's 0.31 (0.10 against
0.27 at r 0.9). The typical error is not meaningful: most orders reject none.

### The part's type within orders of similar quantity

The part's type within orders of similar quantity (testing/sources/levy/within.py, category-within.txt): each step's orders
in quarters of their quantity. The type separates the hours within the quarters beyond 1,000 shuffles of the types
within each quarter at machining (p 0.008), the machining check (0.014) and round grinding (0.023), not at lapping,
laser marking or flat grinding. Forecast from the orders in the same quarter, the type makes it worse (52% against
50%, closer in 452 orders against 515, p 0.046; rerun 2026-12-17): 10 to 13 types among about 40 orders a quarter. So the type makes a
difference with the quantity held at half the steps, too thinly recorded to forecast with.

### The spread around the forecast

The spread around the forecast (testing/forecasting/modality.py, modality.txt; each step's log errors, leave-one-out, tested
for a second mode holding 5% or more of the records): packing has one with nothing accounted for (31% of orders at
2 hours against 1), gone with the descriptors, which tell its records apart (Cramer's V 0.44, no shuffle as high);
the weekday leaves it unimodal, only just (bootstrap share 0.05). Machining gains one with the worker as context (6%
of orders far shorter, 2 hours against 22), not with the descriptors alone. The other three steps unimodal
throughout.

### A job's steps added up

A job's steps added up as unrelated (jobs-hours.txt), the inspectors' and finishers' jobs of two or three steps: 248
jobs (2026-12-08); near calibrated (0.22 over at r 0.8, typical error 46%), and as if they ran long together (0.19,
49%).

### Steps running long together

The whole order's operations at the start (correlated.txt, 150 orders, rerun 2026-12-16): summed as the model does,
each drawn on its own, 34% typical error, over at r 0.5 / 0.8 / 0.9 in 0.43 / 0.23 / 0.13; all at the same quantile
32%, 0.53 / 0.18 / 0.09; with a shared factor fitted on the orders finished before each began (a median 0.10), 35%,
0.43 / 0.23 / 0.13, the independent sum's. A shared factor is not shown.

### Contracts re-issued after extension

Contracts re-issued after extension (reissue.txt): each job's contract offered from the selection when the job began
against the one re-offered from the grown selection. Rerun 2026-12-07 with the model's own test of extension (an
extension touches a job through its steps, an instance mapping to them, or its inputs or outputs): 514 of 878 jobs
touched (59%), most keeping their contract (the checks, machining and round grinding, over at r 0.8 the same either
way); the finishing job, whose operations are added as an order goes, 0.69 to 0.22 on 147. Over the 497 forecast:
the original 58% off, over at r 0.8 0.35; re-issued 45%, 0.21; closer in 99, the rest mostly unchanged.

### Forecasting during progress

Forecasting during progress (unfolding-hours-paired.txt, rerun 2026-12-07): the hours still to come after k
operations done, the model from the operations still to do against the whole order's forecast given the hours spent.
Typical error (over at r 0.8), and the orders where each median is the closer:

| Operations done | n | Model | Adjusted by the order's own record | Baseline | Closer: model / baseline |
|---|---|---|---|---|---|
| 1 | 125 | 34% (0.16) | 39% (0.22) | 56% (0.28) | 92 / 33 |
| 2 | 123 | 36% (0.19) | 43% (0.20) | 66% (0.27) | 95 / 28 |
| 3 | 123 | 36% (0.20) | 37% (0.21) | 73% (0.27) | 97 / 26 |
| 4 | 117 | 39% (0.15) | 46% (0.18) | 75% (0.26) | 94 / 23 |
| 5 | 111 | 36% (0.17) | 52% (0.19) | 89% (0.25) | 104 / 7 |
| 6 | 76 | 41% (0.22) | 53% (0.20) | 96% (0.22) | 71 / 5 |
| 7 | 21 | 15% (0.19) | 43% (0.14) | 95% (0.33) | 19 / 2 |

Beyond chance at every checkpoint (sign test p < 0.001): the orders take 31 distinct processes, so which operations
remain says much of what is left. Each checkpoint scored on the orders every arm forecast.

### The project's own record

The order's own record so far, gentler than the adjustment above (own-record.txt, every order): how far its done
operations ran over their forecasts carried into the rest by a share fitted on the orders finished before it began
(20 or more). Rerun 2026-12-16: about half the orders have 20 finished before them (86 of 150 after one operation, 13
of 84 after six); a tenth to a sixth carries (0.12 after one operation, 0.16 after four). After one operation 34%
against the model's 37%, closer than the model and a placebo (another order's record) in 46 orders against 40 (p
0.59); after two 37%, level with the model (45 against 37, p 0.44) and closer than the placebo in 51 against 31 (p
0.04); from three on level, after six too (closer in 4, further in 9). The record is not shown to carry.

### The project's own record as a context

As a context the model matches on instead (testing/forecasting/own_record_context.py, own-record-context.txt): at each
operation, how the operations ended before it ran against each one's usual hours, banded under, on or over, with the
fallback below 20 past orders, against the bands shuffled. At the operation (rerun 2026-12-07), mixed: packing 5%
against 10% (the placebo 11%); lapping 53% against 47% and round grinding 52% against 44%, worse than without but
better than the placebo (57%, 67%), the shuffled bands costing more than the true ones; laser 63% and flat grinding
71% against 57% and 63% (the placebo level with without), worse; the rest level; the whole order 34% against 35%
(the placebo 37%), its later operations' bands a look-ahead. Rerun as effort (2026-12-08): the same at each
operation, the whole order 34% either way (the placebo 36%). Four more shuffles (2026-12-08): packing 8-11%
against the true bands' 5%, the whole order 35-37% against 34%. Packing's gain holds, but packing runs near 1 hour
and the plain median reads it at 0%, so the gain corrects an error the model's forecast adds. As a band the record
does not help; scaled after the forecast it helps a little.

### Deviations, the certain overruns set aside

With half an order's steps done (claims.txt, 2026-12-05; 150 orders, 23% overrunning): the summed flag followed by
an overrun 78% of the time, a single step's 45%. Leaving out the 9 orders whose hours so far already passed the
whole order's r 0.8 (141, 18% overrunning): the summed flag 70%, catching 64% of overruns; a single step's 37%,
catching 84%. The warning holds ahead of time. Earlier, at a third of the steps (the 6 already past left out; 139
orders, 20% overrunning): the summed flag followed by an overrun 72% of the time, catching 64%; a single step's 55%,
catching 75%. The warning comes early.

### Criteria on performance, newcomers set aside and a placebo

Floors set at the cut, everything read through the model (floors.txt, 2026-12-07): each second-half step done by one
worker (363) against the model's forecast of it from the records at the cut, exposure the model's count of
executions, the level and r 0.8 floors the worker's forecast in their own context. The forecast already reads the
part type, so the like-cases run (floors-like.txt) is the same. The experience floor gains nothing (admitted 0.80
times the forecast, 0.17 over its r 0.8; excluded 0.75, 0.07; among workers known before the cut 0.76, 0.10). The
level and r 0.8 floors admit the same workers and look better (0.74 and 0.05 over against 1.18 and 0.23), but on 5
workers against 4, within chance (below). Too few workers do a step alone to judge them.

### Contexts at the step

Each context scored at the step it applies to, forecast once ready, with the fallback below 20 past orders sharing
the value, against no context and a placebo of its values shuffled (levy-contexts-steps.txt, rerun 2026-12-29; 8
steps with 30 or more orders). A hit, 2 points or more better than no context: the worker 1 (flat grinding 61%
against 63%), the machine none, the shift 1 (the machining check 55% against 63%, its placebo 70%), the weekday 1
(packing 8% against 10%), the load none; the placebos 1 (the worker's at flat grinding, 61%). Three single hits of two
points in 40 tries, against one for the placebos: too few to tell from chance. Mostly the contexts cost: machining 36% with none, 41-52% with each;
round grinding 44%, 52-63%; the final check 64%, up to 74% with the worker. Over at r 0.8 0.17-0.33 throughout. At
the step as on the whole order, the contexts add little, and the one clear gain is the shift at the machining check.

### Allocation from the trace, read back

Each second-half job done by one worker alone, the eligible workers at the cut (5 or more executions of each of the
job's steps, the model's count) ranked by the model's forecast for the job in each one's context, the jobs the top
pick did against those someone else did (allocation.txt, 2026-12-07; 214 jobs, 167 scored). The top pick did 43:
0.77 times the model's forecast, 0.14 over its r 0.8, against the others' 0.98 and 0.18 (124 jobs). Within like
cases, 5 groups have jobs both ways, the top pick level (0.99); 21 of 50 placebo picks as quick, the interval
resampling 17 workers 0.58 to 1.09. Nothing shown.

### Machine 4 against machine 5

Machining hours on machine 4 and machine 5 (both turning and milling) within like orders, the part's type and the
quantity within a doubling (levy-machines-4-5.txt; 271 records on 4, 264 on 5, 11 of 24 cells with both): machine 5
1.11 times machine 4 over the cells, quicker in 4, slower in 7 (p 0.55), the cells from 0.31 to 2.44 times. No
difference between the two machines.

### Contracts over the eligible agents

Each job's contract forecast from the pooled records of the agents eligible for it, against everyone's
(contracts-eligible.txt, rerun 2026-12-17; 113 second-half projects, 305 jobs both ways): 40% either way, 0.19 over
at r 0.8 either way, job by job identical. With no floor, every agent who has done a job is eligible for it, so their
records are everyone's. With a floor of five first-half records at the job (contracts-eligible-floor5.txt): 37%
against everyone's 40%, 0.20 over at r 0.8 against 0.19, the eligible agents' closer on 138 jobs and further on 96;
finishing 39% against 42%, machining 37% against 40%, round grinding 63% against 66%, quality control a point worse.
The experienced agents' records forecast their jobs a little better.

### Learning with exposure

Each step done by one worker, against the model's forecast of it, per doubling of their own executions of the step,
each worker's level taken out (executor-trends.txt, 2026-12-07): the final check 4 workers and laser marking 2, too
few. Machining and round grinding, where round grinding was 4.6% quicker per doubling before (0.8% to 10.7%, 10
workers), drop out: most of their steps are shared between workers. Three months of records, counted from the
export's first day.

### Attribution within the week and like orders

Each step done by one worker, as a ratio to the model's forecast of it, against its cell's median, the same ISO week
and part type (within-week.txt, 2026-12-07; 200 shuffles within cells): quality control 4.1% of the variation between
workers, 2 shuffles of 200 reaching it, 4 workers, too few in both halves; finishing 1.7%, within the shuffles.
Machining and round grinding, where workers differed stably before (6.0% and 4.8%, +0.65 and +0.64 across the halves),
now too few: most of their steps pass between shifts, so no one worker did the step.

### Checks on chance (2026-12-05)

- Deviations, clean (claims.txt): the outcome the steps still to come over their own r 0.8, no flagged step inside
  it. With half done (150 orders, 18% running over), the summed flag followed 34% of the time, a single step's 27%;
  with a third done (21%), 42% and 39%. About twice the base: the warning holds, weaker than the 70-78% figures, which
  counted the flagged steps in their own outcome.
- Criteria (floors.txt): the gap in overruns at r 0.8, excluded less admitted, against 50 placebo draws and an interval
  resampling agents (2026-12-07): the level and r 0.8 floors +0.18 (6 and 8 draws of 50 as high; -0.05 to +0.26), on
  5 and 4 workers, not shown; the experience floor -0.09 (44 draws), none. Against the agent's own forecast
  (2026-12-08): the level and r 0.8 floors +0.06 (23 and 28 draws), none; the experience floor -0.17, the admitted
  over their own forecast more often.
- Persistence within the week and like orders (within-week.txt, 2026-12-07): too few workers in both halves at any
  operation, a step being done by one worker alone.
- The shift at the machining check (shift_check, 20 placebo draws, each half of the orders by date apart): the first
  half 56% against 61% with no context, no placebo as good; the second 52% against 52%, 3 placebos of 20 as good. Not
  the one clear gain: in one half only.

### Working time against elapsed time

Each operation's hours read as working time, Monday to Friday 09:00-17:00 (testing/forecasting/working_time.py,
working-time.txt, 2026-12-08; 472 operations with one record): 59% start outside the calendar, the shop working
nights and weekends, so working time is a median 0.01 of elapsed and the forecast worse, 56% to 89% (packing 23% to
89%). An office calendar does not fit the shop.

### Less history needed, with every categorical descriptor

The part's type is read already (learning-curve-bounded-cap-categorical.txt, 2026-12-09), so the run is the forward
learning curve with the running steps capped. From 10: the model forecasts 32 of 64, the reference class 16; on the
16, 57% (0.38 over at r 0.8) against 53% (0.38), as before. From all: the model 31 of 32, the reference class 25; on
the 25, 36% (0.20) against 55% (0.24).

### Products in lots

174 orders reaching packing (levy-lots.txt): the next step begins before the previous ends in 25% to 69% of
consecutive pairs (machining to machining-qc 69%, final-qc to packing 63%), mostly early in the previous step's span.
The order's span is a median 0.85 of what each step starting after the one before ended would take (quartiles 0.55 to
0.98): 0.94 for orders of up to 35.5 pieces, 0.65 above. Finish-to-start overstates elapsed time, most on large orders.

Rebuilding each span from its steps' recorded spans (levy-lots-rule.txt): finish-to-start misses by 49%, the lots
rule 53%, and the master as it stands 57%. Lots comes
closer on 71 orders and further on 103 (p 0.019), worse on orders of up to 35.5 pieces (28 against 59, p 0.001) and
level above (43 against 44). Steps overlap, but the lots rule does not rebuild the span better than finish-to-start.
Learned by part type instead (lots by type): 61%, further on 115 against 59 (p 3e-5), worse still.

### One step on several tools

873 round grinding records in 36 cells of like orders, each machine against its cell's other records
(levy-round-grinding.txt): machines 3 and 2 1.37 and 1.40 times (p 0.48 and 0.52), 27 0.89 (p 0.65), 12 0.82 (quicker
in 13 cells, slower in 5, p 0.10). No machine differs clearly.

### The tool's state

Against the forecast (levy-breakdowns.txt): the 38 order steps with a breakdown 1.15 times, over r 0.8 0.39; less
their breakdown hours 1.07, 0.34; the later steps of those orders (190) 1.04, 0.33; orders with none (961) 1.01, 0.20.
A breakdown marks the order, not only its step.

As a context (levy-breakdown-contexts.txt, the 150 projects every run forecast): none 34%, after a breakdown on the
order 35%, the machine broke lately 36%, all 0.23 over r 0.8. Known at the step, the breakdown does not help.

Forecast again when the breakdown begins (reforecast.txt, 32 steps, 29 at machining): typical error 33% at the start,
30% knowing the hours worked so far, 33% knowing the breakdown too, further on 30 of 32 (p 2e-7); over r 0.8 0.44,
0.31, 0.38. The hours elapsed help; scaling by what breakdowns meant elsewhere does not, on too few to say more.

## Reading

- The model beats the whole-order baseline (34% against 41%) and is calibrated (0.21 over at r 0.8) where the
  baseline overruns (0.31): the orders' features bring 31 distinct processes, so which operations an order needs
  matters.
- The part and quantity sharpen the machining and grinding steps (36% against 55%, 44% against 70%), where time grows
  with the batch; the checks and laser marking gain nothing from them.
- During progress, the operations still to do forecast what is left far better than the whole order given the
  hours spent (32-38% against 53-94% at every checkpoint), calibrated: the route matters most mid-course.
- Too few orders for splits: the shift as context, and the part alone, both cost more records than they add.
- Who did the work matters little: workers mixed, machines level.
