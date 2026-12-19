# Washington public buildings: tests for the SNN paper

The agents are the firms, at the trades' steps alone. Bid and Close are the agency's, Start is the prime's wait for
the first trade, and the agent of Collect affidavits is whichever firm filed last, so none is read as a firm's work.
No outcome is recorded, so nothing here reads quality. An effect is the median of a firm's log ratios to the forecast,
leave-one-out. Run 2026-12-18; outputs in prospectingclaude/ and data/prospectingclaude/ (across datasets).

Not testable: an all-rounder and credit backwards, which need an outcome. Priorities could be read on days against
labour hours, both costs; not yet run.

## Results

### The firm's effect or its caseload's

`caseload washington`

- The agency's bid and award come before a subcontractor arrives, so a firm cannot change them. Firms still differ
  there, +0.19 between halves over 393 (95% interval +0.10 to +0.30, p 0.005): they are given different work.
- That does not go with their own effects (+0.44 between halves): one against the other -0.06 (-0.13 to +0.02).
- The award says little of how long the work will run (+0.06 over projects), so this clears only the caseload it can
  show.
- Firms compared within the same agency: +0.19 (+0.08 to +0.30), against +0.38 on the same records. About half of what
  looks like the firm's may be its agency's.

### Firms' strengths hold

`effects_hold washington`, `dates`, `within=band`

- 412 firms with 10 or more in each half: +0.54 between halves, within the year +0.56, early against late +0.48 over
  365 (p 0.010 each).

### How long a strength lasts

`effects_fade washington`

- Each firm read from five projects a year, so every reading is as noisy as another. Two readings of one year agree
  +0.27 (+0.21 to +0.34); one year apart +0.28, two +0.24, three and four +0.16, five +0.11 (-0.01 to +0.25).
- The same on the firms read four or more years apart, so it is the strength fading, not the firms changing. Records
  hold their worth for about two years.

### With other primes

`across_partners washington`, `within=client`

- A subcontractor's effect under some primes against its effect under others: +0.40 over 557 firms (+0.35 to +0.46),
  against +0.45 with the primes shared. A prime's effect carries to other subcontractors as well: +0.40 over 268
  (+0.30 to +0.50).
- With the client held, the subcontractor's +0.19 (+0.13 to +0.26) and the prime's +0.17 (+0.02 to +0.30): about half
  of each was the agency's. Little of the rest was the prime's (-0.04, -0.07 to -0.00).

### When a firm leaves

`leavers washington`

- 90 firms whose last project ends a year or more before the record does. Their clients' other work at the firm's main
  step, the year after against the year before, beyond other clients: -0.13 in log (-0.29 to +0.02), so no slower.
  Stayers at a date of their own +0.00.
- By the leaver's own effect before leaving, each half against the stayers: the quicker 45 (median -0.46) -0.18 (-0.41
  to +0.06), the slower 45 (median +0.35) -0.08 (-0.25 to +0.10). Neither shows a loss.

### The trade's firm and the prime

`two_agents washington power start`, `two_agents washington plumbing start`, where the two are different firms

- Power, 1,197 projects: the trade's firm alone carries 32% of the variance left, the prime 31%, the two 37%. Each adds
  variance beyond chance (p 0.010), but neither's order holds beyond chance with the other held (p 0.34 and 0.15).
- Plumbing, 640 projects: 10%, 12% and 18%. Both hold with the other held: the plumber +0.46 (p 0.020), the prime +0.53
  (p 0.030).

### General or step-specific strengths

`step_specific washington`, `within=band`, `related`

- A firm's effect at one trade against its effect at another, on different projects: +0.23 over 131 firms (+0.05 to
  +0.41), against +0.48 at its main trade. But 36% of the trades' records give one span for two or more of a firm's
  trades, which makes it alike at all of them.
- Without those records: between jobs +0.08 (-0.19 to +0.31, 25 pairs), within a job +0.23 (-0.38 to +0.73, 11),
  against +0.44 within a trade. Not shown general.

### Learning

`learning washington`, `new`

- With the firm, the year and the contract's size held: days +1.1% for each doubling of a firm's count at the step (-2.4%
  to +4.9%) over 793 firms. None seen.
- Firms new to a step since 2021: -10.8% (-24.7% to +17.9%) over 55, too few.

### Top firms stay ahead

`matching_gain washington`

- 31 steps: the first half's top quarter against the rest, forecast 36% fewer days, realised 35%. No work was
  reassigned, so this is not a gain from matching.

### Hard cases

`hard_cases washington`, `scaled`, by contract amount

- The quickest quarter against the slowest, second half: -1.42 in log under $100,000, -0.77 to $1,000,000, -0.52 above.
- Small contracts vary more (usual spread 2.13 in log against 1.41). In usual spreads the lead still shrinks: -0.71,
  -0.48, -0.37, the last less the first +0.33 (+0.11 to +0.48). With firms ranked within each size it is at the edge
  (+0.29, -0.06 to +0.48).

### Steps differ in how much is left unexplained

`step_spread washington`, every step

- 46 steps: the spread around the forecast runs from 2.99 times (concrete-delivery) to 15.35 (cleaning), median 4.43;
  beyond chance (p 0.005), the order between halves +0.82.
- Most days left unexplained: affidavits 8.7%, carpentry 8.4%, labouring 7.5%, power 7.3%.

### Where the room is

`room washington`

- Ranked firms (10 or more steps) hold 63% of the time at the steps read. Of it, diffusion 23% to 33%, optimisation 25%
  to 35%, by the order taken, 42% left at the best.

### What is still to come

`next_nodes washington`

- The components begun later than half the median project's span, 6,509 projects forecast: Brier skill +0.10 given its
  descriptors, +0.08 from its selection alone, against the base rate.
