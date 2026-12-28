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

Written 2026-12-28, after a review of 1 to 7's results, before any run of these.

8. SNN's form against the copy (`small_runs incoming`): the projects of 5, each recipe forecast as a + b x, x its score
   at the size below, a and b least squares over the recipes between the two sizes below, the weight on the incoming
   score fitted; its r 0.8 from the fit's residuals. Pass if its median error, pooled over sizes, is below the copy's
   and the copy and shift's, each 95% interval below zero. Expected to beat the copy and to be level with the copy
   and shift, which is the same form with b at 1.
9. A model's own checkpoint (`small_runs checkpoint`): at 10%, 25% and 50% of training, each final score forecast from
   the same model's checkpoint as in 8, fitted on the nearest smaller size with both; against the copy, the
   checkpoint's score, and the copy and shift, plus that smaller size's median gain to the end; the model beside,
   which reads no checkpoint. Pass if every interval is below zero at each share. Expected to beat the copy at each
   share and not the copy and shift.
10. A new recipe from its parts (`small_runs unseen`): the projects of 5, each recipe forecast as in 3 with its own
    records left out at every size, so from the recipes sharing its corpus, filter or mix; against the level, the
    median of every recipe at the size below plus the median shift between the two below. Pass if its median error,
    pooled over sizes, is below the level's, the interval below zero, and at 1B the forecasts order 75% or more of
    pairs as the actual. Expected to beat the level and to order fewer than 75% at 1B (3 ordered 83% seeing the
    recipe).
11. Priorities change the choice (`small_runs priorities`): two parties at 1B, knowledge (MMLU, ARC Challenge and
    Easy, OpenBookQA, CommonsenseQA) and commonsense (HellaSwag, PIQA, Winogrande, Social IQa, BoolQ), each choosing
    the recipe whose forecast (as 3) is best on its own benchmarks' mean. Pass if the two pick differently and each
    pick is within 1 point of its own party's best. The master has one path, so priorities can change the recipe
    chosen, not the process. Expected not to pass: the benchmarks rise together, as the hub's scores do (llm-training
    SNN.md 27).

Added 2026-12-28, after 8 to 11's results, before any run of these.

12. Two incoming metrics at once (`small_runs both`): at 10%, 25% and 50% of training, each final score forecast as a
    + b1 x1 + b2 x2, x1 the model's own checkpoint and x2 the recipe's final score at the size below, the weights
    fitted over the recipes at the nearest smaller size with both; against each input alone, fitted over the same
    recipes. A fixed weight of 1 cannot combine two inputs, so this is where fitting the weights should pay. Pass if
    both intervals are below zero at each share. Expected to beat the size below at every share and the checkpoint
    alone at 10%, level with it at 50%, where the checkpoint already carries most of the end.
13. An r 0.8 in proportion to the score (`small_runs relative`): 8's and 9's fitted forms with their r 0.8 from the
    residuals as ratios to the fit, so the band widens as the score rises. Pass if 15% to 25% of actuals fall over it,
    in 8 and at each share of 9. Expected not to pass: the residuals are read where the weight is fitted, a size
    below, so they understate the error at the size forecast whatever their scale.

Added 2026-12-28, after 13's result, before any run of it.

14. An r 0.8 from past forecast errors (`small_runs calibrated`): 8's and 9's fitted forms, each size's r 0.8 the
    forecast plus the 0.8 quantile of the form's own errors at the size below, the first size left out. Pass if 15%
    to 25% of actuals fall over it, in 8 and at each share of 9. Expected to come nearer 20% and miss at 750M and
    1B, where the error jumps from the size below (the part-trained 750M).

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

### 8. SNN's form against the copy (`small_runs incoming`): not passed

Run 2026-12-28. The fitted form's median error, pooled over sizes, is 0.46 points below the copy's (−0.67 to −0.13)
and level with the copy and shift (−0.14, −0.23 to +0.13). Beside it, level with the model (−0.19, −0.37 to +0.20).
At 1B it misses by 8.27 points, the copy 6.99, the model 1.35, as 750M is part-trained. Its r 0.8 is too narrow:
44% of actuals fall outside it, against 20%. Fitting the weight on the incoming score adds nothing to a shift of 1.

