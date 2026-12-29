# New York tree work: forecasting results

Days. Forward folds of six months, orders made 2017 to 2019, 500 orders tested. Typical error: the median of
|actual - forecast| / forecast at r 0.5. Over: the share over the forecast at r, against 1 - r. Runs 2026-12-18 on the
build reading the request's complaint and the tree's age, the census's diameter, condition and structure no longer
read, nor block size or the work's quantities (RATIONALE.md); outputs in prospectingclaude/. The tests for the SNN
paper are in SNN.md.

## Whole order

On the 476 both forecast (evaluation_nyc-trees_days_300.log, rerun 2026-12-29): the model 77%, the baseline 75%; over
at r 0.8 0.45 and 0.46. Level. With every descriptor off the model forecasts all 500, 87% on the same 476
(descriptors_nyc-trees.log): the descriptors are worth 10 points. Falling back to fewer descriptors where none match
(model_trials_nyc-trees_fallback.log): 499 forecast; on the 23 it adds, 123% against the baseline's 562%, p 0.052, too
few to read.

### The steps

Close order, on every order and most of the time: 70% against its plain past's 96%. The work steps have 23 to 44
orders each in the test, too few to read (prune 309% against 178%, remove 230% against 457%, plant 180% against 180%).

### Labour hours and cost

At the crews' steps (evaluation_nyc-trees_labour_hours_300.log): clearing 20% against 50%, pruning 50% against 50%,
removal 60% against 50%. Cost at the contractors' items: bed 4% and planting 0% against 39% and 60%, as items are
priced by the unit and most orders hold one.

### The length of the past

From N past orders (learning_curve_nyc-trees.log, 200 tested, leave-one-out): 93% at 10, 54% to 59% from 30 to 3,000,
level with the baseline throughout.

### Not usable

The evaluations of wood left and tree lost, the main evaluation not fitting an outcome of 1 or 0; outcomes are tested
in SNN.md.
