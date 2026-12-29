# New York tree work: tests for the SNN paper

One question each. The agents are the contracts, named on Close order where the work is untimed (its days mostly the
contractor's) and on the line items. The crews named on the tasks are not standing crews: of 42,280 crew ids, 39,305
work on one day only, so a crew id is a day's crew, and the tests below compare contracts until a standing identity
is found (NYC Open Data's crew or staff tables, if published). The outcome is a defect found by an inspection nobody
requested within three years of the work (the importer's "defect found", at the last work step), like cases by the
order's type and the tree's trunk diameter. Results go below, each under its own ### heading.

In the sample of one planting space in ten, 1,424 orders have the outcome (42% with a defect): thin for the agent
tests. The full data would give about ten times as many.

## The tests

1. Where improvement is needed: steps ranked by unexplained spread around the forecast, scaled by volume; the ranking
   held between random halves. `step_spread nyc-trees`
2. Agent strengths hold: each contract's effect on days and on defects found, given the order; agreement
   between random halves. `effects_hold nyc-trees`
3. No all-rounder: agents' effects on days against their effects on defects found. `all_rounder nyc-trees`
4. Priorities reorder the ranking: agents ranked under weightings of days against defects found.
   `priorities_rank nyc-trees`
5. General or step-specific strengths: whether an agent's effect at one step (removal) predicts it at another
   (pruning, clear-up). Needs standing crews: a contract mostly works one step. `step_specific nyc-trees`
6. A step's cost depends on the metric: steps ranked by share of days and by share of defects found.
   `step_costs nyc-trees`
7. Matching gain: later orders forecast with their agent and with the top-ranked one. `matching_gain nyc-trees`
8. Credit backwards: defects found credited to the steps that ran long. `credit_backwards nyc-trees`
9. Specialists on hard cases: whether the top agents' advantage grows with the trunk's diameter.
   `hard_cases nyc-trees`
10. Continuity: the same agent across an order's steps, against hand-offs, on days and defects. Needs standing crews.
    `continuity nyc-trees`
11. Outcomes at team level: defects pooled by contract, where per order they are noise. `team_outcomes nyc-trees`
12. Departures: agents present in one year and gone the next; contracts end by design (one a borough and year), so
    this needs standing crews. `departures nyc-trees`
13. Emerging trends: days against the forecast, year by year. `trends nyc-trees`

14. Where the room is, and of what kind: each step's time split into case mix, persistent differences between agents
    (diffusion), each agent's own variation (optimisation) and what is left at the best (innovation). `room nyc-trees`
15. Planted trees lost within three years, by contract, genus, site and bed method; contracts' rates between halves.
    `prospecting trees-survival`
16. Methods' spread: each line item's method by year, borough and contract, and the planted tree's loss with it
    against without, within genus. `prospecting trees-methods`
17. Knowledge lost at turnover: block pruning contracts' closing days and defects by the quarter of the contract's life.
    `prospecting trees-turnover`
18. The constraint: Close order's share of the days, and what halving it would save. `prospecting trees-constraint`
19. Local learning: the work steps forecast with the inspection's risk rating read and without.
    `prospecting trees-local-learning`
20. Block pruning against single-tree pruning on defects found, by trunk diameter; block size against defects.
    `prospecting trees-block-single`
21. Defects found against the time since the work, by the kind of work. `prospecting trees-since-work`
22. Crew size against labour hours a task. `prospecting trees-crew-size`
23. Risk rating against the days to the work and against later defects. `prospecting trees-risk-time`
24. Requests' waits for inspection by priority and borough. `prospecting trees-waits`
25. The closing lag by contract kind and borough. `prospecting trees-close-lag`
26. The best time between prunings: failures (a limb or tree down, a limb hanging) per tree-year by years since the
    last pruning, by genus and trunk diameter, every planting space 2015 on, from the sources; the interval costing
    least under several weightings of a failure against a pruning. `prospecting trees-maintenance`

## Results

Run 2026-12-18 on the sample of orders made 2017 to 2019 (38,854), but for test 26, read from the sources. Outcome:
a defect found, less its expected rate among like cases. Agents: mostly contracts, whose days are mostly Close order's,
so an agent's speed here is largely when its contract closes its orders, not how fast its work is done.

### 1. Where improvement is needed

- Steps differ in spread beyond chance (p 0.005); their ranks persist between halves (+0.60).
- Days left unexplained: Close order 55%, Inspect again 32% (the time to the later inspection), Prepare tree bed 6%,
  Remove tree 4%, the rest under 2% each.

### 2. Agent strengths hold

- Days: 96 agents, +0.93 between halves (p 0.010); in follow-ups designed after the first results, within borough
  +0.91 and early against late +0.73 (39 contracts).
- Defects found, at the work step since 2026-12-18 evening, with the years from the work to the inspection held: 17
  agents, +0.34 (p 0.08); in the follow-ups, within borough the same, early against late untestable (one contract
  spans both).

### 3. No all-rounder

- 35 agents: days effect against defects effect +0.06; 2 of the quickest 8 among the best 8 on defects. With the two
  read on different orders +0.10, 95% interval −0.25 to +0.37 (31 agents): too wide to read.

### 4. Priorities reorder the ranking

- Against the even weighting: all defects shares 6 of the top 10 (+0.66), all days 5 (+0.76); first place moves
  between four contracts.

### 5. General or step-specific strengths

- 29 agents at two steps, each step read on a different half of the orders: +0.38 between steps, +0.94 within their
  main step: step-specific, as a contract mostly works one step.

### 6. A step's cost depends on the metric

- Too few steps (8 with 30 or more orders). The claim is dropped (EVIDENCE-SNN.md).

### 7. Matching gain

- The first half's top quarter against the rest: forecast 47% fewer days, realised 56% in the second half. Mostly the
  closing lag (Close order).

### 8. Credit backwards

- Defects found against a step running long, the years since the work held: Remove tree +0.09, Inspect again +0.04,
  Clear up −0.09, Inspect −0.09; the credit does not hold between halves (+0.11).

### 9. Specialists on hard cases

- Days, top quarter less bottom in log: −1.78, −1.70, −1.95 for trunks under 6, 6 to 17 and 18 inches or more: no
  growth with difficulty. Defects: +0.06, +0.12, +0.07, on 19 to 61 orders a cell.

### 10. Continuity

- Orders of two steps by one agent: 1.42 of the forecast; by two, 0.48 (84 orders). Too thin, and the agents are not
  standing crews.

### 11. Outcomes at team level

- 7 groups by job: −0.20 between halves (p 0.66). Nothing shown.

### 12. Departures

- 29 agent-bands followed by leaving: +0.46 over 16 step-bands. Contracts end by design, so not read as knowledge lost.

### 13. Emerging trends

- Days against the forecast flat over the years (-0.01 on the build of 2026-12-18 evening, +0.02 before). Defects found 36%, 41% and 53% for orders of 2017, 2018 and
  2019 (+0.16, 1,424 orders), with a later inspection's three years' follow-up in each.

### 14. Where the room is

- Rerun 2026-12-18: unranked time apart, the best quarter chosen on one half and measured on the other, both orders.
- All steps: 92% of the time by ranked contracts; in it diffusion 49% to 61%, optimisation 11% to 23%, left at the best
  27%.
- Close order (81% of the time, 99% ranked): diffusion 48% to 60%, optimisation 12% to 24%, left at the best 28%.
- The room is mostly between contracts, whichever order: closing as fast as the best quarter would save about half.

### 15. Planted trees lost

- 2,520 planted trees, 99 lost within three years (4%).
- By contract, 4% to 27% (38 contracts with 20 or more trees), but a contract's rate does not hold between halves
  (+0.18 over 37): no stable contractor quality shown.
- By genus, oaks 0% (54) to lindens 11% (38); street 4%, park 2%.

### 16. Methods' spread

- "Planting procured street trees" rose from 45% of planting orders in 2017 to 97% in 2022 as "plant procured street
  trees" fell from 49% to none: a line item renamed, not a method spreading.
- Lawn beds with the soil amended or replaced appear from 2019, in one to five contracts a year; their loss within 1
  point of the others on one genus, too few to read.

### 17. Knowledge lost at turnover

- Block pruning contracts' orders by the quarter of the contract's life: Close order 165, 141, 164 and 168 days;
  defects found 65%, 74%, 58% and 79%. No learning through a contract, no reset at the next.

### 18. The constraint

- Rerun 2026-12-18 on the 8,017 orders with timed work: Close order is a median 3% of an order's days (quartiles 1%
  and 24%), over half in 14%; halving it would cut an order's days a median 2%. The closing lag is in the untimed
  contract orders, where the work and the closing are one span.

### 19. Local learning

- The whole order forecast with the inspection's risk rating 73% typical error, without it 71%, the plain baseline
  72%. Not shown: the whole order is mostly Close order, the work steps have 22 to 40 orders each, and other descriptors
  from upstream (the order's type) stay in, so local learning is not separated.

### 20. Block against single-tree pruning

- Defects found: block pruning 70% (533 orders), single-tree pruning 59% (64), other work 23% (902), higher on larger
  trunks in each. Block size against defects: +0.02. Batching shows no cost in what a later inspection finds.

### 21. Defects against time since the work

- After block pruning: 60% under a year, 69% at one to two, 80% at two to four, 90% after four. After planting: 8%,
  13%, 34%, 48%. Findings return steadily with time.

### 22. Crew size against labour hours

- Removal: 0.25 hours a task with one or two staff to 0.75 with five or more (+0.15), likely larger trees given larger
  crews. Clear-up and pruning: no relation.

### 23. Risk rating against time to work

- Ratings of 9 to 12 worked in a median 22 days, against 31 to 49 below. The rating does not foretell a later defect
  (−0.13).
- On the risk orders by priority (`prospecting trees-limits`), days from the inspection to the last task: medians 4, 15
  and 8 at priorities 12, 11 and 10, then 113 at 9, 115 at 8, 114 at 7, 90 at 6, 21 at 5. The programme is followed at
  its top three priorities, not along the scale.

### 24. Requests' waits for inspection

- Routine requests: a median 3.3 days in Manhattan to 7.5 in Brooklyn.

### 25. The closing lag

- Block pruning: a median 102 days to close in Manhattan to 272 in Queens; the crews' orders 0 to 3 days. Other
  contracts range from about 10 days to over 700 (tree and sidewalk repair).

### 26. The best time between prunings

`prospecting trees-maintenance`: 611,437 planting spaces, about 3.0 million tree-years, 2015 to December 2026.

Rerun 2026-12-18: prunings dated by their work where the order has no finish (30,854, by the crews' last task or the
contract's last line item), a tree's time at risk ended at its removal, a year read only while a quarter of the first
year's tree-years remain (8 or 9 years for most groups). This replaces the earlier runs' 6 to 8 and 11 to 12 years.

- The time since pruning, the calendar year and the trunk size are fitted together. Before, the calendar year was taken
  out by each year's failure rate, which holds the effect of the time since pruning too (every tree counted in 2015 was
  in its first year since), and flattened the rise.
- All trees, failures per 1,000 tree-years by year since pruning: 18, 23, 25, 27, 29, 30, 31, 31. The risk rises
  fastest over the first three years and levels by the seventh. Trunks of 18 inches or more: 33 rising to 59.
- The interval costing least, by what a failure costs in prunings. Up to 10: none under 8 years pays for nearly any
  group (the largest block-pruned trunks 8). At 20: 5 years for trunks of 18 inches or more (4 under block pruning), 5
  for planes, 6 for oaks; for all trees still none under 8. At 50: 4 for all trees, 3 for the largest trunks, planes
  and oaks.
- After single-tree pruning, failures start high and fall: trees pruned because they were failing. Block pruning, a
  cycle the tree does not set, is the reading to use.
- Still in it: trunk size as measured now, not at the pruning.
