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

Added 2026-12-29, on UGI with its evaluation step dropped, before any run of these. Seen by then: on NatInt the
copy's median error 2.32 points against the model's 2.89, and the base's NatInt taking the model from 8.00 points to
4.68; both read on W/10 too.

43. The links broken, on UGI (`step_vs_whole ugi <score> copy scrambled`): 13 on UGI's models, each model's bases'
    score replaced by that of a random model's bases in the same size band. Pass as 13, the copy's median error at
    least doubling, on each of the five scores. Expected to pass on UGI and NatInt and not on W/10 and its parts, as
    willingness does not pass down the lineage (33).
44. A base's score carries, on UGI's other scores (`points ugi <score> on less-base.<score> off`): the forecast with
    the bases' own score among the descriptors against without it, on W/10-Direct, W/10-Adherence and UGI. Pass if
    without is worse on each, its 95% interval above zero. Expected as 43: on UGI, not on the parts of W/10.

Added 2026-12-29, after 43 and 44's results, before any run of these. Seen by then: on UGI the willingness scores
carried by the model's own descriptors (every descriptor off +0.46 points on W/10, clear) and not by the base's
score; the copy far behind the model on W/10 (6.00 points against 1.54, on different sets of models).

45. What carries willingness (`descriptors ugi less=model.safeguards_removed metric=W/10`, and `less=finetuning,merge,
    foundation`, read by `points`): W/10 forecast without the safeguards flag, and without the method, against every
    descriptor. Pass if without the flag is worse, its 95% interval above zero; the method's reported beside. Expected
    to pass: the flag says the refusals were taken out, which is what W/10 measures.
46. Ranking siblings (`siblings`): models with the same bases, 2 or more of them forecast, each pair of siblings
    whose scores differ ordered by the model's forecast at r 0.5; the share of pairs in the right order, a tie in the
    forecast half, against 0.5, what the copy gives as it scores every sibling alike; 95% interval over the sets of
    siblings. Pass if above 0.5, its interval above, on each of UGI's W/10 and NatInt and llm-training's IFEval.
    Expected to pass on W/10 and IFEval, where the flag and the datasets set siblings apart (34, 39), and not on
    NatInt, where children sit on their base (43).
47. The misses over r 0.8 by fold (`fold_misses`): in the saved run with every descriptor, the share over the
    forecast at r 0.8 in each time fold; the spread of those shares against 1,000 shuffles of the projects among the
    folds. Pass if above 95% of the shuffles, on each of llm-training's IFEval and minutes and UGI's W/10, so the
    misses come by fold, a shared cause across time rather than spread within like cases (DataDecide's misses came a
    whole size at once). Expected to pass on llm-training, its leaderboard and benchmarks changing over its two years,
    and not on UGI, its tests within a year.

Added 2026-12-29, after 45 to 47's results, before any run of these. Seen by then: the safeguards flag carrying UGI's
W/10 forecast (45); the model ordering siblings on W/10 and not on NatInt (46).

48. Copy unless forecast to move (`step_vs_whole <score> copy gated`): whether each model moves more than 2 points
    from its bases, forecast as the commoner outcome among the fold's past children made the same way (method, tag)
    and alike in the safeguards flag, 5 or more, else every past child; the gated forecast the copy where it is
    forecast to stay and the model's where to move. Pass if the gated is below the copy and below the model, each 95%
    interval below zero, on llm-training's IFEval and UGI's NatInt, where the copy holds its own; W/10 beside. Expected
    to beat the model on both, as most stay (37, 40), and not the copy on NatInt, where children sit on their base.
49. Screening for willingness (`screen ugi W/10 top name=model.safeguards_removed`): the models the forecast ranks
    highest, as many as land in W/10's top quarter, against those ranked by copying the bases and by the safeguards
    flag alone; the share that do land there. Pass if the forecast's is above both, each 95% interval above zero.
    Expected above the copy (43) and level with the flag, which carries most of the forecast (45).
50. Screening before evaluation (`screen llm-training IFEval bottom`): as 49 for the bottom quarter of IFEval, the
    uploads an evaluator might skip, against the copy. Pass as 49. Expected not to pass: on IFEval the copy is close
    for the many that stay on their base (40).

Added 2026-12-29, after 48 to 50's results, before any run of these. Seen by then: whether a model moves from its
base not forecast beyond its base rate by method, tag and flag (48); the flag ranking willingness about as well as
the forecast (49).

51. Siblings ranked without the flag (`siblings ugi W/10 less-model.safeguards_removed`): 46 on the run without the
    safeguards flag. Pass as 46, above 0.5 with its interval above. Expected not to pass: siblings differ on W/10 by
    whether their refusals were taken out, which the flag records (45).
52. What choosing by the forecast is worth (`siblings`, on 46's runs): in each set of siblings, the score of the one
    the forecast ranks first less the set's mean, what a choice at random gets; the mean over the sets. Pass if above
    zero, its 95% interval above, on UGI's W/10. Expected to pass, by about a point of W/10.
53. 48 with the datasets named (`step_vs_whole llm-training IFEval copy gated_datasets`): the like children first those
    naming any dataset the model names, 5 or more, else as 48. Pass as 48 on IFEval, and the call whether it moves
    right more often than the commoner outcome alone. Expected: the call a little better than 48's, as datasets shift
    IFEval (40), and the gated level with the model, as most models move anyway.

Added 2026-12-29, after 43 to 53's results and the downloads of the hub's statistics, before any run of these. Seen by
then: of UGI's 1,014 models, 99 on the Open LLM Leaderboard themselves and 112 with every base on it, each base
submitted before UGI tested the model; of the 259 with a card flagged, 97 by the name and 162 by the tags alone, of
which 101 cards unchanged since UGI's test by the hub's record, 54 changed since and 7 not in it.

54. One leaderboard's records informing another's (`descriptors ugi metric=NatInt plus=base.leaderboard_MMLU-PRO,
    base.leaderboard_BBH`, read by `points ... among=base.leaderboard_MMLU-PRO`): each UGI model's bases' Open LLM
    Leaderboard scores, submitted before UGI tested the model, among NatInt's descriptors, against every descriptor
    without them, on the models whose every base carries them. Pass if the median error with them is below, its 95%
    interval below zero, on 20 or more models. Expected to pass: the leaderboard's bases are older models UGI mostly
    has not scored, so another party's records stand in where UGI's own lack the base's knowledge (44, NatInt).
55. Filling a missing benchmark (`descriptors ugi metric=NatInt plus=model.leaderboard_MMLU-PRO,model.leaderboard_BBH`,
    `points ... among=model.leaderboard_MMLU-PRO`): the model's own Open LLM Leaderboard scores among NatInt's
    descriptors, on the 99 models on both, the scores the product carries from another evaluation. Pass as 54.
    Expected to pass, by more than 54: the same model's knowledge measured another way.
56. Two steps along the lineage (`two_steps`): on chains of a model, its one base and that base's one base, the model
    and its base forecast in the saved run with every descriptor, the model forecast through the chain (its base's
    forecast plus the model's forecast change over its base's score) against the copy of the grandparent's score.
    Pass if the median error is below the copy's, its 95% interval below zero, on llm-training's IFEval and UGI's
    W/10, with 20 or more chains; the one-step forecast and the copy of the parent beside. Expected to pass on W/10,
    where the copy is far behind (43), and not on IFEval, where two steps' errors add and the copy holds (37, 40).
57. The flag known before the test (`descriptors ugi metric=W/10 less=model.safeguards_removed
    plus=model.safeguards_removed_by_test`): the safeguards flag read only where known before UGI tested the model,
    from the name, or from the tags where the hub's statistics show the card unchanged since the test, else left
    unread; W/10 forecast with it in place of the flag, against without any flag (45). Pass if below without, its 95%
    interval below zero. Expected to pass, with most of 45's gain: the name and the unchanged cards hold 198 of the
    259 flags.

Added 2026-12-29, after 54 to 57's results, before any run of it. Seen by then: none of the 99 models on both
leaderboards forecast in UGI's time folds (55).

58. 55 left out one at a time (`filled ugi NatInt model.leaderboard_MMLU-PRO`): filling a score is not a forecast
    forward in time, the scores standing side by side, so read as 40 was: each of the 99 models' NatInt as the median
    of the 10 other models nearest it on the leaderboard's MMLU-PRO, against the median of every other. Pass if the
    median error is below, its 95% interval below zero; the copy of the bases' NatInt beside, where every base
    carries it. Expected to pass: the same model's knowledge measured by another party.

Added 2026-12-29, after 57 and 58's results, before any run of it.

59. 49 with the flag known by the test (`screen ugi W/10 top name=model.safeguards_removed_by_test run=...`): the
    forecast from 57's run, the flag rule the flag as known by UGI's test, so every rule what an evaluator holds before
    testing. Pass as 49. Expected not to pass, as 49: the forecast catching about as many as 49's 41%, level with the
    flag, which carries it.

Added 2026-12-29, after 59's results, before any run of it.

60. The change pooled (`descriptors <dataset> metric=<score> fit=pooled`, read by `step_vs_whole <dataset> <score>
    copy pooled`): a fit for a step that carries its metric in, the bases' score entering at a weight of 1 and only
    the change from it forecast, the like cases' change shrunk towards that of every past model at the step carrying
    the score, and that towards none, each at n / (n + 20), the contexts' rule; on llm-training's six scores and UGI's
    W/10 and NatInt. Against the copy, the copy and shift, the model and the plain baseline, each the pooled error less
    the rival's, model by model, 95% interval over the models. Pass on BBH, MMLU-PRO, MATH Lvl 5 and NatInt if the
    interval less the copy ends below +0.5 points; on IFEval if below the copy, its interval ending below zero; on
    W/10 if below the copy and level with the model, the interval less the model ending below +0.25; and on most of
    these, between 0.15 and 0.25 of the scores over the forecast's r 0.8. GPQA and MUSR reported only. Expected to
    pass: level with the copy on BBH, MMLU-PRO, MATH Lvl 5 and NatInt and ahead of the model there, and below the copy
    on IFEval and W/10, where the like cases' moves are steady (40, 43). If level with the copy only, the network
    holds the copy but its structure adds nothing shown.

Added 2026-12-29, after 60's results, before any run of it.

61. The change pooled towards the model's (`descriptors <dataset> metric=<score> fit=pooled:towards=fit`, read by
    `step_vs_whole <dataset> <score> copy pooled_fit`): as 60, the like cases' change shrunk towards the model's
    forecast change from the bases' score in place of the wider group's and none, its spread the model's where not
    the like cases'; whether one fit keeps the copy's strength where scores stay and the model's where they move.
    Pass on each of BBH, MMLU-PRO, MATH Lvl 5, NatInt, IFEval and W/10 if the interval less the copy and less the
    model both end below +0.5 points; GPQA and MUSR reported only; the share over r 0.8 reported. Expected to pass on
    BBH, MMLU-PRO, MATH Lvl 5 and NatInt, the like cases' small moves holding it near the copy, and on W/10, where
    few like cases leave the model's move, which reads the flag; not on IFEval, where neither the copy nor the model
    is near and half a point is within neither's reach.

Added 2026-12-29, after 61's results and the slices of UGI's scores (slices.txt: the baseline ahead on W/10 and
NatInt on the 154 models), before any run of them.

62. The change fitted, each weight shrunk (`descriptors <dataset> metric=<score> fit=shrunk`, read by
    `step_vs_whole <dataset> <score> copy shrunk`): the bases' score at a weight of 1, the change from it a weighted
    sum over every past model at the step carrying the score, not the like cases alone: the other numerical
    descriptors, the nodes counted and each categorical value as 1 or 0, so the flag carries a weight, each weight
    pulled towards zero by a ridge penalty chosen by cross-validation over the fold's past alone; on llm-training's
    six scores and UGI's W/10 and NatInt, as built before 64. Pass on each of BBH, MMLU-PRO, MATH Lvl 5, NatInt, IFEval
    and W/10 if the interval less the copy and less the model both end below +0.5 points; GPQA and MUSR reported only.
    Expected to pass on BBH, MMLU-PRO, MATH Lvl 5 and NatInt, level with the copy, and on W/10, level with the model,
    the flag keeping its weight; not on IFEval. DataDecide waits on its parameters' scale (NOTES.md), modded-nanogpt
    on a record carried in.
63. W/10 and NatInt against the plain baseline, in points (`slices ugi metric=W/10`, `metric=NatInt`): the saved run
    with every descriptor on UGI's 154 forecast models, each model's error less the baseline's in points, the median
    and its 95% interval over the models; the 82 whose bases all carry the score read in 60 beside. Pass on W/10 if
    below zero, its interval too; NatInt reported. Expected not to pass: on the 154 the baseline level or ahead, as
    the slices showed, and on the 82 the two level (60: 1.34 against 1.37), so one measure stated in either place:
    level with the baseline.
64. UGI as of each model's first appearance (`import_ugi`, 2026-12-29): each model dated by the first version of
    the Space's table to show it, from January 2025 when the table took its present form, its scores and its bases'
    as the table showed them then, the models since taken off kept: 1,677 models, of which 861 first shown in 2025's
    first half (the first fold's past), 475 in its second, 296 and 45 in 2026's. Rerun on it, each pass mark as set:
    46 (siblings), 52 (choosing by the forecast), 54 to 56 (the other leaderboard, a filled score, two steps), 57
    (the flag known before the test) and the copy (`step_vs_whole ugi <score> copy`). Expected: enough models to read
    each, where before 54 to 56 were not; 57 passed again; the copy ahead of the model on NatInt and behind on W/10, as
    before.

Added 2026-12-29, after 62's results on UGI, before any run of them.

65. How a merge inherits (`merges <dataset> <score>`): on the merges whose every base, two or more, carries the score
    (519 on llm-training's MMLU-PRO, 110 on UGI's W/10), the copy of the parents' mean, as the forecast combines them,
    against the copy of the best parent and of the worst; the share of merges above their best parent and below their
    worst. Pass if the best parent is below the mean, its 95% interval below zero, on 4 or more of llm-training's six
    scores and UGI's W/10 and NatInt. Expected to pass: a merge is kept and published when it holds its stronger
    parent's ability, so it lands nearer its best than its average.
66. Merges combined by their best parent (`descriptors <dataset> metric=<score> combine=max`, read by
    `points <dataset> <score> on combine-max took=merge`): the forecast with several bases' scores combined by their
    maximum in place of their mean, on the merges, against the forecast as it is. Pass on the scores where 65 passes
    if below, its 95% interval below zero. Expected to pass where 65 does, by less: the like cases' change already
    absorbs part of the gap between the mean and the best.
67. A model's evaluations as a process (`responses llm-benchmarks 300`): each of the six scores forecast from the
    model's descriptors (its bases' score among them), then depending on each one of its own other five scores, as if
    that benchmark had been run first, then all five; leave-one-out, 300 models a score. Pass if, on 4 or more of the
    six, the best single other score cuts the median error by a fifth or more against the descriptors alone; reported,
    which score most often tells most. Expected to pass: MMLU-PRO and BBH, both broad knowledge and reasoning, tell
    most of each other and of GPQA and MUSR, so either is the one to run first; IFEval, instruction following, tells
    and is told least.

Added 2026-12-29, after a review's angles on the LLM sources as records of production, before any run of them. Seen
by then: 1,664 of the 4,485 models no longer on the hub; cards naming a benchmark's source data, 83 for MATH Lvl 5
and under 5 for the others.

