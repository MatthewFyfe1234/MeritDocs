# LLM production: forecasting results

Minutes, on the LLM production master (RATIONALE.md): MLPerf's 2,247 runs (Initialise, Train, Evaluate) and the hub's 3,503 timed Uploads (the repository's lifetime, from its creation to its last commit before submission, not the work), of 6,732 projects; a hub model is whole where every step it necessitates is recorded (2,291). Forward folds unless said; 500 projects tested, half of them hub models. Typical error: the median of |actual - forecast| / forecast at r 0.5. Over: the share over the forecast at r 0.8, nominally 0.20. The outcome: a hub model in the bottom quarter of the six benchmarks' average among the models of its year, so that it reads quality for the time, not age. Runs 2026-12-23, after a fix that gives a hub model its whole time (a step outside a metric's steps passes it on); outputs in prospectingclaude/. The tests for the SNN paper are in SNN.md.

## Whole project

The base's id no longer read (since the rebuild of 2026-12-23, as it left few models forecast), the model forecasts 218 of the 500 (evaluation), at 23% against the baseline's 22% on the 135 both forecast, over 0.30 and 0.31. The two sources apart: MLPerf's 109 at 15% both; the hub's 109 at 100% (the baseline 98% on 26), as Upload is. The results below on minutes were run with the base's id read, when the model forecast 115 (16% against 16%), 109 of them MLPerf's; on MLPerf's runs nothing changes. With the fallback, 496 of 500 are forecast, level with the model as it is on the 112 all forecast (16%; per_domain, fit_variants); recency 15% against 16%, over 0.29 against 0.32. On those 112 every score is level (proper_scores): log error 0.17 both, pinball 0.77 against 0.80, the over 0.04 higher (+0.00 to +0.10); bounding steps still running or capping them, the same. A regression on the same descriptors does worse, 42% against 16% (−26.2 points, −41.5 to −15.9; flat_baseline). Against the span from first start to last end the model and baseline are 20% both (calendar_span).

### The descriptors

Off, the model forecasts 496 at 85%, the plain median's error; on the 115 the model forecasts with them, 45% against 16% (descriptors). Leave-one-out with a submission's runs left out together (ladder, 212 forecast by every rung): the whole 73%, the steps 67%, with the descriptors 19% (−47.9 points, −59.1 to −36.1), against the whole with the descriptors 22% (−2.8, −6.5 to +1.9). The month makes it worse, 28% (+8.7, +2.4 to +16.7), the agent no better, 32%. Leaving out one run at a time had given 7% with the descriptors, read from the run's siblings in its submission, which differ only by seed. Their cost is coverage: a model is forecast only when its like cases exist. Coupled with each other (coupled): the organisation with the batch size (Cramér's V 0.79) and framework (0.69); the chat template 0.58, the generation 0.54, safeguards removed 0.50.

### Calibration

- The over is 0.32 against the nominal 0.20, the baseline's 0.28. A floor of 20 past projects for the baseline takes it from 16% to 23%, the over 0.28 to 0.29 (baseline_floor).
- From the root alone (at_start, 41 runs): the model 18%, the baseline 17%, the over 0.22 and 0.24 at r 0.8.
- The past limited to projects settled by each fold (settled, 50 projects): the model 22% against the baseline's 22%, further on 39 of 50 (p 0.0001), over 0.24 and 0.22.
- A run's steps' errors go together (claims, 215 MLPerf runs: ICC +0.77). A warning at half the steps done is raised for 46%, followed by an overrun in 53%, catching 72% of overruns; the 20 already past left out, 44% and 71%.
- The run's own record so far (own_record, MLPerf): after one step done the model 14%, its record fitted 15% (the model closer in 337 of 529); after two, the most recent record fitted 19% against the model's 19% (closer in 544 of 983, p 0.001).
- Below zero: 8% of step samples, no project total (negative_samples).

### Upload's two modes

Without descriptors Upload's errors fall in two modes (modality): 38% of records a median of 8 minutes, the rest about 5,000. The descriptors tell the two apart (Cramér's V 0.32, shuffles 0.00) and leave one mode, but on 175 of 400. Train's are the same, 11% of records against the rest, told apart by the descriptors. No optional node improves Upload's forecast beyond Merge's 4 points on 14 (node_presence).

