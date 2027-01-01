# Cincinnati fleet repairs: tests for the SNN paper

One question each. The city's vehicle work orders from 2008 (source/SOURCES.md). No mechanic is recorded, so the agents
are the shops. The outcome is a comeback: the same vehicle in for repair again within 30 days of a repair finished.
Results go below, each under its own ### heading.

## Predictions

Written 2026-12-21, before the importer, the masters and any run, so the results cannot have shaped them. Each gives
the direction expected and the pass mark. None is edited once the first run starts: a result that misses is reported as
a miss. A test the masters turn out unable to support is dropped and said so here, not reworded.

1. The forecast, whole order, forward in blocks of six months (`evaluation`). Labour hours: the model level with the
   whole-order baseline, as most orders are one repair with little structure to use; pass if its ratio error is within
   3 points of the baseline's. Downtime: the model ahead, as the waits split apart from the work; pass if its ratio
   error is 5 points or more below the baseline's, by-fold p below 0.05.
2. Calibration, the same runs: over at r 0.8 between 0.15 and 0.25 on labour hours; on downtime above 0.25, as long
   waits for parts are still open when a block is forecast. Pass if both hold.
3. Where improvement is needed (`step_spread`): the wait before first labour holds the most unexplained downtime, and
   the steps' ranks hold between random halves. Pass if it ranks first and the correlation is +0.5 or more.
4. Agent strengths hold (`effects_hold`): shops' effects on downtime agree between halves, +0.5 or more with p below
   0.05; on comebacks, rarer and noisier, under +0.3. Pass if both hold.
5. No all-rounder (`all_rounder`): shops' effects on downtime against on comebacks between −0.3 and +0.3. Pass if so.
6. Matching gain (`matching_gain`): the first half's top quarter of shops forecast quicker, and at least half of that
   forecast gain realised in the second half. Pass if so. Shops are set by the vehicle's department, not chosen, so a
   pass reads as differences between shops, not as a gain from choosing.
7. The commons (`commons`, the department as the party): a department forecasts its own vehicles' repairs better from
   every department's orders than from its own, where it has fewer than 50 past orders at the step; the pool shuffled
   (`commons shuffled`) loses most of the gain. Pass on the shuffled control's own pass mark, and the mixed ahead of own
   with its interval below zero for those departments.
8. Credit backwards (`credit_backwards`): comebacks credited to the steps that ran long do not hold between halves, a
   correlation under +0.3, as in the trees and most sources. Pass if so: a null predicted.
9. Where the room is (`room`): of downtime's room, more between shops (diffusion) than in each shop's own variation
   (optimisation). Pass if so.
10. Emerging trends (`trends`): downtime against the forecast moves less than 5% a year. Pass if so.

Not predicted: retention on returns (`returns`), as the model reads no descriptor naming the vehicle; teams and
continuity, with no mechanic recorded.

## Results

Run 2026-12-21 on the visit master (RATIONALE.md): a visit is the project, each order a part, so the predictions'
"order" is read on visits. 4 of 10 predictions pass (2, 5, 6, 10), 5 miss (1, 3, 4, 7, 9), 1 is dropped (8). The
comeback is the definition
predicted, 52% of visits with a repair, still to decide (RATIONALE.md).

### 1. The forecast (evaluation)

- Labour hours: ratio error model 73%, baseline 72%, within 3 points: passed. Closer on 163, further on 185, by-fold p
  0.39 (21 folds, 473 visits).
- Downtime hours: model 573%, baseline 601%, 28 points below, but closer on 150, further on 140, by-fold p 0.55: not
  passed. Downtime is wide (a visit of 149 hours forecast at 2 at r 0.5), and a one-kind visit, most of them, gets the
  same forecast from both. The prediction needs both: not passed.
- Not predicted, days: model 890%, baseline 1,772%, closer on 175, further on 111, by-fold p 0.005.

### 2. Calibration

- Over at r 0.8: labour hours 0.22, in 0.15 to 0.25; downtime hours 0.26, above 0.25: passed.

### 3. Where improvement is needed (step_spread)

- Read in days, as downtime hours is recorded at the work steps alone. Repair work holds the most unexplained time
  (55%), then body work (25%) and new equipment fitting (13%); the waits hold 0.1% to 1.3% each, repair's wait 0.4%.
  The steps' ranks hold between halves, +0.96. The wait does not rank first: not passed.

### 4. Agent strengths hold (effects_hold)

- Downtime hours: the shops' effects agree between halves +0.59 (p 0.02, 22 shops). Comebacks: +0.68 (p 0.01, 19
  shops), predicted under +0.3. Not passed: the comebacks hold as strongly as the downtime.
