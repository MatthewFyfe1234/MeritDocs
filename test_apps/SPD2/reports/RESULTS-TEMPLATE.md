# <Dataset name>: forecasting results

<Metric and unit. Folds: forward by blocks of n months or days, or leave-one-out where dates are not real; how many
projects tested.> Typical error: the median of |actual - forecast| / forecast at r 0.5. Over: the share over the
forecast at r, against 1 - r. Full output in <files> in prospectingclaude/.

## Whole project, against the whole-project baseline

| | Model | Baseline |
|---|---|---|
| Typical error | | |
| Over at r 0.5 (nominal 0.50) | | |
| Over at r 0.8 (nominal 0.20) | | |
| Over at r 0.9 (nominal 0.10) | | |

## Steps, against the plain median of the step's past records

| Step | n | Model / plain | Over at r 0.5 / 0.8 |
|---|---|---|---|

## Context

<Which context, read from which field, and the error with it against without; or "Not tested: why.">

## Executors

<Own past records against pooled, and the two mixed (own's share h / (h + k)), by the executor's past records; then
development and stability (executor-trends.txt, each month's common shift taken out): change per doubling of the
executor's own experience with its 95% interval (users resampled), share getting quicker, rank correlation between
halves of the dates. Or "Not tested:
why.">

## Transfer

<A sparse project type forecast from the others, against its own; or "Not tested: why.">

## Further tests

<Any other: self-selection, forecasting during progress, doses, tools; or "None.">

## Reading

- <One line each: what the results show, and what they do not.>
