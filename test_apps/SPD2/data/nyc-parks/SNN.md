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
