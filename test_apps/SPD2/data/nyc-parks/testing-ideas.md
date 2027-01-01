# NYC parks: testing ideas

From the source's profile (source/ARCHITECTURE.md, its figures checked 2026-12-29 by script). SNN.md runs three tests on the capital projects (the steps' spread, the years, the boroughs' commons, unread). No agent is named but the liaison, so the agent tests could not run. RESULTS.md holds the SPD testing; the importer uses the inspections only as the works' outcome.

## SNN

### The inspections as a process of their own

- **A timed step with an agent.** 154,388 inspections from 1999 to 2026, begin and end on every row: a median 18 minutes, 9% under 5, 10% over 53. 51 inspectors, numbered; six rounds a year. A step with an agent, a time and a quality, in numbers the capital projects lack: the agent tests SNN.md could not run (effects hold, no all-rounder, step-specific strengths), on minutes and ratings.
- **Careers.** Inspector 4 spans 1999 to 2026 (11,495 inspections), inspector 31 2003 to 2026 (18,348); 32 have 500 or more. Learning, stability and newcomers over decades.
- **What the inspection covers.** inspected-features (53,649 features, 20 kinds, per park or zone), the park's acres and type, athletic facilities and structures: the descriptors of the inspection step, known before it.
- **Workload and context.** Inspections an inspector does that day, the season, visitors counted (46%), closure, snow (177 unrated inspections with snow in the comment).
- **The schedule.** Six rounds a year, about 25,000 inspections each: a park's due inspection as a contract, with gaps where a round is missed.

### Integrity of records

- **Raters disagree.** Among the 32 inspectors with 500 or more PIP inspections, the share rated unacceptable runs from 4% to 27%. Consecutive ratings of a park within 14 days agree 75% of the time with a different inspector (242 of 324), 85% with the same (35 of 41). Each inspector covers a median 741 parks, so severity can be read with the park held. Two-inspector visits (2,615) as a direct check.
- **The inspector held in the capital projects' outcome.** Acceptable after is read from whoever inspected; with raters this far apart, it needs the inspector held, or reads from inspectors who rated the park both before and after.
- **Entered after the visit.** The entry date is the visit's day on 99% (29 over a week): little to find.
- **Month dates.** Every capital date on the first of a month: phases known to a month either way.
- **Comments.** 21% of inspections carry one: text beside the rating, its words as signals of the rating.

### The capital projects' contracts and agents

- **Projected against actual completion.** Construction ends in its projected month on 450 of 1,564, design 316 of 1,802, procurement 152 of 1,708. The tracker keeps only the latest projection, revised to the actual on many (RATIONALE.md): a deadline kept or a forecast rewritten, which this file cannot tell apart, so Parkinson is not testable here.
- **Adjusted completions.** Design 655, procurement 930, construction 479 with an actual: a re-issued contract, but dated late (equal to the actual on half).
- **One budget line, many sites.** fmsid shared by 38 groups of 132 projects; one project, Bronx and Queens roofing, over 27 parks. A contract held across projects, and related projects as network position.
- **Funding bands.** 633 projects give a band, not a sum: a categorical descriptor, where it is now left unset.
- **The liaison, numbered.** 7 named liaisons over 2,320 projects (the busiest 681), kept out as named people (RATIONALE.md). Numbered, a manager's effect over the whole project: thin, readable for the busiest four.

### Context

- **Maintenance agreements.** 148 fields under a partner's maintenance: a second agent on upkeep, context on the after-ratings.
- **Weather.** Real dates: rain and snow by day as context on cleanliness and the inspection's minutes, and on construction by month. Needs fetching.

### Beyond forecast error

- **Screening.** Flag parks forecast to rate unacceptable at the next round, and count the catch.

### What it cannot test

- The capital projects' designers, contractors and procurement staff: unnamed. Contracts from the tracker's latest-only projections. Rare harm: the safety rating is on 1%. Tools and materials.

### Order

1. The inspections as a process: the inspector as agent on minutes and ratings, careers, rater agreement with the park held.
2. The inspector held in the capital projects' outcome.
3. The liaison numbered, as the projects' one agent.
4. The rest.

Largest gain upstream (not downloaded): Checkbook NYC's contracts, keyed by the budget line, naming each construction contract's firm and its registration date (agents for Construct and Start work); earlier copies of the tracker, if archived, for the projections as first set, which would make the deadline test clean; 311 service requests on parks, a signal before the inspection.

## SPD

RESULTS.md tests the whole project and its four phases against the baseline, the descriptors, fallback, funding, the length of the past and the kinds of work. Every project has the same four phases and no agent is named on them, so a derived process and the agent tests are untestable on the capital projects. Where an idea is above, only its SPD reading is given here.

### Eligibility and agents

- **The inspections as a second process** (above, The inspections as a process of their own): a step with numbered agents where the projects have none. Exposure, floors, contracts over the eligible and attribution on the inspection step, its descriptors the features inspected.
- **The rater as the control's agent** (above, Raters disagree): the inspection is Control on the project's product, its agent's severity held before its rating is read as the outcome. The outcome, acceptable after, has never been evaluated (RESULTS.md, Not usable).

### Contract

- **A contract across projects** (above, One budget line, many sites): a job held across several projects, where a contract is a job within one. Whether the shared line's projects run together.
- **Re-issue dated late** (above, Adjusted completions): a re-issued term, unreadable as forecast input while equal to the actual on half.

### Methods compared

- **The agency's plan as a rival.** The planned phase lengths are mostly standard: of the projects with a phase's start and projected completion, a year's design on 26% of 2,323, nine months' procurement on 63% of 2,276, a year's construction on 40% of 2,206 (the earlier 27% of 1,976, 58% of 1,780 and 45% of 1,713 not reproduced by that measure). The plan against the forecast; the tracker keeps only the latest plan, revised to the actual on many (construction 450 of 1,564), so the plan read as it stood, not as first set.

### The master's order

- **Phases begun out of order.** Construction starts before procurement's actual completion on 113 of 2,218 projects with that completion (the earlier 102 of 1,708 not reproduced): work orders under a contract already running perhaps, departures from the master's order. Already a finding (RESULTS.md, Not usable; RATIONALE.md): no test.

### What it cannot test

Agents of the capital projects, a process derived from the selection, self-selection, tools, materials, carbon. Worth to SPD for the inspections as a step with agents and Control on the product.

### Order

1. The inspections as a second process with agents, the rater held.
2. The plan as a rival.
3. A contract across projects.

Largest gain upstream: as for SNN, Checkbook NYC's contracts (firm and registration date) for agents and the contract's start, and earlier tracker copies for the plan as first set.

### From EVIDENCE.md, claim by claim (2026-12-30)

- **The fiscal year's end.** The city's year ends 30 June (from knowledge): do phases close bunched before it, and those closing just before run shorter than their forecasts?
