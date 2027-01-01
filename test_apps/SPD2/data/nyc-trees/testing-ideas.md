# NYC trees: testing ideas

From the source's profile (source/ARCHITECTURE.md, its figures checked 2026-12-29 by script). SNN.md runs 26 tests on the sample, mostly on contracts, as crew ids last a day (39,305 of 42,280); the ideas below are those it does not cover. The importer keeps one planting space in ten and orders made 2017 to 2019, about 4% of the closed orders.

## SNN

### The full data

- **Ten times the sample, and 2015 to 2026.** 938,659 closed orders, tasks and contract items to 2026. SNN.md's agent tests were thin on 1,424 outcomes; the full data gives many times as many, fewer in the recent years that lack three years' follow-up. Contracts over their whole lives, and the years since 2019 for trends. Labour hours stay 2017 to 2019 only.

### Agents

- **The task entity.** 18 groups on the tasks, "the group responsible for performing work" (a utility-line unit on wire clearance, a horticulture unit watering and planting), unread now. Standing, where a crew id lasts a day: groups span 4 to 13 years. Coarse: group 0 holds 81% of the tasks. A standing agent for SNN.md's agent tests, continuity and departures (tests 10 and 12).
- **Staff by grade.** Climbers, pruners, foresters, gardeners counted on each task: the crew's make-up as context on the labour hours (test 22 reads size only).
- **The public as an agent.** Requests from 311 (816,376), the public website (276,534), the Tree Map (8,081); 165,037 requests have duplicates (up to 670), demand on one tree as a signal before the work. Whether reports are borne out: condition not found 95,071, insufficient information 51,976, inspected with no order 165,810, against 259,786 completed. The false-alarm rate by source.

### The contract

- **Unit prices.** The same line item priced differently by contract: a 2.5 to 3 inch street tree planted at $460 to $2,000 over 96 contracts, new sidewalk beds $18 to $62 over 114. The bid as the contract's term: whether a dearer contract plants trees that survive (test 15's loss), closes sooner, or neither.
- **Request priority.** Commitment 6,054 and ASAP 3,654 against 1.15 million routine: a promise made to a caller, against the days to the work (test 24 reads routine only).
- **Recommended species** (5% of orders): mostly on pruning and removal orders, on few planting orders, so it reads as the tree's species, not a planting specification; it cannot be set against what was planted.

### Failures and rework kept

- **Cancelled orders.** 117,269, with reasons: void 10,734, EAB treatment expired 2,075, previously pruned 1,070, duplicate 1,014, overwritten in FY19 and FY20 2,306. Work planned and not done: duplicates and "previously pruned" as an inspection's error, expiry as a contract lapsing.
- **Pending and alternate orders.** 69,500 and 32,271: work deferred or replaced.

### Queues and workload

- **The open backlog.** 418,252 orders open, 266,894 of them block pruning, most made 2022 to 2026. The queue an order joins as context on Close order (55% of unexplained days, test 1) and on the wait to inspection; and the closed-only cut's bias, the slow orders still open.

### Integrity of records

- **Reinspections.** 2,784, each naming the inspection that triggered it: an inspection checked by another.
- **Inspection depth.** Level 1 visual 584,930, Level 2 basic 1,175,179, Level 3 advanced 1,977: the same tree read with more or less care, whether the deeper inspection finds what the shallower missed.
- **Mis-dated line items.** Contract-work dates from 1899 to 6527: entries typed by hand, by contract.
- **Bulk closing.** Block pruning closed a median 102 to 272 days after the work by borough (test 25): the closing as an office's batch, not the work's end.

### Tools and materials

- **Equipment** on the work order: the tool a step needs, as a descriptor and as a tool on the step.
- **Tree guards.** Helpful 4,288, harmful 219 on planting spaces: a material fitted (Fit guard) judged later, harm from a material.

### Rare harm and the outside

- **Storms.** The Storm project (22,593 orders); tasks peak in August 2020 (7,987; Tropical Storm Isaias that month, from knowledge, not in the data). A surge of harm: forecasts during and after, and whether recent pruning spared trees.
- **Emerald ash borer.** 60,740 orders: a pest arriving, treatment spreading, and ash losses against it.
- **Weather** by day joins on real dates.

### Context

