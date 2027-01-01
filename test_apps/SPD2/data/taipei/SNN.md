# Taipei buildings: tests for the SNN paper

One question each. The agents are the contractors at Build and the designers at Apply for permit; the owner is masked
and the office's inspectors not named. The outcome is the occupancy permit's approval in its slowest quarter (175 days
or more against the Act's 10-day inspection), so mostly the corrections the inspection asked for: a rough read of the
building's quality, like cases by main use and building area, public use and the year (before 2006, 2006 to 2010,
2011 to 2015, 2016 on) held (simulation.outcomes), as its rate rose from 11% to 17% of buildings first recorded in
2001 to 2005 to about a third from 2011 (trends.txt). Results below,
each under its own ### heading; outputs in data/prospectingclaude/ (across datasets) and prospectingclaude/.

1. Contractor strengths hold, between halves, early against late, and within district. `effects_hold taipei`,
   `dates`, `within=district`
2. The designer against the contractor: Build's time split between the two firms. `two_agents taipei build apply`
3. No all-rounder. `all_rounder taipei`
4. Priorities reorder the ranking. `priorities_rank taipei`
5. Matching gain. `matching_gain taipei`
6. Specialists on hard cases, by basement levels. `hard_cases taipei`
7. Where the room is, contractors ranked from 5 buildings. `room taipei min=5`
8. The Act's limits followed, and work bunching at them. `prospecting taipei-deadlines`
9. Batch size: buildings on one permit. `prospecting taipei-batch`
10. Learning through the firm: Build against the contractor's buildings before. `prospecting taipei-learning`
11. Incentives spreading through the firms who work together. `prospecting taipei-incentives`

Not testable: credit backwards and teams (4 steps, 4 jobs); step-specific strengths (only Build names its agent).

## Results

### 1. Contractor strengths hold

- Days: 43 contractors, +0.47 between halves (p 0.010); within district +0.47; early against late +0.46 over 34
  (p 0.020): over 25 years the ranking persists. Within the year +0.46 (p 0.010), so the +0.47 is not the years each
  contractor built in, though days ran from 0.78 of the forecast in 2002 to 1.25 in 2014.
- Outcome: +0.66 between halves (p 0.010), within district +0.66; early against late +0.24 (p 0.11), not clear of
  chance: contractors' pace persists over time where their outcomes are not shown to.

### 2. The designer against the contractor

- 785 buildings whose contractor and designer both have 10 or more (45 contractors, 38 designers). Of Build's residual
  the contractor carries 11%, the designer 6%, the two 14%.
- The designer's effect between halves is +0.22 alone, +0.11 with the contractor held, no higher than with designers
  shuffled among each contractor's buildings (p 0.31): none seen.
- The contractor's is at the edge of chance: +0.21 with the designer held (p 0.11 against contractors shuffled among
  each designer's buildings), +0.21 within the year (p 0.14). It adds 8% of the variance where chance adds 6% (p
  0.050, within the year 0.040). A lean towards the step's own agent, not shown.
- `across_partners taipei`, `within=building.zoning`: a contractor's effect under some designers against under others
  +0.33 over 102 (+0.18 to +0.44), against +0.36 with designers shared, so it goes with the contractor. The designer's
  carries less to other contractors, +0.12 over 114 (-0.00 to +0.29), against +0.18 shared. Holding the zoning, as
  no client is recorded, changes neither (+0.32, +0.12).

### The contractor's effect or its caseload's

`caseload taipei`

- The office approves the permit before the contractor builds, and contractors do not differ there: +0.02 between
  halves over 116 (95% interval -0.16 to +0.20, p 0.47), against +0.35 at Build. The permit's time does tell of
  Build's (+0.23 over buildings), so no difference shows in the buildings contractors are given.
- One against the other +0.05 (-0.11 to +0.18).

### 3. No all-rounder

- 142 contractors: days effect against outcome effect +0.26; 12 of the quickest 35 among the best 35 (8.6 were they
  unrelated). With the two read on different buildings +0.19 (95% interval +0.06 to +0.31, 121 contractors), corrected
  for noise +0.52 (+0.17 to +1.01): quick contractors are quick through the occupancy approval too. Both are speed, and
  the masked owner may drive both, so the link is a firm's pace more than its quality.

### 4. Priorities reorder the ranking

- Against the even weighting: all outcome shares 4 of the top 10 (+0.74), all days 5 (+0.81). The two effects go
  together only loosely (test 3), so the top of the ranking moves with the weights.

### 5. Matching gain