### The scores

With every descriptor, only 13 models are forecast whole (7 scored), as the base's id is sparse. With it left out (descriptors less), 226 are forecast; on those, against the same models with the descriptors off: IFEval 37% / 43%, BBH 43% / 45%, GPQA 62% / 65%, MMLU-PRO 42% / 57%, MUSR 50% / 53%, MATH Lvl 5 78% / 107%. The descriptors help on MMLU-PRO and MATH, little elsewhere; the whole-project baseline on the same descriptors does better still on most (IFEval 24%, MMLU-PRO 28%, MATH Lvl 5 59%, on 186). The step figures over all 500 in evaluation (MMLU-PRO 66% against the plain 92%) are left aside, as most of those models have no like cases. The base alone on MMLU-PRO (only model): 84% against 84%, on 18. The base's own score, though it ranks with its models' at +0.55 to +0.87, helps the forecast little as the model encodes it (SNN.md, A material's results). Ratios break near zero (MATH Lvl 5, where many models score little), so in points (points, the base's id not read, 201 models every run forecast), the descriptors less off, a merge's bases' scores averaged: MMLU-PRO −5.2 points (−7.0 to −2.6), IFEval −4.5 (−8.5 to +1.2), BBH −1.6, MUSR −0.4, and worse on GPQA, +1.4 (+0.5 to +2.0), and MATH Lvl 5, +3.7 (+0.3 to +6.0). Only on MMLU-PRO do the descriptors clearly help; the ratios had MATH Lvl 5 helped, which in points it is not. The over at r 0.8 is 0.34 to 0.60 with them, against 0.22 to 0.53 off.

Where the model trails its baseline (step_vs_whole, the 157 models both forecast, in points, model | baseline): IFEval 13.4 | 9.6, MMLU-PRO 6.9 | 5.8, MATH Lvl 5 7.5 | 5.3. On merges the two agree (IFEval 4.2 | 4.2) and on the middle size band (4.6 | 4.6); the gap is in models trained from scratch (13.7 | 2.4, n 7), those whose base carries no score (15.6 | 3.3, n 17), single-base fine-tunes and the size bands either side. The two part where a model has few like cases with the same descriptors bound, not where it has many: too few like cases, as the planted effect below shows.

A planted effect read back (planted_score, IFEval, +5 points): planted on a categorical value (the chat template), the model's and the baseline's forecasts for those models rise by +5.00, the rest's by 0.00. Planted on a number (14 billion parameters or more), the model's rise by a median 0.00 and the baseline's by 0.53. The numbers are read (numeric_trace): the fit keeps the size, and where a model's like cases mix sizes its forecast moves (a model with 143 like cases, 82 of them planted, by +3.8). But in its fold's past most models have no like case or one, matched on five or six categorical values, so nothing scales them and the median moves none. On MLPerf's minutes both plants are read, +5.0% for PyTorch and +5.0% for 512 accelerators or more, the rest 0.0%. The hub's limit is too few like cases, not the reading of numbers.

Safeguards removed (without), IFEval, the base's id left out of both arms so that most models are forecast: on the 228 both forecast, 36% with the flag and 34% without, over 0.31 both. The flag adds nothing to the forecast. What removing safeguards costs in scores (safeguards_cost, 256 flagged, flagged less unflagged within like cases, in points): with the size alone held, flagged models score higher, IFEval +9.5 (+2.3 to +18.2) and MATH Lvl 5 +4.6 (+2.5 to +7.2); with the base, size and uploader held (19 groups, 34 flagged models) every score within ±2 points, the intervals across zero (IFEval −1.2, −9.4 to +6.7). The apparent gain is who removes safeguards and from which base; no cost or gain shows once they are held, on few groups.

### Backing off to enough like cases

Each score forecast with every descriptor, where a step has fewer than k like cases the categorical descriptor the fewest past models share left out, one at a time, until k match (descriptors backoff; since 2026-12-23 the model's own for the six scores, dataset.json's like cases, its results the same): 346 of 500 models forecast, against 201 with every descriptor. Whole project, k 5 / 10 / 20 against every descriptor and none: IFEval 31 / 31 / 28% against 34% and 44%, BBH 22 / 16 / 12% against 35% and 46%, GPQA 49 / 37 / 36% against 68% and 68%, MMLU-PRO 19 / 13 / 11% against 29% and 58%, MUSR 37 / 33 / 28% against 45% and 47%, MATH Lvl 5 34 / 29 / 30% against 74% and 116%. The over at r 0.8 falls from 0.34 to 0.60 to 0.19 to 0.37 at k 20. Against the baseline, on the 160 both forecast, k 20: IFEval 23% against 20%, BBH 9% against 34%, GPQA 26% against 58%, MMLU-PRO 7% against 19%, MUSR 29% against 38%, MATH Lvl 5 19% against 46%.

In points, on the 201 every run forecast (points), k 20 against every descriptor: IFEval 13.7 / 13.7 (−0.1, −5.1 to +3.9), BBH 2.5 / 10.4 (−8.0, −9.7 to −6.4), GPQA 1.5 / 4.7 (−3.1), MMLU-PRO 2.6 / 7.9 (−5.3, −7.6 to −3.7), MUSR 3.2 / 4.6 (−1.4), MATH Lvl 5 3.0 / 10.9 (−7.9, −10.0 to −4.5). Step against whole, in points on the same 160 models (step_vs_whole, model | baseline): BBH 2.2 | 9.1, MMLU-PRO 1.9 | 5.8, GPQA 1.3 | 3.9, MATH Lvl 5 2.4 | 5.4, MUSR 2.9 | 4.1, IFEval 12.5 | 10.6; before the back-off the model trailed on all three run (IFEval 13.4 | 9.6, MMLU-PRO 6.9 | 5.8, MATH Lvl 5 7.5 | 5.3). The model now leads on fine-tunes (MMLU-PRO 2.5 | 10.4) and merges (0.5 | 3.2), and trails on the 7 trained from scratch (14.8 | 1.0) and the 17 whose base carries no score (6.0 | 4.0). IFEval is the one score it leaves where it was. Most of the gain is the base's score (SNN.md, A material's results).

