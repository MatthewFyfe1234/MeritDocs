# SF buildings: tests for the SNN paper

One question each. The agent is the contractor named on the permit, who does every construction stage; the outcome is a failed inspection at any stage. Results go below, each under its own ### heading.

## The tests

1. Where improvement is needed: stages ranked by unexplained spread around the forecast, scaled by volume; the ranking held between random halves.
2. Contractor strengths hold: each contractor's effect on days and on failed inspections, given the permit; agreement between random halves.
3. No all-rounder: contractors' effects on days against their effects on failed inspections.
4. Priorities reorder the ranking: contractors ranked under weightings of days against failed inspections.
5. General or stage-specific strengths: whether a contractor's effect at one stage predicts it at another.
6. A stage's cost depends on the metric: stages ranked by share of days and by share of failed inspections.
7. Matching gain: later permits forecast with their contractor and with the top-ranked one.
8. Credit backwards: failed inspections credited to the stages that ran long.
9. Specialists on hard cases: whether the top contractors' advantage grows with the building's stories.

The tests on several agents per project (diffusion, continuity) and on year bands do not apply: one contractor per permit, permits filed in 2017 and 2018 only.

## Results

Outcome: failed inspection, less its expected rate among like cases (permit type and cost band). Contractor effects: median ratio to the model's forecast. Halves: random halves of the permits. Run 2026-12-16, the forecast reading the kinds of work, the purpose and the building's age and areas, so a contractor's effect is what is left beyond the work they take on. The strengths hold as before (run 2026-12-15, without them) and the gains are a little smaller; the hard cases' outcomes changed (test 9).

### 1. Where improvement is needed

`py -m testing.forecasting.step_spread sf-buildings`, days. 64,154 project steps, 6 stages.

- Stages differ in spread beyond chance (p 0.005); spread ranks persist between halves (+0.94).
- Days left unexplained: final 64% (75% before), foundation 11%, frame 9%, review 7%, close 6%, start 3%.
- The ranking holds between halves: +0.60, 6 of 6 shared; the final inspection is far ahead of the rest, whose order is not settled.

### 2. Contractor strengths hold

`py -m testing.agents.effects_hold sf-buildings`

- Days: 378 contractors with 10+ in each half; +0.60 between halves (p 0.010).
- Failed inspections: 173 contractors; +0.47 (p 0.010). Unlike MIMIC, outcome strengths hold too.
- Knowing the work better did not weaken them (+0.61 and +0.48 before).
- Early against late (`dates`): days +0.50 over 340, failed inspections +0.45 over 148 (both p 0.010).

### The contractor's effect or its caseload's

`py -m testing.agents.caseload sf-buildings`

- The city reviews the plans before the contractor starts, yet contractors differ there between halves almost as much as on their own stages: +0.48 (95% interval +0.32 to +0.61, p 0.005) against +0.63, over 153. They are given different work, or their own drawings slow the review.
- It does not clearly go with their own effects: +0.10 (−0.03 to +0.23), corrected for noise +0.18 (−0.05 to +0.45).

### 3. No all-rounder

`py -m testing.agents.all_rounder sf-buildings`

- 566 contractors; days effect against outcome effect −0.09, unrelated.
- 35 of the quickest 141 among the best 141 on outcome, as many as were they unrelated; the quickest ranks 109th of 566.
- With the two read on different permits −0.11 (95% interval −0.18 to −0.04, 455 contractors), corrected for noise −0.26 (−0.44 to −0.09): supports the claim, the quicker failing slightly more.

### 4. Priorities reorder the ranking

`py -m testing.agents.priorities_rank sf-buildings`: weight w on days, 1 − w on failed inspections, against the even weighting.

- w 0: +0.66, 0 of the top 10 shared; w 0.25: +0.88, 7; w 0.75: +0.87, 9; w 1: +0.62, 6.
- Ranking on outcome alone gives a wholly different top 10.

### 5. General or stage-specific strengths

`py -m testing.agents.step_specific sf-buildings`

- 160 contractors with 10+ at two stages, each stage read on a different half of the permits; effect at one stage against the other +0.35.
- Within their main stage between halves +0.60: strengths are partly general.

### 6. A stage's cost depends on the metric

- Dropped: a stage's excess is that of every permit passing through it (EVIDENCE-SNN.md); here 6 stages were too few anyway.

### 7. Matching gain

`py -m testing.agents.matching_gain sf-buildings`: 4 stages with 3+ ranked contractors, 6,092 second-half steps.

- The first half's top quarter against the rest: forecast 42% fewer days, realised 52% in the second half. In MIMIC the forecast is twice the realised (16% against 8%).

### 8. Credit backwards

`py -m testing.handovers.credit_backwards sf-buildings`: failure rate in a stage's longest quarter less its shortest.

- Final +0.040, frame +0.037, foundation +0.029, review +0.014, close −0.028, start −0.070.
- Credit ranks hold between halves +0.83: failures go with a long final, frame and foundation.

### 9. Specialists on hard cases

`py -m testing.agents.hard_cases sf-buildings`: top and bottom 139 of 558 contractors (first half), second half by stories.

- Days, top less bottom in log: under 2, −1.14; 2 to 3, −0.99; 4 or more, −0.89.
- Outcome: +0.026, +0.046, +0.031: the quickest fail a little more at every height (before: −0.037, −0.004, +0.013). No interval given, so a lean, not a finding.
- The top contractors' advantage in days shrinks on taller buildings, the reverse of MIMIC, but not clearly against each band's usual spread (`scaled`, a follow-up designed after the first results): the last less the first +0.16 (95% interval −0.14 to +0.35).

### Reading a deviation

`deviation_read sf-buildings days`, 4,168 stages of 1,500 projects, leave-one-out, 750 of zero days (counted within
their limit; rerun 2026-12-30 after a review found them left out). A lead: no pass mark was set before it ran.

- Each stage runs over r 0.8 21%. Projects with a stage over match independence up to four stages: 2 stages 35%
  against 36%, 3 44% against 49%, 4 56% against 59%. Five stages run above it, 76% against 67%.
- After a stage over, the next runs over 26%; after one within, 15%. The rest of the project runs over its medians'
  sum 62% against 48%.
- The next stage's forecast scaled by the last's log ratio (slope 0.10 to 0.11): typical error 114% against 116%,
  nearer on 785, further on 712 (p 0.06), over 0.23 both.

### Trialling a variant

`variant_trial sf-buildings days`, 16 values first appearing after a stage's first tenth (ADU = Y, new construction
and some occupancies). A lead: no pass mark was set before it ran.

- The period's conditions move the reading by a median 1.25 times; the two disagree in sign on 2 (12%). Before/after
  reads every one worse than the same period does (ADU final 3.74 against 2.86 times the others), as stages lengthened
  over the years: the period charges the variant rather than crediting it.
