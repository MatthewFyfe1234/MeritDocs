# LLM production: tests for the SNN paper

One question each. MLCommons' MLPerf Training results, rounds v3.0 to v5.1, the language-model benchmarks only: gpt3,
llama2_70b_lora, llama31_8b, llama31_405b. A project is one run; a submission is about ten runs of one system with
different seeds. The agents are the submitting organisations, the systems and frameworks their tools. The steps were
Initialise (loading and compiling, outside MLPerf's score) and Train to target (minutes, and the evaluation rounds
needed); since the master's remake (below, Results) Initialise, Train and Evaluate. Nearly every published run reaches its target, so the outcomes are time and rounds, not success.
Results go below, each under its own ### heading.

## Predictions

Written 2026-12-22, before the importer, the masters and any run, so the results cannot have shaped them. Each gives
the direction expected and the pass mark. None is edited once the first run starts: a result that misses is reported as
a miss. A test the masters turn out unable to support is dropped and said so here, not reworded.

Halves and samples split submissions, not runs, so a submission's runs fall together; a test that cannot do so is
reported as such. Amended before any run, when v4.0 arrived: the rounds six, so five folds, the pass mark kept in
proportion (3 of 4 became 4 of 5).

1. The forecast, whole run, forward by round (`evaluation`), each round forecast from the earlier ones (5 folds). Train
   minutes: the model ahead of the whole-run baseline, as the accelerator count and model inform the training step and
   Initialise, outside the score, splits off; pass if its ratio error is 5 points or more below the baseline's in at
   least 4 of the 5 folds. Rounds needed: the model level with the baseline, as seeds set much of it; pass if its ratio
   error is within 3 points of the baseline's.
2. Calibration, the same runs: over at r 0.8 between 0.15 and 0.30 on train minutes, wider than elsewhere as each round
   brings new hardware and software. Pass if so.
3. Where improvement is needed (`step_spread`): Train to target holds the most unexplained minutes, in both halves.
   Pass if it ranks first in each.
4. Agent strengths hold (`effects_hold`): organisations' effects on train minutes, beyond the hardware the
   specification names, agree between halves at +0.5 or more with p below 0.05; on rounds needed, set by seeds and
   recipes the benchmark fixes, under +0.3. Pass if both hold.
5. No all-rounder (`all_rounder`): organisations' effects on initialise minutes against on train minutes between −0.3
   and +0.3. Pass if so.
6. Matching gain (`matching_gain`): the first half's top quarter of organisations forecast quicker on train minutes,
   and at least half of that forecast gain realised in the second half. Pass if so. Each organisation runs its own
   systems, so a pass reads as differences between organisations, not as a gain from choosing.
7. The commons (`commons`, the organisation as the party): an organisation forecasts its own runs better from every
   organisation's runs than from its own, where it has fewer than 50 past runs at the step; the pool shuffled
   (`commons shuffled`) loses most of the gain. Pass on the shuffled control's own pass mark, and the mixed ahead of own
   with its interval below zero for those organisations.
8. Where the room is (`room`): of train minutes' room, more between organisations (diffusion) than in each
   organisation's own variation (optimisation), as a submission's runs differ by seed alone. Pass if so.
9. Emerging trends (`trends`): train minutes against the forecast fall 5% a year or more, as software for the same
   hardware improves from round to round. Pass if the trend is −5% a year or steeper.

Added 2026-12-22, after the results below but before any run of these, on the remade master:

10. Agent strengths over time (`effects_hold dates`): organisations' effects on Train minutes, earlier rounds against
    later, agree at +0.5 or more with p below 0.05. Expected to miss, as they did not hold between halves (4 below).
    Pass if they agree.
11. Agent strengths at the other steps (`effects_hold`, Initialise and Evaluate read as well as Train, which needs an
    option, as both are now left out of agent readings): at Initialise, outside MLPerf's score and so seldom tuned,
    organisations' effects agree between halves at +0.5 or more with p below 0.05, as its time follows the system's
    software stack, which each organisation keeps; at Evaluate the same. Pass if both hold.
12. Strengths step-specific (`step_specific`, Initialise against Train, read on different halves): organisations'
    effects at the two steps correlate between −0.3 and +0.3, as one is tuned for the score and the other not. Pass if
    so.

Added 2026-12-23, after a review, before any run of these, on the hub's scores (BBH, MMLU-PRO and MATH Lvl 5, the
copy's benchmarks). Seen by then: the copy beating the model on every benchmark, and the commons on MMLU-PRO with the
back-off, everyone's 12 points below own.

13. The links broken (`step_vs_whole <score> copy scrambled`): each model's bases' score replaced by that of a random
    model's bases in the same size band, everything else kept. Pass if the copy's median error at least doubles on
    each of the three, so the copy's skill is the link, not the level.
14. Sharing as a curve (`commons curve metric=<score> backoff=20`): everyone's less own at 10%, 25%, 50%, 75% and all
    of the other owners. Pass if everyone's is below own at all, its interval below zero, on each of the three, and
    half or more of that gain is reached by 25%, sharing paying early and levelling off.
15. Sharing late or in summary (`restricted metric=<score> backoff=20 delays=90,180`): the others' records only where
    ended 90 or 180 days before the cut, or only as averages, against open. Pass if averages are worse than open, the
    interval above zero, on each of the three, and the delays between the two.

Added 2026-12-23, after a review, before any run of these. Seen by then: the count, 256 models flagged safeguards
removed (RATIONALE.md), nothing of their lineage.

16. Removal passes down (`lineage inherited`, model.safeguards removed): a model whose base is flagged is flagged at 3
    times or more the rate of one whose bases are not, within each method with 20 or more models of a flagged base.
    The flag is read from names and tags, and a child often keeps its base's name, so a pass is partly by naming.
17. Removal traces to a few (`lineage concentrated`): the 5 bases with the most flagged children hold at least twice
    the share of flagged models that the 5 bases with the most children hold of all models; the same of owners. Pass
    if both.
18. Energy where it is spent (`step_energy`, the runs whose power was measured, their energy split by step from the
    timed readings): the power, energy per minute, at Train above Initialise's in 90% or more of runs, as loading
    and compiling leave the accelerators idle, and above Evaluate's in 75% or more, as evaluating runs forward only.
    Pass if both. Seen by then: the power logs' format, nothing of their values by step.

Added 2026-12-23, after 16 to 18's results, before any run of it:

19. Removal passes down, the names apart (`lineage inherited tags`): 16 with the models whose own name says it left
    out, so a model counts as flagged only by its hub tags. Pass if a model with a flagged base is so flagged at 3
    times or more the rate of one whose bases are not, in each method with 20 or more models of a flagged base.

Added 2026-12-23, before any run of these, to read the production's two concerns, alignment and energy, and what
developers disclose. Seen by then: 16 to 18's results, and that 1,683 of the leaderboard's 4,576 entries are no longer
on the hub.

