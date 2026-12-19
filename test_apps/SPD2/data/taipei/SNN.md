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

- Days: 49 contractors, +0.40 between halves (p 0.010); within district +0.41; early against late +0.15 over 35
  (p 0.16), not clear of chance: over 25 years the ranking does not persist. Within the year +0.46 (p 0.010), so the
  +0.40 is not the years each contractor built in, though days ran from 0.78 of the forecast in 2002 to 1.25 in 2014.
- Outcome: +0.57 between halves (p 0.010), within district +0.57; early against late +0.34 (p 0.02), from +0.25
  before the year was held: contractors' outcomes persist over time where their pace does not.

### 2. The designer against the contractor

- 840 buildings whose contractor and designer both have 10 or more (48 contractors, 40 designers). Of Build's residual
  the contractor carries 10%, the designer 6%, the two 14%.
- The designer's effect between halves is +0.13 alone, −0.14 with the contractor held, no higher than with designers
  shuffled among each contractor's buildings (p 0.73): none seen.
- The contractor's is at the edge of chance: +0.25 with the designer held (p 0.040 against contractors shuffled among
  each designer's buildings), +0.23 within the year (p 0.069). It adds 8% of the variance where chance adds 6% (p
  0.050, within the year 0.079). A lean towards the step's own agent, not shown.
- `across_partners taipei`, `within=building.zoning`: a contractor's effect under some designers against under others
  +0.39 over 112 (+0.27 to +0.51), against +0.43 with designers shared, so it goes with the contractor. The designer's
  carries less to other contractors, +0.10 over 128 (-0.03 to +0.23), against +0.20 shared. Holding the zoning, as
  no client is recorded, changes neither (+0.37, +0.13).

### The contractor's effect or its caseload's

`caseload taipei`

- The office approves the permit before the contractor builds, yet contractors differ there between halves, +0.20 over
  123 (95% interval +0.02 to +0.35, p 0.010), against +0.40 at Build: they are given different buildings.
- One against the other +0.11 (-0.01 to +0.23), corrected for noise +0.40 (-0.04 to past 1): how much of a contractor's
  effect is its caseload is open.

### 3. No all-rounder

- 155 contractors: days effect against outcome effect +0.44; 14 of the quickest 38 among the best 38 (9.3 were they
  unrelated). With the two read on different buildings +0.31 (95% interval +0.19 to +0.42, 125 contractors), corrected
  for noise +0.82 (+0.55 to +1.25): quick contractors are quick through the occupancy approval too. Both are speed, and
  the masked owner may drive both, so the link is a firm's pace more than its quality.

### 4. Priorities reorder the ranking

- Against the even weighting: all outcome shares 4 of the top 10 (+0.81), all days 8 (+0.85). Little reordering, as
  the two effects go together (test 3).

### 5. Matching gain

- One step: the first half's top quarter against the rest, forecast 15% fewer days, realised 18%.

### 6. Specialists on hard cases

- The quickest quarter against the slowest, second half: 1 to 2 basement levels −0.23 in log, 3 or more −0.36: the
  advantage grows with depth. None below too few.

### 7. Where the room is

- Ranked from 5 buildings, 71% of Build's time is by ranked contractors (51% from 10). Diffusion 12% to 14%,
  optimisation 15% to 17% in either order, 71% left at the best: little of the time is the contractors'.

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
  Build itself about as long (703 to 821 days). The forecast already reads it (residuals +0.01 to +0.03).

### 10. Learning through the firm

- Across contractors, Build against the forecast is flat with experience (−0.01 to +0.06). Within a contractor, later
  buildings run longer (median rank correlation +0.30, 19% getting quicker), as Build ran longer over the years for
  every firm (test 8).
- With the years held (each residual less its year's median): across contractors +0.02 for a first building to −0.05
  from the 21st; within a contractor +0.02, 46% getting quicker. No learning shown.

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
