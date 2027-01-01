# LLM production: forecasting results

Minutes, on the LLM production master (RATIONALE.md): MLPerf's 2,247 runs (Initialise, Train, Evaluate) and the hub's 3,503 timed Uploads (the repository's lifetime, from its creation to its last commit before submission, not the work), of 6,732 projects; a hub model is whole where every step it necessitates is recorded (2,291). Forward folds unless said; 500 projects tested, half of them hub models. Typical error: the median of |actual - forecast| / forecast at r 0.5. Over: the share over the forecast at r 0.8, nominally 0.20. The outcome: a hub model in the bottom quarter of the six benchmarks' average among the models of its year, so that it reads quality for the time, not age. Rerun 2026-12-30 and 31 on the build without the subtasks (moved to llm-subtasks); outputs in prospectingclaude/. The tests for the SNN paper are in SNN.md.

## Whole project

The base's id no longer read (since the rebuild of 2026-12-23, as it left few models forecast), the model forecasts 200 of the 500 (evaluation), at 58% against the baseline's 48% on the 142 both forecast (ratio error 111% against 72%, closer on 51, further on 66, p 0.20), over 0.27 and 0.29; before the builds of 2026-12-29 and 30, 218, at 23% against 22%. The rise is mostly the mix: 56 of the 142 are the hub's, at Upload's 100% either way, against 26 of 135 before. MLPerf's runs: 86 of 196 forecast, at 19% against 18% (before, 109 of 247 at 15% both); Train 17% against the plain median's 53%. MLPerf's coverage is unchanged, 44% both times, and the same on the runs both samples hold: the sample holds fewer of its runs, as more hub models now have every step recorded. The runs left unforecast (110) are those no run of an earlier round matches on every categorical value, and the baseline misses the same ones: 53 bring an accelerator not run before, 23 a new benchmark's corpus or optimiser, 2 a new framework, 32 a new combination of values seen before; 85 of the 86 forecast have an earlier exact match. The forecast reads no tools, so the accelerator made a tool (2026-12-30) moves none of this. With the fallback, 496 of 500 are forecast, the same on the 142 (fit_variants; the 3 only it forecasts 1,109%); recency 108% against 111% in ratio error. On the 142 (proper_scores): log error 0.66 against the baseline's 0.52 (+0.002 to +0.490), pinball 1.20 against 1.25, the over level. A regression on the same descriptors forecasts 490: on the 142 66% against the model's 58%, on the 200 both forecast 93% against 92%, level (flat_baseline). Against the span from first start to last end the model is 97%, the baseline 53% (calendar_span): the hub's models, whose steps do not run end to end, are further from the span.

### The descriptors

Off, the model forecasts 496 at 90%, the plain median's error; on the 200 the model forecasts with them, 92% both ways, the over 0.27 with them against 0.04 off (descriptors). Leave-one-out with a submission's runs left out together (ladder, 388 forecast by every rung): the whole 88%, the steps 83%, with the descriptors 78% (−5.5 points, −17.0 to +4.7), against the whole with the descriptors 42% (+35.7, +18.9 to +45.3). The month takes it to 72%, the agent to 63% (−9.1, −19.4 to +6.5), neither clear. Before the rebuild, on 212 mostly MLPerf runs, the steps with the descriptors were 19%; the hub's models now in the sample are forecast whole far better than by their steps. Leaving out one run at a time had given 7% with the descriptors, read from the run's siblings in its submission, which differ only by seed. Their cost is coverage: a model is forecast only when its like cases exist. Coupled with each other (coupled): the organisation with the owner (Cramér's V 0.90), the sender (0.83), the batch size (0.79) and framework (0.69); the month with the sequence length (0.62) and size (0.50).

### Calibration

- The over is 0.27 against the nominal 0.20, the baseline's 0.29. A floor of 20 past projects for the baseline takes it from 50% to 70%, the over 0.30 to 0.17 (baseline_floor).
- From the root alone (at_start, 53 projects every forecast covers): the model 58%, the baseline 68%, the over 0.13 and 0.17 at r 0.8.
- The past limited to projects settled by each fold (settled, 43 projects): the model 24% against the baseline's 24%, further on 30 of 43 (p 0.014), over 0.20 and 0.17.
- A run's steps' errors go together (claims, 215 MLPerf runs: ICC +0.77). A warning at half the steps done is raised for 46%, followed by an overrun in 53%, catching 72% of overruns; the 20 already past left out, 44% and 71%.
- The run's own record so far (own_record, MLPerf): after one step done the model 14%, its record fitted 15% (the model closer in 337 of 529); after two, the most recent record fitted 19% against the model's 19% (closer in 544 of 983, p 0.001).
- Below zero: 9% of step samples, no project total (negative_samples).

### Upload's two modes

Without descriptors Upload's errors fall in two modes (modality): 38% of records a median of 8 minutes, the rest about 5,000. The descriptors tell the two apart (Cramér's V 0.32, shuffles 0.00) and leave one mode, but on 175 of 400. Train's are the same, 11% of records against the rest, told apart by the descriptors. No optional node improves any step's forecast by 2 points or more (node_presence).

### The scores

With every descriptor, only 13 models are forecast whole (7 scored), as the base's id is sparse; with it left out, 201 to 226, most with no like case or one in their fold's past, so the forecast matches on five or six categorical values and nothing scales it (the planted effect, below). The model backs off to 20 like cases since 2026-12-23 (Backing off). Ratios break near zero (MATH Lvl 5, where many models score little), so the scores are read in points, a merge's bases' scores averaged.

A planted effect read back (planted_score, IFEval, +5 points; rerun 2026-12-31 with the back-off): planted on a categorical value (the chat template), the model's forecasts for those models rise by +5.00 and the rest's by +3.84, as backing off mixes the two in one pool; the baseline's +5.00 and 0.00. Planted on a number (14 billion parameters or more), the model's rise by a median 0.73, the rest's −0.24; the baseline's 0.35. The numbers are read (numeric_trace): the fit keeps the size, and where a model's like cases mix sizes its forecast moves (a model with 143 like cases, 82 of them planted, by +3.8). But in its fold's past most models have no like case or one, matched on five or six categorical values, so nothing scales them and the median moves none. On MLPerf's minutes both plants are read, +5.0% for PyTorch and +5.0% for 512 accelerators or more, the rest 0.0%. The hub's limit is too few like cases, not the reading of numbers.

Safeguards removed (without), IFEval, the base's id left out of both arms so that most models are forecast: on the 322 both forecast, 35% with the flag and 34% without, over 0.45 both. The flag adds nothing to the forecast. What removing safeguards costs in scores (safeguards_cost, 256 flagged, flagged less unflagged within like cases, in points): with the size alone held, flagged models score higher, IFEval +9.5 (+2.3 to +18.2) and MATH Lvl 5 +4.6 (+2.5 to +7.2); with the base, size and uploader held (19 groups, 34 flagged models) every score within ±2 points, the intervals across zero (IFEval −1.2, −9.4 to +6.7). The apparent gain is who removes safeguards and from which base; no cost or gain shows once they are held, on few groups.

### Backing off to enough like cases

Each score forecast with every descriptor, where a step has fewer than k like cases the categorical descriptor the fewest past models share left out, one at a time, until k match (descriptors backoff; since 2026-12-23 the model's own for the six scores, dataset.json's like cases, its results the same): 316 of 500 models forecast (rerun 2026-12-31). Whole project, k 5 / 10 / 20 against no descriptor: IFEval 32 / 28 / 25% against 40%, BBH 18 / 14 / 11% against 39%, GPQA 51 / 36 / 35% against 63%, MMLU-PRO 21 / 18 / 14% against 53%, MUSR 35 / 30 / 27% against 36%, MATH Lvl 5 37 / 30 / 31% against 100%. The over at r 0.8 is 0.36 to 0.51 at k 5, 0.17 to 0.42 at k 20. Against the baseline, on the 144 both forecast, k 20: IFEval 20% against 32%, BBH 8% against 22%, GPQA 33% against 65%, MMLU-PRO 10% against 21%, MUSR 27% against 40%, MATH Lvl 5 25% against 66%: the model ahead on all six, IFEval now among them.

In points, on the 316 every run forecast (points), k 20 against no descriptor: IFEval 11.8 / 17.2 (−5.4, −7.9 to −3.2), BBH 3.1 / 10.5 (−7.4, −9.3 to −5.8), GPQA 1.8 / 3.2 (−1.4), MMLU-PRO 3.7 / 11.6 (−7.9, −9.7 to −5.4), MUSR 2.4 / 3.7 (−1.3), MATH Lvl 5 4.2 / 6.7 (−2.5, −4.3 to −1.9). Step against whole, in points on the 144 both forecast (step_vs_whole, model | baseline): BBH 2.5 | 7.8, MMLU-PRO 2.2 | 5.0, GPQA 1.6 | 3.4, MATH Lvl 5 3.8 | 7.6, MUSR 2.3 | 3.8, IFEval 10.0 | 13.4; before the back-off the model trailed on all three run (IFEval 13.4 | 9.6, MMLU-PRO 6.9 | 5.8, MATH Lvl 5 7.5 | 5.3). The model leads on fine-tunes (MMLU-PRO 4.0 | 7.1), merges (1.1 | 3.1) and the 53 whose base carries no score (4.7 | 6.6), and trails on the 6 trained from scratch (2.9 | 0.9). IFEval now gains too. Most of the gain is the base's score (SNN.md, A material's results).