The conventional techniques on top of it (fit_variants scores, k 20, the six scores; as is reproduces the runs above): none passes on any score. Widen, robust and the clamp to 0–100 move the ratio error by under 1 point, intervals across zero; ridge is worse on five (MATH Lvl 5 +8.0, −1.6 to +11.1); shrinking towards all the step's models, in place of backing off, worse on all six (IFEval +5.1, +0.7 to +16.4), with a worse limit on BBH and MMLU-PRO.

### Days and CO2

Days (the method's time from the base's release): with the descriptors the model forecasts none; off, 88% on 229, level with the plain median at each step (fine-tuning 81%, merging 99%); the baseline's error is infinite, as some values are zero. CO2 kg: on 55% against the baseline's 58%, off 46% with the over at 0.09 (346 both): its two descriptors (size, precision) make it worse.

### Upload

Upload is 99.8% of the minutes left unexplained, its spread around the forecast 7.96 against 1.13 to 1.18 at MLPerf's steps (step_spread). Where forecast, it is 100% off against the plain median's 99%, over 0.08 (two_contexts): the descriptors tell nothing of how long a model takes from creation to its last commit.

### The length of the past

Leave-one-out (learning_curve): 79% from 10 past projects, 39% from 100, 9% from 1,000, 7% from 3,000, level with the baseline; the fallback the same. Its past held the tested runs' siblings, as in ladder (above). With a submission's runs kept out of its runs' past: 60% from 10, 32% from 100, 24% from 1,000, 22% from 3,000 against the baseline's 24%, over 0.33 against 0.38. The 7% was the siblings; with them out, the model is about where it is forward. Forward (learning_curve forward, the latest third from February 2025): 12% from 100, 11% from 3,000, over 0.20 against the baseline's 0.09 at the most; bounding steps still running, or capping them, the same. Forward 16% against 14% for the same projects each forecast from every other submission (window, 315 scored, the baseline 15%, over 0.34 both); by third, forward 90% (5 scored), 19% and 15%. The window costs little.

