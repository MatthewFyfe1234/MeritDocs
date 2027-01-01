# New York tree work: forecasting results

Days. Forward folds of six months, orders made 2017 to 2019, 500 orders tested. Typical error: the median of
|actual - forecast| / forecast at r 0.5. Over: the share over the forecast at r, against 1 - r. Runs 2026-12-18 on the
build reading the request's complaint and the tree's age, the census's diameter, condition and structure no longer
read, nor block size or the work's quantities (RATIONALE.md); outputs in prospectingclaude/. The tests for the SNN
paper are in SNN.md.

## Whole order

On the 476 both forecast (evaluation_nyc-trees_days_300.log, rerun 2026-12-29): the model 77%, the baseline 75%; over
at r 0.8 0.45 and 0.46. Level. With every descriptor off the model forecasts all 500, 87% on the same 476
(descriptors_nyc-trees.log): the descriptors are worth 10 points. Falling back to fewer descriptors where none match
(model_trials_nyc-trees_fallback.log): 499 forecast; on the 23 it adds, 123% against the baseline's 562%, p 0.052, too
few to read.

### Proper scores

On the same 476 (proper-scores.txt, 2026-12-30), model less baseline with 95% intervals: pinball 0.45 against 0.50
(−0.066 to −0.026), over at r 0.8 0.45 against 0.46 (−0.027 to −0.004), log error 0.80 against 0.82 (−0.064 to
+0.025). Level at the median, slightly ahead across the spread.

### The window

Leave-one-out against forward (window.txt, 2026-12-30): leave-one-out the model 58% (0.21 over at r 0.8), the baseline
59% (0.22), both calibrated; forward 77% and 75%, 0.45 and 0.46 over. Forward, the first third's folds run furthest
over (0.65 against 0.34 to 0.36 later), the past then holding the fewest long orders: the window, not the model, makes
both run over.

### Running orders counted

With the orders running at each fold's start counted as at least as long as they had run (baseline-bound.txt,
2026-12-30, the same 476): the model 77% to 66%, over 0.45 to 0.35; the baseline 75% to 65%, 0.46 to 0.34. Each closer
bounded than as is (p < 0.001); the two level bounded (closer on 214, further on 252, by fold p 0.50).

### The arcs

The master varied (master-sensitivity.txt, 2026-12-30, 289 orders scored on their elapsed time): 85% as built, 0.51
over at r 0.8. With 15 of its 31 reasoned arcs dropped, 85% to 90%; with each job one step, 87%; with each job's steps
chained at random, 85%. The forecast does not turn on the arcs.

### The steps

Close order, on every order and most of the time: 70% against its plain past's 96%. The work steps have 23 to 44
orders each in the test, too few to read (prune 309% against 178%, remove 230% against 457%, plant 180% against 180%).

### Labour hours and cost

At the crews' steps (evaluation_nyc-trees_labour_hours_300.log): clearing 20% against 50%, pruning 50% against 50%,
removal 60% against 50%. Cost at the contractors' items: bed 4% and planting 0% against 39% and 60%, as items are
priced by the unit and most orders hold one.

### The length of the past

From N past orders (learning_curve_nyc-trees.log, 200 tested, leave-one-out): 93% at 10, 54% to 59% from 30 to 3,000,
level with the baseline throughout.

### Two kinds of agent

No step is held by both city crews and contracts, 30 or more of each (agent-types.txt; removal 1,390 against 10): not
testable.

### Qualifications as recorded

The step's grades are on the crew for every prune and 97% of removals (grades-labour-hours.txt); at clearing, 25%, no
difference (1.00 times both, over r 0.8 0.42 against 0.39).

### The bid as the term

145 contracts priced for a 2.5 to 3 inch street tree, 265 to 2,000, median 980 (unit-price.txt). Over 33 with 20 or
more trees, the dearer against its year loses more trees (+0.25) and plants slower against the forecast (+0.49, 32).
Within the borough and year (25 contracts): the dearer lose fewer (−0.16) and still plant slower (+0.36). The loss
went with the borough; the slower planting holds within it.

### A defect as the work runs

692 steps, a defect found on 21% (outcome-chance-defect-found.txt): the chance read once the step has run past half,
one and two times its median is no better than the chance at its start (Brier 0.1496 against 0.1486, 0.1357 against
0.1339, 0.1331 against 0.1302). By quarter of time over the forecast, the quickest quarter finds a defect on 0.16, the
others 0.23 or 0.24: a quick step finds fewer, beyond that time tells nothing.

### The fiscal year's end

5,691 steps (calendar-fiscal.txt): 7.8% end in the 28 days before 30 June, against 7.7% of the year; within step and
fiscal year those run 0.90 times the rest against the forecast, 3.2 points more over r 0.8. No bunching.

### Not usable

The evaluations of wood left and tree lost, the main evaluation not fitting an outcome of 1 or 0; outcomes are tested
in SNN.md.