Against copying the base (step_vs_whole copy, 137 models whose bases all carry the score, median error in points): the child scoring its bases' mean beats the model on every score, BBH 1.15 against 2.31 (+1.17, +0.47 to +1.57), MMLU-PRO 1.46 against 1.95 (+0.49, +0.05 to +1.32), MATH Lvl 5 3.10 against 4.35 (+1.25, −0.26 to +2.13), GPQA 1.34 against 1.40, MUSR 1.47 against 2.29, IFEval 10.12 against 11.31. The model reading the base's score alone does no better (BBH 1.75, MMLU-PRO 1.29). The copy plus the median shift of earlier children made the same way is worse than the copy on four scores (IFEval 17.30); the model beats it on IFEval (−5.98, −7.71 to −0.36). Not passed (the model below both rivals on BBH, MMLU-PRO and MATH Lvl 5). Merges sit closest to their bases (copy 0.7 to 2.6 points) and the model trails there too. On the models more than 2 points from their bases, a split by the outcome that fails the copy by construction, the two are level on BBH (+0.54, −0.89 to +1.83) and MATH Lvl 5 (−1.22, −2.95 to +1.32), the copy ahead on MMLU-PRO (+3.02). The precision splits none of the 137. The back-off's gain is the model moving towards the copy, not past it: the base's recorded score is what forecasts a model, and copying it is the better use of it. Why (numeric_trace copy, 12 models): reading the base's score alone, the fit is one line over the past models, its slope pulled below 1 by the few children far from their base, and the spread about the line resampled alike at every score, so the forecast cannot sit on the base where most children do (median error 0.75 against the copy's 0.26 on BBH, 0.47 against 0.19 on MMLU-PRO).

