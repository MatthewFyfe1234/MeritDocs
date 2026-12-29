# Washington public buildings: forecasting results

Days. Forward folds of twelve months, 2019 to 2024, 500 projects tested in all, each forecast from the records ended
before its year. Typical error: the median of |actual - forecast| / forecast at r 0.5. Over: the share over the
forecast at r, against 1 - r. The past holds ended steps only; steps still running, counted as at least as long as
they had run, are a side result (The length of the past). Runs 2026-12-18 on the build reading the county, the prime's
intent's fields read at Close alone (RATIONALE.md); the filing habit and The process are from the build before,
without the county. Outputs in prospectingclaude/. The tests for the SNN paper are in
SNN.md.

## Whole project, by what was known

Against the whole-project baseline, which reads the agency's category, the contract type, the contract amount and the
county, all known at award. Each row on the projects both forecast, so the rows cover different projects:

| Known at | Projects | Model | Baseline | Over at r 0.8, model | Baseline |
|---|---|---|---|---|---|
| Award | 336 | 113% | 59% | 0.61 | 0.38 |
| Work start | 281 | 54% | 56% | 0.37 | 0.35 |
| 30 days in | 259 | 47% | 56% | 0.32 | 0.36 |
| 90 days in | 241 | 46% | 54% | 0.30 | 0.35 |
| As it ended | 234 | 44% | 54% | 0.29 | 0.33 |

- At award 5% of the components are known and the model forecasts those alone, so it runs far short. The baseline is
  the better forecast at award; from work start the model is level, and ahead as more is known.
- The last row is from the final selection, so it uses components the project had not yet planned.
- The model forecasts fewer projects: 240 of 500 as it ended, against 338 before the county was read; the baseline
  370. The county's 39 places split the past projects alike (Changes to the model tried).

### The steps

From the final selection, typical error against the step's plain past (evaluation_washington_days_300.log): labouring
74% against 84%, plumbing 82% against 100%, low-voltage 87% against 99%, carpentry 83% against 88%, sheet-metal 93%
against 100%, power 100% against 100%. At the steps every project has: bid 100% against 100%, start 94% against
100%, affidavits 73% against 73%. Close 76% against 90%, where before the county it was level (84% against 82%). The
steps with few records (boiler, machinery, heating, cleaning) are unread.

### Against the forecast, year by year

Days against the forecast, leave-one-out, by the year of the first record (trends_washington.log): 0.87 in 2019, 0.95,
1.04, 1.07, 1.01, then 0.92 in 2024; rank correlation with the year +0.00. Forward, by the year a step began
(drift_washington_forecast.log): -0.019 (-0.072 to +0.023). No drift.

### From the award, by the courses like projects took

Each project's components guessed from like projects (at_start_washington.log, 93 projects every forecast covers):
the model 55%, 0.27 over at r 0.8, the baseline 56%, 0.34; with the components known 48%, 0.24. Guessing them mends
the award's shortfall, to level with the baseline.

### The descriptors

On the 240 projects every run forecast (descriptors_washington_kinds.log): 44% with all, 46% with the categorical
alone, 52% with the numerical alone or none. They cost coverage: 240 of 500 projects forecast with all, 495 with none.

### The length of the past

Each project forecast from every other (window_washington.log): the model 40%, 0.18 over at r 0.8, the baseline 44%,
0.21, both near calibrated. Forward, the model's share over falls from 0.43 in the earliest third to 0.31 and 0.23, as
the finished projects grow from 286 to 7,525: the overruns are the short past's. On finished projects only
(finished_only_washington.log, 194) the model 44% against 44% on every ended step, the baseline 55%: the lead is not
its partial records.

With the unfinished projects counted as at least as long as they had run, the steps and projects capped at their 90th
percentile (baseline-bound-cap.txt, 234 projects): the model 45% (44% without), the baseline 52% (53%), the model
closer on 124, further on 108 (p 0.33). The model's share over falls from 0.29 to 0.23: better calibrated, no more
accurate. Before the county, uncapped, the model was closer on 205 of 338 (p below 0.001).

More projects mostly widen what can be forecast (learning_curve_washington.log, 200 tested): from 100 past projects to
all 12,691 the model's error goes from 54% to 42%, the share of projects it can forecast from 15% to 82%.

### The steps together, and early warning

On 257 projects (claims_washington.log). Steps' errors barely go together (intraclass +0.04). Along paths 48%, summed
52%; 46% of projects have steps overlapping. Half the steps done, their sum over its r 0.8 is followed by an overrun
58% of the time (29% of all projects overrun), catching 59%; clean (the steps still to come over their own), 24%
against 25%.

### Changes to the model tried

On the 240 projects the model forecasts, typical error 44% as it is.