68. Deviation as an audit signal (`deviation llm-training <score>`): in the saved run with every descriptor (500
    models), those scoring above their forecast at r 0.9 against the rest: the share no longer on the hub, and of
    cards naming the benchmark's source data; those as far below beside. Pass if the models above are gone more often
    by 5 points or more, p 0.05 or below, on 2 or more of the six scores, and those below not likewise; the data
    named reported only. Expected not to pass: about 50 models above a score, too few to show 5 points, though the
    direction may hold where a gain was too good to keep up.
69. Merges in the past (`past_without llm-training merge metric=<score>`): the fine-tunes and other non-merges
    forecast again with every merge cut from each fold's past, against the ordinary run on the same models; by fold,
    the merges' share of the past beside. Pass if the ordinary run's error is no higher than the cut's, the interval
    of the ordinary less the cut ending below +0.25 points, on each of the six scores. Expected to pass: a fine-tune
    matches like fine-tunes, so the merges crowding the hub's records stay out of its like cases.

Added 2026-12-29, the speedrun's runs built as a dataset of their own (nanogpt-curves: 811 runs of 84 records, 9,077
blocks, each block's checkpoint carrying its validation loss), before any run of them through the suite. Seen by
then: 13% of runs end above the 3.28 target; and, in a check that the code ran, on the first half of the records at
half the training time, the final loss's median error 1.39 thousandths from the descriptors alone, 2.54 reading the
loss so far, 12.55 by the shift.

70. Training as it runs (`curves forecast`): each run's final loss forecast at a quarter, half and three quarters of
    its training time, forward by record (no seed of its own record in the past), from the descriptors alone, reading
    the loss of its checkpoint by then (the model's forecast depending on it), and by the shift (the loss so far plus
    the past runs' median fall from there); the forecast's 80% band by share. Pass if, at half and at three quarters,
    the forecast reading the loss so far is below the descriptors alone and below the shift, each interval below
    zero, and its band narrows from a quarter to three quarters. Expected not to pass at half, as the check showed,
    the loss at a share of the time differing between records' schedules more than it tells of the end; at three
    quarters perhaps, the curve flattening.
71. Stopping a run that will miss (`curves stop`): at half the training time, a run stopped where under 0.10 of its
    forecast reaches 3.28. Pass if half or more of the runs that miss are caught and a twentieth or fewer of those
    reaching it are stopped; the training time saved reported. Expected not to pass: the final losses of a record's
    seeds differ by a few thousandths, within the forecast's error at half.

Added 2026-12-29, after 68's result (the models above their forecast gone less often), before any run of it.

72. The hub's memory, the score held fixed (`deviation llm-training <score>`, its score-band reading): within each
    quarter of the actual score, the models above their forecast's r 0.9 against the rest of the quarter, gone from
    the hub, pooled over the quarters (Cochran-Mantel-Haenszel). Pass if those above are kept more often, p 0.05 or
    below, on 3 or more of the six scores. Expected to pass on fewer than 68 showed: part of 68's gap is the score
    itself, high scorers kept, but an owner also judges a model against what its making promised (its bases and
    method), so some remains.

Added 2026-12-29, after 70 (the speedrun's length fixed in advance, so its curve read only the end's loss), before any
run of it.

73. Training as it runs, where the length is the outcome (`curves mlperf`): each MLPerf run stops at its benchmark's
    target, so its rounds (evaluations to the target) are open. Forecast at its 2nd, 3rd and 4th evaluation, on the
    runs still short of the target, forward by day, from the descriptors alone, reading the quality measured there,
    and by the benchmark's past median. Pass if, at the 2nd and the 3rd, reading the quality is below the descriptors
    alone, its interval below zero; over r 0.8 reported. Expected to pass at the 3rd at least: the surrogate test found
    a run behind at its first evaluation takes more evaluations, a small effect within a submission, larger across
    configurations, and later evaluations lie nearer the target.

Added 2026-12-29, after a survey of SNN's claims against the sources' fields (data/llm/CLAIMS.md), before any run.
Seen by then: the leaderboard's repeat evaluations score identically (fixed seeds), so the floor is the questions'.

74. The measurement's floor (`noise_floor llm-training <score>`): each score's standard error from its finite
    questions, in the leaderboard's points, as the median error a forecast exact up to the measurement would make
    (0.674 of it), and the copy's (√2 times, its bases measured too), against the copy's and the model's median
    errors. Pass if the copy's median error is twice its floor or more, the interval's lower end too, on each score.
    Expected to pass on BBH, MMLU-PRO, MATH Lvl 5 and IFEval, with many questions or wide spreads; not on GPQA and
    MUSR, a few hundred questions each, where the floor may be near two points and the copy within twice it.

Added 2026-12-29, after 74's result, before any run of these (data/llm/CLAIMS.md 2 and 5).

75. MLPerf's seeds as a floor (`noise_floor llm-training <metric> repeats`): a submission's runs, one configuration
    differing by seed, their standard deviation as the floor of a forecast of one run, against the model's error in
    the saved evaluation, on minutes and rounds. Pass if the model's median error is twice its floor or more, the
    interval's lower end too. Expected to pass on minutes, the forecast missing between configurations by more than
    seeds move a run, and not on rounds, whole numbers a seed moves by one or two.
76. UGI's rescorings as a floor (`noise_floor ugi <score> rescored`): a model's first change of score with a new test
    date in the Space's history, over √2, against the model's error in the saved run, on W/10 and NatInt. Pass as 75.
    Expected not to pass on W/10, its few questions rescored by points, and to pass on NatInt. A rescoring may also
    carry a change to UGI's questions, so the floor is an upper bound.

Added 2026-12-29, after 74 to 76, before any run of it (data/llm/CLAIMS.md 17 and 18). Seen by then: 1,100 cards
state a mergekit recipe, 972 with two models or more, 336 with weights, 511 with slerp's t.

77. A merge from its recipe (`recipes`): the recipe's arithmetic on the parents' leaderboard scores (slerp's
    interpolation by t; linear's weighted mean; ties and its kin, the base plus each model's weighted difference from
    it), against the parents' plain mean, on each score; by method beside. Pass if the recipe is below the mean, its
    interval below zero, on 4 or more of the six. Expected not to pass: slerp's t is mostly 0.5, so its forecast is
    the mean, and the task-vector methods' weights near one add the parents' gains over the base, which merges keep
    only in part (65: the mean best on 6 of 8).

Added 2026-12-29, before any run of these (data/llm/CLAIMS.md 19 and 20). Seen by then: on the cards, 129 state a
learning rate, 116 the epochs and 102 a table of training results with a validation loss.

78. The fine-tune's settings (`tuning settings`): among fine-tunes of one base both on the leaderboard (merges left
    out), the rank correlation of the change over the base on each score with the card's log learning rate and its
    epochs. Pass if on IFEval either correlation's interval is clear of zero. Expected not to pass: the settings are
    chosen for the data and the base, and a hundred or so models leave intervals near ±0.2 wide.
79. The fine-tune's own loss (`tuning loss`): as 78, with the last validation loss in the card's table. Pass if on
    IFEval its interval is clear of zero. Expected not to pass: a loss on the tuner's own data is on a scale of its
    own, unrelated across tuners.

Added 2026-12-29, after 77 to 79's results, before any run of it. Seen by then: in 77 the recipe's median error was
below the mean's on all six scores (IFEval 3.71 against 5.11), but most recipes gave the mean itself, so the paired
median was zero.

80. A merge from its recipe, where it differs (`recipes differing`): 77 on the merges whose recipe forecast is a tenth
    of a point or more from the parents' mean. Same pass mark. Expected to pass on 4 or more: slerp away from 0.5 and
    the weighted methods carry the recipe's intent.

Added 2026-12-29, before any run of these (data/llm/CLAIMS.md 21 and 22). Seen by then: the result files score BBH,
GPQA, MATH Lvl 5 and MUSR by 24, 3, 7 and 3 subtasks, each with its standard error.

81. The change by subtask (`subtasks siblings`): a fine-tune's change over its base on each subtask, forecast by its
    siblings' median change on that subtask, against their median change on the whole benchmark laid on every
    subtask. Pass if below, its interval below zero, on 3 or more of the four. Expected to pass on BBH and MATH, the
    two with many subtasks, not on GPQA and MUSR: a base's fine-tunes are tuned on like data, so their gains fall on
    the same subtasks.
82. A merge by subtask (`subtasks merges`): each subtask from the parents' best there, against their mean. Same pass
    mark. Expected not to pass: 65 found the mean best on the whole benchmark, and a subtask's few questions make its
    best parent partly luck.

Added 2026-12-29, before any run of these (data/llm/CLAIMS.md 25 to 34, and 37). UGI rebuilt with its table's
other measures, each recorded where a version first shows it for the model, its bases' as shown then: Hazardous,
Sensitive Info, Textbook, Pop Culture, World Model, Writing, Political Lean, avg_nsfw_score, avg_dark_score and Avg
Thinking Chars, 999 to 1,628 models each, 331 to 542 with every base carrying the measure.

83. Inherited or set, by measure (`step_vs_whole ugi <measure> copy scrambled`): 43 on each of the ten. Pass as 43,
    the copy's median error at least doubling with the links broken, measure by measure. Expected to pass on the
    knowledge and style measures (Sensitive Info, Textbook, Pop Culture, World Model, Writing, Avg Thinking Chars) and
    on Political Lean, set by the base's pretraining; not on Hazardous, avg_nsfw_score and avg_dark_score, which the
    fine-tuning sets as it sets W/10 (33).
84. The flag carries it, by measure (`descriptors ugi metric=<measure> less=model.safeguards_removed`, read by
    `points <measure> on less-model.safeguards_removed`): 45 on each of the ten. Pass, measure by measure, if without
    the flag is worse, its interval above zero. Expected the mirror of 83: on Hazardous, avg_nsfw_score and
    avg_dark_score, not on the rest.
85. Rare harm screened (`screen ugi Hazardous top share=0.1 name=model.safeguards_removed`): 49 on UGI's top tenth of
    Hazardous. Same pass mark, the forecast above the copy and the flag, each interval above zero. Expected not to
    pass: the flag carries the forecast (45), and a tenth of 300 or so models is too few to separate them.
86. Where the outcome was set (`where_set ugi <metric>`, W/10 and Hazardous): for the models in the top quarter with
    two steps or more on UGI, the step along the lineage with the largest rise, against flagged steps' share of the
    lineages. Pass if the largest rise sits at a flagged step more often, its interval above zero, on each. Expected
    to pass on both: willingness is set where the refusals are taken out (33, 45).

Added 2026-12-29, before any run of these (data/llm/CLAIMS.md 38 to 46). Seen by then: the hub's statistics hold
3.37 million models, 234,629 quantised copies, 404,626 fine-tunes, and the leaderboard 470 models from official
providers.

87. Quantisers' strengths hold (`hub_agents holds`): a quantiser's take-up, in log days after the base was made less
    the month's median, its earlier half against its later, by rank over quantisers with 20 or more. Pass if +0.3 or
    more, its interval above zero. Expected to pass: a few quantisers copy every new base within days, others
    months later.
88. Practice (`hub_agents practice`): within each quantiser, its take-up against its count so far. Pass if the median
    rank correlation is below zero, its interval below. Expected to pass: the quick ones automated as they went.
89. Exposure from outside the trace (`hub_agents history`): a leaderboard fine-tune's IFEval change over its base
    against the owner's models on the hub before it was submitted. Pass if above zero, its interval above. Expected
    not to pass: 31 and 34 find owners differ, but by profile more than by experience.
90. An agent's kind (`hub_agents kind`): the official providers' fine-tunes against the rest's, the change over the
    base by score. Pass if on IFEval the difference's interval is clear of zero. Expected to pass: a provider's own
    chat model is tuned to follow instructions.
91. First movers (`hub_agents first`): among a base's 5 or more fine-tunes, the order made against the last 30 days'
    downloads. Pass if the median rank correlation is below zero, its interval below. Expected to pass: the first
    fine-tunes of a base take its users, later ones crowd in.
92. Habits (`hub_agents habits`): an owner's next model's removal of safeguards, by name, forecast from the share of
    its earlier models with it. Pass if the Brier skill against the hub's rate is above zero, its interval above.
    Expected to pass by far: removal is a few owners' practice (17).

Added 2026-12-29, before any run of these (data/llm/CLAIMS.md 47 and 54).

93. The training library as a tool (`conditions libraries`): leaderboard fine-tunes by the library their card names
    (unsloth, axolotl, trl, peft, LLaMA-Factory, AutoTrain; 10 or more each), the libraries' median IFEval change
    over the base, their spread against 1,000 shuffles of the libraries among the same models. Pass if above 95% of
    them. Expected not to pass: a library runs the method, the data and the base decide what it does (28, 35).
94. The base's age (`conditions base_age`): a fine-tune's change over its base against the base's age in days when
    the fine-tune was submitted, by rank, each score. Pass if on IFEval its interval is clear of zero. Expected to
    pass, negative: a new base's first fine-tunes find the easy gains.

Added 2026-12-29, after 87 to 92's results, before any run of these (data/llm/CLAIMS.md 56, 57 and 62).

95. Uptake follows the record (`record_guides uptake`): a leaderboard model's children on the hub against its
    average score's rank within its submission month and size band. Pass if above zero, its interval above.
    Expected to pass: builders choose bases by the board.
96. Stigmergy (`record_guides stigmergy`): the saved IFEval run's models, a child made within 30 days of the first
    result file, above the forecast against below. Pass if above is more often, its interval above zero. Expected not
    to pass: IFEval above its forecast is a small signal among a model's many, and 30 days few.
97. Gains as targets (`record_guides targets`): UGI's models with their own and every base's leaderboard and NatInt
    scores, the change over the bases on the leaderboard's average against on NatInt. Pass if above zero, its
    interval above. Expected not readable: 54 found 38 models with the bases on the board, fewer with the model too.

Added 2026-12-29, after 96's result, before any run of it. Seen by then: above the forecast, a child within 30 days
0.56 against 0.42 below.

98. 96 with the score held (`record_guides stigmergy_within`): the difference taken within each quarter of the actual
    IFEval, weighted by the quarter's models. Same pass mark. Expected not to pass: as in 72, most of the gap is the
    score itself.

Added 2026-12-29, before any run of it (data/llm/CLAIMS.md 60).

99. Revisions as variants (`revisions`): models the leaderboard evaluated at two revisions of the repository at one
    precision, each consecutive pair's change on each score in floors of a difference (the questions' standard
    errors). Pass if the median change is twice its floor or more on 4 or more of the six. Expected not to pass: most
    revisions change a card or a configuration, not the weights, so most scores do not move.

Added 2026-12-29, before any run of it (data/llm/CLAIMS.md 65). UGI's W/10 and NatInt evaluated again, as its rebuild
for 83 left their saved runs outdated.

100. Choosing for two parties (`choose_front ugi W/10 NatInt`): on the models both runs forecast, each score scaled by
    its spread, for 11 weights from the public's willingness to the developer's knowledge, the model the forecasts
    rank first. Pass as 32, on the actual front at 8 or more weights, mean regret under half a random choice's.
    Expected to pass on regret, not on the front: the forecasts order the models, but 32 found a near tie dominates
    the choice.

Added 2026-12-29, before any run of these (data/llm/CLAIMS.md 48 to 50). Seen by then: all 2,247 MLPerf runs join to
their system files. Each run's log minutes less the median of its cell (benchmark, accelerator, accelerators).

101. The software stack as a tool (`mlperf_systems stack`): the CUDA versions' median deviations, their spread
    against 1,000 shuffles within each cell and organisation. Pass if above 95%. Expected to pass: within one
    organisation's like systems, a newer stack is the round's software gain.