The score carried from the base (step_vs_whole copy carried, a test, not the master): each past model's record its change from its bases' mean, the change forecast with every descriptor but the base's score, the base's score added back. Closer than the model on most scores (BBH 1.45 against 2.31, MMLU-PRO 1.81 against 1.95, MUSR 1.90 against 2.29, MATH Lvl 5 3.88 against 4.35), but not than the copy: BBH +0.31 (−0.14 to +0.74), MMLU-PRO +0.35 (−0.05 to +0.71), MATH Lvl 5 +0.78 (−0.26 to +1.72), IFEval +2.13, MUSR +0.43, GPQA +0.06. Not passed (closer than the copy, the interval below zero, on BBH, MMLU-PRO and MATH Lvl 5): a forecast change drawn from like cases scatters about zero where most changes are near none. The hub supports the claim, a material's recorded result informs the work done with it, and not the mechanism: the model's forecast does not use the record better than copying it.

The conventional techniques on top of it (fit_variants scores, k 20, the six scores; as is reproduces the runs above): none passes on any score (rerun 2026-12-31). Widen, ridge, robust and the clamp to 0–100 move the ratio error by under 1 point, intervals across zero; shrinking towards all the step's models, in place of backing off, is level in ratio error with a worse limit on BBH (pinball +0.016); the nearest like cases alone are worse (BBH +24.6 points, +17.8 to +29.7).