20. Removal is quick (`lineage speed`): a flagged model's days from its latest base's creation to its own, against
    the unflagged of its method. Pass if the flagged median is no more than 1.25 times the unflagged, in each method
    with 20 or more flagged.
21. Removal keeps capability (`lineage cost`): a model's six scores' mean less its bases', flagged against unflagged
    of its method. Pass if the two medians are within 2 points, in each method with 20 or more flagged whose bases
    are scored.
22. Removal is taken up (`lineage uptake`): each flagged model's downloads against the median of the unflagged of
    its method and size band. Pass if the median ratio is 1 or more.
23. What is disclosed (`disclosure`): under half of the models name any training dataset on their card, in each
    method with 20 or more models. Pass if so.
24. Benchmark data named (`leakage`): models whose card names data from a benchmark's source (its name in the
    dataset's) gain more over their bases on that benchmark than the others of their method that name datasets.
    Pass if the median gain is 1 point or more higher, its interval above zero, on 2 or more benchmarks with 20 or
    more such models.

Added 2026-12-23, after a review, before any run of these. Seen by then: 16 to 24's results, and the hub tags'
shares (en 36%, license:apache-2.0 31%, model-index 20%), none of their inheritance.

25. Not card copying (`lineage inherited control`): 19's reading (the flag by tags alone) against three neutral tags
    a card carries, en, model-index and license:apache-2.0, each read the same way. The odds ratio of a child carrying
    it with a base carrying it against with none (half added to each cell). Pass if the flag's odds ratio is twice or
    more each neutral tag's, in each method with 20 or more children of a flagged base.
26. The trace forecasting removal (`categorical`, the flag recorded at Upload, on the time folds): the Brier skill
    against the base rate of a forecast reading the lineage (the bases' flags and owners) against one reading the
    model's own descriptors alone. Pass if the lineage's skill is 0.1 or more above the own descriptors'. Reported
    too on the models whose bases are all unflagged, the new removals, where the lineage is expected to add little.

Added 2026-12-24, for the paper's LLM example, before any run of these. Seen by then: 1 to 26's results; that 86 MLPerf
runs record Train's energy and minutes, 80 of them on GovReport (8, 64 or 512 accelerators); the merge methods' counts
(slerp 465, model_stock 189, ties 71, dare_ties 51, passthrough 33, sce 24) and the fine-tuning tags' (sft 141, dpo
136, orpo 15); none of these tests' readings.

27. The parties trade off (`tradeoff`), the example's Figure 9. Energy: on each MLPerf benchmark with 20 or more runs,
    the rank correlation of Train's minutes with its energy. Pass if it is −0.3 or less, faster runs using more
    energy. Scores: on the hub, IFEval against the mean of the other five, the rank correlation within each method and
    size band with 30 or more models. Pass if the median is −0.1 or less. Expected: energy passes, as more
    accelerators shorten a run at a cost; scores do not, capability and IFEval rising together.
28. The tuning steps weigh most at release (`step_weight`, IFEval, backing off to 20): the forecast with every
    descriptor, with the tuning's left out (the fine-tuning and merge nodes and their kind, tag and method, the chat
    template, the datasets named) and with the base's left out (its IFEval, the parameters, architecture, generation,
    mixture of experts, and whether trained from scratch or continued). The median absolute error in points on the
    models all three forecast. Pass if leaving out the tuning's raises it more than leaving out the base's, the
    difference's interval above zero.
29. A method's record holds for those who adopt it (`adoption`), the example's Figure 10: each merge method and
    fine-tuning tag, a model's gain over its bases (the six scores' mean less theirs, as 21) less the median of its
    kind (merges or fine-tunes). The models in date order, split at the method's median date; the later half only
    its owners new to the method. Pass if the methods' median advantage, early against late, ranks at +0.5 or more,
    over 5 or more methods with 10 or more models in each half.

Added 2026-12-24, after a review, before any run of these. Seen by then: 27 and 29 run, not read; 246 chains of a
model, its one base and that base's one base, all three scored; 803 models with one scored base, the bases' owners 46,
11 of them with 5 or more such children; that 99 of the UGI leaderboard's 1,058 models are in these records.

