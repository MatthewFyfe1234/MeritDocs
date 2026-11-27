# DSLIB construction: forecasting results

Cost, euro. Leave-one-out over the 16 projects, all built in parallel from March 2016, so none can be forecast from
houses finished before it. Typical error: the median of |actual - forecast| / forecast at r 0.5. Over: the share over
the forecast at r, against 1 - r. Full output in evaluation-cost.txt and unfolding-cost-paired.txt in prospectingclaude/.

## Whole project, against the whole-project baseline

Each activity's planned cost bound on its node; the house's planned cost on the house.

| | Model | Baseline | The contractor's plan |
|---|---|---|---|
| Typical error | 5% | 6% | 0.4-5% for most, 18-19% for batch A |
| Over at r 0.5 (nominal 0.50) | 0.38 | 0.45 | |
| Over at r 0.8 (nominal 0.20) | 0.25 | 0.27 | |
| Over at r 0.9 (nominal 0.10) | 0.25 | 0.18 | |

Baseline forecast, each step from its own past records alone (no descriptors or context), accumulated along the
process (16 forecast): cost 12%, over at r 0.5 / 0.8 / 0.9 0.38 / 0.06 / 0.06; duration 11%, 0.44 / 0.12 / 0.06
(descriptors-off-duration.json).

## Steps, against the plain median of the step's past records

| Step | n | Model / plain |
|---|---|---|
| Shell | 5 | 10% / 38% |
| Flooring | 15 | 5% / 20% |
| Stairs | 15 | 8% / 19% |
| Plastering | 15 | 9% / 15% |
| Screed | 15 | 21% / 30% |
| Electrics, phase 1 | 15 | 15% / 19% |
| Underfloor heating | 6 | 34% / 10% |
| Roof insulation | 11 | 24% / 13% |

## Context

Not tested: the estate's activities ran in fixed five-day slots.

## Executors

Not tested: no resources are recorded.

## Transfer

Not tested: the single houses forecast partly from the estate's finishing, to do.

## Further tests

A trade's activities added up as unrelated (jobs-cost.txt): 117 jobs; too narrow (0.29 over at r 0.8), adding them as
if they ran over together fitting better (0.21). The same trade in the same house runs over together, and neither
the trade nor the house is described: what is shared is missing from the data.

Forecasting during progress: the cost still to come after k activities done (unfolding-cost-paired.txt; the
dependent column from unfolding-cost-dependent.txt). Paired: of the 11 houses the baseline can forecast, those where
the model's median is the closer.

| Activities done | Model | Adjusted by the house's own record | Dependent on the cost so far | Baseline | Paired, model closer |
|---|---|---|---|---|---|
| 1 | 5% | 6% | 5% | 6% | 7 of 11 |
| 5 | 5% | 5% | 4% | 7% | 7 of 11 |
| 10 | 4% | 4% | 4% | 9% | 8 of 11 |
| 15 | 4% | 3% | 4% | 11% | 9 of 11 |
| 20 | 6% | 6% | 4% | 18% | 9 of 11 |
| 23 | 5% | 3% | 2% | 36% | 10 of 11 (p 0.01) |

The baseline varied between runs (3% or 6% for the first activities) because it was fitted to the other houses in a
set's order, which changes from run to run, and with so few houses the fit is sensitive to it; the houses are now
taken in sorted order, and the runs above reproduce. The model never varied.

Against earned value management (housing-evm.txt), at the same checkpoints, the cost still to come: the model; the
plan, the planned cost still to do (BAC - EV); and earned value, that over the cost performance so far ((BAC - EV) /
CPI), with each activity's planned cost as bound on its node. Typical error, and the houses where the model is closer
than earned value:

| Activities done | Model | Plan | Earned value | Model closer / earned value closer |
|---|---|---|---|---|
| 1 | 5% | 3% | 7% | 10 / 6 |
| 2-4 | 5-6% | 3-4% | 3-6% | 3-5 / 11-12 |
| 7-17 | 4-5% | 3-8% | 6-10% | 9-12 / 3-6 |
| 18-23 | 5-7% | 3-7% | 3-7% | 5-9 / 6-9 |

The plan is best early, priced from what the dataset lacks; earned value's performance index carries early overruns
onto the rest and doubles its error mid-build, where the model holds; late, level. Sixteen houses of one contractor.

At Vanhoucke's own tracking periods (housing-periods.txt), the final cost: the model the actual cost so far plus each
step's forecast times its share of planned cost not yet earned; earned value's forecasts as each workbook gives them.
Typical error as a share of the final cost:

| Period | Houses | Model | EAC, PF = 1 | EAC, PF = CPI | EAC, PF = SCI(t) | Model closer / CPI closer |
|---|---|---|---|---|---|---|
| 1 | 16 | 3.2% | 1.3% | 2.4% | 6.0% | 5 / 11 |
| 2 | 16 | 2.8% | 3.6% | 5.4% | 5.2% | 11 / 5 |
| 3 | 16 | 2.0% | 0.7% | 1.4% | 1.4% | 7 / 9 |
| 4 | 4 | 5.1% | 0.0% | 0.9% | 0.8% | 0 / 4 |

The model leads only at the second period, mid-build; the plan for the rest (PF = 1) is the best overall. The model
runs over its forecast more than it should (0.25-0.38 at r 0.8).

Each trade's steps in turn (2026-11-21): within a trade, each step passing its product to the next, 16 links the
schedules make through other trades added, two that jumped a step (floor insulation to flooring, past screed; plumbing
phase 1 to underfloor heating, past phase 2) left out. Cost, summed, is unchanged; duration, run along the paths, the
same within a point: 8% with descriptors against 10% without, 8% along paths against 28% for the steps' sum. Solar
before the electrics' first phase, as the order puts it, against one house of three (order-dslib-construction.txt).

Contracts re-issued after extension (reissue.txt, cost): 115 of 136 jobs changed (85%), the original 393% off and over
at r 0.8 0.90, re-issued 8% and 0.29, closer in 102. A trade's later steps count as added late where the contractor's
plan knew them, so the original is short partly by construction.

Product lags (lags.txt): the gap on each arc, the target's first start less the source's end (working hours at 8 a day,
weekends off). Nearly alike in every house: screed to flooring 18 days in 11 of 15, ventilation's first fix to finish
53. The schedule repeated, most long gaps other trades' work between; the screed's gap shorter in cold months (8.5
days, 4 houses) than warm (18). No product lag can be told apart from the plan.

## Reading

- At the start the model and the whole house by its planned cost are level (5% against 6%); the contractor's plan is
  better still for most houses, priced from the bill of quantities and quotes the dataset lacks.
- The model corrects a plan's shared bias (batch A, 18% over plan in every house: 13-15% off) but does not beat an
  accurate plan.
- During progress the whole-house forecast of the cost still to come degrades (6% to 36%), knowing only the
  amount spent; the step model holds at 4-6%, knowing which activities are left, closer in most houses throughout,
  though with 11 houses only the last checkpoint is beyond chance.
  Depending on the cost so far adds little here (2% against 5% at the end), cost not building up as time does.