- **The site.** Sidewalk damage and ratings, jurisdiction (Green Thumb gardens 5,154), do-not-plant spaces (4,521), overhead utilities (3%), wire conflict: the site as the work finds it, and eligibility for planting.

### Beyond forecast error

- **Screening.** Flag requests forecast to be "condition not found" before a forester is sent, and count the catch.
- **Choosing a contract.** Among contracts of one kind in a borough and year, the cheaper against the quicker and the one whose trees survive.

### What it cannot test

- Foresters and inspectors: unnamed. Individual staff: counts by grade only. Labour hours outside 2017 to 2019. The sanitation department as a second agency: wood flagged for its pickup on 61% of orders, its removal dated in August 2020 only.

### Order

1. The full data, SNN.md's agent tests rerun with the task entity as the agent.
2. Unit prices as the contract's term, against survival and closing.
3. The 2020 storm and the ash borer as shocks.
4. Cancelled orders and requests not borne out, as failures.
5. The open backlog as queue context.
6. The rest.

Largest gain upstream (not downloaded): the contract awards (Checkbook NYC, by contract number), naming each contract's firm, so contracts become contractors across years and boroughs; the 2015 street tree census (TreesCount), volunteers' readings of every street tree with stewardship signs, volunteer care as the commons against the city's work; 311 in full, with the callers' descriptions.

## SPD

RESULTS.md tests the whole order against the baseline, the descriptors and fallback, Close order, labour hours and cost, and the length of the past; the work steps are too few in the sample to read. Where an idea is above, only its SPD reading is given here.

### Eligibility and agents

- **Two kinds of agent on one skillset.** Of the 938,659 closed orders, those under a contract against those without (city crews): tree removal 8,700 against 85,562, pruning 3,253 against 44,328, street planting 73,538 against 6,200, block pruning 418,792 against 59,544. The same step held by either, comparability between them on like orders, as the master's skillset lanes intend.
- **Qualifications as recorded** (above, Staff by grade): the skillsets present on the crew against the steps it took, eligibility by grade from the records.
- **The public as the need's agent** (above, The public as an agent): requests not borne out as a selection begun in error.

### Contract

- **A contract across projects.** Block pruning in 2017 to 2019: 230,146 orders closed on 20,718 street-days, a median 4 a street and day, under 2 to 8 contracts per borough and year. A contract spanning projects, its size a scale descriptor (read at closing now, so not yet in the forecasts).
- **The bid as the term** (above, Unit prices): price as a contract term, against delivery and survival.
- **A term promised** (above, Request priority): the days to the work by priority; no term length is stated for Commitment or ASAP, so there is no term to read against.

### Selection and extension

- **Forecasting the process.** Of 845,915 closed orders that reach a planting space through their inspection, 502,403 are followed by a later inspection of the space, 120,588 within a year, 48,438 of those rating the tree poor, critical, dead or unknown; 59,700 are followed by a new closed order on the space within a year (the earlier 66,350 defects and 89,507 new orders not reproduced by these measures). Extension by later inspections: the Discussion's likelihood of further selections, by the work done, its agent and the time since.
- **Failures and the need cut** (above, Cancelled orders, Pending and alternate orders): work planned and not done, the selection cut during execution.

### Tools and materials

- **Equipment and guards** (above, Tools and materials): a tool on the step, a material judged later.

### What it cannot test

Individual staff (counts by grade), foresters and inspectors (unnamed), labour after 2019, self-selection, carbon. Worth to SPD for two agent types on one skillset and extension by inspection.

### Order

1. The full data (above), so the work steps can be read.
2. Two kinds of agent on one skillset.
3. Forecasting the process from the later inspections.
4. The contract across projects and its terms.

Largest gain upstream: as for SNN, the contract awards naming each contract's firm, so the contract side becomes agents.

### From EVIDENCE.md, claim by claim (2026-12-30)

Only what the sections above do not hold, in the order to test.

- **Work repeated as often as the selection determines.** Block pruning: the trees on the block (25,116 blocks) as the quantity behind the step.
- **A later finding as a forecast.** The chance a later inspection finds a defect, as the work runs.
- **The fiscal year's end.** As nyc-parks: closings bunched before 30 June, and quicker.
- **Weather.** For planting, by day and borough; fetched, so raised before it is.
