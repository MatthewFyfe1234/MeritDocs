# Machine shop (Levy): forecasting results

Hours on the operations. Leave-one-out over the 155 orders whose records hold every operation their features and
the order bring (finished by the export's end, begun within it), each forecast from every other order's records. Typical error: the median of |actual - forecast| /
forecast at r 0.5. Over: the share over the forecast at r, against 1 - r. Full output in evaluation-hours.json and
levy-*.txt (simulation/prospecting.py) in prospectingclaude/.

## Whole project, against the whole-project baseline

| | Model | Baseline |
|---|---|---|
| Typical error | 33% | 41% |
| Over at r 0.5 (nominal 0.50) | 0.42 | 0.50 |
| Over at r 0.8 (nominal 0.20) | 0.21 | 0.31 |
| Over at r 0.9 (nominal 0.10) | 0.11 | 0.27 |

Scored on the 125 orders both forecast (the model 150, the baseline 125). Baseline forecast, each step from its own
past records alone (no descriptors or context), accumulated along the process (descriptors-off-hours.json, 155
forecast): 52%, over at r 0.5 / 0.8 / 0.9 0.38 / 0.19 / 0.14.

## Steps, against the plain median of the step's past records

| Step | n | Model / plain | Over at r 0.5 / 0.8 |
|---|---|---|---|
| Machining | 136 | 36% / 56% | 0.53 / 0.23 |
| Machining check | 136 | 63% / 53% | 0.48 / 0.22 |
| Laser marking | 134 | 57% / 57% | 0.50 / 0.26 |
| Flat grinding | 52 | 64% / 66% | 0.48 / 0.26 |
| Lapping | 108 | 48% / 59% | 0.52 / 0.25 |
| Round grinding | 93 | 44% / 70% | 0.54 / 0.26 |
| Final inspection | 155 | 65% / 69% | 0.53 / 0.18 |
| Packing | 155 | 11% / 0% | 0.50 / 0.21 |
| Heat treatment, fixes | 6 and 4 | too few | |

## Context

Each context of a step, read where its first report began, for the whole order on the 150 orders every run forecast,
with the fallback to everyone's records where fewer than 20 past orders share the value (coupled-hours.txt): none
35% (over at r 0.8 0.23); the worker 37% (0.27); the machine 34% (0.23); the shift 37% (0.21); the weekday 38% (0.25).
No context sharpens the order; with the fallback the shift no longer hurts
(36% to 69% without it, on all 225 orders before the re-specification, levy-shift.txt). Load, time elapsed and the
worker's day, run before the re-specification (levy-contexts.txt): 38%, 37%, 33% for the whole order but not step by
step: not supported.

Each context without the descriptors (coupled-hours.txt, the 155 orders): none 52%; the worker 50%; the machine 51%;
the shift 53%; the weekday 53%; all 0.19-0.21 over at r 0.8. The worker stands in a little for the part and quantity
(tied to them, Cramer's V 0.21 each; the machine 0.16 and 0.14, the shift and weekday 0.04-0.10), and adds nothing
once they are known. The descriptors are worth 17 points, no context near it.
The worker's own records pooled with everyone's (coupled-hours-pooled.txt, own's share h / (h + 20)) behave as the
worker as context: 52% to 49% without the descriptors, 36% to 35% beside them (0.24 over at r 0.8).

## Executors

The worker's own records against everyone's, and the two mixed, own's share h / (h + k) at k 5, 20 and 50
(levy-executors_.txt), on steps one worker did alone, by the worker's past records at the step, each arm on the same
cases: everyone's level or better almost everywhere, final inspection with 5-20 past records 53% against own 87%
(mixed at k 20 75%, n 33), laser marking with 0-5 60% against 74% (n 35); own better only at laser marking with 5-20
(59% against 64%, n 49) and the machining check with 0-5 (68% against 87%, n 27). No case has a worker with 100 or
more past records at the step, so the earlier machining-check result for such workers is not reproduced.

The machine as the agent (levy-machines.txt): no difference (laser 65% each, lapping 48% each); each step runs on one
machine or a few.

Who did an earlier operation, at a later one done by another (downstream.txt, fair: the later worker's own tendency
taken out, upstream workers whose work passed to several): the machinist at the final inspection, its forecast 60% to
53% and 13.6% of its variation between machinists (shuffled as high 5 of 200); the laser marker at the final
inspection 71% to 58%, too few markers to test; the machinist at the machining check, the lapper and the grinder at
the final inspection, nothing. Three months: too few workers in both halves to test persistence.

## Transfer

Parts with few orders forecast from the other parts (levy-transfer.txt), k of the part's own orders in training, each
k scored on the orders every arm forecast:

| Part (orders) | k | Scored | Steps, all parts | Steps, own part | Whole, own part | Whole, all parts (part dropped) |
|---|---|---|---|---|---|---|
| Ballnut (44) | 2 / 10 | 10 / 28 | 24% / 40% | 41% / 26% | 41% / 40% | 19% / 26% |
| Cable Head (28) | 2 / 10 | 13 / 14 | 58% / 47% | 69% / 23% | 69% / 25% | 60% / 45% |
| Spur Gear (21) | 2 / 10 | 2 / 4 | 7% / 25% | 36% / 15% | 290% / 48% | 13% / 26% |

The steps fitted on all parts are the better from the first orders; the part's own orders catch up by about ten (the
cable head 23% from its own ten against 47% pooled, the ballnut 26% against 40%). The whole order on quantity alone,
part dropped, does better for the ballnut, worse for the cable head once ten of its own are known (45% against 25%).
The spur gear too few to read.

## Further tests

Setup against production (levy-setup.txt, from the source's report types): setup is 2,424 of 13,923 hours (17%), at
machining and round grinding. Setup does not grow with the order's quantity (R2 0.02), production does (machining 22
hours per 100 parts, R2 0.41): a fixed part and a part per unit, which the fit's intercept and slope already take.

Forecasting during progress (unfolding-hours-paired.txt): the hours still to come after k operations done, the
model from the operations still to do against the whole order's forecast given the hours spent. Typical error (over
at r 0.8), and the orders where each median is the closer:

| Operations done | n | Model | Adjusted by the order's own record | Baseline | Closer: model / baseline |
|---|---|---|---|---|---|
| 1 | 114 | 32% (0.17) | 38% (0.23) | 53% (0.21) | 82 / 32 |
| 2 | 109 | 34% (0.17) | 44% (0.22) | 59% (0.17) | 83 / 26 |
| 3 | 109 | 35% (0.19) | 33% (0.23) | 66% (0.17) | 87 / 22 |
| 4 | 100 | 38% (0.15) | 45% (0.21) | 69% (0.14) | 81 / 19 |
| 5 | 88 | 38% (0.17) | 52% (0.22) | 84% (0.06) | 84 / 4 |
| 6 | 60 | 33% (0.15) | 50% (0.23) | 93% (0.02) | 58 / 2 |
| 7 | 15 | 7% (0.13) | 36% (0.13) | 94% (0.07) | 14 / 1 |

Beyond chance at every checkpoint (sign test p < 0.001): the orders take 31 distinct processes, so which operations
remain says much of what is left. Each checkpoint scored on the orders every arm forecast. (The pooling test below is
from an earlier run on every order.)

Whether the gain is the decomposition (levy-pooling.txt): each step still to do forecast from orders on the same
route only, against the model, each step pooled over every order that ran it. The same-route forecast cannot forecast
52 of the 225 orders at all (routes too rare); on the rest, pooled is a few points better (after one operation 32%
against 39%, after four 39% against 47%, after six 73% against 85%), closer more often (84 against 63, after five 70
against 41, p 0.008), and calibrated where same-route overruns (0.17-0.20 over at r 0.8 against 0.27-0.30). Knowing
the route carries most of the gain over the whole order; pooling across routes adds the orders on rare routes, the
calibration and a few points.

Workers on a step (levy-teams.txt): mostly handovers between shifts (290 steps), some overlapping reports (90), not
crews. Each worker adds a similar share of the hours and the elapsed time grows: machining, large orders, one worker 5
hours and 5 elapsed, two 25 and 65, four or more 55 and 197. The number of workers stands for how long the job ran,
across shifts, more than it shapes it.

A job's steps added up as unrelated (jobs-hours.txt), the inspectors' and finishers' jobs of two or three steps: 248
jobs; calibrated (0.21 over at r 0.8, typical error 46%), and as if they ran long together (0.19, 49%).

Rejected parts (levy-rejected.txt): calibrated, model 0.20 over at r 0.8 against the baseline's 0.28 (0.11 against
0.25 at r 0.9). The typical error is not meaningful: most orders reject none.