- Without the county (model_trials_washington_without_county.log): 338 forecast; on the 240, 42%, closer on 70,
  further on 52 (p 0.12); on the 72 it adds, 40% against the baseline's 66% (p below 0.001). The county costs
  coverage and buys nothing: better dropped from what the forecasts read.
- A categorical descriptor with no past match dropped at that step, in turn (model_trials_washington_fallback.log):
  495 forecast, the 240 unchanged; on the 255 it adds, 58% against the baseline's 91%, closer on 179, further on 75
  (p below 0.001). Worth taking.
- The contract amount read at the bid: 44% against 44%, p 0.45, no step moved a point. The fit on the logarithms
  (log-fit-trial.txt): 44% against 44%, over at r 0.8 0.27 against 0.29. Neither worth taking.
- The firms' filing habit at the
affidavits, from their median lag on earlier projects (filing_habit_washington.log, earlier build): the slowest of
its firms -0.2 points (-3.4 to +2.3, 5,943 later projects), the prime's +1.6 (-1.8 to +4.7), the last filer's, known
only at the end, -1.8 (-5.0 to +1.8). None helps. The last filer is among the other steps' firms on 72% of projects,
the prime on 46%. Its 105% is the ratio error of the leave-one-out residual, not the forward typical error at the
step (73% above).

### Scores and calibration

On the 234 both forecast (proper_scores_washington.log): the log error 0.47 against the baseline's 0.57 (-0.224 to
+0.002), the pinball loss 0.23 against 0.33 (-0.141 to -0.055), over at r 0.8 0.29 against 0.33. Resampling the
folds (calibration_margin.log), the model's typical error 10 points below the baseline's (-15 to -2). Calibrated on
the earlier folds (conformal.log), the model's share over at r 0.8 goes from 0.29 to 0.24, its error unchanged.

### The firms

The trades' steps alone, without bid, start, affidavits and close. Floors set at the cut (floors_washington.log, 36
steps): experience and past level admit no fewer overruns beyond chance (8 and 21 placebos of 50 as high); the r 0.8
floor admits more (0.34 over against the excluded's 0.23, -0.18 to -0.03). Allocation from the trace
(allocation_washington.log, 435 jobs): the top pick took 1.13 times the others within like cases, 25 of 50 placebos
as quick: nothing shown. An agent's level persists between halves (+0.35), its spread as much (+0.34;
risk_washington.log, 472 agents).

### The process

Every arc is followed by 10 projects or more (arc-use.txt). No step begins against its order (order-washington.txt),
by construction: the importer dates Start from the first trade and the affidavits from the last completion. Another
node's presence moves no step's forecast clearly: 29 tried at each, most steps under 100 projects (node-presence.txt).

## Further tests

### Firms that have worked together before

59,263 subcontracts started from 2021, 60% with a hirer worked for before, since 2019 (washington-together.txt,
rerun 2026-12-29).

- Days are no fewer with a familiar hirer: 4.3% more within the same subcontractor and year (p 0.21), 5.7% more
  within the same hirer and year (p 0.075), neither clear of chance. Nor do they move with the projects shared (+3.8%
  after one, +0.5% after five or more): no effect of familiarity.
- From finishing to the affidavit, 5.3% fewer days within the same subcontractor (p 0.005), none within the same hirer
  (p 0.56).

### The last affidavit

12,995 projects with two or more firms' affidavits dated (washington-last-affidavit.txt).

- The last to file is the prime on 46% (32% by chance), and a firm that also finished last on 56%.
- Lateness belongs to the firm: +0.86 between random halves of its projects, over 905 firms (p 0.005).
- A firm files a median 54 days after finishing. Were none to take longer, the last affidavit would come a median 10
  days sooner (quartiles 0 and 74), on a median wait of 55 days from the last completion.

### The order of the trades

Pairs of systems started by different firms on different days (washington-trade-order.txt).

- General works starts before Interior in 89%, Envelope in 88% and Structure in 87%; Site before Structure in 84%.
- Electrical and Mechanical have no order (51%), nor General works and Site (51%).
- The trades overlap: the first finishes before the other starts in 4% to 17%.

### Contracts and shares at the legal limits

223,360 contracts by amount (washington-limits.txt).

- Small works end at $350,000: 66 contracts in the last $10,000 below it, 2 in the next above. They do not pile up
  beneath it (71 and 48 in the two bands before).
- Other contracts show no break at $350,000.
- Where 15% apprentices is required, the projects just short and just meeting it are as many (115 and 118): no
  bunching.

### The apprentices' share

By the final hours reported, within the year, size and number of components (washington-apprentice-pace.txt, rerun
2026-12-29).

- Days against the forecast: +0.03 over 5,337 projects (p 0.030). Slightly more days, too weak to matter.
- Labour hours against the forecast: -0.05 over 5,400 (p 0.005). Slightly fewer hours, too weak to matter.
