# Courts (SCALES): tests for the SNN paper

One question each. Cases in the US District Court for the Northern District of Illinois, filed 2015 to 2017; the agents are the district and magistrate judges and the two sides' attorneys, two to four a case; district judges are assigned by the court's random draw. The outcome is a motion against the plaintiff (to dismiss, for summary judgment) granted. Results go below, each under its own ### heading.

## To do

1. Random assignment holds: whether the district judges' cases differ at filing beyond chance.
2. Where improvement is needed: steps ranked by unexplained spread around the forecast, scaled by volume; the ranking held between random halves.
3. Agent strengths hold: each agent's effect on duration and on motions granted, given the case; agreement between random halves. With random assignment, a judge's effect is theirs.
4. No all-rounder: agents' effects on duration against their effects on motions granted.
5. Priorities reorder the ranking: agents ranked under weightings of duration against motions granted.
6. General or step-specific strengths: whether an agent's effect at one step predicts it at another.
7. A step's cost depends on the metric: steps ranked by share of duration and by share of motions granted.
8. Matching gain: later cases forecast with their agent and with the top-ranked one.
9. Credit backwards: motions granted credited to the steps that ran long.
10. Specialists on hard cases: whether the top agents' advantage grows with the number of defendants.

## Results

Outcome: a motion against the plaintiff granted, less its expected rate among like cases (case type and defendants band). Agent effects: median ratio to the model's forecast. Halves: random halves of the cases. Run 2026-12-16 on the master with service on the defendant, which adds a step the plaintiffs' attorneys do and so more agents to rank. Every finding of the run before stands, the step-specific strengths more clearly.

### 1. Random assignment holds

`py -m simulation.assignment_balance scales`: 51 district judges (the agents at close) with 10+ cases; how far their cases differ at filing, against the judges shuffled (200).

- No difference beyond chance in class action (p 0.30), defendants (0.56), demanded (0.69), plaintiffs (0.56).
- Clear differences in case type and sub-category (p 0.005); smaller in jury demand (0.025), origin and pro se plaintiff (0.045 each).
- So the draw is not random by case type: the judges' caseloads differ in kind (possibly related cases reassigned to one judge, or judges joining and leaving over the years). A judge's effect needs the case type held, as the forecast's like cases do.

### 2. Where improvement is needed

`py -m simulation.step_spread scales`, duration. 11 steps.

- Steps differ in spread beyond chance (p 0.005); spread ranks persist between halves (+0.95).
- Duration left unexplained: close 60%, settlement conference 12%, answer 7%, summary judgment 6%, the ruling on a motion to dismiss 5%, the motion 4%, service 3%, the rest under 3%.
- The ranking holds between halves: +0.89, 10 of the top 10 shared.
- The ruling on a motion to dismiss has the widest spread (7.1) but few cases, so it ranks fifth. Service varies widely too (4.0), but is short.

### 3. Agent strengths hold

`py -m simulation.effects_hold scales`

- Duration: 147 agents with 10+ in each half; +0.65 between halves (p 0.010).
- Motions granted: 31 agents; +0.63 (p 0.010).

### 4. No all-rounder

`py -m simulation.all_rounder scales`

- 51 agents; duration effect against outcome effect +0.32: here the quicker agents also do better on outcome, unlike MIMIC and the permits.
- 3 of the quickest 12 among the best 12 on outcome, as many as were they unrelated; the quickest ranks 16th of 51.

### 5. Priorities reorder the ranking

`py -m simulation.priorities_rank scales`: weight w on duration, 1 − w on motions granted, against the even weighting.

- w 0: +0.81, 6 of the top 10 shared; w 0.25: +0.95, 8; w 0.75: +0.93, 9; w 1: +0.78, 7.
- The top agent changes as the weight moves to motions granted, not to duration.

### 6. General or step-specific strengths

`py -m simulation.step_specific scales`

- 58 agents with 10+ at two steps; effect at one step against the other +0.16.
- Within their main step between halves +0.65: step-specific.

### 7. A step's cost depends on the metric

`py -m simulation.step_costs scales`: 11 steps with 30+ cases.

- Ranked by duration against ranked by excess motions granted: −0.66, 1 of the top 5 shared.
- Most duration: close 54%, settlement 11%, answer 10%. Most excess motions granted: the summary judgment steps (ruling, motion, response), then the response to dismissal.

### 8. Matching gain

`py -m simulation.matching_gain scales`: 7 steps with 3+ ranked agents, 11,293 second-half steps.

- Forecast: the best-ranked agent at each would take 47% less time (median step 46%).
- Realised: the first half's top quarter took 33% less than the rest in the second half.

### 9. Credit backwards

`py -m simulation.credit_backwards scales`: motions-granted rate in a step's longest quarter less its shortest.

- Answer +0.23, ruling on the motion to dismiss +0.19, ruling on summary judgment +0.13, summary judgment +0.08, settlement +0.07; close −0.02, service −0.03, reply −0.08.
- Credit ranks hold between halves only +0.45 over 11 steps (+0.36 before): not a stable finding.

### 10. Specialists on hard cases

`py -m simulation.hard_cases scales`: top and bottom 50 of 200 agents (first half), second half by defendants.

- Duration, top less bottom in log: under 2, −0.54; 2 to 3, −0.45; 4 or more, −0.45.
- Outcome: −0.14, −0.17, −0.24: the top agents' advantage on outcome grows with the defendants, as in MIMIC.

### A pilot on a sample

`py -m simulation.pilot check scales`: test 3's duration on 30 cases an agent, 200 draws, pursued where clearly above zero and dropped where clearly below 0.3. Run before service was added.

- 63 agents: the correlation reads +0.38 (median) against the full +0.58; pursued 84%, not clear 15%, dropped under 1%.
- With the agents shuffled: dropped 64%, not clear 31%, pursued 4%.
- So a pilot can spare most runs with nothing to find and rarely loses a strong effect. Motions granted cannot be piloted: too few sampled cases have a ruling.
