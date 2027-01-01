# Washington public buildings: tests for the SNN paper

The agents are the firms, at the trades' steps alone. Bid and Close are the agency's, Start is the prime's wait for
the first trade, and the agent of Collect affidavits is whichever firm filed last, so none is read as a firm's work.
No outcome is recorded, so nothing here reads quality. An effect is the median of a firm's log ratios to the forecast,
leave-one-out. Run 2026-12-22 on the build of 2026-12-18 evening; outputs in prospectingclaude/ and data/prospectingclaude/ (across datasets).

Not testable: an all-rounder and credit backwards, which need an outcome. Priorities could be read on days against
labour hours, both costs; not yet run.

## Results

### The firm's effect or its caseload's

`caseload washington`

- The agency's bid and award come before a subcontractor arrives, so a firm cannot change them. Firms still differ
  there, +0.23 between halves over 329 (95% interval +0.13 to +0.33, p 0.005): they are given different work.
- That does not go with their own effects (+0.28 between halves): one against the other -0.02 (-0.11 to +0.07).
- The award says little of how long the work will run (+0.05 over projects), so this clears only the caseload it can
  show.
- Firms compared within the same agency: +0.15 (+0.02 to +0.26), against +0.25 on the same records. About 40% of what
  looks like the firm's may be its agency's.

### Firms' strengths hold

`effects_hold washington`, `dates`, `within=band`

- 342 firms with 10 or more in each half: +0.46 between halves, within the year +0.46, early against late +0.38 over
  292 (p 0.010 each).

### How long a strength lasts

`effects_fade washington`

- Each firm read from five projects a year, so every reading is as noisy as another. Two readings of one year agree
  +0.19 (+0.13 to +0.25); one year apart +0.18, two +0.11, three +0.10, four +0.15, five +0.12 (+0.01 to +0.22).
- The same on the firms read four or more years apart, so it is the strength fading, not the firms changing. Records
  lose about a third of their worth within two years, then hold.

### With other primes

`across_partners washington`, `within=client`

- A subcontractor's effect under some primes against its effect under others: +0.30 over 468 firms (+0.23 to +0.37),
  against +0.33 with the primes shared. A prime's effect carries to other subcontractors as well: +0.40 over 242
  (+0.32 to +0.49).
- With the client held, the subcontractor's +0.12 (+0.04 to +0.18) and the prime's +0.23 (+0.11 to +0.37): about half
  of each was the agency's. Little of the rest was the prime's (-0.04, -0.09 to +0.01).

### When a firm leaves

`leavers washington`

- 84 firms whose last project ends a year or more before the record does. Their clients' other work at the firm's main
  step, the year after against the year before, beyond other clients: -0.10 in log (-0.28 to +0.05), so no slower.
  Stayers at a date of their own +0.01.
- By the leaver's own effect before leaving, each half against the stayers: the quicker 42 (median -0.47) -0.07 (-0.31
  to +0.17), the slower 42 (median +0.26) -0.14 (-0.36 to +0.05). Neither shows a loss.

### The trade's firm and the prime

`two_agents washington power start`, `two_agents washington plumbing start`, where the two are different firms

- Power, 1,032 projects: the trade's firm alone carries 22% of the variance left, the prime 22%, the two 25%. The prime
  adds variance beyond chance (p 0.020), the trade's firm at the edge (p 0.079); neither's order holds beyond chance
  with the other held (p 0.29 and 0.31).
- Plumbing, 535 projects: 8%, 8% and 15%. With the other held the prime holds, +0.58 (p 0.010), the plumber does not,
  +0.17 (p 0.14).

### General or step-specific strengths

`step_specific washington`, `within=band`, `related`

- A firm's effect at one trade against its effect at another, on different projects: -0.01 over 115 firms (-0.20 to
  +0.17), against +0.41 at its main trade. And 37% of the records give one span for two or more of a firm's trades,
  which would make it alike at all of them.
- Without those records: between jobs +0.10 (-0.38 to +0.45, 17 pairs), within a job +0.03 (-0.48 to +0.58, 9),
  against +0.30 within a trade. Not shown general.

### Learning

`learning washington`, `new`

- With the firm, the year and the contract's size held: days +3.0% for each doubling of a firm's count at the step (-1.6%
  to +8.1%) over 671 firms. None seen.
- Firms new to a step since 2021: -15.8% (-29.1% to +5.4%) over 47, too few.

### Top firms stay ahead

`matching_gain washington`

- 28 steps: the first half's top quarter against the rest, forecast 36% fewer days, realised 32%. No work was
  reassigned, so this is not a gain from matching.

### Hard cases

`hard_cases washington`, `scaled`, by contract amount

- The quickest quarter against the slowest, second half: -0.87 in log under $100,000, -0.52 to $1,000,000, -0.30 above.
- Small contracts vary more (usual spread 2.04 in log against 1.60). In a follow-up designed after the first results, in usual spreads the lead still shrinks: -0.43,
  -0.32, -0.19, the last less the first +0.24 (+0.08 to +0.39). With firms ranked within each size, +0.31 (+0.01 to
  +0.51).

### Steps differ in how much is left unexplained

`step_spread washington`, every step

- 46 steps: the spread around the forecast runs from 3.45 times (carpentry) to 17.82 (cleaning), median 5.18;
  beyond chance (p 0.005), the order between halves +0.64.
- Most days left unexplained: affidavits 8.6%, carpentry 7.7%, labouring 7.4%, power 7.1%.

### Where the room is

`room washington`

- Ranked firms (10 or more steps) hold 61% of the time at the steps read. Of it, diffusion 14% to 22%, optimisation 28%
  to 36%, by the order taken, 49% left at the best.

### What is still to come

`next_nodes washington`

- The components begun later than half the median project's span, 6,509 projects forecast: Brier skill +0.10 given its
  descriptors, +0.08 from its selection alone, against the base rate.

### Reading a deviation

`deviation_read washington days`, 12,015 steps of 1,430 projects, leave-one-out, 1,490 of zero days (counted within
their limit; rerun 2026-12-30 after a review found them left out). A lead: no pass mark was set before it ran.

- Each step runs over r 0.8 26%, not 20%. Projects with a step over run above independence's share: 4 steps 53%
  against 59%, 5 73% against 67%, 6 or more 83% against 74%.
- One step's deviation says much here: after a step over, the next runs over 43%; after one within, 21%. The rest of
  the project runs over its medians' sum 58% against 44%.
- The next step's forecast scaled by the last step's log ratio (slope 0.15 to 0.19, fitted on the other half):
  typical error 110% against 114%, nearer on 4,399, further on 3,298 (p < 0.001), over 0.28 both. Judging against
  what was received helps a little.

### Trialling a variant

`variant_trial washington days`, 66 values first appearing after a step's first tenth, each with 20 or more projects.
A lead: no pass mark was set before it ran.

- The variant against the others in its own period, and against all before it: the period's conditions move the
  reading by a median 1.16 times; the two disagree in sign on 9%; before/after reads the variant 10% or more better
  than the same period on 55%. The values are descriptors (contract type, county, agency), not methods chosen.
