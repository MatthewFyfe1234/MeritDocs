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

On 349 later steps the network 29% against the model's 27% (+1.9 points, −5.7 to +4.5); with the agent as an input
44% (+17.1, +10.1 to +20.2). A new option's records added (Merge, 698 past projects): trained again it moves 0.08, 28%
to 25%; trained on the new records only it moves 0.31, to 45%; the model does not move.

On the scores (`neural metric=IFEval`, `MMLU-PRO`, the model backing off to 20 like cases), 1,500 later steps: the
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

Whether a base's recorded scores inform the scores of the models made from it: each benchmark forecast with the base's id left out, with the base's own score on that benchmark (where evaluated by the day the model was submitted) and without, on the 201 models both forecast, in points (points), with and without the score, a merge's bases averaged: IFEval 13.7 / 13.9, BBH 10.4 / 11.8, GPQA 4.7 / 4.0, MMLU-PRO 7.9 / 10.1, MUSR 4.6 / 5.5, MATH Lvl 5 10.9 / 11.1. On MMLU-PRO the score brings the forecast 2.2 points closer (0.05 to 4.0), on BBH 1.4 (−1.4 to +3.2), little elsewhere, GPQA 0.7 further; summing a merge's bases, as before, MMLU-PRO had gained 1.1 with its interval across zero. The forecasts are narrower with it, the over at r 0.8 0.34 to 0.60 against 0.24 to 0.59. Yet the scores bear strongly (base_scores, 1,863 models with a base scored by their submission, of 2,339 naming one): a base's score ranks with its model's at +0.55 on IFEval to +0.87 on MMLU-PRO, a model scoring a median within 0.12 points of its base. So the data holds what the claim needs, and with exact matching the forecast uses little of it: a model has too few like cases for the score to scale (RESULTS.md, The scores). Backing off to 20 like cases (RESULTS.md, Backing off), on the 346 models every run forecast, without the score against with it, in points: BBH 10.0 / 2.8 (+7.2, +6.3 to +9.2), MMLU-PRO 11.0 / 2.9 (+8.1, +6.7 to +9.1), MATH Lvl 5 8.5 / 3.6 (+4.9, +3.8 to +6.8), MUSR 3.9 / 2.8 (+1.1, +0.7 to +1.6), GPQA 2.9 / 1.9 (+1.0, +0.5 to +1.5), IFEval 15.1 / 15.5 (−0.4, −2.4 to +2.8). The over at r 0.8 falls with it on every score, IFEval's from 0.49 to 0.26. With like cases enough, the base's score carries nearly all of the back-off's gain on five of the six: a material's recorded results inform the work done with it. IFEval, which ranks least with its base (+0.55), is the exception.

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