- Checks (2026-12-23). Over 10 random halves: downtime a median of +0.62 (+0.55 to +0.73), p 0.05 or under in all 10;
  comebacks +0.73 (+0.65 to +0.84). Shuffled within like cases: downtime p 0.089, comebacks p 0.010. Early against
  late: downtime −0.17 (p 0.53, 18 shops), comebacks −0.10 (p 0.72): the shops' strengths hold within a period, not
  across the 16 years.

### 5. No all-rounder (all_rounder)

- The shops' effects on downtime against those on comebacks: +0.30 over 21 shops, at the mark's edge; each read on its own
  half, +0.19 (95% interval −0.22 to +0.55), +0.28 corrected for noise. Passed, at the edge.
- Checks (2026-12-23): over 10 random halves a median of +0.20 (+0.10 to +0.27), corrected +0.27; with each shop's own
  pull on the forecast taken out, +0.17.

### 6. Matching gain (matching_gain)

- On the 2 steps with 3 or more ranked shops: the first half's top quarter forecast 40% less downtime, 38% realised in the
  second half: passed. Shops follow the vehicle's department, so this reads as differences between shops.
- Checks (2026-12-23): over 10 random halves, forecast 39% (31% to 50%), realised 37% (26% to 48%); with each shop's
  own pull taken out, 38% and 37%.

### 7. The commons (commons, commons shuffled)

- Every comparison reads +0.0 points: own, everyone's and mixed give the same forecasts at every size, and the shuffled
  control is not passed. The department is a descriptor the forecast already groups by (dataset.json uses), so the
  pool brings a department nothing its own past lacks: the test cannot read the commons on this master. Not passed.

### 8. Credit backwards (credit_backwards)

- 2 steps with 30 or more projects in each half, under the 5 the test needs: dropped, the master unable to support it.

### 9. Where the room is (room)

- Read in days (as 3). Of the ranked shops' time, optimisation 53% against diffusion 36% (diffusion taken first), 81%
  against 8% the other way: the room is more in each shop's own variation. Not passed.

### 10. Emerging trends (trends)

- Downtime against the forecast, by year, from 0.60 (2008) to 0.94 (2022), about 3% a year, rank correlation with the
  year +0.03: passed. Comebacks flat, 48% to 57% a year.

## Not predicted

Run 2026-12-23: the SNN tests run on every source, none predicted for the fleet, so none is a pass or a miss here.
Downtime hours unless said. Tests needing two shops in one visit do not run on it (one shop a visit in 99%).

### The network (`neural`, `neural added`)

On 1,156 later steps, ratio error: the network 647%, the model 607%, the median 665%; with the shop as an input 536%
and 550%. The network's typical error less the model's +0.2 points (+0.0 to +0.9): no gain. A new option's records
added (tires, 712 past visits): trained on the new only it moves 2.5 and its error on the option goes from 30,000% to
21,000%, unreadable either way.

### Structure against a plain network (`structure_pays`)

Days. From 50 past visits the process 180% against a plain network's 197% (+17.6 points, +0.4 to +35.2); from 100 on,
level (162% to 196%, rank correlations up to +0.22).

### Trained end to end (`whole_network`)

Days. Local 184.8% against end to end 178.3% (−6.5 points, −12.6 to +1.4); on the same finished visits −5.4 (−13.3 to
−1.0). A small gain end to end.

### Weights hold (`weights_hold`)

Five steps, 109 weights, 46 clear: between random halves 95% keep their sign, by date 85%, by client 73% with 26% of
their size left. Planted weights recovered, sign in 100%.

### A wrong start (`wrong_start`)

Errors of 900% to 6,500% throughout, the records alone 1,372% from 200: unreadable.

### Forgetting (`forgetting`)

The Police department's visits learnt first, then the others': the first kind's error falls from 366% to 360% one
network, 380% to 370% a network a step. Nothing is forgotten, as nothing much was learnt.

### The process's links (`process_shape`)

Days, 638 later visits, a median of two steps: no process 167% against the process's 260% (−93.5 points, −120.9 to
−55.8), rank correlations +0.05 to +0.10 throughout. In days, mostly zero at the steps, the structure cannot help.

### Steps together (`interactions`)

0.99 times the spread they would have apart (p 0.56): nothing.

### A new step (`new_method`, `few_like`)

Maintenance, repair and tire work treated as new: the model forecasts 23% of later steps from 10 records, 64% from
200, and misses by more than the plain median at most counts (1,756% against 834% at 100 records; level at 200,
1,372% against 1,479%). The fallbacks are
calibrated (over 0.20 to 0.33) on others of the same dates.

### Decline (`decline`, `one_or_several`)