On the scores (learning_curve metric=IFEval, MMLU-PRO, 138 models tested): the model forecasts nearly all from 30 past models, the baseline a fifth; on the models both forecast, MMLU-PRO the model ahead from 30 to 3,000 (300: 7% against 18%), level at the most (8% against 6%); IFEval the baseline ahead throughout (300: 19% against 14%; the most 13% against 11%).

### Contexts

The organisation and the month (two_contexts): neither 16%, the organisation 17%, the month 19%, both 21%; the over 0.32 to 0.28. At each step the organisation takes Initialise from 43% to 38%; Upload stays at 100% every way. Tallied (tally, 49 projects): the hour 23% against its placebo's 31%, the weekday 25% against 19%, the month 20% against 20%: no context helps.

### The steps together

Modelling the steps' correlation (correlated, rho 0.29, 983 MLPerf runs) leaves the error at 16% and the over at 0.31 to 0.30.

### The master

Dropping 3 of the 7 reasoned arcs between steps leaves the error at 16% to 18%, the over 0.31 to 0.53; each job one step, 23% and 0.67 on 9 projects; each job's steps chained at random, 16% and 0.31 to 0.44 (master_sensitivity).

### The outcome

Cut over every model, the bottom quarter took 55% of 2023's models, 23% of 2024's and 22% of 2025's (trends): it read a model's age, as later models score higher. It is now cut within each year, 25% of every year, and the outcome tests rerun on it.

A method planted on the outcome (method_planted, 1,533 projects, 34% going badly): at random, 10 points credited in 98%, the null read in 2%; given by the record, 10 points credited in only 10%, the null blamed in 5% (50% when the outcome read age); given by how hard the case ran, read against like cases and how it ran, 10 points in 95%, the null 2%. Passed held for how the case ran, not passed plain.

Rare harms (rare_harm, 78 organisations, a median of 7 past models): at the real rate (27%), everyone's models forecast an owner's no better than its own (+9.2, −11.9 to +36.6); as the harm is made rarer, everyone's do better, −9.0 at 2.6% (−16.1 to −2.4), −10.0 at 0.8%, which no organisation holds enough models to read alone.

### The methods' spread

By year, of the hub's 4,485 models (measure_diffusion): merging 0%, 8%, 31%, 58% from 2022 to 2025; fine-tuning 28%, 68%, 63%, 36%; continuing 3% to 1%; from scratch 69%, 20%, 5%, 5%. Merging takes over from fine-tuning among the models submitted to the leaderboard: 2025 holds only its last months, when submissions were crowded with merges, so this is the leaderboard's history, not the field's. Whether uploaders follow the others' lead: 9 agent-years, too few to read.

### What comes next

Which nodes a model selects next (next_nodes, 3,366 forecast): from its current selection, Brier skill +0.77 against the base rate, +0.78 with its descriptors. On the uncertain pairs (2,045) it is +1.000 both ways. Not a fault, but nothing to read: the uncertain node is Publication, which every hub method is followed by and no MLPerf run, so the current selection tells the source and the source tells the rest. Of 2,031 nodes selected after the cut, 1,770 are Publication.

### Demand and drift