### Days and CO2

Days (the method's time from the base's release): with the descriptors the model forecasts 127 at 100%, off 164 at 99%, level with the plain median at each step (fine-tuning 95%, merging 100%); the baseline's error is infinite, as some values are zero. CO2 kg: on 55%, off 35% with the over at 0.08 (322 both): its two descriptors (size, precision) make it worse.

### Upload

Upload is 100% of the minutes left unexplained, its spread around the forecast 62.45 against 1.13 to 1.18 at MLPerf's steps (step_spread). Where forecast, it is 100% off against the plain median's 99%, 0.25 over at r 0.8 (two_contexts): the descriptors tell nothing of how long a model takes from creation to its last commit.

### The length of the past

Leave-one-out with a submission's runs kept out of its runs' past (learning_curve, rerun 2026-12-30), on the projects both forecast: 26% from 10 past projects, 40% from 100, 67% from 1,000, 63% from 3,000, against the baseline's 26%, 32%, 39% and 42%, over 0.25 against 0.36 at 3,000. The projects forecast change with the past's size: a larger past matches more hub models, at Upload's 100%, so the error rises with it, and the baseline, forecasting fewer of them, does better. Forward (learning_curve forward, the latest third from February 2025): 12% from 100 against 15%, 47% from 3,000 against 38%, over 0.19 against 0.31. Forward against each forecast from every other submission (window), by third: 100% both ways in the first two, where hub models dominate; 16% against 15% in the last (80 and 160 scored), level with the baseline. The window costs little.

On the scores (learning_curve metric=IFEval, MMLU-PRO, 222 models tested): the model forecasts nearly all from 30 past models, the baseline a sixth; on the models both forecast, MMLU-PRO the model ahead from 300 (14% against 17%; 3,000 9% against 11%); IFEval the baseline ahead to 1,000 (300: 21% against 15%), the model ahead from 3,000 (13% against 16%).

### Contexts

The organisation and the month (two_contexts): neither 92%, the organisation 91%, the month 90%, both 92%; the over 0.27 to 0.23. At each step the organisation takes Initialise from 41% to 38%; Upload stays at 100% every way. Tallied (tally, 76 projects): the hour 55% against its placebo's 72%, the weekday 50% against 64%, the month 57% against 64%: each context ahead of its placebo, on 76 projects.

### The steps together

Modelling the steps' correlation (correlated, rho 0.29, 983 MLPerf runs) leaves the error at 16% and the over at 0.31 to 0.30.

### The master

As built, 81% and 0.25 over on 115 projects (rerun 2026-12-30). Dropping 4 of the 8 reasoned arcs between steps leaves the error at 81%, the over 0.39 to 0.40; each job one step, 26% against 14% as built, 0.38 over, on 8 projects; each job's steps chained at random, 81% and 0.25 to 0.31 (master_sensitivity).