A 22% decline at repair work found 57% of the time, 88% through; at 65%, every time, 56% through. With each shop's
level and spells kept (clustered), 8% and 20%. The real record raises alarms at 2 of 5 steps as run (tires,
maintenance), none clustered. Several records against one: at repair, several find the 22% decline 52% of the time,
one 2%; clustered, several 0% and 10% at 65%, one 2%. Neither finds single long runs (0% to 15%).

### Firm size (`firm_size`, `hardening_planted`)

The meter band held, 24 shops: across shops +4.4% for each doubling (p 0.80 clustered), within the shop −7.5% (p
0.41), with its speed held +5.1% (p 0.49); none counts. Planted, size is found in 25% of worlds, the null in 15%: not
passed on its own mark. Power: not testable, needing 137 shops, 5.5 times those here.

### A fault traced (`fault_traced`)

25 shops and 9 departments. A department 49% longer is named 88% of the time, a shop 49% longer 42%. With each shop's
records dealt together (clustered), nothing is named at any size: the plain reads are the shops' and departments' own
levels, not the fault.

### Hard cases (`hard_cases`)

By meter reading, the quickest quarter of shops against the slowest: under 15,000 +0.28 in log, 15,000 to 84,999
−0.66, 85,000 and over −0.33; over 10 random halves +0.19 (−1.38 to +0.53), −0.59 (−0.88 to −0.28), −0.44 (−0.80 to
−0.22). The quick shops' lead is on the older vehicles, not the newest. Comebacks: differences of 0.02 to 0.09.

### Strength across steps (`step_specific`)

15 shops at two steps: one step's effect against the other's −0.29 (−0.78 to +0.28), within the main step between
halves +0.74 (16 shops). The shops' strengths are step-specific.

### Priorities (`priorities_rank`, `choose_by_risk`, `priorities_choice`, `weighted_sum`)

The shops ranked by downtime and comebacks weighted: all on comebacks against even weights +0.69, 8 of the top 10
shared; all on downtime +0.82. Choosing by risk at r 0.8 against the median, 26 shops at 2 steps: −31.7% (−56.3% to
+60.5%), within chance. Choosing, 18 shops at 2 steps: downtime and comebacks unrelated across halves (−0.05, −0.40 to
+0.34). All weight on downtime delivers −43% (−63% to −13%) against a forecast −44%, comebacks level; all on comebacks
delivers −13.9 points (−29.8 to −3.1) against −12.7. Delivered as forecast, the same with the shop's own pull taken
out. 53% of the 32 shop-steps are chosen by no weights; the balanced pick against the weighted sum's +0.08 of a spread (+0.00 to
+0.23).

### Crowding (`crowded`)

18 shops, a median of 2 at work in a step and quarter: −10.8% to +4.3% of the time saved, within chance at every slack.

### The commons, given and taken (`commons_give`)

No department's records reach another's forecast, as the forecast reads the department (dataset.json uses): every give
empty, every take zero. As result 7, the commons cannot be read on this master.

### Rare harm (`rare_harm`)

Comebacks, 12,004 later visits of 9 departments, log loss less the department's own in hundredths: everyone's +0.33
(+0.06 to +0.84) at the real rate (52.5% bad), worse than its own; +0.05 at 15.8%, level at 5.2% and 1.5%; the mixed
level throughout. Each department holds the records needed down to a 5% rate; at 1.5%, 22% of departments do.

### Where to improve (`improve_where`)

Days. Every record cut by 20%: repair work pays most (55%), then new equipment and body work (15% each); ranking by
unexplained time finds the best three (+0.98). Each shop brought to the step's best quarter: repair work 73%. Whether
the flagged steps quickened since: −0.04 (p 0.48).

### Exposure (`exposure_quantity`)

Experience as estimated repair hours worked, and as records counted, each against the shop's own median: +0.033.
A floor by either admits no better work (typical ratio admitted 1.32 against 1.17 excluded by quantity, 1.36 against
1.09 by count).

### Reading a deviation (`deviation_read`)

3,268 steps of 1,478 visits, nearly all of two steps, 1,853 of zero days (counted within their limit; rerun
2026-12-30 after a review found them left out: the first run read 67% of visits over against 36%, on the nonzero
steps alone). A lead: no pass mark was set before it ran. Each step over r 0.8 21%; visits of two steps with one
over 37% against independence's 36%. After a step over the next runs over 27%, after one within 21%; the rest of the
visit over its medians' sum 58% against 46%. The next step scaled by the last's log ratio (slope 0.20 to 0.31, on
the 181 pairs both above zero): typical error 313% against 328%, nearer on 104, further on 76 (p 0.04).

### Trialling a variant (`variant_trial`)

Two values (departments at the tyre wait) first appear late enough: too few to read. A lead, no pass mark set.