- Starts a quarter (demand_steps): from the work under way, better than last year's count by −0.53 in log (−0.94 to −0.07): passed.
- Each step against its usual value by year (drift): 1910 times (2022), 12.7 (2023), 1.41 (2024), 0.87 (2025), the early hub uploads' long spans; against the forecast 1.00 every year.

## Agents

- Agents read at MLPerf's Train and the hub's Upload. Upload's time is 99% of all, but 84% of it is by agents with fewer than 10 Uploads; of what is left between agents, 2%, their order reversing between halves (−0.47; room).
- On the outcome, 4 agents have 10 or more models in each half (effects_hold): nothing to read. Credit backwards needs two steps with 30 projects in each half and has one (credit_backwards, credit_backwards_planted).
- An organisation's spread holds across halves (+0.35); its own spread for the most erratic third takes the over to 0.48, against everyone's 0.35 (risk_model).
- Planted declines at Upload are found in 7% at most, clustered (decline clustered, one_or_several clustered): its spread hides them.
- Firm size, the year and size band held (firm_size clustered): across agents +3.8% for each doubling (p 0.53), within +0.2% (p 0.71); within, the agent's speed in the year before held, −9.6% (−13.9% to −5.1%, p 0.005). Power (hardening_planted power): not testable here, 406 agents needed; planted clustered, the null clear in 28%: not passed.
- The month within the agent (within_agent): at Upload 15.9% of the variance across everyone, 3.7% within agents (the placebos 0.7%); at MLPerf's steps 2% to 7%. Within the week and like cases (within_week): Set-up's agents differ (0.17 of the variation, no shuffle as high) but do not persist between halves (−0.09); Development's hardly differ (0.01), yet persist (+0.93 on 7).
- Practice (learning, 47 agents): −0.4% for each doubling of an agent's count at the step (−2.2% to +2.1%).
- Contracts by job (contracts): Development 24%, Set-up 35%, Publication 100% (n 11); the eligible agents' pool the same.
- Floors (floors): an r 0.8 floor against the agent's own forecast leaves the excluded over by +0.14 more (+0.05 to +0.27); the experience floor nothing.
- Spread (risk, 30 agents): from 1.13 to 1.25 times, holding between halves at +0.18.
- The commons on the scores (commons metric=IFEval, MMLU-PRO, the base's id not read, a merge's bases averaged): on 128 later models of 21 organisations, on IFEval an owner's own models 9% against everyone's 12% (+3.2 points, −0.2 to +10.1); on MMLU-PRO own 7%, everyone 5% (−1.8, −9.0 to +1.0). With the model's back-off to 20 like cases (Backing off), 280 models of 38 organisations: IFEval own 21%, everyone 21% (−0.4, −18.7 to +6.9); MMLU-PRO own 21%, everyone 9% (−12.0, −40.9 to +0.6), mixed 11% (−10.4 against own, −36.1 to −0.6). With like cases enough, own models' advantage on IFEval goes, and on MMLU-PRO everyone's records mixed in forecast an owner's work better than its own. Split by the leaderboard's official providers (by=model.official provider): every one of the 21 owners read is the community's; no lab has the past models at a step the test needs, so labs against newcomers cannot be read here.
- Node presence on the scores (node_presence metric=IFEval, MMLU-PRO, 210 models): whether the model is a merge, though the leaderboard step does not serve that node, improves the forecast, MMLU-PRO 31% to 24% (3 of 4 nodes gain 2 points or more), IFEval 37% to 31% (1 of 4; the base's presence worsens it, to 40%). Over at r 0.8 0.40 to 0.35 and 0.37 to 0.36.
- Pooled with others (restricted): 86 steps every way, 8 organisations, too few.
- Too few to read: credit, priorities, team outcomes, step costs, departures, continuity, all-rounders at 10 models an owner (at 5 none, SNN.md), the strength step-specific, choosing by risk (at 5 too).
- A claim against the record cannot be read: 65 models carry their owners' own claimed scores (the leaderboard's own entries left out), about 8 on each of its benchmarks.
