# DataDecide: tests for the SNN paper

One question each. Ai2's DataDecide: language models pretrained on many data recipes at several sizes and seeds,
scored on the same benchmarks (data/datadecide/RATIONALE.md, imported 2026-12-23). A project is one model's
pretraining; the choice is the recipe, made from the small runs. Results go below, each under its own ### heading.

## Predictions

Written 2026-12-22, before the download, the importer, the masters and any run, so the results cannot have shaped
them. Each gives the direction expected and the pass mark. None is edited once the first run starts: a result that
misses is reported as a miss. A test the masters turn out unable to support is dropped and said so here, not reworded.

1. Choosing from small runs: the recipes' order at the smallest size forecasts their order at the largest, the share
   of pairs of recipes ordered alike 75% or more. Pass if so.
2. What the choice costs: the recipe best at the smallest size, taken to the largest, within 1 point of the largest's
   best on the benchmarks' mean. Pass if so.

Written 2026-12-23, after a review, before the checkpoints were imported and before any run of these two. Seen by then:
1 and 2's results, and the evaluation's typical errors at Evaluate over every size, each benchmark and run alone (2% to
16%), not these readings.

3. A recipe's parts carry it (`small_runs forecast`): each 1B recipe, held out whole, forecast from the smaller sizes
   reading its parts and its size (business distribution, each benchmark, their mean). Pass if the typical error of
   the mean is 2% or under and the forecasts order the recipes as the actual scores do on 75% or more of pairs.
4. Early reads late (`small_runs early`): at 10% of training, the recipes' order on the benchmarks' mean at each size
   matches their order at the end. Pass if 80% or more of pairs match at each size of 150M and up.

Written 2026-12-23, after a review, before any run of it. Seen by then: 1 to 4's results and the evaluation against
the plain median.

5. Against the size below (`small_runs below`): each size from 8M, held out with those above, each recipe forecast
   from the sizes below (as 3), against two rivals: the copy, the same recipe's score at the size below; the copy and
   shift, the copy plus the median shift of all recipes between the two sizes below. Pass if the model's median error
   on the benchmarks' mean, pooled over sizes, is below each rival's, the 95% interval of the difference below zero.
   Expected to beat the copy, which misses the gain with size, and not the copy and shift.
6. Against a scaling fit (`small_runs fit`, written with 5): the same projects, against each recipe's own line, its
   score on the benchmarks' mean fitted to the log of the size over the sizes below and read at the size held out, the
   kind of rule the DataDecide paper sets its small runs against. Pass if the model's median error, pooled over sizes,
   is below the fit's, the 95% interval of the difference below zero. Expected to miss.
7. The link broken, a control (`small_runs scrambled`, written with llm-training/SNN.md 13): the copy from a random
   recipe at the size below. Pass if the copy's median error at least doubles or its pairs fall to 60% or under.
   Passes by construction, as shuffled labels carry no order, so a check of the test, not evidence.

## Results

Run 2026-12-23 on the master with checkpoints. Output in data/prospectingclaude/small-runs.txt and
data/datadecide/prospectingclaude.

### 1. Choosing from small runs: not passed

`small_runs order`: 4M against 1B orders 31% of pairs alike, below chance (50%): at 4M more pairs of recipes are
reversed than kept. It rises with size, 74% at 20M, 77% at 60M, 83% at 150M. The DataDecide paper reports about 80% at
150M (its abstract, decision accuracy on the mean over seeds), which this reproduces. The ranking reads the data alone,
so tests 1, 2 and 4 check the import against the source; the model's own part is test 3 and the evaluation.

### 2. What the choice costs: not passed

`small_runs cost`: 4M's best, Dolma1.7, is 5.89 points below 1B's best, DCLM-Baseline (QC 20%) at 59.10. From 14M the
cost is 0.05 to 4.68 points, not falling steadily with size.

### 3. A recipe's parts carry it: not passed

`small_runs forecast`: all 25 1B recipes forecast from the smaller sizes; typical error 2.3% against 2%, pairs ordered
as the actual 83%. The 2% was set after the evaluation's errors were seen, so the miss is a miss, not near a pass. The
83% matches ranking at 150M alone (test 1): the model adds nothing to that simple rule here.

### 4. Early reads late: passed

`small_runs early`: from 150M, 88%, 88%, 90%, 88% and 82% of pairs at 10% of training ordered as at the end. Below
150M it falls to 35% at 8M. The paper finds intermediate checkpoints decide as well as final ones at equal compute.

### Evaluation, by benchmark

`evaluation datadecide <benchmark>`, step by step, each size forecast from those below: the model's typical error 2%
to 15%, against the plain 2% to 42%; closer on 8 of the 10 (p below 0.001 on each), level on BoolQ and Winogrande.
The plain median ignores size, so this is a weak rival; test 5 sets the model against the size below.

### 5. Against the size below: not passed, as expected

`small_runs below`, 300 projects from 8M: the model's median error 0.27 points below the copy's (−0.57 to −0.06), level
with the copy and shift (+0.05, −0.21 to +0.29). The model is ahead at 60M, 90M and 1B, behind at 530M and 750M. The
750M models are part-trained (RATIONALE.md, Quality), which the copy from them at 1B and the model at 750M both miss.
Pairs ordered as the actual: the copy at or above the model from 90M.

### 6. Against a scaling fit: not passed

`small_runs fit`, the same projects: the model's median error 0.21 points below the fit's (−0.46 to +0.07), level. The
fit orders pairs at least as well at every size.

### 7. The link broken, a control: passed

`small_runs scrambled`: the copy's pairs from 75% to 49%. Its error is unchanged (1.45 to 1.40 points), as the recipes'
scores at a size lie close together: the level comes from the size, the order from the recipe.