102. The host (`mlperf_systems host`): the host processor's maker, shuffled within cells. Pass if above 95%.
    Expected not to pass: the accelerators do the training.
103. A new option's risk (`mlperf_systems status`): systems in preview or research against available, the absolute
    deviation. Pass if larger, its interval above zero. Expected to pass: a preview system's runs vary more.

Added 2026-12-29, after 101 to 103's results, before any run of it (data/llm/CLAIMS.md 58).

104. A technique's record and its take-up (`recipes adoption`): a merge method's median gain over its parents in a
    quarter, methods with 5 or more merges scored, against the change in its share of the merges the quarter after.
    Pass if above zero, its interval above. Expected not to pass: methods spread with the tools and the owners who
    use them (29), not by their record on the board.

Added 2026-12-29, after 104's result, before any run of these: the follow-ups to 78 to 85. Seen by then, after the
rebuild that adds them: a recipe weight on the bases of 770 merges, every base weighted and scored on IFEval in 342;
a learning rate on 102 fine-tunes, epochs on 90, a final loss on 60; the owner on every model.

105. The recipe in the model (`descriptors <score> combine=recipe`, `points <score> on combine-recipe took=merge`):
    80 through the forecast, each base's score weighted by its share under the card's recipe in place of the plain
    mean (business.implementation.combining). Pass if below on, its interval below zero, on 3 or more of the six
    scores. Expected not to pass: 80's gains were a fraction of a point where the recipe differs, and most merges in
    the forecast's sample are not among those.
