# DSLIB construction: testing ideas

From the source's profile (source/ARCHITECTURE.md, its figures checked 2026-12-29 by script, with the ProTrack files and a project card). No SNN testing. The importer reads the baseline schedule and the last tracking period of 24 projects, one contractor's houses and apartment building of 2016.

## SPD

RESULTS.md tests most of what SPD's Evaluation draws on: the whole and the steps, the plan corrected for bias, earned value and earned schedule at the tracking periods, the reference class, transfer between houses and apartments, re-issue, well-formedness, the master varied, product lags read from the gaps, forecasting during progress and the left-out projects mapped onto the master. Agents, eligibility and context are untested, none being recorded.

### Methods compared

- **Schedule risk analysis.** Risk profiles on 661 of the 24 projects' activities, skewed on 393 and symmetric on 268 (ProTrack's distribution codes). The project card says ProTrack's standard scenarios were used ("one of nine std. scenarios"), not the contractor's own estimates. Simulated through the baseline against the model's spread at r: the Discussion's schedule risk analysis, on Vanhoucke's own method; weak, since the profiles are defaults.
- **The network's topology.** Each card and the analysis sheet give the topology (serial-parallel, activity distribution, length of arcs, topological float) for all 231 projects (unread): descriptors of the project, once imported. The criticality and sensitivity indices (CI, SI, SSI, CRI) are given per project only, per activity just as ProTrack result fields with undocumented codes, so they cannot rank steps.

### Products on the arcs

- **Planned lags.** 52 of the 718 links in the workbooks carry a lag: overlaps of a week on 18 and of 4 days on 5, waits of 2 weeks on 9, 6 weeks on 7 and 1 week on 3, the rest single. RESULTS.md's product lags could not tell the gaps from the plan without them: the planned lag on the arc against the gap recorded, and the drying times (plastering to painting) as products with lags of their own.

### Forecasting forward and control

- **Forecasting forward.** Of the 30 residential projects mapped onto the master (2011 to 2023), 22 have tracking periods (C2019-01 and C2019-02 in the workbooks only): a timeline the 24 lack, forecasting each from those finished before it. Their contractors are not named, so how many firms they span is unknown.
- **Control over many periods.** C2011-10, C2012-17 and C2015-35 have 41 tracking periods each in ProTrack, the others 1 to 24, against the 24's two to four (plus the finish). Control and earned value compared period by period, where the 24 give three points.

### Agents and the calendar

- **Agents, from the rest of DSLIB.** Of the residential projects with resources, only C2012-17 (10 renewable resources, 41 periods, 79% of its activities on the master's steps) has tracking, its resources trades (mason, carpenter, roofer, plumber, electrician and others) and tools (concrete mixer, crane, digger); C2016-38 (9) and C2019-19 (6) are baselines only. One project: eligibility and contracts cannot be read from it.
- **The calendar as a qualification of time.** The 24's agenda is weekdays only, 8-hour days, no holidays, though the building industry's summer and winter holidays fall within them; of the five other residential projects checked, two carry holidays. The Step definition's working hours, as set by the party, against the activities spanning the holidays.

### What it cannot test

Self-selection, qualifications, tools, carbon, context beyond the calendar; materials (consumable resources on 2 of 231 projects, neither residential). Worth most to SPD for methods compared (plan, earned value, risk analysis) and for control over tracking periods, where no other source has a plan.

### Order

1. Forecasting forward on the 22 tracked residential projects, with control over their many periods.
2. Planned lags against the recorded gaps.
3. The network's topology as descriptors, once imported.
4. The schedule risk analysis.

Largest gain upstream: none outside DSLIB; within it, the projects of other sectors (163 on disk), read on masters of their own, for transfer between sectors.

### From EVIDENCE.md, claim by claim (2026-12-30)

- **Copied records left out.** The spans equal to the baseline (risk analysis 0%): once as_planned shows how many, the model fit without them and scored on the rest; if nearly all, the spans cannot test a forecast here.