### The outcome

Cut over every model, the bottom quarter took 55% of 2023's models, 23% of 2024's and 22% of 2025's (trends): it read a model's age, as later models score higher. It is now cut within each year, 25% of every year, and the outcome tests rerun on it.

A method planted on the outcome (method_planted, 2,350 projects, 25% going badly; rerun 2026-12-30): at random, 10 points credited in 100%, the null read in 5%; given by the record, 10 points credited in only 12%, the null blamed in 8% (50% when the outcome read age); given by how hard the case ran, read against like cases and how it ran, 10 points in 100%, the null 5%. Passed held for how the case ran, not passed plain.

Rare harms (rare_harm, 78 organisations, a median of 7 past models): at the real rate (27%), everyone's models forecast an owner's no better than its own (+9.2, −11.9 to +36.6); as the harm is made rarer, everyone's do better, −9.0 at 2.6% (−16.1 to −2.4), −10.0 at 0.8%, which no organisation holds enough models to read alone.

### The methods' spread

By year, of the hub's 4,485 models (measure_diffusion): merging 0%, 8%, 31%, 58% from 2022 to 2025; fine-tuning 28%, 68%, 63%, 36%; continuing 3% to 1%; from scratch 69%, 20%, 5%, 5%. Merging takes over from fine-tuning among the models submitted to the leaderboard: 2025 holds only its last months, when submissions were crowded with merges, so this is the leaderboard's history, not the field's. Whether uploaders follow the others' lead: 9 agent-years, too few to read.

### What comes next

Which nodes a model selects next (next_nodes, 3,366 forecast): from its current selection, Brier skill +0.90 against the base rate, +0.91 with its descriptors. On the uncertain pairs (8,129) +0.94 and +0.95. Not a fault, but nothing to read: the uncertain node is Publication, which every hub method is followed by and no MLPerf run, so the current selection tells the source and the source tells the rest. Of 2,031 nodes selected after the cut, 1,770 are Publication.

### Demand and drift

- Starts a quarter (demand_steps): from the work under way, better than last year's count by −0.53 in log (−0.94 to −0.07): passed.
- Each step against its usual value by year (drift): 1910 times (2022), 12.7 (2023), 1.41 (2024), 0.87 (2025), the early hub uploads' long spans; against the forecast 1.00 every year.

### Progress at the forecast median

MLPerf runs still training at the forecast median, by third of their progress toward the target then (mlperf-progress.txt, 1,119 runs): 0.43, 0.39 and 0.41 over r 0.8. How far a run has come tells nothing more about whether it will run over.

### Stopping at r 0.8

Stopping every run still training at its r 0.8 (mlperf-stopping.txt, 2,247 runs) would have stopped 21% short of a target they reached, to save 1.3% of training minutes; only those below half their progress, 4% for 0.1%. Stopping on the forecast costs far more than it saves.

### The accelerator's spread

Two accelerators have 8 or more runs in both the earlier rounds and the later (mlperf-spread.txt): the spread of log actual over forecast 0.15 then 0.17 (H100), 0.12 then 0.14 (H200). Too few to read.

## Agents