- One step: the first half's top quarter against the rest, forecast 13% fewer days, realised 8%.

### 6. Specialists on hard cases

- The quickest quarter against the slowest, second half: 1 to 2 basement levels −0.08 in log, 3 or more −0.24: the
  advantage grows with depth. None below too few.

### 7. Where the room is

- Ranked from 5 buildings, 70% of Build's time is by ranked contractors (51% from 10). Diffusion 11% to 13%,
  optimisation 15% to 18% in either order, 72% left at the best: little of the time is the contractors'.

### 8. Deadlines

- Start work: 63% within the 6 months allowed, 91% within 9 once extended; 556 started in the month before 6 months,
  432 in the month after.
- Build: a median 0.74 of the months allowed, 33% over; 369 finished in the last tenth before the limit, 242 in the
  first tenth after.
- Work bunches at the extended limit to start: 1,068 started in the ninth month, against 404 in the eighth and 254 in
  the tenth. At 6 months and at the end of the months allowed the fall is only a little steeper than those either side
  (0.78 of the month before, against 0.95 and 0.94; 0.66 of the tenth before, against 0.85 and 0.89). Build's share
  over rose from 28% to 30% in 2000 to 2009 to 41% to 42% from 2015.
- The rule fits small buildings badly (`prospecting taipei-allowance`): it gives 4 months a basement level and 3 a
  storey, where buildings took 14.5 months and 2.6 and 0.7. Over it: 78% with no basement, 41% with one level, 8% with
  four; so the share over partly reflects the rule, not lateness.

### 9. Batch size

- New homes: a median 703 days a building on a permit of one, 410 of two, 200 of three to five, 85 of six or more,
  Build itself about as long (703 to 821 days). The forecast already reads it (residuals −0.01 to +0.05).

### 10. Learning through the firm

- Across contractors, Build against the forecast is flat with experience (−0.02 to +0.06). Within a contractor, later
  buildings run longer (median rank correlation +0.26, 20% getting quicker), as Build ran longer over the years for
  every firm (test 8).
- With the years held (each residual less its year's median): across contractors +0.02 for a first building to −0.03
  from the 21st; within a contractor +0.08, 41% getting quicker. No learning shown.

### 11. Incentives spreading

- Named in the permit's notes, 2015 to 2019 against 2020 to 2024: the green building label 31% to 63%, the floor area
  bonus 10% to 46%, the unsafe old building scheme 2% to 36%, smart building 5% to 21%, urban renewal 18% to 15%. 2025
  on is too few permits.
- Designers not yet using a scheme took it up more where a contractor they had worked with already had, within the
  year and the designer's size (permits before: 1 to 2, 3 to 9, 10 or more): +23.7 points for the unsafe old building
  scheme (3 strata), +12.7 smart building, +4.3 urban renewal, +3.3 floor area bonus, +3.2 green label; each beyond
  the contractors shuffled among the year's permits (p 0.005 to 0.010, 200 shuffles).
- With the district held too, the strata thin to 1 or 2 with 10 or more designers both exposed and not (none for the
  unsafe old building scheme and smart building): the floor area bonus +3.8 (p 0.005), urban renewal −2.8 (p 0.87),
  green label 0.0 (p 0.66), on one or two strata each. Unread: too few designers a district to hold it, so contact
  and a shared market (renewal sites, a district, a kind of owner) are not told apart.

### A floor on harm

`prospecting taipei-unoccupied-designers`: building permits to 2019 never occupied, by designer, halves split at
2008-05-15; 130 designers with 5 or more permits in each half; 10% unoccupied in the first. A lead: no pass mark was
set before it ran.

- A designer's share in one half does not carry to the other: rank correlation 0.05. A floor at twice the first
  half's share would have excluded 21 designers, whose second-half share is 2.0 points above the rest's, reached by
  26% of 200 shuffles. A floor on the designer would exclude by chance. The contractor, nearer the building's
  completion, is named only on occupancy, so cannot be read.

### Reading a deviation

`deviation_read taipei days`, 6,610 steps of 1,322 buildings, leave-one-out, a lead (2026-12-30).

- Each step runs over r 0.8 20%, as nominal. Buildings with a step over: 59% against independence's 67% (5 steps).
- One step's deviation says much: after a step over the next runs over 42%, after one within 22%. The rest of the
  building over its medians' sum 63% against 47%.
- Judging the next step against what it received helps a little: typical error 53% against 55%, nearer on 2,089,
  further on 1,732 (p < 0.001), over 0.25 against 0.24.
