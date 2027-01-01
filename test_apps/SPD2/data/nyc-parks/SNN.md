# New York parks capital projects: tests for the SNN paper

The parks name no agent but the liaison, which is not kept (RATIONALE.md), so the agent tests cannot run; these read
the steps, the years, the boroughs and the works' outcome. Runs 2026-12-18; outputs in prospectingclaude/.

## Results

### Steps differ in how much is left unexplained

The spread around the model's forecast differs between the steps more than chance gives (0 of 200 deals, p 0.005) and
holds between halves (+0.80): Start work widest (2.2 to 4.0 times, interquartile range as a ratio), Construct
narrowest. Design leaves the most days unexplained, 39%, then Procure 29%, Construct 26%, Start work 7%
(step_spread_nyc-parks.log).

### Year by year

Days against the forecast are steady from 2010 to 2022, rank correlation -0.14 over 1,003 projects, the last years low
(0.57, 0.39) as only the quick have finished. The bad outcome, acceptable on under 80% of the inspections in the year
after, shows no trend: -0.05 over 1,219 projects (trends_nyc-parks.log).

### The boroughs' commons

Unread. Borough is a descriptor the model matches on, so a borough's own past and everyone's forecast alike (54% each,
every mix the same), and seven boroughs are too few for commons_give.

### Reading a deviation

`deviation_read nyc-parks days`, 3,117 phases of 852 projects, leave-one-out, 124 of zero days (counted within their
limit; rerun 2026-12-30 after a review found them left out). A lead: no pass mark was set before it ran.

- Each phase runs over r 0.8 33%. Projects with a phase over run above independence's share: 3 phases 62% against
  49%, 4 76% against 59%; the phases' own excess accounts for most of it.
- After a phase over, the next runs over 39%; after one within, 30%. The rest of the project runs over its medians'
  sum 49% against 47%.
- The next phase's forecast scaled by the last's log ratio (slope 0.03 to 0.04): no change (64% against 63%, p 0.25).