Contracts re-issued after extension (reissue.txt): each job's contract offered from the selection when the job began
against the one re-offered from the grown selection. The finishing operations are added as an order goes, changing
140 of 878 jobs (16%, nearly all finishing): the original 236% off, over at r 0.8 0.75; re-issued 41%, 0.24; closer
in 98 of 136.

The part's type within orders of similar quantity (simulation/levy/within.py, category-within.txt): each step's orders
in quarters of their quantity. The type separates the hours within the quarters beyond 1,000 shuffles of the types
within each quarter at machining (p 0.008), the machining check (0.014) and round grinding (0.023), not at lapping,
laser marking or flat grinding. Forecast from the orders in the same quarter, the type makes it worse (53% against
50%, closer in 349 orders against 403, p 0.053): 10 to 13 types among about 40 orders a quarter. So the type makes a
difference with the quantity held at half the steps, too thinly recorded to forecast with.

The spread around the forecast (simulation/modality.py, modality.txt; each step's log errors, leave-one-out, tested
for a second mode holding 5% or more of the records): packing has one with nothing accounted for (31% of orders at
2 hours against 1), gone with the descriptors, which tell its records apart (Cramer's V 0.44, no shuffle as high);
the weekday leaves it unimodal, only just (bootstrap share 0.05). Machining gains one with the worker as context (6%
of orders far shorter, 2 hours against 22), not with the descriptors alone. The other three steps unimodal
throughout.

## Reading

- The model beats the whole-order baseline (33% against 41%) and is calibrated (0.21 over at r 0.8) where the
  baseline overruns (0.31): the orders' features bring 31 distinct processes, so which operations an order needs
  matters.
- The part and quantity sharpen the machining and grinding steps (36% against 56%, 44% against 70%), where time grows
  with the batch; the checks and laser marking gain nothing from them.
- During progress, the operations still to do forecast what is left far better than the whole order given the
  hours spent (32-38% against 53-94% at every checkpoint), calibrated: the route matters most mid-course.
- Too few orders for splits: the shift as context, and the part alone, both cost more records than they add.
- Who did the work matters little: workers mixed, machines level.