### 9. A model's own checkpoint (`small_runs checkpoint`): not passed

Run 2026-12-28, 225 models at each share. Against the copy, the fitted form is ahead at every share: 3.91 points
(−4.36 to −3.36) at 10%, 1.75 (−2.21 to −1.16) at 25%, 0.93 (−1.11 to −0.74) at 50%. Against the copy and shift it
is 0.19 points behind at 10% (+0.02 to +0.37) and level at 25% and 50%. The model, which reads no checkpoint, is
level with it at 10% and behind at 25% (+0.51) and 50% (+0.73). Its r 0.8 is too narrow: 41% to 50% fall outside. A
checkpoint is worth reading, and the smaller size's gain to the end reads it as well as a fitted weight.

### 10. A new recipe from its parts (`small_runs unseen`): not passed

Run 2026-12-28. 144 of the 300 forecast with the recipe's own records left out; the other 156 share no corpus, filter
or mix with another recipe. Pooled, level with the level (−0.22 points, −0.66 to +0.25) and with the model, which
sees the recipe (+0.02, −0.19 to +0.21). At 1B, 64% of pairs ordered as the actual, under the 75%, as expected. The
level has no pairs, as it gives every recipe at a size the same score. Half the recipes have no parts to forecast
from, and on the rest the parts forecast no better than the size alone.

### 11. Priorities change the choice (`small_runs priorities`): not passed

Run 2026-12-28, the 25 recipes at 1B. The two parties' means rank the recipes alike at only +0.28 (rank
correlation), so the parties do pull apart, unlike the hub's. Knowledge's best is DCLM-Baseline (QC FW 10%) at
56.14; the forecasts pick DCLM-Baseline (QC 7%, FW3), 0.59 short. Commonsense's best is Falcon+CC (QC Orig 10%) at
64.37; the forecasts pick DCLM-Baseline (QC 7%, FW2), 2.09 short, so the pass fails on commonsense. The picks differ,
and each costs the other party 5.65 and 0.51. From 150M's actual alone the picks cost 3.32 and 2.46: the forecasts
choose better for both parties.

### 12. Two incoming metrics at once (`small_runs both`): not passed

Run 2026-12-28. Both inputs together are behind the checkpoint alone at every share: +0.45 points (+0.20 to +0.96)
at 10%, +0.42 (+0.20 to +0.67) at 25%, +0.20 (+0.07 to +0.37) at 50%. They are ahead of the size below alone at 10%
(−0.34) and 50% (−0.54), level at 25%. The loss is at 750M and 1B, where the size below is part-trained (750M) or
its fit carries that in: at 1B, 6.81 points at 10% against the checkpoint's 1.54. Over their r 0.8, 41% to 45%.
Adding a second input with a fitted weight lets a bad input in; the model's own checkpoint is the one to read.

### 13. An r 0.8 in proportion to the score (`small_runs relative`): not passed, as expected

Run 2026-12-28. Over the r 0.8 in proportion: 44% in 8, and 50%, 40% and 41% at 10%, 25% and 50% of training,
against 44%, 50%, 41% and 42% in points. Scaling the band changes nothing: it is too narrow because it is read from
the fit's own residuals, a size below, not because of its scale.

### 14. An r 0.8 from past forecast errors (`small_runs calibrated`): not passed

Run 2026-12-28. Over it: 45% in 8, and 33%, 39% and 36% at 10%, 25% and 50% of training, against 43% to 45% from the
fit's residuals. By size the share is near 0% or near 100%, 0% at one size and 100% at the next: the recipes at a size
miss together, all high or all low, so their errors at one size say little of the next. The miss is a shift common
to every recipe at a size; a band for it would be read from how that shift varies between sizes, not from the
recipes.
