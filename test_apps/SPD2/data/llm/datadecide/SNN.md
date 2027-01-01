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

Added 2026-12-29, after llm-training/SNN.md 74 (the measurement's floor), before any run of it.

15. The seeds as a floor (`noise_floor datadecide <benchmark> repeats step=pretrain`): each model's three seeds at
    the end of training, their standard deviation over √3, as the floor of a forecast of its score, against the
    evaluation's typical ratio error there, on each of the ten benchmarks. Pass if twice its floor or more on each.
    Expected not to pass on most: at small sizes the seeds move a score by about as much as the forecast misses.

Added 2026-12-29, before any run of it (data/llm/CLAIMS.md 23). Not tested, CLAIMS.md 24: every model is trained to
five times Chinchilla's tokens per parameter, so the ratio never varies.

16. A finer record part way (`datadecide.proxies`): at 10%, 25% and 50% of training, the 25 recipes of a size ranked
    by the probability given the correct answer (per character) and by accuracy, each against the final accuracy, by
    benchmark and size. Pass if at 10% the probability's rank correlation is above the accuracy's, its interval above
    zero. Expected to pass: early accuracy sits near chance on most benchmarks, where the probability still moves.

Added 2026-12-29, before any run of it (data/llm/CLAIMS.md 55). Seen by then: each size has the default seed and
two others, the same three across its 25 recipes (large aux 2 and 3 at 1B, small aux 2 and 3 below).

17. The kind of seed (`datadecide.seeds`): at the end of training, each seed's score less its model's mean, the
    variance of the seeds' mean deviations over the recipes of a size, summed over sizes and benchmarks, against
    1,000 shuffles of the seeds within each model. Pass if above 95% of them. Expected not to pass: a seed sets the
    initial weights and the data's order, and the data differs by recipe.

## Results

Run 2026-12-23 on the master with checkpoints, every test rerun 2026-12-29 after the rebuild. Output in data/prospectingclaude/small-runs.txt and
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

`small_runs forecast`: all 25 1B recipes forecast from the smaller sizes; typical error 5.9% against 2%, pairs ordered
as the actual 86%. The forecasts run high, 3 to 5 points over each of the five leading recipes. The 2% was set after the
evaluation's errors were seen, so the miss is a miss. The 86% is a little above ranking at 150M alone (83%, test 1).

### 4. Early reads late: passed

`small_runs early`: from 150M, 88%, 88%, 90%, 88% and 82% of pairs at 10% of training ordered as at the end. Below
150M it falls to 35% at 8M. The paper finds intermediate checkpoints decide as well as final ones at equal compute.

### Evaluation, by benchmark

`evaluation datadecide <benchmark>`, step by step, each size forecast from those below: the model's typical error 2%
to 15%, against the plain 2% to 42%; closer on 8 of the 10 (p below 0.001 on each), level on BoolQ and Winogrande.
The plain median ignores size, so this is a weak rival; test 5 sets the model against the size below.

### 5. Against the size below: not passed, as expected

`small_runs below`, 300 projects from 8M: the model's median error level with the copy's (+0.14 points, −0.24 to
+0.68), and 0.47 points behind the copy and shift (+0.07 to +1.03). Against the copy the model is ahead at 8M, 14M,
60M, 90M and 1B, behind from 150M to 750M (8.00 to 11.92 points from 300M, against the copy's 1.57 to 4.15). The
750M models are part-trained (RATIONALE.md, Quality), which the copy from them at 1B and the model at 750M both miss.
Pairs ordered as the actual: the copy at or above the model from 90M.

### 6. Against a scaling fit: not passed

`small_runs fit`, the same projects: the model's median error 0.20 points above the fit's (−0.18 to +0.76), level. The
fit orders pairs at least as well at every size but 14M.

### 7. The link broken, a control: passed

`small_runs scrambled`: the copy's pairs from 75% to 49%. Its error is unchanged (1.45 to 1.40 points), as the recipes'
scores at a size lie close together: the level comes from the size, the order from the recipe.

### 8. SNN's form against the copy (`small_runs incoming`): not passed

Run 2026-12-28. The fitted form's median error, pooled over sizes, is 0.46 points below the copy's (−0.67 to −0.13)
and level with the copy and shift (−0.14, −0.23 to +0.13). Beside it, ahead of the model (−0.60, −1.11 to −0.12).
At 1B it misses by 8.27 points, the copy 6.99, the model 3.47, as 750M is part-trained. Its r 0.8 is too narrow:
44% of actuals fall outside it, against 20%. Fitting the weight on the incoming score adds nothing to a shift of 1.

### 9. A model's own checkpoint (`small_runs checkpoint`): not passed

Run 2026-12-28, 225 models at each share. Against the copy, the fitted form is ahead at every share: 3.91 points
(−4.36 to −3.36) at 10%, 1.75 (−2.21 to −1.16) at 25%, 0.93 (−1.11 to −0.74) at 50%. Against the copy and shift it
is 0.19 points behind at 10% (+0.02 to +0.37) and level at 25% and 50%. The model, which reads no checkpoint, is
level with it at 10% and 25% and behind at 50% (+0.18, +0.02 to +0.34). Its r 0.8 is too narrow: 41% to 50% fall outside. A
checkpoint is worth reading, and the smaller size's gain to the end reads it as well as a fitted weight.

### 10. A new recipe from its parts (`small_runs unseen`): not passed

Run 2026-12-28. 144 of the 300 forecast with the recipe's own records left out; the other 156 share no corpus, filter
or mix with another recipe. Pooled, level with the level (+0.46 points, −0.30 to +1.55) and with the model, which
sees the recipe (+0.16, −0.47 to +0.47). At 1B, 65% of pairs ordered as the actual, under the 75%, as expected. The
level has no pairs, as it gives every recipe at a size the same score. Half the recipes have no parts to forecast
from, and on the rest the parts forecast no better than the size alone.

### 11. Priorities change the choice (`small_runs priorities`): not passed

Run 2026-12-28, the 25 recipes at 1B. The two parties' means rank the recipes alike at only +0.28 (rank
correlation), so the parties do pull apart, unlike the hub's. Knowledge's best is DCLM-Baseline (QC FW 10%) at
56.14; the forecasts pick DCLM-Baseline (QC 7%, FW3), 0.59 short. Commonsense's best is Falcon+CC (QC Orig 10%) at
64.37; the forecasts pick DCLM-Baseline (QC 20%), 1.31 short, so the pass fails on commonsense. The picks differ,
and each costs the other party 5.65 and 1.00. From 150M's actual alone the picks cost 3.32 and 1.31: the forecasts
choose better for knowledge, the same for commonsense.

### 12. Two incoming metrics at once (`small_runs both`): not passed

Run 2026-12-28. Both inputs together are behind the checkpoint alone at every share: +0.45 points (+0.20 to +0.96)
at 10%, +0.42 (+0.20 to +0.67) at 25%, +0.20 (+0.07 to +0.37) at 50%. They are ahead of the size below alone at 10%
(−0.34) and 50% (−0.54), level at 25%. The loss is at 750M and 1B, where the size below is part-trained (750M) or
its fit carries that in: at 1B, 6.81 points at 10% against the checkpoint's 1.54. Over their r 0.8, 41% to 45%.
Adding a second input with a fitted weight lets a bad input in; the model's own checkpoint is the one to read.

### 13. An r 0.8 in proportion to the score (`small_runs relative`): not passed, as expected

Run 2026-12-28. Over the r 0.8 in proportion: 44% in 8, and 50%, 43% and 43% at 10%, 25% and 50% of training,
against 44%, 50%, 44% and 44% in points. Scaling the band changes nothing: it is too narrow because it is read from
the fit's own residuals, a size below, not because of its scale.

### 14. An r 0.8 from past forecast errors (`small_runs calibrated`): not passed

Run 2026-12-28. Over it: 45% in 8, and 33%, 38% and 38% at 10%, 25% and 50% of training, against 43% to 45% from the
fit's residuals. By size the share is near 0% or near 100%, 0% at one size and 100% at the next: the recipes at a size
miss together, all high or all low, so their errors at one size say little of the next. The miss is a shift common
to every recipe at a size; a band for it would be read from how that shift varies between sizes, not from the
recipes.

### 15. The seeds as a floor (`noise_floor datadecide <benchmark> repeats step=pretrain`): passed, against the expectation

Run 2026-12-29, 350 models, three seeds each, at the end of training. The evaluation's typical ratio error against the
seeds' floor as a share of the score: HellaSwag 7.4x, arc_easy 5.3x, MMLU 4.9x, PIQA 4.8x, CSQA 3.7x, OpenBookQA and
SocialIQA 3.1x, BoolQ 2.9x, arc_challenge 2.7x, Winogrande 2.3x; twice or more on all ten. No interval, as the saved
run keeps no projects. The seeds do not account for the forecast's misses: averaged over three, they move a score
by a third or less of what the forecast misses by, so most of the error is between recipes and sizes.

### 16. A finer record part way (`datadecide.proxies`): passed, narrowly

Run 2026-12-29, the 25 recipes ranked within each size and benchmark. At 10% of training (121 cells; 4M and 10M have
no checkpoint that early) the probability of the correct answer ranks the recipes' final accuracy at +0.64, accuracy
itself at +0.54; paired, +0.02 (+0.00 to +0.06), above in 73 of 121, passed at the edge. The gain sits at the small
sizes (8M +0.12, 60M +0.10, 90M +0.14; 1B +0.01). By 25% the two are level, and by 50% accuracy is ahead (−0.05,
−0.12 to −0.03), most at the smallest sizes. Normalised over the choices, the probability is level at 10% and behind
later. A finer record of the product tells the end better only early, while accuracy still sits near chance.

### 17. The kind of seed (`datadecide.seeds`): not passed, as expected

Run 2026-12-29, 3,850 models with three seeds at the end, 154 sizes by benchmark. The seeds' deviation shared across
a size's recipes is 1.1 times the shuffles' median, above 65% of them. No seed is lucky across recipes (each within
a quarter of a point at every size): the seeds' spread is noise of each run, so 15's floor reads it rightly.