- Agents read at MLPerf's Train and the hub's Upload. Upload's time is nearly all, but 84% of it is by agents with fewer than 10 Uploads; of what is left, 20% lies between agents (no shuffle as high), their order holding between halves (+0.56; room). Train: SNN.md 8.
- MLPerf's repeat runs of one submission count once in the agent tests below. Effects between halves (effects_hold): minutes +0.80 on 16 agents (p 0.020), the outcome +0.40 (p 0.069). Credit backwards needs two steps with 30 projects in each half and has one (credit_backwards).
- An organisation's spread holds across halves (+0.35); its own spread for the most erratic third takes the over to 0.48, against everyone's 0.35 (risk_model, 18 agents).
- Planted declines at Upload are found in 5% at most (3% for projects), clustered (decline clustered); one_or_several clustered finds none: its spread hides them.
- Firm size, the year and size band held (firm_size clustered): across agents +8.5% for each doubling (p 0.76), within −31.1% (p 0.020); within, the agent's speed in the year before held, −39.6% (p 0.015). Power (hardening_planted power): not testable here, 5,912 agents needed; planted clustered, the null clear in 12%: not passed.
- The month within the agent (within_agent): at Upload 15.9% of the variance across everyone, 3.7% within agents (the placebos 0.7%); at MLPerf's Initialise 6.8%, Train 2.4%. Within the week and like cases (within_week): Set-up's agents differ (0.165 of the variation) but do not persist between halves (−0.09); Development's hardly differ (0.012), yet persist (+0.93 on 7); Publication 0.635.
- A tool shared across agents (two_agents tool, at Train, 108 submissions, 5 organisations and 6 framework releases with 10 or more): the organisation alone carries 8% of the residual's variance, the release 10%, together 13%; the release adds 5.0% (by chance 2.0%, p 0.10), the organisation 2.2% (0.8%, p 0.17).
- The accelerator as the tool (two_agents tool=accelerator, 129 submissions, 6 organisations and 4 accelerators with 10 or more): the chip carries 0% and adds 0.2% beyond the organisation (by chance 1.2%, p 0.94); within year, benchmark and framework the same. With 5 or more submissions each (215, 16 organisations, 9 chips) or 3 (238, 21, 10), the chip still adds 0.2%; the organisation's effects hold between halves, +0.49 and +0.27 with the chip held (p 0.02 and 0.11), and the chip's order too, +0.65 and +0.64 (p 0.05 and 0.06). Within cells of one organisation, year, benchmark and size running two chips or more (tool_cells, 27 cells, 169 submissions, 13 chips), the chip carries 15.4%, below the shuffles' median 26.6% (p 0.97); H200 slower in 10 of 12 cells (p 0.04), as one of 13 would be by chance. The forecast reads the chip as a descriptor, so little is left for it; with the forecast blind to the chip it carries 48.4% within cells and holds between halves (SNN.md 117).
- Practice (learning, 40 agents): −14.6% for each doubling of an agent's count at the step (−34.4% to +9.7%).
- Contracts by job (contracts): Development 24%, Set-up 35%, Publication 100% (n 78).
- Floors (floors): an r 0.8 floor against the agent's own forecast leaves the excluded over by +0.07 more (−0.04 to +0.19); the experience floor nothing (−0.01).
- Spread (risk, 30 agents): from 1.13 to 1.25 times, holding between halves at +0.18.
- The commons on minutes, as a curve and with delays: SNN.md 7, 14 and 15. On the scores (commons metric=IFEval, MMLU-PRO, the model's back-off to 20 like cases), 258 steps of 36 organisations: IFEval own 17%, everyone 17% (−0.5, −19.5 to +6.8); MMLU-PRO own 16%, everyone 9% (−7.5, −30.8 to +0.7), mixed 7% (−8.9 against own, −31.9 to −0.6). On MMLU-PRO everyone's records mixed in forecast an owner's work better than its own. Split by the leaderboard's official providers (by=model.official provider): all 36 owners read are the community's, so labs against newcomers cannot be read here.
- Node presence on the scores (node_presence metric=IFEval, MMLU-PRO, at fine-tuning and merging): no node gains 2 points; the base's presence worsens fine-tuning slightly (IFEval 35% to 38%, MMLU-PRO 30% to 32%).
- Too few to read: credit, priorities, team outcomes, step costs, departures, continuity, all-rounders at 10 models an owner (at 5 none, SNN.md), the strength step-specific, choosing by risk (at 5 too).
- A claim against the record cannot be read: 65 models carry their owners' own claimed scores (the leaderboard's own entries left out), about 8 on each of its benchmarks.