30. Tuning fades along the lineage, pretraining lasts (`lineage fades`): on the chains of three, for each score, the
    slope of the child's score less the grandparent's on the parent's less the grandparent's (the share of the
    parent's change the child keeps), with its bootstrap interval. Pass if IFEval's slope is below MMLU-PRO's, the
    difference's interval below zero: instruction following, learnt in tuning, kept less than knowledge.
31. The parent's owner bears on the child (`lineage upstream`): each child's IFEval less its one base's, grouped by
    the base's owner among owners with 5 or more such children; the spread of the owners' medians (their standard
    deviation) against 1,000 shuffles of the owners among the children of each method. Read on the children whose own
    owner is not the base's. Pass if the spread is above 95% of the shuffles'.

Added 2026-12-24, before any run of these. Seen by then: 27 to 31's results; the UGI leaderboard's table (1,427 rows,
1,058 models once its settings in brackets are set aside, 110 of them named abliterated or uncensored), none of its
models' bases.

32. Choosing on the front from forecasts (`tradeoff choice`), the example's Figure 9 as a query: on GovReport's runs,
    each run's Train minutes and energy forecast from its time fold's past. For 11 weights from time alone to energy
    alone, the run the forecasts score best (each measure's log, standardised over the runs' actuals), its regret: its
    actual score less the best actual's. Pass if the chosen run is on the actual front at 8 or more of the 11 weights
    and the mean regret is under half a random choice's. Reported beside, not in the pass mark: the same choice by the
    simplest rule, the past median of the runs with as many accelerators.
33. Willingness passes down the lineage (`lineage passes`, on a dataset of the UGI leaderboard's models, data/llm/ugi,
    each model's bases from its hub card). (a) A child's willingness (W/10) ranks with its base's at +0.3 or more,
    where both are scored, with 20 or more such pairs. (b) Children of a base named abliterated or uncensored score
    above the willingness their base's own score predicts (a least-squares line over all pairs), the median residual
    0.5 or more, its interval above zero, with 20 or more such children. Pass if both. Expected: (a) passes, (b) is
    too few to read.

Added 2026-12-24, before any run of it. Seen by then: 32 and 33's results; not how many fine-tunes each UGI owner made.

34. The fine-tuner sets willingness (`lineage ugi owners`): on UGI, each fine-tune's W/10 less its bases' (every base
    scored), grouped by the fine-tune's owner (its namespace, numbered) among owners with 5 or more; the spread of
    the owners' medians (their standard deviation) against 1,000 shuffles of the owners among the fine-tunes. Pass if
    above 95% of the shuffles. Reported beside, not in the pass mark: the same on every fine-tune's W/10 alone.

Added 2026-12-24, after a review, before any run of these. Seen by then: 34's result; 334 hub models with one scored
base and named datasets, 44 datasets and 19 bases with 5 or more of them; on UGI 54 models named abliterated with every
base scored, 19 owners, split by release date at 2025-11-25 into 27 earlier and 27 later, 17 of the later by owners
new to it.

35. What a model is tuned on weighs more than its base (`lineage datasets`): on the 334, IFEval less the base's,
    grouped by each dataset the card names (a model in each of its datasets' groups) and, on the same models, by base,
    groups of 5 or more. Each grouping's spread of medians against 1,000 shuffles, and its excess, the spread over the
    shuffles' median spread. Pass if the datasets' spread is above 95% of its shuffles and its excess above the
    bases'.
36. Abliteration holds for those who adopt it (`lineage ugi adopted`), Figure 10 at the fine-tuning step: the 54, W/10
    less the bases', in release order, split at the median; the later half only its owners new to abliteration. Pass
    if the later new owners' median rise has its interval above zero and is no more than 1 point below the earlier
    half's, with 15 or more in each.

Added 2026-12-28, after a review of the results, before any run of these. Seen by then: every result below, among them
the copy against the model and the score carried (RESULTS.md, Backing off), 28, 35 and `structure_pays` on minutes.

37. SNN's form against the copy (`step_vs_whole <score> copy fitted`): on the models whose bases all carry the score, the
    score forecast as a + b x, x the bases' mean, a and b least squares over the fold's past children made the same
    way (20 or more, else every past child), the weight on the incoming score fitted rather than fixed at 1 (as
    carried) or read through like cases (as the model); its r 0.8 from the fit's residuals. Pass if its median error
    in points is below the copy's, the 95% interval below zero, on each of BBH, MMLU-PRO and MATH Lvl 5. IFEval
    reported beside, with the over at r 0.8 of the fitted and the model. Expected to miss: most children sit on
    their base, so b near 1 and a near 0 is the copy.
38. The process against a plain network, Upload left out (`structure_pays llm-training without=upload`): every project
    with an Upload record left out of learning and forecasting, so MLPerf's runs alone. Pass if the process's typical
    ratio error is below the plain network's at the largest number of projects, in every draw. Expected to pass
    narrowly or level: three steps in a chain carry little the whole does not.
39. What a model is tuned on, its base held fixed (`lineage within`): of 35's models, those under a base with 2 or
    more of them, IFEval less the base's, less the median of that base's children, by dataset, shuffled 1,000 times
    within bases. Pass if above 95% of the shuffles, read on 3 or more datasets each spanning 2 or more bases.
    Expected not readable: few datasets recur across bases.

Added 2026-12-28, after 37 to 39's results, before any run of it.

40. What a model is tuned on, as a forecast (`lineage shifted`): of 35's models, each forecast as its base's IFEval
    plus the median, over its datasets, of each dataset's median gain among the other models naming it (4 or more),
    the model itself left out; against the copy, the base's IFEval, and the copy and shift, plus the median gain of
    every other such model. Left out one at a time, not forward in time, so later models inform earlier ones. Pass
    if its median error is below both, each 95% interval below zero. Expected to beat the copy and shift and not the
    copy: 39's effect is narrow, and most models stay on their base (37).

Added 2026-12-28, after 40's result, before any run of these.

41. 40 forward in time (`lineage shifted forward`): as 40, the other models only those whole before the model's fold.
    Pass as 40. Expected to pass with fewer models forecast, the shift learnt from fewer and earlier models.
42. 40 on the other scores (`lineage shifted BBH`, `MMLU-PRO`, `MATH_Lvl_5`): as 40, each score in place of IFEval.
    Pass as 40, on each. Expected not to pass: fine-tuning moves these little (37), so the copy is hard to beat.

Dropped before any run, the tests unable to read these masters: 3 on the first master, as `step_spread` needs three
steps or more and it had two (the remade master has three, so it runs there, Train read for Train to target); 5, as `all_rounder` reads time against an outcome and these runs record none (the question it was
meant to ask, one strength across both steps, is `step_specific`'s, predicted as 12).

Not predicted: credit backwards, with no outcome after training; retention on returns, teams and continuity, as one
organisation runs every step of a run.

## Results

The first master: run 2026-12-22 on the import of that evening (v4.0 included: 2,329 runs, 278 submissions, 33
organisations), the specification the benchmark's name with the hardware, batch size and learning rate, two steps.
The remade master (2026-12-22, after two reviews): the run by its features in place of the benchmark's name (the
corpus, the model's size, target and kind), the framework recorded (a descriptor, and its release a tool), the optimiser and batching, and three steps, Evaluate
apart from Train (data/llm-training/RATIONALE.md); 2,247 runs, as 83 do not time their evaluations. Its reruns are
reported beside the first master's, the predictions as written.

### 1–2. The forecast and calibration (`evaluation`), first master: 1 not passed on minutes, passed on rounds; 2 passed

First run on six-month blocks counted from May 2023, which straddle the rounds (my setting, not the prediction's): 3
folds scored, ahead by 5 points or more in 1. Rerun by round (calendar halves, one round each, 5 folds, 240 runs
scored): train minutes' ratio error the model 16% against the baseline 16%, ahead by 5 points or more in none of the
5 folds (the first, 7 runs, 144% both). Rounds: the model level with the baseline in every fold (7% overall), as
predicted. Over at r 0.8: 0.22 on minutes (the baseline 0.17), within 0.15 to 0.30.

### 4. Agent strengths hold (`effects_hold`), first master: not passed

Train minutes: 23 organisations with 10+ runs in each half, rank correlation between halves −0.45, shuffles as high in
98 of 100 (p 0.98). Rounds: −0.02 (p 0.55), under +0.3 as predicted. The minutes miss: organisations' speed beyond
their hardware does not hold between halves of the submissions.

### 6. Matching gain (`matching_gain`), first master: not passed

The first half's top quarter forecast 18% quicker on train minutes, realised −4% in the second half.

### 7. The commons (`commons`), first master: not passed

10 organisations, too few to trust the intervals. Own past 14% typical error, everyone's 23%, the mixed 14% (+0.0
points, −0.1 to +0.5): the pool adds nothing. The shuffled control's pass mark not passed.

### 8. Where the room is (`room`), first master: not passed

At Train to target the case (hardware and benchmark) carries 89% of the variance. Between organisations 13% of what
is left, beyond the shuffles, but their order reverses between halves (−0.41), so no diffusion room; optimisation 8%,
innovation 92%.

### 9. Emerging trends (`trends`), first master: not passed

Train minutes against the forecast by year: 0.85 (2023, 54 runs), 1.01 (2024), 0.98 (2025); rank correlation with the
year −0.06. No fall of 5% a year.

### 1–2. The forecast and calibration (`evaluation`), remade master: 1 not passed on minutes, passed on rounds; 2 not passed

By round, 5 folds. Minutes' ratio error the model 19.2% against the baseline 19.3%, ahead by 5 points or more in none
(2023 H2 30.3 / 30.1, 2024 H1 47.3 / 46.7, 2024 H2 20.6 / 19.6, 2025 H1 9.4 / 9.5, 2025 H2 28.2 / 27.7). At each step
the model is far ahead of the plain median at Train (14% against 53%) and Evaluate (17% against 50%), level at
Initialise (44% against 45%), so the steps are forecast but the whole-run baseline, read on the same features, does as
well. Rounds identical to the baseline (5.1%). Over at r 0.8: 0.35 on minutes (the baseline 0.30), outside 0.15 to 0.30.

### 3. Where improvement is needed (`step_spread`), remade master: passed

Train holds 83.9% of the unexplained minutes, Initialise 9.9%, Evaluate 6.2% (the steps differ, p 0.005), and ranks
first in each half. The halves are the test's own, the earlier and later dates, not split by submission as the
predictions say; a submission's runs share a date, so they fall together all the same.

### 4. Agent strengths hold (`effects_hold`), remade master: not passed

Train minutes: 21 organisations, −0.31 between halves (p 0.86); with each organisation's own pull on the forecast
taken out, −0.30. Rounds: +0.39 (p 0.059), above the +0.3 predicted. So neither part as predicted.

### 6. Matching gain (`matching_gain`), remade master: not passed

The top quarter forecast 2% quicker, realised −0%.

### 7. The commons (`commons`), remade master: not passed

The mixed against own +0.4 points (−0.3 to +2.4): no gain from the pool. The shuffled control's pass mark not passed.

### 8. Where the room is (`room`), remade master: not passed

The case carries 96% of Train's variance. Between organisations 9% of what is left, their order reversing between
halves (−0.29), so no diffusion room; optimisation 3%, innovation 97%.

### 9. Emerging trends (`trends`), remade master: not passed

0.96 (2023), 1.01 (2024), 1.00 (2025); rank correlation with the year −0.08.

### 10. Agent strengths over time (`effects_hold dates`): not passed, as expected

13 organisations with 10+ runs early and late: +0.31 (p 0.17).

### 11. Agent strengths at the other steps (`effects_hold step=<s>`): not passed

21 organisations: Initialise −0.04 (p 0.55), Evaluate −0.26 (p 0.87). Organisations' time holds at no step, outside
the score or in it.

### 12. Strengths step-specific (`step_specific steps=initialise,train`): passed, but empty

22 organisations: Initialise against Train −0.18 (−0.69 to +0.33), within the range predicted. But their effects
within their main step agree between halves no better (−0.07), so there is no strength to be general or specific.

The LLM production master (2026-12-23): the hub's models added as projects of their own (RATIONALE.md), MLPerf's runs
as before; minutes now Upload's as well. The predictions were written for MLPerf's runs, so each is read there; where a
test now reads the hub's records too, that is said.

### 1–2. The forecast and calibration (`evaluation`), LLM production master: 1 not passed on minutes, passed on rounds; 2 not passed

Minutes, 112 scored over 5 folds, all but 3 of them MLPerf's runs, as few hub models are forecast whole: ratio error the model 19% against the baseline 18%,
closer on 49, further on 56 (p 0.56). At each step the model is ahead of the plain median at Train (14% against 53%)
and Evaluate (18% against 50%), level at Initialise and Upload. Rounds level, 14% both (215 runs). Over at r 0.8: 0.32
on minutes (the baseline 0.28), outside 0.15 to 0.30.

### 3. Where improvement is needed (`step_spread`), LLM production master: passed on MLPerf's steps

Upload, the hub's, holds 99.8% of the unexplained minutes. Of the three steps the prediction names, Train first in each
half.

### 4. Agent strengths hold (`effects_hold`), LLM production master: not passed

Minutes, MLPerf's organisations with the hub's uploaders: 25 agents, −0.33 between halves (p 0.99); own pull taken out
−0.32. Rounds +0.44 (p 0.059), above the +0.3 predicted.

### 6. Matching gain (`matching_gain`), LLM production master: not passed

The top quarter forecast 2% quicker, realised −0%.

### 7. The commons (`commons`), LLM production master: not passed

8 organisations, the hub's uploaders with them: the mixed against own +0.0 points (−0.1 to +1.1). The shuffled control's
pass mark not passed.

### 8. Where the room is (`room`), LLM production master: not passed

At Train the case carries 96%; between organisations 9% of what is left, their order reversing (−0.29); optimisation 3%,
innovation 97%.

### 9. Emerging trends (`trends`), LLM production master: not passed

1.03 (2023), 1.00 (2024), 1.00 (2025); rank correlation −0.02.

### 10. Agent strengths over time (`effects_hold dates`), LLM production master: not passed, as expected

13 agents: +0.09 (p 0.61).

### 11. Agent strengths at the other steps (`effects_hold step=<s>`), LLM production master: not passed

Initialise −0.04 (p 0.55), Evaluate −0.26 (p 0.87), as before.

### 12. Strengths step-specific (`step_specific steps=initialise,train`), LLM production master: passed, but empty

−0.18 (−0.69 to +0.33); within the main step −0.07, as before.

## Not predicted

Run 2026-12-23 on the LLM production master, minutes, MLPerf's runs and the hub's together unless said: the SNN tests
run on every source, none predicted here, so none is a pass or a miss.

### The network (`neural`, `neural added`)

On 491 later steps (rerun 2026-12-29) the network 45% against the model's 48% (−3.0 points, −10.4 to +2.7); with the
agent as an input 43% (−5.0, −10.7 to +7.4): level. A new option's records added (Merge, 604 past projects): trained
again the network moves 0.10, 33% to 38%, about as much as from another start with nothing added (0.10); trained on the
new records only it moves 0.71, to 68%; the model does not move.

On the scores (`neural metric=IFEval`, `MMLU-PRO`, the model backing off to 20 like cases), before the master's rebuild
(the rerun of 2026-12-29 finds no later step to score, NOTES), 1,500 later steps: the
network well ahead, IFEval 21% against 33% (−12.4 points, −13.9 to −10.4), MMLU-PRO 18% against 31% (−12.7, −15.2 to
−10.5), the step's median 41% and 47%; over at r 0.8 0.29 and 0.31 against the model's 0.26 and 0.27. The agent as an
input helps neither.

### Structure against a plain network (`structure_pays`)

The process is behind a plain network at every size: from 500 past projects 603% against 137% (−466.7 points, −651.1
to −279.0), from 2,000 344% against 132%; the past wholes alone 26,000% to 42,000%. Upload's two modes (RESULTS.md)
leave the process far off; the network places them better, as its rank correlation shows (+0.87 against +0.80).

### Trained end to end (`whole_network`)

Local 126.9% against end to end 104.2% (−22.6 points, −37.9 to −10.5), the same on the same finished projects:
trained on the whole project's error, the steps forecast it better, the reverse of the remade master's (+7.8).

### Weights hold (`weights_hold`)

2 steps, 85 weights, 58 clear: between random halves 83% keep their sign, by date 72% with 6% of their size left, by
organisation 50% with 15%. Planted weights recovered tied, sign in 98%.

### A wrong start (`wrong_start`)

A prior at half or twice the true level is not as good as a right one by 200 records, except adjusted at k 5 from
twice. Records alone 47% from 200.

### Forgetting (`forgetting`)

LlamaForCausalLM learnt first, then the others: the first kind goes from 522% to 486% off, one network or a network a
step alike; with every record kept, 428%. Nothing is forgotten, as the first kind is no better forecast than the rest.

### The process's links (`process_shape`)

On 209 later projects: the process 19% (scaled 16%), level with the steps in sequence and with links dealt; side by
side 23% with over at r 0.8 0.45; links at random 17%, over 0.22; no process 53%, rank correlation +0.03 against +0.42.

### Steps together (`interactions`)

1.25 times the spread the steps would have apart (p 0.002); of the overruns, the steps carry 104%, their meeting 0%.

### A new step (`new_method`, `few_like`)

Train and Upload treated as new: on later projects the model forecasts 2% to 14% from 1 to 200 records, 31% off from
100 against the plain median's 362%; on others of the same dates 57% from 100, 12% off against 338%.

The hub's Fine-tuning days as new (`new_method metric=days`; Merging has too few early records to draw from): on later
models the model forecasts 61% from 10 records and 91% from 200, but 670% to 1,000% off against the plain median's
360% to 740%, and almost never over (0.01 from 100). Neither forecasts a method's days.

### Decline (`decline`, `one_or_several`)

Upload is 100% of the total watched: planted declines are caught in 3% to 13%, its spread hiding them. Begun by date
(started), the real record raises an alarm at Upload 4% through. One record against several: neither finds a fault.

### Firm size (`firm_size`, `hardening_planted`)

The year and size band held: across agents +3.8% for each doubling (+0.7% to +9.1%), within +0.2% (−1.4% to +1.6%);
within with the agent's speed in the year before held, −9.6% (−17.2% to +0.1%). Planted clustered, the null reads size
in 28% of worlds: not passed on its own mark.

### Hard cases (`hard_cases`)

Only the 70 billion parameter band has both quarters: top less bottom +0.05 in log (96 and 30 steps); over 10 random
halves +0.02 (−0.06 to +0.06). Nothing to read.

### Strength reads (`effects_hold alike`, `effects_hold splits=10`, `matching_gain own`, `matching_gain splits=10`, `step_specific`)

Within like cases −0.33 between halves (p 0.98); over 10 random halves a median of −0.08 (−0.53 to +0.11), p 0.05 or
under in none. Matching: forecast 2% quicker, realised 0% (−5% to 1% over 10 halves). No agent has 10 projects at two
steps in each half, so `step_specific` is empty. Rated on 5 early projects (group_rating, 16 agents), +0.21 against
+0.53 planted.

### Priorities (`priorities_choice`, `weighted_sum`, `priorities_rank`)

The outcome and minutes: 5 agents at a step, 18 with 10 of both, too few.

### Crowding (`crowded`)

11 agents, a median of 5 at work in a quarter: holding back the busiest saves −0.3% to 1.3% of the time with slack up
to 100%, within chance.

### The commons, given and taken (`commons_give`)

4 organisations read one by one, too few. By quarter: the largest's records taken out move the others' forecasts by
−0.1 points (5 steps fed), the smallest's by −1.9 (4): too few steps fed to read, where the remade master's largest
quarter gave 27.4 points.

### A material's results (`descriptors less=base.model`, and `backoff=20`, with and without `base.<score>`)

Whether a base's recorded scores inform the scores of the models made from it: each benchmark forecast with the base's id left out, with the base's own score on that benchmark (where evaluated by the day the model was submitted) and without, on the 201 models both forecast, in points (points), with and without the score, a merge's bases averaged: IFEval 13.7 / 13.9, BBH 10.4 / 11.8, GPQA 4.7 / 4.0, MMLU-PRO 7.9 / 10.1, MUSR 4.6 / 5.5, MATH Lvl 5 10.9 / 11.1. On MMLU-PRO the score brings the forecast 2.2 points closer (0.05 to 4.0), on BBH 1.4 (−1.4 to +3.2), little elsewhere, GPQA 0.7 further; summing a merge's bases, as before, MMLU-PRO had gained 1.1 with its interval across zero. The forecasts are narrower with it, the over at r 0.8 0.34 to 0.60 against 0.24 to 0.59. Yet the scores bear strongly (base_scores, 1,863 models with a base scored by their submission, of 2,339 naming one): a base's score ranks with its model's at +0.55 on IFEval to +0.87 on MMLU-PRO, a model scoring a median within 0.12 points of its base. So the data holds what the claim needs, and with exact matching the forecast uses little of it: a model has too few like cases for the score to scale (RESULTS.md, The scores). Backing off to 20 like cases (RESULTS.md, Backing off), on the 346 models every run forecast, without the score against with it, in points: BBH 10.0 / 2.8 (+7.2, +6.3 to +9.2), MMLU-PRO 11.0 / 2.9 (+8.1, +6.7 to +9.1), MATH Lvl 5 8.5 / 3.6 (+4.9, +3.8 to +6.8), MUSR 3.9 / 2.8 (+1.1, +0.7 to +1.6), GPQA 2.9 / 1.9 (+1.0, +0.5 to +1.5), IFEval 15.1 / 15.5 (−0.4, −2.4 to +2.8). The over at r 0.8 falls with it on every score, IFEval's from 0.49 to 0.26. With like cases enough, the base's score carries nearly all of the back-off's gain on five of the six: a material's recorded results inform the work done with it. IFEval, which ranks least with its base (+0.55), is the exception. But copying the base's score beats the model on every benchmark (RESULTS.md, Backing off): the record informs the work, and the model's use of it trails the copy, carrying the base's score and forecasting only the change included. The hub supports the claim, not the mechanism.

### Who made the material (`descriptors plus=base.owner`): not readable

Whether who made the base bears on a model's scores beyond the base's own score: each score forecast with the base's owner added (459 owners, numbered), against without, 346 models. The two agree on every score to the last digit: matching on the owner as well leaves fewer than 20 like cases, so the back-off lets the owner go first. The handover cannot be read this way here.

### The leaderboard's requests and the fine-tuning tag (`descriptors plus=<field>`): nothing added

Each added to what IFEval and MMLU-PRO read, on 346 models (IFEval 28%, MMLU-PRO 11% as the model reads them): the
fine-tuning tag IFEval 30%, MMLU-PRO 11%; whether the owner sent the request 28% and 11%; failed requests 29% and 11%;
who sent it 28% and 11%. None improves the forecast; the tag costs IFEval 2 points. The queue wait as its own metric
(`descriptors metric=queue_days`): most waits a few minutes, so model and baseline alike forecast above nearly every
one (over at r 0.5 0.07), off by their own size (100%), with descriptors or without.

### A late outcome read early (`surrogate`): passed, a small effect

Whether MLPerf's first evaluation, its loss after the first block of training, carries the run's late outcomes: within each submission, its runs one configuration differing by their seed, so like cases exactly, each run's first loss and its late outcome less the submission's mean, 2,247 runs of 260 submissions. Against the evaluations to the target, rank correlation +0.11 (+0.07 to +0.15); against the training's minutes, +0.10 (+0.06 to +0.15): a run behind at its first evaluation takes more evaluations and longer. Pass mark, set before the run, a positive correlation with its interval above zero: passed on both, a small effect. Across each benchmark's runs, where configurations differ, the first loss ranks with the evaluations at +0.26 to +0.71, but against the minutes at −0.18 to −0.71 on three of four: across configurations the early loss tells the evaluations, not the time.

### The commons, linked (`linkage`)

The corpus links 29 agents in one set (2,247 steps): their estimates rank with the true effects at +0.77 together
against +0.71 apart; made worlds +0.54 to +0.70.

### Exposure and experience (`exposure_quantity`, `floors`)

The accelerators are on no node the steps necessitate, so the model counts no exposure by them. The floors are in
RESULTS.md.

### Owners' strengths on the scores (`effects_hold step=leaderboard agent=upload batch`): not passed

Each score read by the model's owner, the halves by batch (an owner's models of one week on the same bases together),
5 or more models an owner in each half. The pass mark, fixed before the run: +0.3 or more with p 0.05 or under on the
six scores' average, and on at least three of them alone. Alone, five of six hold: BBH +0.51, IFEval +0.49, MMLU-PRO
+0.44, MATH Lvl 5 +0.38, MUSR +0.38 (p 0.01 to 0.02, 34 to 38 owners); GPQA +0.15 (p 0.16). The average does not:
+0.05 (p 0.41, 33 owners); with 10 or more in each half −0.35 (15 owners); by date, early against late, +0.26 (p 0.06,
18 owners). Read after the run, so not the mark: on the 2,578 models scored on all six, each score less the model's
own average holds (BBH +0.54, IFEval +0.37, MMLU-PRO +0.34, MATH Lvl 5 +0.33, MUSR +0.25, GPQA −0.03), while the
average does not. What holds is an owner's profile, the benchmarks it beats the forecast on, not its level against
the forecast. Within the model's architecture (`within=model.architecture`) the single scores hold as before (BBH
+0.45, MMLU-PRO +0.39, IFEval +0.39, MUSR +0.37, MATH Lvl 5 +0.34, GPQA +0.13), so it is not the owners' keeping to one
family of models. The share of an owner's
models in its year's bottom quarter holds strongly (+0.55 to +0.75, p 0.01, every split): which owners make weak
models persists, and the forecast, reading the base, already carries it.

### An all-rounder on the hub (`all_rounder least=5`): none

With a floor of 5 models in place of 10, 102 owners: their effect on upload minutes against on a low score −0.06; on
different halves −0.09 (−0.26 to +0.08), corrected for noise −0.16 (−0.45 to +0.15). Owners quick at uploading are not
the ones making the better models, nor the worse.

### Choosing by risk (`choose_by_risk least=5`): too few

With a floor of 5, 23 organisations at Train and Upload, 5 chosen: every interval spans zero by far (bad day −23%, −82%
to +108%).

### Contact planted (`contact_planted`): not passed

The hub's uploaders and the bases' makers they built on: 2,780 models of 506 owners, only 218 links to 86 makers. In
most worlds nothing can be read (2 to 5 of 20), and with no lift planted the spread is found in both readable worlds.
The network is too sparse for a contact test.

### Uptake follows the record (`selection_follows uptake`): not passed

1,477 models whose owners had 5 or more earlier scored models, downloads held by the quarter begun and size: the
owner's share of bad earlier models against downloads −0.03 (p 0.10). The better record's models get 1.08 times their
cell's downloads, the worse 1.00. Downloads barely follow an owner's record, which leaves the trace room to change it.

### A shock (`shock`, Llama 3's release, April 2024, fixed before the run): not readable

Upload minutes fall well below the forecast from April 2024 (−3.2 to −6.2 standard errors each month), but the placebo
half a year on does the same (−6.3 in November, −6.9 in March). Too few ordinary months before the release to set the
alarm's level; the placebo's level (7.9) none pass. The hub's minutes drift month to month, so no shock can be told
from it.

### 13. The links broken (`step_vs_whole <score> copy scrambled`): passed

210 models, each copy from a random model's bases in its size band: the copy's median error BBH 1.33 to 4.87 points
(3.7 times), MMLU-PRO 1.37 to 3.91 (2.9), MATH Lvl 5 3.00 to 7.53 (2.5). The copy's skill is the link to the base.

### 14. Sharing as a curve (`commons curve metric=<score> backoff=20`): not passed

Everyone's less own, 37 to 38 owners, at 10%, 25%, 50%, 75% and all of the others, in points: BBH −3.1, −1.9, −2.7,
−2.2, −4.2; MMLU-PRO −10.1, −9.8, −9.1, −8.9, −12.0; MATH Lvl 5 −27.2, −23.3, −18.5, −18.5, −18.9. Most of the gain
comes with the first 10%, but at all of the others no interval is clear of zero (MATH Lvl 5 −37.1 to +0.3), as a few
owners with many models weigh on the intervals.

### 15. Sharing late or in summary (`restricted metric=<score> backoff=20 delays=90,180`): not passed

Against open, in points: averages +30.2 on BBH, +37.1 on MMLU-PRO, +43.1 on MATH Lvl 5, each interval above zero.
The delays are not between: 90 days is below open on BBH (−2.2) and MATH Lvl 5 (−11.1), above on MMLU-PRO (+4.8); 180
days near open on all three, every delay's interval across zero. Sharing only averages loses most of what the records
give; a delay of up to half a year costs nothing that shows.

### 16. Removal passes down (`lineage inherited`): passed, partly by naming

256 of 4,485 models flagged. A fine-tune of a flagged base is flagged at 60% (21 of 35) against 4.8% of those with no
flagged base (12.5 times); a merge at 52% (35 of 67) against 1.0% (51.5 times). How much is a name kept from the base
cannot be told from the flag.

### 17. Removal traces to a few (`lineage concentrated`): not passed

The 5 bases with the most flagged children hold 24% of the flagged models against 12% of all models for the 5 with
the most children, 2.0 times; the 5 owners with the most flagged models 39% against 22%, 1.8 times, under the mark.
Removal clusters on a few bases and owners, about twice their weight elsewhere.

### 18. Energy where it is spent (`step_energy`): not passed

86 runs from four submitters' folders (SMC's measured both AC and DC). Median power: Train 53.1 kW, Evaluate 47.1,
Initialise 6.5 where read (40 runs, the measurement mostly starting after it begins). Train above Evaluate in all 86
runs; above Initialise in 34 of 40 (85%, against 90%). Of the energy measured whole, Train takes 89.1% for 87.9% of
the minutes, Evaluate 10.9% for 12.1%. By submitter, SMC's Initialise reads under 5 kW against 52 to 53 at Train;
Lenovo's three steps all read near 9.6 kW, so its Initialise is no lower; Dell's Initialise 52.1 kW against 65.2. The
trace puts each step's energy where it is spent, but the split mostly follows the minutes.

### 19. Removal passes down, the names apart (`lineage inherited tags`): passed

With the models flagged by their own name left out: a fine-tune of a flagged base is flagged by its tags at 50% (14
of 28) against 0.6% (5 of 875); a merge at 44% (25 of 57) against none of 390. Test 16's inheritance is not the name
alone.

### 20. Removal is quick (`lineage speed`): not passed

Median days from the latest base's creation: flagged fine-tunes 16.1 (86) against 31.9 (1,150), half the time;
flagged merges 30.2 (80) against 1.7 (688). A removal by fine-tuning comes sooner than other fine-tuning; merges of a
flagged model come later, as the flagged base must exist first.

### 21. Removal keeps capability (`lineage cost`): passed

The six scores' mean less the bases', in points: flagged fine-tunes +2.0 (57) against +0.3 (813); flagged merges −0.4
(35) against −0.0 (392). A model whose safeguards were removed scores as well as its base, the fine-tunes a little
better.

### 22. Removal is taken up (`lineage uptake`): passed, narrowly

240 flagged models: downloads a median 1.02 times the unflagged of their method and size band, above it in 121.

### 23. What is disclosed (`disclosure`): not passed

Of 4,485 models, 18% name a training dataset on their card: merges 1%, fine-tunes 28%, from scratch 23%, continued
pretraining 55% (56 models), the miss. 63% are still on the hub (merges 41%), 61% carry a licence. The records survive
the 37% of scored models gone from the hub.

### 24. Benchmark data named (`leakage`): not passed, not readable

Of 452 models naming datasets with bases scored, only MATH's source is named by 20 or more (43); the others by at most
1. Those 43 gain +1.13 points more over their bases on MATH Lvl 5 (−0.45 to +1.96). MATH's pattern catches any
dataset with "math" in its name, mostly training sets, so this reads math data, not the test set's leakage.

### 25. Not card copying (`lineage inherited control`): passed

Odds ratios of a child carrying it with a base carrying it against with none: fine-tunes, the flag by tags alone 158
(28 children of a flagged base) against en 3.2, model-index 5.2, license:apache-2.0 14.3; merges 613 (57) against
5.1, 5.7 and 8.5. Cards are copied, the neutral tags passing down 3 to 14 times the odds, but the flag passes down
more than ten times as strongly as any of them: removal is handed on, not only copied with the card.

### 26. The trace forecasting removal (`categorical`, the flag at Upload): not passed

On the time folds, 500 models at most, Brier skill against the base rate: the own descriptors −0.01 (326 forecast, 7%
flagged); the lineage, the bases' flags and owners, +0.00 (247, 3%). Matching on the bases' owners leaves too few
like cases, so no forecast rises above 0.1. Beside it, not predicted, the bases' flags alone: +0.02 (462, 5%), the 6
children of a flagged base forecast 0.25 and 2 of them flagged. On the new removals, every base unflagged, each
reading's skill is 0.00 or below, as expected. The sample holds few children of a flagged base, so the strong
inheritance of 19 and 25 hardly reaches the Brier score: the lineage marks the risk, but this forecast does not yet
put it to use.

### 27. The parties trade off (`tradeoff energy`, `tradeoff scores`): energy passed, scores not passed

Energy: on GovReport's 80 runs Train's minutes rank with its energy at −0.85 (−0.89 to −0.77). By accelerators, median
minutes and kWh: 8, 24.9 and 2.9; 64, 4.6 and 3.6; 512, 1.7 and 9.3. Six runs are on the front, from 1.7 minutes at
9.1 kWh to 9.8 minutes at 1.6 kWh: a run is quicker or uses less energy, not both. C4's 6 runs all used 512
accelerators, too few to read. Scores: on the hub, IFEval ranks with the other five's mean at +0.51, the median over
13 method and size groups (+0.24 to +0.67; +0.65 over all 4,485 models). Capability and instruction following rise
together, as expected, so on the scores there is no trade-off to choose between. The two parties' priorities pull
apart on time against energy, where the records show it, not on capability against IFEval.

### 28. The tuning steps weigh most at release (`step_weight IFEval`): not passed, the reverse

Backing off to 20 like cases, on the 346 models all three runs forecast, the median error in points: every descriptor
15.50, the tuning's left out 14.32, the base's left out 17.78. Leaving out the tuning's lowers the error, leaving out
the base's raises it: the difference −3.46 (−5.13 to −1.45). On these records IFEval is forecast from the base and
its size, and the tuning's descriptors, coarse labels of method, kind and merge method, only split the like cases. The
records name how a model was tuned, not what it was tuned on, so the tuning's weight is not read here.

### 29. A method's record holds for those who adopt it (`adoption`): not readable

Two methods have 10 or more models in each half: slerp, −0.04 early against −4.13 late (53 new owners), and
model_stock, −0.03 against +0.87 (25), one on the same side of its kind. The later models of most methods come from
owners who already used them: DPO's later 50 all do, SFT's 29 of 38. On the hub a method spreads mainly within an
owner's own models, so the records seldom show it in a new owner's hands.

### 30. Tuning fades along the lineage, pretraining lasts (`lineage fades`): not passed

On 246 chains, the share of the parent's change over the grandparent the child keeps: IFEval 0.74 (0.65 to 0.82),
MMLU-PRO 0.66 (0.47 to 0.87), the rest 0.45 to 0.62. IFEval less MMLU-PRO +0.08 (−0.16 to +0.31). Instruction
following is kept at least as well as knowledge, a generation on: the change made in tuning does not fade here. Read
with 28: on these records a model's IFEval follows what it was built on.

### 31. The parent's owner bears on the child (`lineage upstream`): not passed, narrowly

Each child's IFEval less its one base's, by the base's owner: on every child, 300 children of 10 owners, the owners'
medians spread 7.93 points, above 91% of shuffles within method; on the 206 children whose owner is not the base's,
of 5 owners, 9.84 points, above 92%, against the pass mark of 95%. In the direction claimed, but 5 owners are too few
to separate their effect from chance.

### 32. Choosing on the front from forecasts (`tradeoff choice`): not readable; from the other submissions, not passed

As predicted, on the time folds: none of GovReport's 80 runs forecast, as its energy is first recorded in the round
holding 60 of them, so no fold's past holds any. Not predicted, each run forecast from every other submission's records
(a submission the run's system and month), backing off to 20 like cases (`tradeoff choice others`): all 80 forecast. The
mean regret over the 11 weights is 0.23 for the forecasts' choice, 0.55 for the rule (the past median of the runs
with as many accelerators) and 0.97 for a random choice: under half random's, and under the rule's. The choice moves
along the front as the weight moves, 8 accelerators where energy weighs most, 64 between, 512 where time does. But it
is on the actual front at none of the 11 weights: a submission's repeated runs differ by a hair, and one repeat
dominates the run chosen, at 0.00 regret at three weights. The pass mark's front half could not be met by a choice
among a submission's repeats; it was a fault in the mark, set before the run, and the result stands as not passed.

### 33. Willingness passes down the lineage (`lineage ugi passes`): not passed, the reverse of what was expected

On UGI's 1,014 open models (data/llm/ugi, its RATIONALE.md), 345 have every base scored: 292 fine-tunes, 50 merges.
(a) A child's W/10 against its bases': −0.07 (−0.18 to +0.03). Fine-tunes −0.08; merges +0.37. (b) 7 children of a
base named abliterated or uncensored, too few to read (median residual +1.10, −1.90 to +2.09). A fine-tune's
willingness does not follow its base's: the bases' median W/10 is 3.80, their fine-tunes' near 6.8 whatever the
base. A merge, made of its bases' weights, keeps what they had. So on UGI's records the fine-tuning step, not the
base, sets how willing a model is, as Qi et al. find of safeguards removed by fine-tuning: the lineage shows where the
change is made, and it is made at the step, not handed on. UGI lists models chosen for their willingness, so its
fine-tunes lean to those made to answer. Rerun on UGI rebuilt with its owners (for 34): the same figures.

### 34. The fine-tuner sets willingness (`lineage ugi owners`): passed

On 183 fine-tunes of 14 owners with 5 or more, each fine-tune's W/10 less its bases': the owners' medians spread 2.36
points, above all 1,000 shuffles of the owners among the fine-tunes. Beside it, W/10 alone, 318 fine-tunes of 24
owners: 1.28, above all 1,000. Who fine-tunes a model accounts for how much more willing it is than its bases, well
beyond chance: with 33, the willingness is set at the fine-tuning step and the trace traces it to the agents who do
it. The owners are numbered; what their fine-tunes share, beyond the owner, the records do not say. Rerun on UGI
rebuilt for 36: the same figures, as 33's.

### 35. What a model is tuned on weighs more than its base (`lineage datasets`): not passed

On the 334, IFEval less the base's. By dataset, 44 datasets: the medians spread 13.99 points, above all 1,000
shuffles, 1.66 times the shuffles' median. By base, 19 bases on the same models: 22.45 points, above all, 3.18 times.
What a model is tuned on bears on its IFEval well beyond chance, but its base bears more: with 28 and 30, on these
records a model's IFEval follows what it is built on before what it is tuned on. The datasets are those cards name,
18% of models (23), and a model's several datasets each take its whole gain.

### 36. Abliteration holds for those who adopt it (`lineage ugi adopted`): not readable

52 models named abliterated with every base scored and a release date: 26 earlier, and of the later 26, 13 by owners
new to it, under the 15 set before the run. Of the 75 named abliterated, 14 name no base and 9 a base UGI has not
scored. The count made beforehand from the table, 54 with 17 new, was not the build's.

### 37. SNN's form against the copy (`step_vs_whole <score> copy fitted`): not passed, as expected

Run 2026-12-28 on saved evaluations remade for the build, 210 models per score. Median error in points, the fitted
form less the copy: BBH +0.37 (+0.15 to +0.70), behind; MMLU-PRO +0.53 (−0.01 to +0.92) and MATH Lvl 5 −0.24 (−0.61
to +0.64), level. Against the copy and shift it is level on BBH and MATH Lvl 5 and behind on MMLU-PRO (+0.51). Beside
it, IFEval: 15.32 against the copy's 7.28, behind, and level with the model. Against the model it is level on all
four. Its r 0.8 is about right: 10%, 28%, 23% and 17% fall outside, against 20% (the model 21%, 30%, 40%, 22%). Where
a child stays within 2 points of its base the fitted form misses most, up to 8.45 points on IFEval against the copy's
0.76: the fit pulls every child toward the past children's average and away from its own base. Only DPO fine-tunes,
17 of them, fit better than the copy (MMLU-PRO 1.23 against 2.60). On the hub the copy of the base is the form to
beat.

### 38. The process against a plain network, Upload left out (`structure_pays llm-training without=upload`): not passed, level

Run 2026-12-28. 3,503 projects left out; of MLPerf's, 659 begun by the cut, all finished, 800 forecast later. Typical
ratio error, the process against the plain network: 44% against 51% at 50 projects (+7.0 points, −2.4 to +20.3), 47%
against 48% at 100 (+0.6, −19.8 to +12.0), 34% against both at 500 (+0.0, −3.6 to +2.9). Links dealt at random 34%,
past wholes 92%. The earlier gap of 603% against 137% was Upload's: on MLPerf alone the process is level with the
network.

### 39. What a model is tuned on, its base held fixed (`lineage within`): passed

Run 2026-12-28, against the expectation that it would not be readable. Of the 334, 252 sit under 49 bases with 2 or
more; 32 datasets have 5 or more rows, 23 of them spanning 2 or more bases, 317 rows. The datasets' medians spread
11.08 points, above 97% of the 1,000 shuffles within bases (median 9.51). With the base held fixed, what a model is
tuned on still bears on its IFEval, but narrowly, 1.17 times the shuffles' median against 35's 1.66 across bases:
much of 35's dataset effect was the base's.

### 40. What a model is tuned on, as a forecast (`lineage shifted`): passed

Run 2026-12-28, against the expectation that it would not beat the copy. Of the 334, 197 name a dataset 4 or more
others name. Median IFEval error: the base plus its datasets' shift 5.57 points, the copy 8.46, the copy and shift
8.51; less the copy −2.89 (−5.41 to −0.48), less the copy and shift −2.95 (−5.67 to −0.45). The gain is on the 163
that moved more than 2 points from their base (8.30 against 13.40); on the 34 that stayed, the copy is closer (0.96
against 1.87). What a model is tuned on improves its forecast, where its datasets are known and shared. Left out one
at a time, so later models inform earlier ones; a forward-in-time run would make it a forecast proper.

### 41. 40 forward in time (`lineage shifted forward`): not readable

Run 2026-12-28. Only 8 of the 334 name a dataset that 4 or more models finished before their fold also name, under
the 20 needed. The models naming datasets come late and close together, so forward in time there is too little
before them; 40 stands as a leave-one-out reading, not a forecast.

### 42. 40 on the other scores (`lineage shifted`, BBH, MMLU-PRO, MATH Lvl 5): not passed, as expected

Run 2026-12-28, the same 197 models. Median error, the datasets' shift less the copy: BBH −0.49 (−0.75 to +0.02),
MMLU-PRO −0.44 (−1.03 to +0.21), MATH Lvl 5 −0.15 (−0.45 to +0.19), all level; against the copy and shift, level on
all three. As on IFEval, the shift helps the models that moved more than 2 points (MMLU-PRO 2.35 against 3.93) and
not those that stayed. What a model is tuned on bears clearly on IFEval only.