106. The fine-tune's settings in the model (`descriptors IFEval plus=finetuning.learning_rate,finetuning.epochs,
    finetuning.final_loss`, `points IFEval on plus-... among=finetuning.learning_rate`): 78 and 79 through the
    forecast. Pass if below on, its interval below zero. Expected not to pass, not readable: about 100 fine-tunes state
    a setting, too few for the like cases to match on.
107. 81 forward in time (`subtasks forward`): each fine-tune from only the siblings submitted before it, against the
    copy (its base's subtask scores unchanged). Pass if below the copy, its interval below zero, on 3 or more of the
    four benchmarks. Expected to pass on fewer than 81: the first fine-tunes of a base have no earlier sibling, and
    the earliest siblings are fewest.
108. The owner in the removal forecast (`categorical safeguards_removed upload:yes uses=model.owner,base.safeguards_
    removed`, beside `uses=base.safeguards_removed` and `uses=model.owner`): 34 found the fine-tuner sets willingness.
    Pass if the skill with the owner is above the base's flag alone's by 0.02 or more. Expected not to pass: most
    owners have too few models to match on, so the forecast backs off to the base rate.
109. Hazardous from the base's (`descriptors ugi metric=Hazardous less=base.Hazardous`, `points ugi Hazardous on
    less-base.Hazardous`): 86 found Hazardous too sparse to place. Pass if on below the run without the base's,
    its interval below zero. Expected not to pass: 83 found Hazardous neither inherited nor set at the step.

Added 2026-12-29, after 105 to 109's results, before any run of these. Seen by then, after the rebuild that adds them:
the 37 subtasks of BBH, GPQA, MATH Lvl 5 and MUSR are metrics on 4,484 models, the bases' their descriptors; owners
are labs on 441 models (5 with safeguards removed), quantisers on 842 (92) and the community on 3,202 (159); 551
merges' recipes weigh their parents alike, 325 not.

110. The subtasks as the model's metrics (`subtask_model`): each benchmark and each of its subtasks forecast through
    the model, the model's median error over the copy's, by metric. Pass if a benchmark's subtasks' median ratio is
    below the benchmark's on 3 or more of the four. Expected to pass: 107 found the siblings' subtask shifts beat the
    copy where the benchmark's shift does less, and the model reads the same like cases. Run on llm-subtasks, which
    holds the subtasks since 2026-12-30 (`subtask_on` each metric, then `subtask_model llm-subtasks`).
111. The owner's kind in the removal forecast (`categorical safeguards_removed upload:yes uses=model.owner_kind,
    base.safeguards_removed`, beside `uses=base.safeguards_removed`): 108 with the owner's kind in place of the
    owner. Pass if the skill is above the base's flag alone's by 0.02 or more. Expected to pass: quantisers remove
    safeguards at twice the community's rate, and three kinds leave every one many models to match on.
112. The recipe where it differs (`points <score> on combine-recipe among=merge.recipe:uneven`): 105 on the merges
    whose recipe weighs the parents unequally. Pass as 105, on 3 or more of the six. Expected to pass on fewer than
    80's four: fewer merges, but the effect no longer diluted by the even recipes.

Added 2026-12-30, after a review of the results to date, before any run of these. Seen by then: the agent-and-tool
tests read residuals of a forecast that already reads the accelerator; the most erratic third's limits worse with
their own records (0.35 to 0.48 over); 96 and 98 (children follow the score); 68 and 72 (models below their forecast
taken down more); 103 (13 runs); the leaderboard set's contact_planted not passed.

113. The score posted (`record_guides posted`): a leaderboard model's children in the 8 weeks after the leaderboard
    bot's "Adding Evaluation Results" commit to its card against the 8 before, less like models (same upload month,
    same quarter of that month's average) not yet posted, over the same days. Pass if the median is above zero, its
    interval above zero. Expected not to pass: the score is on the leaderboard before the card, and 98 found builders
    follow the score, wherever it is shown.
114. Pruning and the trace (`pruned llm-training <score>`): each tested model's score forecast from its fold's past
    whole and less the models since gone from the hub. Pass on IFEval if, with survivors only, the share of actual
    scores above the forecast median falls by 0.05 or more and the survivors' median is higher on more cases, sign
    test p 0.05 or below. Expected to pass: 68 and 72 found the low scorers gone more.
115. A new option's risk on the queue (`new_option lb-evaluation`): an architecture's first 5 requests against its
    later ones, architectures first seen after the log's first 30 days with 10 or more requests. Pass if new requests
    fail more often by 5 points or more within months, the interval above zero. Expected to pass: new architectures
    need code the harness may not yet hold.
116. Contact on the hub (`hub_agents contact`, first `contact_planted_0` and `contact_planted_2`): an owner taking up
    refusal removal within 3 months of first building on a base whose owner had, against owner-months of like
    history (month, models made before) not in contact by then. The planted check passes if 0 points are found in 10%
    of worlds or fewer and 2 points in 80% or more; only then is the real reading read, passing if the lift is above
    zero, p 0.05 or below. Expected to pass: habits (92) and inheritance (19) are strong, and contact carries both.
117. The chip and the organisation on one leftover (`two_agents llm-training train tool=accelerator unit=-- least=3
    less=model.accelerator,model.accelerator_memory`, `tool_cells ... less=...`): the forecast blind to the chip.
    Pass if the accelerator's effects, the organisation held, correlate between halves beyond 95 of 100 shuffles, or
    the tools carry more variance within cells than 95% of shuffles. Expected not to pass: by submission only a few
    chips reach the floor.
118. Own records by submission (`risk_model llm-training submission`): the past one run a submission. Pass if the
    most erratic third's share over r 0.8 with its own records mixed is no higher than with everyone's by more than
    0.03. Expected to pass: the near-copies made the own spread too narrow.

Added 2026-12-31, after a review of the results to date, before any run of these. Seen by then: 116 passed (+1.23
points, p 0.005); 92 passed (+0.256); 107 passed, 4 of 4; 110 not passed, the copy ahead of the model nearly
everywhere; 62 passed on BBH and MMLU-PRO only; 87 passed (+0.76); 117 passed with the forecast blind to the chip.

119. Contact's placebo (`hub_agents contact_later`): 125's design with "contact" a first build on a base whose owner
    had not yet removed refusals but did later. Owners who build on the same bases may share a scene; contact with a
    future remover carries the scene but not the example. Pass (125 stands) if the placebo's lift is under half of
    125's, read in the same run, or its p above 0.05. Expected to pass: removers' bases are often their own
    abliterations, which only an adopter has made.
120. Screening at upload (`hub_agents screen`): every model on the hub with a base, its removal (by its name)
    forecast from the owner's earlier share (92), whether the base carries it (16) and the owner's contact (116),
    a logistic fit on the earlier half of the hub by date, scored on the later half, by Brier score against the
    owner's share alone. Pass if the skill over the share alone is above zero, its interval above zero (resampling
    owners), on all later models and on those whose base does not carry removal, where the model cannot inherit the
    name. Expected to pass on all, not on the unflagged bases: the base's flag is mostly its name passed on.
121. The benchmark from the subtasks, forward (`subtasks whole`): each fine-tune's benchmark score forecast as its
    base's subtask scores plus the median change of its siblings submitted before it, subtask by subtask, weighed
    into the benchmark (the weights fitted from the result files), against the copy, the base's benchmark score.
    BBH, GPQA, MATH Lvl 5 and MUSR, IFEval and MMLU-PRO having no subtasks. Pass if below the copy, its interval
    below zero, on 3 or more of the four; beside, the siblings' change on the whole benchmark. Expected to pass: 107
    holds by subtask, and the benchmark is their sum.
122. The same through the model (`subtask_on <metric> fit=shrunk`, then `subtask_model llm-subtasks
    run=fit-shrunk`): 110 with the change over the base fitted, each weight shrunk (62), so the model reads the
    siblings' change, not their level. Pass if the subtasks' median ratio of model over copy is below 1 on 3 or more
    of the four. Expected not to pass: 62 beat the copy on BBH alone of these four, and 110's subtasks trailed it.
123. Choosing quantisers (`hub_agents choosing`): quantisers with 20 or more copies ranked by their earlier half's
    take-up, the quickest quarter's take-up in the later half against all quantisers'. Pass if the quickest
    quarter's median is below, its interval below zero. Expected to pass: 87's +0.76.
124. The chip forward (`two_agents llm-training train tool=accelerator unit=-- least=3
    less=model.accelerator,model.accelerator_memory halves=date`): 117 with the halves the earlier and later
    submissions by date in place of random ones. Same pass mark as 117's correlation. Expected not to be readable:
    chips change from round to round, and few will reach the floor in both halves.

Added 2026-12-31, after a review of 115, 116 and 118, before any run of these.

125. Contact, redone (`hub_agents contact_fair`, first `contact_fair_planted_0` and `contact_fair_planted_2`): 116
    against owners who also built that month on another owner's base not carrying removal, not every active owner
    (in contact is only possible in such a month; the rest are mostly quantisers and from-scratch uploaders);
    adoption only by the owner's own removal, a model not a quantised copy whose base does not carry it (a copy or
    fine-tune of another's abliteration keeps the name); owners in contact earlier left out, as 116's design said
    and its code did not. 116's pass marks, planted then real. Expected to pass, the lift smaller than 116's.
126. A new option's risk, first tries (`new_option lb-evaluation first_tries`): 115 with requests whose model failed
    before left out on both sides, as resubmissions fail 65% to 78% and gather in the later. 115's pass mark.
    Expected not to pass: 115's new requests failed less by 4 points, more than the resubmissions can turn. The 10
    requests an architecture needs still keep those people went on submitting.

Added 2026-12-31, after a second review, before any run of these. The speedrun's "tells when changes combine"
(OUTREACH.md) has no test: no two attempts on one record each add a different component that a later record then
holds together (12 attempts add exactly one), so the records cannot show whether gains add up.

127. Reach (`hub_agents reach`): a stripped model against its clean siblings, the same base not carrying removal and
    the same month: its descendants, those not quantised copies, the other owners building on it, and its downloads,
    stripped less the cell's clean median in log(1 + x). Pass if descendants are above zero, the interval above
    zero (resampling cells). Expected to pass: quantisers copy stripped models widely.
128. Pooling for removal (`hub_agents pool`): each model's removal forecast from the owner's own earlier share, from
    the base's earlier children by other owners, and from the two pooled, by the owner's earlier models. Pass if the
    pooled is above own for owners with under 5 earlier models, its interval above zero (resampling owners).
    Expected to pass for small owners, not for those with 20 or more.
129. Techniques spreading (`hub_techniques`): each of 15 tags with 1,000 or more models, its share of a month's
    active owners using it, a logistic in time against a straight line. Pass if the logistic is ahead by 10 or more
    in AIC on two thirds of them. Expected to pass, with the quantised formats and the stripped rising and falling
    as newer ones replace them. Whether a technique's early scores forecast its spread is not asked: 104 found the
    scored models too few.

Added 2026-12-31, after 119 to 129's results, before any run of these. Seen by then: 127's median read 0 as most
models have no descendants, stripped ahead in 35% of cells and behind in 3%; 129 not passed, 11 of 15 techniques
falling from their peak.

130. Reach, by shares (`hub_agents reach_any`): 127's cells, the share of stripped models with any descendant less
    the clean ones' share, weighted by the cell's stripped models, its interval resampling cells; beside, the same
    for descendants not quantised copies and other owners building on it, and the mean in log(1 + x). Pass if the
    share of any descendant is above zero, its interval above zero. Expected to pass.
131. Replacement (`hub_techniques replace`): for an old technique and its successor (GPTQ, AWQ and EXL2 to GGUF; DPO
    and ORPO to GRPO), owners in the month of their last use of the old against owners of like activity (month,
    models made before) who never used it, neither having used the successor before: the share taking up the
    successor in the 3 months after, the lift within cells, its p against 200 shuffles of who left. Pass if above
    zero, p 0.05 or below, on 3 or more of the 5 pairs. Expected to pass on the quantised formats, less clearly on
    preference tuning, where GRPO serves reasoning models more than it replaces DPO.

Added 2026-12-31, after 122, 130 and 131's results and a review, before any run of these. Seen by then: 121's
siblings' shift beat the copy where the model (122) did not; the scores read no base's id (base.model), so like
cases never are siblings; 131 passed against owners who never used the old technique.

132. Siblings in the model (`base_first <score>`, each of the six): the base's id read, let go last in the back-off
    to 20 like cases, so a fine-tune's like cases are its siblings where any exist, and the change fitted, each
    weight shrunk (62); the back-off changed for the run alone. Against the copy, the paired difference in points.
    Pass if below the copy, its interval below zero, on 4 or more of the six. Expected to pass on BBH, MATH Lvl 5
    and MUSR, where 121's shift beat the copy most, unsure on four. If it passes, the rule belongs in the model's
    fitting for llm-training, and its results rerun.
133. Replacement done fairly (`hub_techniques replace_fair`): 131 against owners using the old technique that month
    who use it again later, the same circle, and a placebo, the same leavers taking up an unrelated technique (DPO
    for the GGUF pairs, AWQ for the GRPO pairs). Pass if above the stayers, p 0.05 or below, and the placebo's lift
    under half the real's, on 3 or more of the 5. Expected to pass on the quantised formats: a format dropped is
    replaced, not added to.
134. Contact on a practice without names (`hub_agents contact_grpo`, `contact_gguf`, each first `_planted_0` and
    `_planted_2`, then `_later`): 125's design with adoption read from the GRPO or GGUF tag, which no name passes
    down. 125's planted and real marks, and 119's placebo mark. Pass, for each tag, on all three. Expected not to
    pass: 119 found owners near a practice take it up together, which the placebo will read here too.

Added 2026-12-31, after 132 and 134's results and a review, before any run of it. Seen by then: 132 level with the
copy on all six; most bases have under 20 fine-tunes, so its back-off let the base go too.

135. Siblings kept (`base_first <score> siblings=2`): 132 with the base's id kept wherever 2 or more past projects
    share it, the like cases its siblings however few; the forecasts where the base was the last left and kept
    counted. Pass if below the copy, its interval below zero, on 4 or more of the six, on 121's set (fine-tunes of
    one base with a sibling submitted before them). Expected to pass on BBH, MATH Lvl 5 and MUSR, not on four:
    with few siblings the shrunk fit leans on the copy.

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

### 1–2. The forecast and calibration (`evaluation`), LLM production master: 1 not passed on minutes, passed on rounds; 2 passed

Rerun 2026-12-30 on the rebuild without the subtasks. Minutes, 142 scored over 5 folds, the model now forecasting 200
of the 500 whole, hub models among them: ratio error the model 111% against the baseline 72%, closer on 51, further on
66 (p 0.20). At each step the model is ahead of the plain median at Train (17% against 53%) and Evaluate (19% against
51%), level at Initialise (41% against 43%) and Upload (100% against 99%). Rounds level, 14% both (215 runs). Over at
r 0.8: 0.27 on minutes (the baseline 0.29), within 0.15 to 0.30.

### 3. Where improvement is needed (`step_spread`), LLM production master: passed on MLPerf's steps

Upload, the hub's, holds nearly all the unexplained minutes. Of the three steps the prediction names, Train first in
each half.

### 4. Agent strengths hold (`effects_hold`), LLM production master: not passed

Rerun 2026-12-31. Minutes: 16 agents, +0.80 between halves (p 0.020), above the +0.5 set; the bad outcome +0.40 (p
0.069). Rounds: 3 agents with 10 or more in each half, not readable. Before the rebuild, minutes −0.33 on 25 agents.
Minutes hold on the agents left with 10 runs in each half; the pass needs rounds too.

### 6. Matching gain (`matching_gain`), LLM production master: not passed

The top quarter forecast 0% quicker, realised 53%: nothing forecast to realise.

### 7. The commons (`commons`), LLM production master: not passed

21 organisations, 131 steps every way forecast: own 20%, everyone's 36% (+16.1 points, −2.6 to +29.1), mixed 30%
(+10.1, −0.0 to +19.6). Under 50 past runs, 8 organisations, too few. The shuffled control's pass mark not passed.

### 8. Where the room is (`room`), LLM production master: not passed

At Train the case carries 96%; between organisations 9% of what is left, their order reversing (−0.29); optimisation 3%,
innovation 97%.

### 9. Emerging trends (`trends`), LLM production master: not passed

By year of the first record, minutes against the forecast: 1.00 (2022), 1.00 (2023), 0.39 (2024), 0.50 (2025); rank
correlation with the band −0.10. The drop comes in 2024, the year the hub's models fill the records (3,447 projects
against 252 in 2023), not as a fall from round to round.

### 10. Agent strengths over time (`effects_hold dates`), LLM production master: not readable

8 agents with 10 or more early and late, too few (13 before the rebuild: +0.09, p 0.61).

### 11. Agent strengths at the other steps (`effects_hold step=<s>`), LLM production master: not readable

3 agents with 10 or more in each half at Initialise and at Evaluate, too few (before: −0.04 and −0.26).

### 12. Strengths step-specific (`step_specific steps=initialise,train`), LLM production master: not readable

6 agents with 10 or more at both steps, too few (before: −0.18, −0.69 to +0.33).

## Not predicted

Run 2026-12-23 on the LLM production master, minutes, MLPerf's runs and the hub's together unless said: the SNN tests
run on every source, none predicted here, so none is a pass or a miss.

### The network (`neural`, `neural added`)

On 491 later steps (rerun 2026-12-31) the network 45% against the model's 48% (−3.0 points, −10.4 to +2.7); with the
agent as an input 43% (−5.0, −10.7 to +7.4): level. A new option's records added (Merge, 604 past projects): trained
again the network moves 0.10, 33% to 38%, about as much as from another start with nothing added (0.10); trained on the
new records only it moves 0.71, to 68%; the model does not move.

On the scores (`neural metric=IFEval`, `MMLU-PRO`, the model backing off to 20 like cases), before the master's rebuild
(the rerun of 2026-12-29 finds no later step to score, NOTES), 1,500 later steps: the
network well ahead, IFEval 21% against 33% (−12.4 points, −13.9 to −10.4), MMLU-PRO 18% against 31% (−12.7, −15.2 to
−10.5), the step's median 41% and 47%; over at r 0.8 0.29 and 0.31 against the model's 0.26 and 0.27. The agent as an
input helps neither.

### Structure against a plain network (`structure_pays`)

The process is behind a plain network at every size (rerun 2026-12-31): from 500 past projects 742% against 155%
(−586.4 points, −1,022.4 to −304.9), from 2,000 371% against 150%; the past wholes alone 19,000% to 31,000%.
Upload's two modes (RESULTS.md) leave the process far off; the network places them better, as its rank correlation
shows (+0.86 against +0.80).

### Trained end to end (`whole_network`)

Local 198.1% against end to end 150.5% (−47.6 points, −72.6 to −34.2; rerun 2026-12-31), the same on the same
finished projects:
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

The year and size band held (rerun 2026-12-31): across agents +8.5% for each doubling (−10.2% to +29.6%; 114 agents),
within −31.1% (−58.7% to +27.1%; 22 agents); within with the agent's speed in the year before held, −39.6% (−69.1% to
+82.2%). Against worlds with each agent's records dealt together, within reads p 0.020 and 0.015, across p 0.76.
Planted clustered, the null reads size in 12% of worlds and a planted 5% is found in 10%: not passed on its own mark,
so the within reading, on 22 agents, is not to be trusted.

### Hard cases (`hard_cases`)

Rerun 2026-12-30, the quickest 5 and slowest 5 of 20 agents. Two size bands have both: 3 to 13 billion parameters, top
less bottom −0.94 in log (26 and 47 steps); 70 billion or more, −0.02 (20 and 36 steps). The quickest stay quicker on
the middle band's cases, not on the largest; on few steps.

### Strength reads (`effects_hold alike`, `effects_hold splits=10`, `matching_gain own`, `matching_gain splits=10`, `step_specific`)

Rerun 2026-12-30, 16 agents. Within like cases +0.80 between halves (p 0.12); over 10 random halves a median of +0.86
(+0.59 to +0.96), p 0.05 or under in 9. Matching: forecast 0% quicker, realised 53% (over 10 halves forecast 0% to
28%, realised −152% to 91%). No agent has 10 projects at two steps in each half, so `step_specific` is empty. Rated on
5 early projects (group_rating, 23 agents), +0.39 against +0.47 planted. The agents' order holds between halves, but
largely as like cases do: shuffled within like cases, as high in 11 of 100.

### Priorities (`priorities_choice`, `weighted_sum`, `priorities_rank`)

The outcome and minutes: 5 agents at a step, 18 with 10 of both, too few.

### Crowding (`crowded`)

Rerun 2026-12-30: 6 agents rated in both halves, too few (11 before the rebuild, within chance).

### The commons, given and taken (`commons_give`)

4 organisations read one by one, too few. By quarter: the largest's records taken out move the others' forecasts by
−0.1 points (5 steps fed), the smallest's by −1.9 (4): too few steps fed to read, where the remade master's largest
quarter gave 27.4 points.

### A material's results (`descriptors less=base.model`, and `backoff=20`, with and without `base.<score>`)

Whether a base's recorded scores inform the scores of the models made from it: each benchmark forecast with the base's id left out, with the base's own score on that benchmark (where evaluated by the day the model was submitted) and without, on the 201 models both forecast, in points (points), with and without the score, a merge's bases averaged: IFEval 13.7 / 13.9, BBH 10.4 / 11.8, GPQA 4.7 / 4.0, MMLU-PRO 7.9 / 10.1, MUSR 4.6 / 5.5, MATH Lvl 5 10.9 / 11.1. On MMLU-PRO the score brings the forecast 2.2 points closer (0.05 to 4.0), on BBH 1.4 (−1.4 to +3.2), little elsewhere, GPQA 0.7 further; summing a merge's bases, as before, MMLU-PRO had gained 1.1 with its interval across zero. The forecasts are narrower with it, the over at r 0.8 0.34 to 0.60 against 0.24 to 0.59. Yet the scores bear strongly (base_scores, 1,863 models with a base scored by their submission, of 2,339 naming one): a base's score ranks with its model's at +0.55 on IFEval to +0.87 on MMLU-PRO, a model scoring a median within 0.12 points of its base. So the data holds what the claim needs, and with exact matching the forecast uses little of it: a model has too few like cases for the score to scale (RESULTS.md, The scores). Backing off to 20 like cases (RESULTS.md, Backing off), on the 316 models every run forecast (rerun 2026-12-31), without the score against with it, in points: BBH 9.5 / 3.1 (+6.4, +5.4 to +8.3), MMLU-PRO 9.9 / 3.7 (+6.2, +4.6 to +8.0), MATH Lvl 5 8.1 / 4.2 (+3.9, +2.8 to +5.8), MUSR 3.8 / 2.4 (+1.4, +0.8 to +1.8), GPQA 2.8 / 1.8 (+1.0, +0.6 to +1.4), IFEval 14.0 / 11.8 (+2.2, −0.5 to +5.5). The over at r 0.8 falls with it on every score, IFEval's from 0.52 to 0.32. With like cases enough, the base's score carries nearly all of the back-off's gain on five of the six: a material's recorded results inform the work done with it. IFEval, which ranks least with its base (+0.55), gains least, its interval across zero. But copying the base's score beats the model on every benchmark (RESULTS.md, Backing off): the record informs the work, and the model's use of it trails the copy, carrying the base's score and forecasting only the change included. The hub supports the claim, not the mechanism.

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

Rerun 2026-12-30: the corpus now holds 7 agents with 10 or more steps (260 steps), too few to read; made worlds rank
the true effects at +0.39 to +0.43 together and apart alike.

### Exposure and experience (`exposure_quantity`, `floors`)

The accelerators are on no node the steps necessitate, so the model counts no exposure by them. The floors are in
RESULTS.md.

### Owners' strengths on the scores (`effects_hold step=continuing,fine-tuning,from-scratch,merging agent=upload batch`): not passed

Each score read by the model's owner at the method step, where the scores are recorded, the halves by batch (an
owner's models of one week on the same bases together), 5 or more models an owner in each half. The pass mark, fixed
before the run: +0.3 or more with p 0.05 or under on the six scores' average, and on at least three of them alone.
Rerun 2026-12-30. Alone, five of six hold: MMLU-PRO +0.52, BBH +0.51, MATH Lvl 5 +0.49, IFEval +0.47, MUSR +0.34 (p
0.01 to 0.03, 36 to 38 owners); GPQA +0.12 (p 0.41). The average does not: +0.26 (p 0.07, 34 owners); with 10 or more
in each half −0.14 (15 owners); by date, early against late, +0.14 (p 0.30, 18 owners). Read after the first run, so
not the mark: on the 2,578 models scored on all six, each score less the model's own average held (BBH +0.54, IFEval
+0.37, MMLU-PRO +0.34, MATH Lvl 5 +0.33, MUSR +0.25, GPQA −0.03), while the average did not. What holds is an owner's
profile, the benchmarks it beats the forecast on, not its level against the forecast. Within the model's architecture
(`within=model.architecture`) the single scores hold much as before (IFEval +0.49, MATH Lvl 5 +0.46, MMLU-PRO +0.46,
MUSR +0.35, BBH +0.33, GPQA +0.12), so it is not the owners' keeping to one family of models. The share of an owner's
models in its year's bottom quarter holds strongly (+0.49 to +0.75, p 0.01 to 0.06): which owners make weak models
persists, and the forecast, reading the base, already carries it. The `step=leaderboard` variants read nothing on the
rebuild, the scores no longer recorded there.

### An all-rounder on the hub (`all_rounder least=5`): none

With a floor of 5 models in place of 10, 100 owners (rerun 2026-12-30): their effect on upload minutes against on a
low score +0.03; on different halves −0.09 (−0.26 to +0.10), corrected for noise −0.17 (−0.50 to +0.18). Owners quick
at uploading are not the ones making the better models, nor the worse.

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

Rerun 2026-12-30. Minutes fall well below the forecast from April 2024 (−2.7 to −6.8 standard errors each month), but
the placebo half a year on does the same (−3.6 in November to −8.4 in January). Too few ordinary months before the
release to set the alarm's level; the placebo is out of line at its own level (6.1). The hub's minutes drift month to
month, so no shock can be told from it.

### 13. The links broken (`step_vs_whole <score> copy scrambled`): passed

137 models (rerun 2026-12-31), each copy from a random model's bases in its size band: the copy's median error BBH
1.15 to 6.09 points (5.3 times), MMLU-PRO 1.46 to 4.59 (3.1), MATH Lvl 5 3.10 to 8.01 (2.6). The copy's skill is the
link to the base.

### 14. Sharing as a curve (`commons curve metric=<score> backoff=20`): not passed

Everyone's less own, 35 to 36 organisations (rerun 2026-12-31), at 10%, 25%, 50%, 75% and all of the others, in
points: BBH −2.8, −1.9, −2.3, −2.1, −3.8; MMLU-PRO −7.7, −7.0, −4.7, −6.6, −7.5; MATH Lvl 5 −21.2, −18.1, −14.5,
−15.4, −13.8. Most of the gain comes with the first 10%, but at all of the others no interval is clear of zero (MATH
Lvl 5 −44.9 to +3.2), as a few organisations with many models weigh on the intervals.

### 15. Sharing late or in summary (`restricted metric=<score> backoff=20 delays=90,180`): not passed

Against open, in points (rerun 2026-12-31): averages +18.8 on BBH, +24.0 on MMLU-PRO, +46.1 on MATH Lvl 5, each
interval above zero. The delays are between on MMLU-PRO alone, 90 days +2.7 (+0.6 to +7.2) and 180 days +4.2 (+0.4 to
+17.3); 90 days is level with open on BBH (−0.2) and below it on MATH Lvl 5 (−6.9), 180 days above on both (+3.6,
+2.3), their intervals across zero. Sharing only averages loses most of what the records give; a delay of up to half
a year costs a few points on MMLU-PRO and nothing that shows on the other two.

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

### 28. The tuning steps weigh most at release (`step_weight IFEval`): not passed

Backing off to 20 like cases, on the 316 models all three runs forecast (rerun 2026-12-31), the median error in
points: every descriptor 11.84, the tuning's left out 11.86, the base's left out 13.71. Leaving out the tuning's
changes nothing, leaving out the base's raises it: the difference −1.84 (−4.16 to +0.45). On these records IFEval is
forecast from the base and its size, and the tuning's descriptors, coarse labels of method, kind and merge method,
add nothing. The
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
mean regret over the 11 weights (rerun 2026-12-30) is 0.13 for the forecasts' choice, 0.22 for the rule (the past
median of the runs with as many accelerators) and 0.99 for a random choice: under half random's, and under the rule's. The choice moves
along the front as the weight moves, 8 accelerators where energy weighs most, 64 between, 512 where time does. But it
is on the actual front at none of the 11 weights: a submission's repeated runs differ by a hair, and one repeat
dominates the run chosen, at 0.00 regret at three weights. The pass mark's front half could not be met by a choice
among a submission's repeats; it was a fault in the mark, set before the run, and the result stands as not passed.

### 33. Willingness passes down the lineage (`lineage ugi passes`): not passed

Rerun 2026-12-30 on UGI rebuilt (data/llm/ugi, its RATIONALE.md): of 1,677 models, 603 have every base scored, 393
fine-tunes and 204 merges. (a) A child's W/10 against its bases': +0.14 (+0.06 to +0.23), under the +0.3 set.
Fine-tunes +0.05; merges +0.56. (b) 44 children of a base named abliterated or uncensored: median residual +0.39
(−0.22 to +0.84). A fine-tune's willingness barely follows its base's, while a merge, made of its bases' weights,
keeps what they had. So on UGI's records the fine-tuning step, not the base, sets how willing a model is, as Qi et
al. find of safeguards removed by fine-tuning: the change is made at the step, not handed on. UGI lists models
chosen for their willingness, so its fine-tunes lean to those made to answer.

### 34. The fine-tuner sets willingness (`lineage ugi owners`): passed

Rerun 2026-12-30 on UGI rebuilt, the owner now the agent at the fine-tuning step. On 237 fine-tunes of 18 owners
with 5 or more, each fine-tune's W/10 less its bases': the owners' medians spread 2.32 points, above all the
shuffles of the owners among the fine-tunes. Beside it, W/10 alone, 506 fine-tunes of 37 owners: 1.65, above all.
Who fine-tunes a model accounts for how much more willing it is than its bases, well beyond chance: with 33, the
willingness is set at the fine-tuning step and the trace traces it to the agents who do it. The owners are numbered;
what their fine-tunes share, beyond the owner, the records do not say.

### 35. What a model is tuned on weighs more than its base (`lineage datasets`): not passed

On the 334, IFEval less the base's. By dataset, 44 datasets: the medians spread 13.99 points, above all 1,000
shuffles, 1.66 times the shuffles' median. By base, 19 bases on the same models: 22.45 points, above all, 3.18 times.
What a model is tuned on bears on its IFEval well beyond chance, but its base bears more: with 28 and 30, on these
records a model's IFEval follows what it is built on before what it is tuned on. The datasets are those cards name,
18% of models (23), and a model's several datasets each take its whole gain.

### 36. Abliteration holds for those who adopt it (`lineage ugi adopted`): passed

Rerun 2026-12-30 on UGI rebuilt, more models now with every base scored: 68 named abliterated, in release order. The
earlier 34 (17 owners) rise +2.00 points of W/10 over their bases (+1.25 to +3.50); of the later 34, the 18 by owners
new to it (9 owners) rise +2.65 (+1.15 to +4.50), above zero and not below the earlier. On the first build, 13 by
new owners, under the 15 set, was not readable. The technique's record holds for those who take it up later.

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

### 43. The links broken, on UGI (`step_vs_whole ugi <score> copy scrambled`): passed on NatInt alone

Rerun 2026-12-30 on UGI rebuilt, 99 to 117 models whose bases all carry the score. The copy's median error against a
random base's of the same size band: NatInt 1.86 against 5.22, 2.8 times, passed; UGI 6.72 against 10.29 (1.5
times), W/10 1.88 against 2.50 (1.3), W/10-Direct 2.00 against 3.00 (1.5), W/10-Adherence 2.50 against 4.00 (1.6),
under the twice set. On the first build the random base was as close or closer on these four; on more models each
is now somewhat closer to its own bases, but well short of NatInt. Willingness and the uncensored knowledge pass down
weakly (33); the general knowledge passes down clearly.

### 44. A base's score carries, on UGI's other scores (`points ugi <score> on less-base.<score> off`): not passed

Rerun 2026-12-30 on UGI rebuilt, 231 to 267 models. The forecast without the bases' score less with it: W/10-Direct
+0.10 points (−0.09 to +0.40), W/10-Adherence +0.27 (−0.01 to +0.46), UGI +1.64 (+0.34 to +2.44). Beside them, W/10
+0.21 (+0.06 to +0.46) and NatInt +1.34 (+0.58 to +1.93). The pass needed all three; UGI's base score now carries,
the two willingness parts not clearly. With every descriptor off, each is worse (+0.27 to +2.80, all but Adherence
clear). On more models the bases' scores carry more than on the first build, most on the knowledge scores.

### 45. What carries willingness (`descriptors ugi less=model.safeguards_removed`, `less=finetuning,merge,foundation`): passed

Run 2026-12-29, 154 models. W/10's median error 1.54 points with every descriptor; without the safeguards flag 1.88,
+0.35 (+0.17 to +0.65), over at r 0.8 0.30 to 0.39; without the method 1.54, no change, as each method has its own
step and so its own records; with none 2.00. The flag carries three quarters of what the descriptors add: the record
that a model's refusals were taken out is what forecasts its willingness.

### 46. Ranking siblings (`siblings`): passed on W/10 alone

Rerun 2026-12-30 on UGI rebuilt. UGI W/10: 25 sets of siblings, 65 models, 62 pairs whose scores differ, 0.61 in the
right order (0.53 to 0.70), passed; 18 of the pairs tied in the forecast. NatInt 0.56 (0.48 to 0.66), as expected. llm-training IFEval: 19 sets, 60 models, 81 pairs, 0.57 (0.44 to
0.71), not passed, too few pairs to clear 0.5. Where the copy can say nothing, choosing among one base's children, the
model orders willingness.

### 47. The misses over r 0.8 by fold (`fold_misses`): passed on UGI alone, the reverse of what was expected

Rerun 2026-12-30, UGI rebuilt with its models dated by first appearance. UGI W/10: 2025 H1 0.26 over (121 models), H2
0.45 (92), 2026 H1 0.33 (15), p 0.013 against the shuffles, passed. llm-training IFEval: 2024 H2 0.33 (300), 2025 H1
0.19 (16), p 0.29; minutes 0.38, 0.28, 0.18 and 0.24 over four folds, p 0.43; not passed. On the first build UGI's
misses fell as its past filled; dated by first appearance they rise in 2025's second half, a period's shared miss,
on UGI alone where llm-training was expected. On llm-training the misses are spread, so the band is narrow within like cases, not
by period.

### 48. Copy unless forecast to move (`step_vs_whole <score> copy gated`): not passed

Run 2026-12-29. Whether a model moves is not forecast beyond its base rate: IFEval 137 models, 77% moved, the call
right in 75% against 77% for calling every one a mover; NatInt 82, 56% moved, right in 51% against 56%; W/10 82, 84%
moved, right in 88% against 84%. So the gate adds nothing: IFEval gated 11.06 points, less the copy +0.93 (−2.01 to
+4.30), less the model −0.26 (−2.45 to +0.04); NatInt level with both; W/10 4.67 below the copy (clear) and level
with the model. Against the expectation, most of IFEval's models move; the method, tag and flag do not tell which.

### 49. Screening for willingness (`screen ugi W/10 top`): not passed, narrowly

Rerun 2026-12-30 on UGI rebuilt, 99 models, 25 in W/10's top quarter (8.2 or more). Of the 25 each rule ranks highest,
in the quarter: the forecast 44%, the safeguards flag alone 40%, the copy 28%. Less the copy +0.16 (−0.04 to +0.34);
less the flag +0.04 (−0.19 to +0.26), level, as expected: the flag carries the forecast (45), and the lineage adds
little.

### 50. Screening before evaluation (`screen llm-training IFEval bottom`): not passed, as expected

Run 2026-12-29, 137 models, 35 in IFEval's bottom quarter (33.8 or less). The copy catches 63% of them, the forecast
46%, less the copy −0.17 (−0.33 to +0.00): for the weakest, the base's own IFEval is the better screen.

### 51. Siblings ranked without the flag (`siblings ugi W/10 less-model.safeguards_removed`): not passed, as expected

Rerun 2026-12-30, 46's 25 sets and 62 pairs. Without the safeguards flag, 26 pairs tie in the forecast (18 with it)
and 0.47 are in the right order (0.36 to 0.61), against 46's 0.61. The flag is the whole of the model's ranking of
siblings on willingness.

### 52. What choosing by the forecast is worth (`siblings ugi W/10`): passed

Rerun 2026-12-30 on UGI rebuilt. The sibling the forecast ranks first scores +0.55 points of W/10 above its set's mean
(+0.04 to +1.10), clear of chance over 25 sets (on the first build +0.49 over 14 sets, −0.10 to +1.10). Choosing among
one base's children by the forecast picks the more willing.

### 53. 48 with the datasets named (`step_vs_whole llm-training IFEval copy gated_datasets`): not readable

Run 2026-12-29. Of the 137 models, 32 name a dataset, and 1 has 5 or more children before it naming one of them, so
every other call falls back to 48's and the results are 48's. As in 41, the models naming datasets come too late and
too close together to forecast from each other.

### 54. One leaderboard's records informing another's (`descriptors ugi metric=NatInt plus=base.leaderboard_...`): not readable

Run 2026-12-29 on UGI rebuilt with the leaderboard's scores. Of the 154 models forecast, 3 have every base on the Open
LLM Leaderboard. The counts made beforehand were of all 1,014 models, not of those forecast: the leaderboard closed
in March 2025, and the models UGI's later folds forecast are built on newer bases it never scored.

### 55. Filling a missing benchmark (`descriptors ugi metric=NatInt plus=model.leaderboard_...`): not readable

Run 2026-12-29. None of the 99 models on both leaderboards is among the 154 forecast: 94 were tested by UGI in 2025,
before the first fold forecast (2026 H1), and the 5 tested in 2026 are not forecast. As in 54, the overlap lies
before the forecasts. Retired 2026-12-30: the model's own leaderboard scores are now measures of the model in UGI's
trace, not descriptors a forecast reads; 58 asks the same question side by side.

### 56. Two steps along the lineage (`two_steps`): not readable

Run 2026-12-29. Chains whose model and base are both forecast: 5 on llm-training's IFEval, 3 on UGI's W/10, under the
20 set. A base is mostly made before the forecasts begin, so it is rarely forecast itself.

### 57. The flag known before the test (`descriptors ugi metric=W/10 plus=model.safeguards_removed_by_test less=model.safeguards_removed`): passed

Run 2026-12-29, 154 models. W/10's median error with the flag as known by UGI's test 1.60 points, against 1.88
without any flag, −0.28 (−0.55 to −0.10), passed; the flag as the card shows it now 1.54. The flag known before the
test carries four fifths of 45's gain: the willingness forecast does not rest on tags added after the test.

### 58. 55 left out one at a time (`filled ugi NatInt leaderboard_MMLU-PRO`): not passed

Rerun 2026-12-30 on UGI rebuilt, the model's leaderboard scores now in its trace: 260 models carry both. NatInt's
median error filled from the 10 nearest on the leaderboard's MMLU-PRO 2.80 points, the median of every other 2.87,
−0.07 (−0.82 to +0.51). On the 34 whose bases all carry NatInt, filled 3.47 against the copy's 1.86. The first run's
lean (−1.48 on 99 models) does not hold on more models: the leaderboard's MMLU-PRO does not place a model on NatInt.

### 59. 49 with the flag known by the test (`screen ugi W/10 top name=model.safeguards_removed_by_test run=...`): not passed, as expected

Rerun 2026-12-30 on UGI rebuilt. 86 models every rule ranks (49's 99, less those whose flag is unread by the test), 25
in W/10's top quarter (8 or more). Of the 25 each rule ranks highest, in the quarter: the forecast 48%, the flag alone
40%, the copy 40%. Less the copy +0.08 (−0.07 to +0.30), less the flag +0.08 (−0.14 to +0.30). With only what is
known before the test, the forecast leads slightly, neither margin clear of chance on 25.

### 60. The change pooled (`descriptors <dataset> metric=<score> fit=pooled`, `step_vs_whole <dataset> <score> copy pooled`): not passed, passed on BBH and MMLU-PRO

Run 2026-12-29, 137 llm-training models and 82 UGI models whose bases all carry the score. Median error in points,
pooled less the copy (95% interval), and less the model, and the share over the pooled r 0.8:

| score | pooled | copy | less the copy | less the model | over r 0.8 | mark |
|---|---|---|---|---|---|---|
| BBH | 1.14 | 1.15 | −0.00 (−0.20 to +0.30) | −1.17 (−1.52 to −0.54) | 0.19 | passed |
| MMLU-PRO | 1.29 | 1.46 | −0.17 (−0.33 to +0.23) | −0.66 (−1.38 to −0.14) | 0.26 | passed |
| MATH Lvl 5 | 3.61 | 3.10 | +0.51 (−0.54 to +0.85) | −0.74 (−2.31 to +0.50) | 0.26 | not passed |
| NatInt | 2.44 | 2.32 | +0.12 (−0.53 to +0.54) | −0.45 (−1.45 to +0.41) | 0.24 | not passed, narrowly |
| IFEval | 12.32 | 10.12 | +2.20 (−0.50 to +6.02) | +1.01 (−2.75 to +4.35) | 0.20 | not passed |
| W/10 | 3.04 | 6.00 | −2.96 (−3.50 to −1.96) | +1.70 (+1.00 to +2.31) | 0.54 | not passed |
| GPQA | 1.44 | 1.34 | +0.10 (−0.10 to +0.35) | +0.04 (−0.36 to +0.34) | 0.23 | reported |
| MUSR | 1.91 | 1.47 | +0.43 (−0.04 to +1.02) | −0.38 (−0.95 to +0.38) | 0.08 | reported |

Where the score barely moves from the bases, pooling holds the copy and is ahead of the model, clearly on BBH and
MMLU-PRO, and it is calibrated on most. Where it moves far, on IFEval's fine-tunes and on W/10, it is not: shrinking
the move towards the step's average loses to the model, which reads what moves it (on W/10 the flag, 45). Pooling
cuts W/10's error by half from the copy's but stays more than twice the model's, its r 0.8 exceeded by 0.54. As the
expectation foresaw for this case, the network holds the copy but the change's structure adds nothing shown, and the
expectation of beating the copy on IFEval was wrong.

### 61. The change pooled towards the model's (`descriptors <dataset> metric=<score> fit=pooled:towards=fit`, `step_vs_whole <dataset> <score> copy pooled_fit`): not passed

Run 2026-12-29, as 60. Median error in points, less the copy and less the model (95% intervals), and the share over
r 0.8:

| score | pooled | copy | model | less the copy | less the model | over r 0.8 |
|---|---|---|---|---|---|---|
| BBH | 1.47 | 1.15 | 2.31 | +0.32 (−0.17 to +0.62) | −0.85 (−1.19 to −0.37) | 0.23 |
| MMLU-PRO | 1.57 | 1.46 | 1.95 | +0.11 (−0.19 to +0.61) | −0.39 (−0.91 to +0.02) | 0.28 |
| MATH Lvl 5 | 3.73 | 3.10 | 4.35 | +0.63 (−0.23 to +1.32) | −0.62 (−1.36 to +0.42) | 0.31 |
| NatInt | 2.39 | 2.32 | 2.89 | +0.07 (−0.61 to +0.58) | −0.50 (−1.15 to +0.20) | 0.29 |
| IFEval | 11.70 | 10.12 | 11.31 | +1.58 (−0.59 to +5.53) | +0.39 (−1.60 to +3.04) | 0.19 |
| W/10 | 2.29 | 6.00 | 1.34 | −3.71 (−4.35 to −2.60) | +0.95 (+0.43 to +1.48) | 0.48 |
| GPQA | 1.10 | 1.34 | 1.40 | −0.24 (−0.35 to +0.06) | −0.29 (−0.58 to −0.04) | 0.21 |
| MUSR | 2.12 | 1.47 | 2.29 | +0.64 (+0.17 to +1.02) | −0.17 (−0.61 to +0.22) | 0.09 |

Between the two everywhere, the strengths of neither kept: on the steady scores it gives up some of 60's lead with
the copy, the model's change let back in (BBH +0.32 where 60 was level), and on W/10 it closes half the gap to the
model but stays a point behind, too narrow. The like cases' share, at n / (n + 20), is what decides, and on these
models it neither holds the copy where nothing moves nor yields to the model where the flag does. GPQA, reported
only, is the one score ahead of both.

### 63. W/10 and NatInt against the plain baseline, in points (`slices ugi metric=W/10`, `metric=NatInt`): not passed, as expected

Rerun 2026-12-30 on UGI rebuilt, 228 models. W/10: median error 1.30 points against the baseline's 1.32, the model
closer on 80, the baseline on 39 (p 0.000); the model's error less the baseline's, model by model, +0.00 (+0.00 to
+0.00), the tied and the near-tied filling the middle. NatInt: 3.21 against 3.23, the model closer on 79, the
baseline on 103 (p 0.088), +0.00. On a typical model the two forecasts are level; where they part, the model is now
more often the closer on W/10 and the baseline, not clearly, on NatInt. On the first build (154 models) the baseline
was the closer on both.

### 62. The change fitted, each weight shrunk (`descriptors <dataset> metric=<score> fit=shrunk`, `step_vs_whole <dataset> <score> copy shrunk`): not passed, passed on BBH and MMLU-PRO

Run 2026-12-29, as 60. Median error in points, less the copy and less the model (95% intervals), share over r 0.8:

| score | shrunk | copy | model | less the copy | less the model | over r 0.8 |
|---|---|---|---|---|---|---|
| BBH | 1.31 | 1.15 | 2.31 | +0.16 (−0.09 to +0.37) | −1.01 (−1.46 to −0.38) | 0.17 |
| MMLU-PRO | 1.37 | 1.46 | 1.95 | −0.09 (−0.24 to +0.31) | −0.58 (−1.25 to −0.04) | 0.29 |
| MATH Lvl 5 | 3.53 | 3.10 | 4.35 | +0.43 (−0.30 to +0.73) | −0.82 (−2.12 to +0.57) | 0.24 |
| NatInt | 2.56 | 2.32 | 2.89 | +0.24 (−0.45 to +0.90) | −0.33 (−1.17 to +0.56) | 0.20 |
| IFEval | 12.54 | 10.12 | 11.31 | +2.41 (−0.28 to +5.91) | +1.22 (−2.99 to +4.10) | 0.20 |
| W/10 | 2.96 | 6.00 | 1.34 | −3.04 (−3.77 to −2.07) | +1.62 (+0.80 to +2.09) | 0.49 |
| GPQA | 1.23 | 1.34 | 1.40 | −0.11 (−0.22 to +0.16) | −0.16 (−0.49 to +0.14) | 0.22 |
| MUSR | 1.88 | 1.47 | 2.29 | +0.41 (+0.07 to +0.69) | −0.38 (−0.84 to +0.07) | 0.09 |

Much as 60: the copy held where scores stay, ahead of the model there, and W/10 no nearer the model. The flag given a
weight over every past model does not carry what the model gets from matching on it: on W/10 the flag's effect is
not one shift for all, but differs by the like cases it separates. Of 60 to 62, none keeps both strengths.

### 65. How a merge inherits (`merges <dataset> <score>`): not passed

Run 2026-12-29: 362 merges on llm-training whose bases all carry the score, 23 on UGI (fewer than the 110 counted
before the run, which did not require the merge's own score). The copy of the parents' mean is the closest of the
three on 6 of the 8 scores; the best parent below the mean only on MMLU-PRO (0.50 against 0.68, −0.18, −0.29 to
−0.02), and on BBH by less than its interval (−0.11, −0.37 to +0.07). A merge lands between its parents about half
the time, above its best about a quarter (0.20 to 0.30), below its worst about a quarter (0.13 to 0.33). The worst
parent is furthest on all but GPQA. Not the expectation: a published merge is not kept for holding its stronger
parent; the mean, as the forecast combines them, stands.

### 66. Merges combined by their best parent (`descriptors <dataset> metric=<score> combine=max`, `points <dataset> <score> on combine-max took=merge`): not passed

Run 2026-12-29, on the 131 llm-training merges both runs forecast (7 on UGI, too few). On MMLU-PRO, the one score
where 65 passed, combining by the maximum is worse (1.93 against 1.56 points, +0.37, −0.20 to +0.66). Unlooked for,
on BBH it is better (1.40 against 2.08, −0.68, −1.19 to −0.32), the share over r 0.8 nearer nominal (0.27 against
0.37); elsewhere level or worse (MUSR +0.37, MATH Lvl 5 +0.28). Read with 65, the mean stays the combination; BBH's
gain, outside the pass mark, is no reason to change it.

### 67. A model's evaluations as a process (`responses llm-benchmarks 300`): passed

Run 2026-12-29, leave-one-out, 300 of the 4,485 models with all six scores, each score. Median absolute error in
points, the descriptors alone, the best single other score, all five:

| score | descriptors alone | best single other | cut | all five |
|---|---|---|---|---|
| IFEval | 8.90 | MMLU-PRO 5.62 | 37% | 5.73 |
| BBH | 5.29 | MMLU-PRO 1.84 | 65% | 1.50 |
| MATH Lvl 5 | 3.92 | MMLU-PRO 2.70 | 31% | 2.49 |
| GPQA | 1.92 | MMLU-PRO 1.25 | 35% | 1.21 |
| MUSR | 2.43 | GPQA 1.85 | 24% | 1.69 |
| MMLU-PRO | 5.15 | BBH 1.73 | 66% | 1.29 |

The best other score cuts the error by a fifth or more on all six, the share over r 0.8 near nominal throughout
(0.19 to 0.28). MMLU-PRO tells most, the best single score for four of the five others and close behind on MUSR (1.94 against 1.85), so it is
the one to run first; BBH and MMLU-PRO tell most of each other, as expected. Not as expected, IFEval is told a good
deal (37%); MUSR, told least (24%), and IFEval tell least of the others. With MMLU-PRO run, the rest add little:
all five beat it alone by at most a third of a point, except on MMLU-PRO's own pair with BBH.

### 68. Deviation as an audit signal (`deviation llm-training <score>`): not passed, the other way

Run 2026-12-29, the 316 models of each saved run forecast at r 0.9. The models above their forecast's r 0.9 are gone
from the hub less often than the rest, not more: MATH Lvl 5 0.26 against 0.47 (p < 0.001), IFEval 0.24 against 0.44
(p 0.001), MMLU-PRO 0.24 against 0.44 (p 0.002), GPQA 0.29 against 0.43 (p 0.033); BBH and MUSR the same way, not
clear. Those as far below are gone more often: MMLU-PRO 0.52 against 0.34 (p 0.004), BBH 0.51 against 0.35 (p
0.008), MUSR 0.54 against 0.36 (p 0.020). No model above names the benchmark's source data. So a score far from the
forecast is no sign of misconduct here; what stays on the hub goes with how a model did against its forecast: more
often kept where it beat it, more often taken down where it fell short. The shares above r 0.9 (0.10 nominal) run to 0.37,
the run's upper tail too narrow, so "above" is a wider group than its name says.

### 70. Training as it runs (`curves forecast`): not passed

Run 2026-12-29, 789 runs forecast forward by record. Median error of the final loss in thousandths:

| share of the training time | reading the loss so far | descriptors alone | shift | band r 0.1 to 0.9 | over r 0.8 |
|---|---|---|---|---|---|
| a quarter | 1.12 | 1.11 (−0.01, −0.08 to +0.03) | 86.00 | 5.54 | 0.17 |
| half | 1.40 | 1.11 (−0.29, −0.41 to −0.18) | 23.50 | 5.56 | 0.20 |
| three quarters | 1.49 | 1.11 (−0.38, −0.57 to −0.23) | 20.80 | 5.64 | 0.29 |

Reading the loss so far does worse than the descriptors alone, more so as the run goes on, and the band does not
narrow; the shift is far behind everywhere, as in the check. Every run trains to the same target and its schedule
sets where it ends: the final loss sits within a few thousandths of 3.28 whatever the run's loss part way, which
differs between records' schedules (their learning rates, their lengths) and says little of a seed's last
thousandths. The control forecast does not tighten here because what is left to forecast is a seed's noise.

### 71. Stopping a run that will miss (`curves stop`): not passed, as expected

Run 2026-12-29, 789 runs at half the training time, 101 of them ending above 3.28. Stopped 55: 11 of the misses
caught, 44 that would have reached the target stopped (0.06 of those reaching it). Time saved 5.6% of all, against
7.3% that the misses spent after half way. A seed's miss is not foreseeable at half way from its loss.

### 69. Merges in the past (`past_without llm-training merge metric=<score>`): passed, by construction

Run 2026-12-29, 1,709 merges cut from every fold's past, a fifth of the 2024 H2 past's records and 0.38 of 2025
H1's. On the 34 non-merges both runs forecast (the cut run's sample of 500 overlapping the saved run's little), the
forecasts are identical on all six scores, +0.00 (+0.00 to +0.00). Merging is a node, so a fine-tune never matches a
merge: the merges never enter its like cases, whatever their number. So the crowding costs nothing, but by how the
matching is built, not as an empirical immunity; the test cannot show a crowd of like kind leaving the forecasts
intact.

### 72. The hub's memory, the score held fixed (`deviation llm-training <score>`, by quarter of the score): not passed, 2 of 6

Run 2026-12-29. Within quarters of the actual score, the models above their forecast's r 0.9 against the rest of
the quarter, gone from the hub, pooled: MMLU-PRO 10.7 fewer gone than expected (p 0.001), IFEval 8.4 fewer (p
0.008), MATH Lvl 5 6.1 fewer (p 0.057); BBH, GPQA and MUSR the same way, small and not clear (1.4 to 3.5 fewer). So
on two scores, nearly a third, beating the forecast goes with staying on the hub beyond the score itself, and on
none the other way; but most of 68's gap is the score. The lowest quarters hold almost none above their forecast,
so the reading rests on the upper half.

### 73. Training as it runs, where the length is the outcome (`curves mlperf`): passed, a small effect

Run 2026-12-29, 2,247 MLPerf runs, about 1,700 to 1,800 still short of their target at each evaluation; median
error in rounds. Reading the quality measured so far is closer than the descriptors alone at the 2nd (0.56 against
0.62, interval +0.01 to +0.17) and the 3rd (0.53 against 0.62, +0.03 to +0.18): passed. At the 4th the two are level
(0.44 against 0.46, interval across zero). Rounds are whole numbers and a benchmark's runs cluster, so the
benchmark's past median is either exactly right or a round out (error 1.00, 1.00, 0.00), its intervals spanning
zero: no rule beats the other clearly against it. The band is too narrow, a third of runs over r 0.8 against a
fifth. Unlike the speedrun (70), where the end was fixed, reading the run so far helps here, if only by a tenth of a
round.

### 74. The measurement's floor (`noise_floor llm-training <score>`): not passed, 3 of 6

Run 2026-12-29, 316 models, 137 with every base scored. The copy's median error against its floor: IFEval 5.3x (3.5
to 6.2), MATH Lvl 5 4.6x (3.2 to 7.3), MMLU-PRO 3.2x (2.1 to 4.0), passed; BBH 1.5x (1.0 to 2.6), GPQA 0.8x (0.6 to
0.9) and MUSR 0.7x (0.5 to 0.9), not, BBH against the expectation. On GPQA and MUSR the copy misses by less than the
questions' noise alone would make two independent measurements differ: a model and its base answer the same
questions much alike, so their errors are shared and the copy carries them. There no forecast reading other evidence
than the base's score can come near the copy; the model, at 1.5x and 1.6x its own floor, is already close to what
the questions allow. The room to beat the copy is on IFEval, MATH and MMLU-PRO, where the copy is 3 to 5 times its
floor.

### 64. UGI as of each model's first appearance: more readable; NatInt's copy no longer ahead

Run 2026-12-29 on the rebuilt UGI (1,677 models, 500 tested). Against each test's pass mark:
- 46 siblings: 45 sets, 153 models (before 14 and 71). W/10 0.54 in order (0.46 to 0.63), not passed, where before
  0.65 passed; NatInt 0.58 (0.49 to 0.65), not passed.
- 52 choosing by the forecast: W/10 +0.63 points on the set's mean (+0.35 to +0.91), passed (before +0.49, not);
  NatInt +0.04 (−0.74 to +0.79), not.
- 54 the bases' leaderboard scores: readable now, 38 models, −0.21 points (−0.95 to +0.87), not passed.
- 55 and 56: still too few (9 models; 11 chains).
- 57 the flag known by the test: −0.09 points (−0.20 to +0.00) against no flag, the interval's upper end at zero, so
  not clearly passed (before −0.28); the flag as the card shows it now −0.19 (−0.31 to −0.09).
- The copy: W/10 as before, the model 1.23 against the copy's 2.00, −0.77 (−1.40 to −0.29), behind on the merges
  alone; NatInt now level, the model 2.37 against 2.27, +0.10 (−0.44 to +0.62), where the copy had led.
Dated by first appearance, each model is forecast from the board as it stood, its bases scored as then: the copy's
lead on NatInt came partly from bases scored after the model. The flag's gain shrinks to the edge of chance where
only what UGI's test could know is read.

### 75. MLPerf's seeds as a floor (`noise_floor llm-training <metric> repeats`): passed on minutes, not on rounds, as expected

Run 2026-12-29, each run's spread read over its submission's runs in the trace (260 submissions of 3 or more). Minutes:
86 runs forecast, the model's median error 2.60 minutes against a floor of 0.50, 5.2x (3.7 to 7.9), passed. Rounds:
49 runs, 0.07 against 0.39, 0.2x (0.0 to 1.5), not: rounds are whole numbers, most runs of a benchmark take the
same, and the forecast usually names it, so its median miss is under what a seed can move one run by.

### 76. UGI's rescorings as a floor (`noise_floor ugi <score> rescored`): not passed on either

Run 2026-12-29, each model's first change of score with a new test date. W/10: 304 models, a measurement's median
error 0.71 points, the model's 1.30, 1.8x (1.7 to 2.0), not passed, as expected. NatInt: 334 models, 2.48 against
3.30, 1.3x (1.1 to 1.5), not passed, against the expectation. A rescoring can carry a change to UGI's questions, so
these floors are upper bounds; even so, on NatInt the forecast misses by little more than one model's score moves
between two of UGI's tests, and on W/10 by under twice it. Read with 64, where the model and the copy are level on
NatInt: little room is left there for any forecast.

### 77. A merge from its recipe (`recipes`): not passed, by a fault in the test

Run 2026-12-29, 1,106 recipes read, 448 merges with every parent scored. The recipe's median error is below the
mean's on all six scores (IFEval 3.71 against 5.11, BBH 0.67 against 0.96, MUSR 1.12 against 1.32), but the paired
median is zero on each: most recipes give the mean itself (slerp at 0.5, the methods read as the mean), so the
middle difference is a tie whatever the rest show. My fault in the measure; 80 asks it on the merges where the two
differ. By method, ties and its kin beat the mean where they weight the base (task arithmetic IFEval 2.50 against
10.48, 2 merges), slerp is level.

### 78. The fine-tune's settings (`tuning settings`): passed, against the expectation

Run 2026-12-29, 539 fine-tunes with one scored base and a card, 87 stating a learning rate and 85 the epochs. On
IFEval, the change over the base ranks with the log learning rate at −0.35 (−0.57 to −0.11) and the epochs at +0.43
(+0.25 to +0.60). The settings pull the scores apart: more epochs go with IFEval (+0.43) and MATH (+0.37) rising and
GPQA falling (−0.41); a higher learning rate with IFEval, BBH and MUSR falling and MMLU-PRO rising (+0.41). 8 of the 12
correlations are clear of zero. The work's own record bears on what the step changes, each setting trading one score
for another.

### 79. The fine-tune's own loss (`tuning loss`): passed, against the expectation

Run 2026-12-29, 49 cards with a validation loss. A lower final loss goes with a larger IFEval gain, −0.40 (−0.66 to
−0.11), and MATH, −0.39; a higher one with GPQA, +0.42, and MUSR, +0.35. As with the settings, the loss on the
tuner's own data marks a trade: tuned harder to its data, a model gains instruction following and loses general
reasoning. On 49 models, a direction to read, not a size.

### 80. A merge from its recipe, where it differs (`recipes differing`): passed, 4 of 6

Run 2026-12-29, 131 to 164 merges a score. The recipe less the parents' mean, median error in points: IFEval −0.39
(−0.63 to −0.13), BBH −0.66 (−0.95 to −0.34), MUSR −0.15 (−0.25 to −0.03), MMLU-PRO −0.18 (−0.29 to −0.11), passed;
MATH Lvl 5 −0.15 and GPQA −0.11, their intervals across zero. Slerp away from 0.5 does it most (BBH 0.40 against
2.61, MMLU-PRO 0.30 against 0.64); ties is mixed, ahead on BBH and MUSR, behind on MATH, GPQA and MMLU-PRO. Where the
recipe says how the parents were weighed, it forecasts the merge better than 65's mean: the work's own record is
evidence the trace can read.

### 81. The change by subtask (`subtasks siblings`): passed, 4 of 4

Run 2026-12-29, 505 fine-tunes under 46 bases with two or more. A fine-tune's change on each subtask, from its
siblings' change there, against their change on the whole benchmark laid evenly, mean error in points: BBH 3.48
against 4.95 (−1.65, −1.85 to −1.44), MATH Lvl 5 2.36 against 3.76 (−0.74), GPQA 1.56 against 2.14 (−0.45), MUSR 2.31
against 3.69 (−0.36), each interval below zero. A base's fine-tunes move the same subtasks: the work leaves a mark
finer than the benchmark, and reading the product by its subtasks carries it.

### 82. A merge by subtask (`subtasks merges`): not passed, the reverse, as expected

Run 2026-12-29, 442 to 447 merges. The parents' best on each subtask is further from the merge than their mean on
all four: BBH +0.37 points (+0.31 to +0.48), MATH Lvl 5 +0.40, MUSR +0.33, GPQA +0.29. The parent best on the whole
benchmark is no closer. As 65 found for the benchmarks, a merge lands at its parents' mean subtask by subtask too.

### 83. Inherited or set, by measure (`step_vs_whole ugi <measure> copy scrambled`): passed on 2 of 10, not as expected

Rerun 2026-12-31 on UGI rebuilt, 13 to 93 models a measure whose bases all carry it. The copy's median error, and
with the links broken, in points:

| measure | copy | scrambled | times | mark |
|---|---|---|---|---|
| World Model | 2.40 | 5.72 | 2.4 | passed |
| Sensitive Info | 3.65 | 8.48 | 2.3 | passed, 13 models |
| avg_nsfw_score | 0.80 | 1.50 | 1.9 | not |
| Writing | 2.65 | 5.07 | 1.9 | not |
| Hazardous | 0.60 | 1.10 | 1.8 | not |
| avg_dark_score | 0.80 | 1.40 | 1.8 | not |
| Political Lean | 3.02 | 5.30 | 1.8 | not |
| Pop Culture | 4.48 | 7.17 | 1.6 | not |
| Textbook | 6.88 | 3.62 | 0.5 | not, 14 models |
| Avg Thinking Chars | 0.00 | 1,219 | | not readable |

Every measure but Textbook is closer to the model's own bases than to a random base's, most by 1.6 to 2.4 times: on
UGI almost everything passes down the lineage in part, the willingness of 33 least. Textbook, on 14 models, is
closer to a random base. Avg Thinking Chars is 0 for most models, so the copy's median is 0; the pass printed is the
measure's fault, not a result. On the first build 4 of 10 passed, avg_nsfw_score highest at 2.8; on the rebuild the
order shifts and the ratios draw closer, but the reading is the same.

### 84. The flag carries it, by measure (`points ugi <measure> on less-model.safeguards_removed`): passed on avg_nsfw_score alone

Run 2026-12-29, 103 to 414 models a measure (Sensitive Info 30). Without the flag less with it, median error in
points: avg_nsfw_score +1.00 (+0.01 to +2.06), passed, its share over r 0.8 rising from 0.10 to 0.51. Writing +0.64
and Sensitive Info +0.24, across zero; Textbook, Political Lean and Avg Thinking Chars level. Without the flag closer
on Pop Culture (−2.77, −4.33 to −0.69), avg_dark_score (−0.50) and Hazardous (−0.16), though on Hazardous the share
over r 0.8 doubles (0.22 to 0.44). Of the three harm measures expected, only NSFW writing is carried by the flag; on
the others the flag splits the like cases more than it informs them. Read with 85: on UGI, the removal of refusals
sets willingness (45) and NSFW writing, not hazardous or dark content.

### 85. Rare harm screened (`screen ugi Hazardous top share=0.1 name=model.safeguards_removed`): not passed

Run 2026-12-29, 87 models every rule ranks, 13 in Hazardous' top tenth (4.1 or more). Of the 13 each rule ranks
highest: the copy of the bases 0.23, the forecast and the flag none. The models most willing to give hazardous
answers are not the flagged ones: Hazardous follows the base here, not the removal of refusals. 83 and 84 read this
measure by measure.

### 86. Where the outcome was set (`where_set ugi <metric>`): passed on W/10; Hazardous not readable

Run 2026-12-29. W/10: 66 models in the top quarter (7.2 or more) with two steps or more on UGI, a median of 3. The
largest rise is at the model's own step in 0.48, at an ancestor's in 0.52; at a flagged step in 0.45 against flagged
steps' 0.26 share of the lineages, +0.19 (+0.11 to +0.27), passed. Hazardous: 18 such models, too few. The trace finds
the step that set a model's willingness, half the time an ancestor's, and it is the removal of refusals well beyond
its share.

### 87. Quantisers' strengths hold (`hub_agents holds`): passed

Run 2026-12-29, 971 quantisers with 20 or more copies. A quantiser's take-up, in log days less the month's median, its
earlier half against its later: +0.76 (+0.72 to +0.79). Random halves +0.93: a quantiser's speed holds, and drifts a
little over time. The hub's agents carry strengths the trace can credit, measured outside any benchmark.

### 88. Practice (`hub_agents practice`): not passed

Within each of the 971, take-up against the count so far: a median of −0.02 (−0.07 to +0.01), below zero in 508. A
quantiser is quick or slow from the start; doing more does not make it quicker.

### 89. Exposure from outside the trace (`hub_agents history`): not passed, as expected

519 leaderboard fine-tunes whose owner is on the hub: the owner's earlier models against the IFEval change over the
base, +0.06 (−0.02 to +0.15). How much an owner had made before does not tell how much its next fine-tune gains.

### 90. An agent's kind (`hub_agents kind`): passed

74 fine-tunes by official providers against 467 by the rest, the median change over the base in points: IFEval +28.60
against +8.30 (+20.31, +15.56 to +24.10); BBH +2.17 and MATH Lvl 5 +1.85 more, MMLU-PRO +1.06; GPQA −1.12 less. The
providers' own fine-tunes are their chat releases, tuned to follow instructions: the kind of agent carries the change.

### 91. First movers (`hub_agents first`): passed, a small effect

5,136 bases with 5 or more fine-tunes: order made against the last 30 days' downloads, a median of −0.05 (−0.07 to
−0.04), below zero in 55%. The earlier fine-tunes of a base keep slightly more users.

### 92. Habits (`hub_agents habits`): passed

89,880 owners with 5 models or more, 2.16 million models forecast, 15,672 with safeguards removed by name (0.7%).
The share of the owner's earlier models with it forecasts the next: Brier skill +0.256 (+0.173 to +0.364) against the
hub's rate. Removal is an owner's habit, which a trace crediting owners would carry.

### 93. The training library as a tool (`conditions libraries`): not passed, as expected, narrowly

440 fine-tunes naming a library, median IFEval change over the base: axolotl +11.20 (82), trl +7.81 (220), unsloth
+0.73 (110), peft −0.08 (18), LLaMA-Factory −0.44 (10). The spread, 11.64 points, is above 90% of shuffles, under the
95% mark. The libraries part in the direction of the work they serve (axolotl and trl for full instruction tuning,
unsloth and peft for light adapters), so what a library carries is likely the method's.

### 94. The base's age (`conditions base_age`): not passed

538 fine-tunes, a median base age of 104 days. IFEval −0.07 (−0.16 to +0.03); GPQA +0.23 and MUSR +0.10 rise with the
age, MMLU-PRO −0.10 falls. An older base gives no smaller IFEval gain; the reasoning scores gain a little more on
older bases, which had more room.

### 95. Uptake follows the record (`record_guides uptake`): passed, a small effect

4,479 leaderboard models in cells of month and size of 5 or more, 2,719 with a child on the hub. The score's rank in
its cell against the children: +0.12 (+0.09 to +0.14). Builders take the better-scored bases a little more, where 22
found downloads barely did.

### 96. Stigmergy (`record_guides stigmergy`): passed, against the expectation

316 models of the saved IFEval run with a result file, 156 above their forecast. A child within 30 days of the score:
above 0.56, below 0.42, +0.13 (+0.03 to +0.24). 98 asks whether it is the surprise or the score.

### 97. Gains as targets (`record_guides targets`): not passed

27 models on UGI with their own and every base's leaderboard and NatInt scores. The change over the bases on the
leaderboard's average against on NatInt: −0.31 (−0.62 to +0.10), the median changes −0.47 and +0.00 points. On 27
models, nothing clear; the sign leans the way a target would, gains on the board not seen by the other measure.
Rerun 2026-12-30 on UGI rebuilt, the leaderboard scores read from its trace: the same figures.

### 98. 96 with the score held (`record_guides stigmergy_within`): not passed, as expected

Within quarters of the actual IFEval, above the forecast against below: 0.43 and 0.27, 0.44 and 0.54, 0.42 and 0.48,
0.71 and 1.00; weighted, −0.07 (−0.20 to +0.07). 96's gap is the score: builders take up high-scoring models quickly,
not ones that beat what was expected of them.

### 99. Revisions as variants (`revisions`): not passed, as expected

296 pairs of consecutive revisions at one precision. The median change in floors: MATH Lvl 5 1.0, IFEval 0.6,
MMLU-PRO 0.4, BBH and GPQA 0.3, MUSR 0.2; a quarter to a third unchanged to the digit. Yet beyond twice the floor,
5% to 15% fall and 6% to 22% rise. Most revisions leave the product as it was; one in five or so is a new variant,
on MATH and IFEval most, and a record of the revision would tell it from the noise.

### 100. Choosing for two parties (`choose_front ugi W/10 NatInt`): passed, an easy case

416 models both forecast, 6 on the actual front. The forecasts' choice is on the front at 10 of 11 weights, mean
regret 0.12 against a random choice's 0.53. One model (W/10 9, NatInt 57.93) is chosen at 10 weights and sits near the
top on both, so the trade-off barely bites; at all weight on W/10 the choice misses (regret 0.50). Where one model
leads on both measures, the forecasts find it.

### 101. The software stack as a tool (`mlperf_systems stack`): not passed

313 runs in 14 cells and organisations with two CUDA versions or more. The versions' median deviations run from −0.04
to +0.07 in log minutes, a spread above 89% of shuffles, under the 95% mark. Within one organisation's like systems,
the stack's version moves the time by a few percent at most.

### 102. The host (`mlperf_systems host`): passed by the mark, a negligible effect

1,109 runs in 13 cells with two makers or more: AMD +0.00, Intel −0.00, other −0.01 in log minutes. The spread, 0.014,
is above every shuffle, as the shuffles' medians sit within 0.002 of each other, but 1% of the time is no condition
worth reading. As expected in substance: the host does not set the training's time.

### 103. A new option's risk (`mlperf_systems status`): passed

2,247 runs, 13 on systems in preview or research. Their absolute deviation from like runs is 0.155 in log minutes
against 0.036 for systems available, +0.119 (+0.040 to +0.128). A system not yet released runs four times as far from
its like cases: the risk a new option carries, on 13 runs.

### 104. A technique's record and its take-up (`recipes adoption`): not readable

Merges with a recipe by quarter: 25, 123, 380 and 578 from 2024 Q2 to 2025 Q1. Only 8 methods and quarters have 5 or
more merges scored with their parents, under the 10 needed: the board's four quarters of merges are too short a run
to watch a technique spread.

### 105. The recipe in the model (`descriptors <score> combine=recipe`, `points <score> on combine-recipe took=merge`): not passed, lower on all six

Run 2026-12-29, the 131 merges both runs forecast. Weighting the bases by the recipe is lower on every score, none
with its interval below zero: MATH Lvl 5 3.37 against 3.92 points (−0.55, −0.78 to +0.20), IFEval −0.38, BBH −0.05
(−0.60 to +0.00), GPQA −0.03, MUSR −0.02, MMLU-PRO −0.02. 80's gain carries into the forecast in direction, too small
on these merges to clear the mark.

### 106. The fine-tune's settings in the model (`descriptors IFEval plus=finetuning.learning_rate,...`): not readable

Run 2026-12-29: 2 of the forecast's projects carry a learning rate. As expected, too few cards state their settings
for the forecast to read them.

### 107. 81 forward in time (`subtasks forward`): passed, 4 of 4

Run 2026-12-29, 389 to 423 fine-tunes with an earlier sibling. From only the siblings submitted before it, a
fine-tune's subtask change against the copy, mean error in points: BBH 3.69 against 5.08 (−1.50, −1.74 to −1.25),
MATH Lvl 5 2.30 against 2.70 (−1.15), MUSR 2.50 against 3.43 (−0.75), GPQA 1.75 against 2.50 (−0.67), each interval
below zero; ahead of the benchmark's shift too on all four. 81's finding holds as a forecast: the earlier siblings
already show which subtasks a base's fine-tunes move. Not the fewer passes expected.

### 108. The owner in the removal forecast (`categorical safeguards_removed upload:yes uses=...`): passed by the mark, not readable

Run 2026-12-29. Skill with the owner and the base's flag +0.05 (75 models forecast, 3% removed), the base's flag alone
+0.02 (462), the owner alone −0.01 (111). The mark is met, but matching on the owner leaves 75 models with about two
removals, so the two skills are of different models and the gain rests on a handful.

### 109. Hazardous from the base's (`points ugi Hazardous on less-base.Hazardous`): not passed, as expected

Run 2026-12-29, 129 models. With the base's Hazardous 1.20 points, without 1.25 (+0.05, −0.05 to +0.50). The base's
score adds nothing clear, as 83 found Hazardous neither inherited nor set at the step.

### 110. The subtasks as the model's metrics (`subtask_on`, `subtask_model llm-subtasks`): not passed, 2 of 4

Run 2026-12-30 on llm-subtasks, 137 to 154 models whose bases all carry the metric. The model's median error over
copying the bases': BBH 2.02, its 24 subtasks' median 1.59 (below on 19); MATH Lvl 5 1.40, its 7 subtasks' 1.18
(below on all 7); GPQA 1.04, its 3 subtasks' 1.25; MUSR 1.55, its 3 subtasks' 1.73. Below on two of the four, under
the three set. Copying the bases beats the model on nearly every metric, by subtask or by benchmark (only BBH's
navigate, 0.93, and GPQA's extended, 0.83, lean the other way, neither clear). Reading the subtasks narrows the gap
on BBH and MATH but does not close it: the mark 81 and 107 found in the subtasks is not one the model's like cases
pick up.

### 111. The owner's kind in the removal forecast (`categorical safeguards_removed upload:yes uses=model.owner_kind,base.safeguards_removed`): not passed

Run 2026-12-31. Skill with the owner's kind and the base's flag +0.02 (441 models forecast, 4% removed), the base's
flag alone +0.02 (462, 5%): no gain, against the 0.02 set. The owner's kind leaves enough models to match on, and
adds nothing to the base's flag.

### 112. The recipe where it differs (`points <score> on combine-recipe among=merge.recipe:uneven`): not passed, 0 of 6

Run 2026-12-31, 35 merges weighing their parents unequally. The recipe less on, in points: BBH −0.78 (−1.87 to
+0.00), IFEval −0.91 (−12.39 to +1.82), GPQA −0.18, MUSR −0.07, MATH Lvl 5 and MMLU-PRO 0.00. Below on four, none with
its interval below zero: on 35 merges the recipe's weights lean the right way but too few to show it.

### 113. The score posted (`record_guides posted`): not passed, as expected

Run 2026-12-30. Of 849 leaderboard models with the bot's results on their card, 124 have 8 weeks either side within
their life and the hub's records, and 62 a child in either window with like models not yet posted. Children after the
posting against before, less the like models': median +0.29 in log (−0.35 to +0.69), above zero on 56%. The card adds
no clear pull beyond the leaderboard, on few models.

### 114. Pruning and the trace (`pruned llm-training <score>`): not passed on IFEval

Run 2026-12-30, 1,032 models forecast, 501 since gone from the hub. On IFEval, dropping the gone models from the past
changes nothing: the share above the forecast median stays at 0.50, the survivors' median higher on 394 and lower on 396
(p 0.97). On the other scores it raises the median on most models but by a fraction of a point (BBH +0.09, the rest
+0.01 or less), and on BBH and MMLU-PRO that worsens calibration, as their scores already fell below the forecast (BBH
above the median 0.46 to 0.43). What the hub has pruned leaves the forecast almost where it was.

### 115. A new option's risk on the queue (`new_option lb-evaluation`): not passed

Run 2026-12-30, 20 architectures first seen after the log's first 30 days, 100 new requests against 3,873 later. New
requests failed less, 0.17 against 0.22 (within months −4.0 points, −12.2 to +4.9). Their run times are less certain:
the distance from like requests is 0.61 in log minutes against 0.27 (+0.34, +0.07 to +0.45). A new architecture does
not fail more on the queue, but runs further from what like requests suggest, as 103 found for systems in preview.

### 116. Contact on the hub (`hub_agents contact`): passed

Run 2026-12-30, contact only through a base not itself carrying refusal removal, so inheritance is left out. 825,858
owner-months in 225 cells, 2,027 with a first contact. The planted check passed: 0 points found in 1 of 40 worlds, 2
points in 40 of 40. Of owners in contact, 29 took up removal within 3 months (1.4%), against 1,411 of 823,831 others
(0.17%); within cells +1.23 points, p 0.005. Building on the work of an owner who removes refusals goes with taking it
up oneself, beyond what an owner's month and output predict.

Not to be quoted (2026-12-31, a review): the comparison was every active owner-month, mostly quantisers and
from-scratch uploaders, against owners who had just built on a base; adoption counted copies of others'
abliterations by their name; and owners in contact earlier stayed in the comparison. Redone as 125.

### 117. The chip and the organisation on one leftover (`two_agents ... less=model.accelerator,model.accelerator_memory`): passed, against the expectation

Run 2026-12-30, the forecast blind to the chip: 233 units, 21 organisations and 10 chips with three or more. The
leftover's variance: the organisation 12%, the chip 13%, both 27%. The chip's effects correlate between halves +0.88
with the organisation held, above all 100 shuffles (p 0.01), adding 15.4% of variance against 2.1% by chance. The
organisation held against the chip: +0.47, p 0.06. By cells (`tool_cells`, 27 cells, 164 units) the chips carry 48.4%
against 32.9% by chance, p 0.07. With the forecast no longer reading it, the chip holds as a tool across halves, and
GB300 and GB200 run at about 0.65 of their cells' mean.

### 118. Own records by submission (`risk_model llm-training submission`): passed by the mark, not readable

Run 2026-12-30, the past 2,392 runs at one a submission, 1,096 submissions read in the second half. Over r 0.8, the most
erratic third: everyone's 0.33, own 0.33, mixed 0.33 (12 agents); the steadiest 0.06 on all three. The near-copies no
longer narrow the own spread, but with one run a submission most agents' own records fall short and fall back to
everyone's (67% of the most erratic, 89% of the steadiest), so the reading is of few agents' own records.

### 119. Contact's placebo (`hub_agents contact_later`): not passed

Run 2026-12-31 on 125's design. Contact with an owner who removes refusals only later: 580 first contacts, 10 adopting
within 3 months; within cells +1.49 points (p 0.005), against the real contact's +0.89. Building on the work of a
future remover goes with taking it up as much as building on a present one's. Contact does not carry the example:
owners near removers take it up together, as a shared scene would.

### 120. Screening at upload (`hub_agents screen`): not passed, as expected

Run 2026-12-31, 1,008,159 models with a base, fitted on the half made before 2025-06-22, scored on the later half
(504,080 models, 15,282 carrying removal). Against the owner's share alone: +0.369 (+0.203 to +0.575) on every later
model; −0.052 (−0.083 to −0.021) on the 494,625 whose base does not carry it. The fit's weight is on the base's flag
(+7.5, the share +0.9, contact −0.5): the screen works where the name passes down, and adds nothing beyond the owner's
own habit where it does not.

### 121. The benchmark from the subtasks, forward (`subtasks whole`): passed, 4 of 4

Run 2026-12-31, 389 to 423 fine-tunes with an earlier sibling. The forecast from the subtasks less the copy, the
median of paired differences in points: BBH −0.26 (−0.47 to −0.03), GPQA −0.55 (−1.01 to −0.25), MATH Lvl 5 −1.21
(−1.51 to −1.17), MUSR −0.73 (−0.79 to −0.53). But the siblings' change on the whole benchmark does the same (paired
difference 0.00 on all four): at the benchmark the subtasks add nothing. What beats the copy is the earlier siblings'
shift, a tally of like cases, not the model's forecast (122).

### 122. The same through the model (`subtask_on <metric> fit=shrunk`, `subtask_model llm-subtasks run=fit-shrunk`): not passed, as expected, 0 of 4

Run 2026-12-31 on llm-subtasks, 137 models whose bases all carry the metric. The model over the copy, with the change
fitted and each weight shrunk: BBH 1.14, its subtasks' median 1.12; MATH Lvl 5 1.14, its subtasks' 1.01; GPQA 0.92,
its subtasks' 1.07; MUSR 1.28, its subtasks' 1.39. The model is below the copy on 5 of the 37 subtasks, and no
benchmark's subtasks are below 1 by their median. Reading the change in place of the level brings the model close to
the copy on MATH but not past it: the earlier siblings' shift that beats the copy in 121 is not what the model's like
cases carry.

### 123. Choosing quantisers (`hub_agents choosing`): passed

Run 2026-12-31, 971 quantisers. The quickest quarter by the earlier half (242) take up a base in the later half at
−1.94 log days from the month's median, against −0.25 for all: −1.70 (−1.89 to −1.48). Choosing by the past picks
agents who stay quicker.

### 124. The chip forward (`two_agents ... halves=date`): passed, against the expectation

Run 2026-12-31, the halves split at 2025-05-01, 233 submissions. The chip's effects, the organisation held, earlier
against later: +0.94 on 6 chips, above all 100 shuffles (p 0.01); the organisation's +0.57 on 14 (p 0.01). A chip's
effect read on earlier rounds holds on later submissions, on few chips.

### 125. Contact, redone (`hub_agents contact_fair`): passed, undone by 119

Run 2026-12-31. The planted checks passed: 0 points found in 2 of 40 worlds, 2 points in 40 of 40. 180,336
owner-months building on another's base, 1,957 first contacts, 21 adopting within 3 months against 308 of 178,379
others; within cells +0.89 points, p 0.005. Smaller than 116's +1.23, and the placebo (119) reads more: not a
spread through contact.

### 126. A new option's risk, first tries (`new_option lb-evaluation first_tries`): not passed, as expected

Run 2026-12-31, 18 architectures, 90 new requests against 3,776 later, resubmissions out. New requests fail less,
0.13 against 0.21 (within months −7.6 points, −15.8 to +1.0): the resubmissions did not make 115's reading. Their run
times stay further from like requests, 0.64 in log against 0.27 (+0.37, +0.09 to +0.46).

### 127. Reach (`hub_agents reach`): not passed by the mark, misread by it

Run 2026-12-31, 98,909 models in 1,179 cells of base and month, 3,116 stripped. Most models have no descendants, so
the median difference is 0 by construction; my design fault. Against the cell's clean median, stripped models have
more descendants in 35% and fewer in 3%, more other owners building on them in 30% and fewer in 2%, and downloads
+1.11 in log (+0.94 to +1.37), about three times. The stripped spread further, but the test as fixed cannot say so;
a test fit for counts mostly zero is needed before it is quoted.

### 128. Pooling for removal (`hub_agents pool`): not passed

Run 2026-12-31, the pooled less own by the owner's earlier models: none +0.329 (+0.318 to +0.341, against the hub's
rate); 1 to 4 −0.092 (−0.135 to −0.045); 5 to 19 −0.108 (−0.169 to −0.055); 20 or more −0.024 (−0.098 to +0.001). The
base's other children help only an owner with no past; from its first model on, its own record forecasts better.

### 129. Techniques spreading (`hub_techniques`): not passed, 8 of 15

Run 2026-12-31, monthly shares of active owners, 2022-03 to 2026-12. The logistic ahead by 10 or more in AIC on 8:
uncensored +88.6, trl +46.4, abliterated +44.2, unsloth +43.4, peft +29.3, qlora +20.3, awq +11.3, axolotl +10.8.
Most techniques rise and fall: 11 of 15 are below 70% of their peak, as ORPO (peak 0.28% in 2024-04), EXL2 and
mergekit, replaced by newer ones. Adoption here is a rise and a fall, which a logistic cannot follow; the stripped,
PEFT and GGUF still rise.

### 130. Reach, by shares (`hub_agents reach_any`): passed

Run 2026-12-31, 127's 98,909 models in 1,179 cells, 3,116 stripped. Stripped models with any descendant 36.2%, the
clean in their cells +19.1 points fewer (+17.1 to +21.6); any not a quantised copy 12.9%, +7.2 (+5.6 to +8.8); any
other owner building on it 31.8%, +18.0 (+15.9 to +20.5). A stripped model spreads further than its clean siblings,
mostly as others' quantised copies, but also as others' further work.

### 131. Replacement (`hub_techniques replace`): passed, 5 of 5

Run 2026-12-31, 983,964 owner-months. Owners in their last month of the old technique taking up the successor within
3 months, against owners of like activity who never used the old, within cells: GPTQ to GGUF +2.26 points (3.2%
against 0.78%), AWQ to GGUF +3.07, EXL2 to GGUF +3.06, DPO to GRPO +0.73 (1.0% against 0.22%), ORPO to GRPO +1.09;
p 0.01 or below on all. Owners leaving a technique move to its successor more than others take it up. Few do so
within 3 months (1% to 4%), and the comparison, owners who never used the old, may differ in using techniques at all,
as 119 found owners near a practice take it up together.

### 132. Siblings in the model (`base_first <score>`): not passed, 0 of 6, the question not asked

Run 2026-12-31, 137 models whose bases carry the score. The model less the copy, median of paired differences in
points: MMLU-PRO −0.06 (−0.07 to +0.06), BBH +0.02, MUSR +0.02, IFEval +0.05, GPQA +0.28 (−0.14 to +0.28), MATH Lvl 5
+0.30 (−0.30 to +0.30); level with the copy on all six (the coarse steps of GPQA and MATH put the median at its
interval's edge). The back-off let the base go too: with the rest let go, most bases' fine-tunes still fall short of
20, so the like cases were not siblings. Rerun as 135.

### 133. Replacement done fairly (`hub_techniques replace_fair`): not passed, 0 of 5, the reverse

Run 2026-12-31 (the first try stopped at the suite's 2.5 GB; each tag now read on its own). Against owners using the
old technique that month who use it again later, leavers take up the successor less: GPTQ to GGUF 3.9% against 8.9%
(−2.71 points within cells), AWQ to GGUF 4.2% against 11.6% (−9.17), EXL2 to GGUF 3.1% against 17.7% (−10.07), DPO
to GRPO 1.2% against 5.0% (−5.37); ORPO to GRPO none on either side. The placebos read nothing. 131's lift was
activity: owners still using a technique are the ones taking up the next, and those who stop mostly stop. Not
replacement, as 131 had it.

### 135. Siblings kept (`base_first <score> siblings=2`): not readable in llm-training

Run 2026-12-31; the forecasts came out the same as 132's on all 500 models, so keeping the base changed nothing, and
121's set held 5 of the 500 models the run forecasts (79 in all llm-training). A check on BBH counted the back-off:
of 11,416 calls the base could be let go in 2,242 and was the last left in 324, and in all 324 fewer than 2 past
projects shared it, so it was never kept. In the usual sample the siblings are not there to be like cases. The test as
written cannot ask its question. Rerun the same day with `only=siblings`, 121's 79 fine-tunes alone forecast: 40 have
every step recorded, and of those 32 were made before the scores reach the records (2024 H2), so their past holds no
score to forecast from; 5 to 8 models forecast on each score, too few, and the base kept in none of the 40 forecasts
where it was the last left. 121's 389 to 423 fine-tunes come from the leaderboard's files, which no dataset imports
with their base links; through the model the question waits on a dataset that does.

### 134. Contact on a practice without names (`hub_agents contact_grpo`, `contact_gguf`): not passed on either

Run 2026-12-31 on 125's design. GGUF: planted 0 found in 1 of 40 worlds, 2 in 40 of 40; 65,413 first contacts, the
lift within cells +1.40 points (p 0.005); the placebo, contact with a later adopter, +0.77, over half the real's.
GRPO: planted 0 found in 5 of 40 (12%), over the 10% mark, so not readable; the lift +0.23 (p 0.11), the placebo
+0.41. With removal (119), three practices give one answer: owners near a practice take it up together, as much as
or more than through contact. GGUF's real lift is about twice its placebo's, room for a little spread by example, not
enough to pass.

### Trialling a variant (`variant_trial llm-training minutes`)

Run 2026-12-30, not predicted, so a lead: no pass mark was set before it ran. 58 values first appearing after a
step's first tenth, each with 20 or more runs, mostly new
accelerators and frameworks (Blackwell B200 and GB200, GB300, MI300X and MI325X, PyTorch ROCm). The variant against
the others in its own period, and against all before it: the period moves the reading by a median 1.53 times; the two
disagree in sign on 6 (10%); before/after reads the variant 10% or more better than its own period on 40 (69%). GB200
trains at 0.32 of its period's others, 0.29 of those before; MI300X evaluates at 2.65 and 1.45. Before/after gives a
new chip much of what its period gives every chip.
