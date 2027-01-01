# Loan applications (BPIC 2012): tests for the SNN paper

One question each. The bank's staff are the agents and the work items the steps. No outcome is imported (activated,
declined or cancelled), so agents are read on their work hours alone; like cases by the amount asked for (quartiles).
Each test's pass mark is the one it carries in its source file. Results go below, each under its own ### heading.

## Results

Run 2026-12-30.

### Agent strengths hold

`effects_hold bpic2012`, with `alike` and `dates`: passed.

- 44 staff with 10 or more in each random half: +0.92 between halves (p 0.01).
- Shuffled only within like cases, so each keeps their caseload: the same (+0.92, p 0.01).
- Early against late: +0.83 over 37 (p 0.01).

### The staff's effect or their caseload's

`caseload bpic2012`, the leads as the early step.

- The leads say little of how the later steps will run (+0.06, −0.00 to +0.12 over projects).
- 27 staff: their own effect +0.68 between halves (+0.36 to +0.89); at the leads +0.21 (p 0.19); one against the
  other −0.16 (−0.40 to +0.11). As far as the leads can show, the effects are the staff's own.

### Matching gain

`matching_gain bpic2012`: the first half's top quarter at each step against the rest, forecast 43% less work, realised
10% in the second half. Ahead, but by a quarter of what was forecast.

### General or step-specific strengths

`step_specific bpic2012`: 33 staff at two steps, +0.14 between steps (−0.23 to +0.49) against +0.84 within one.
Step-specific.

### Specialists on hard cases

`hard_cases bpic2012`, the quickest 9 against the slowest 9 of 39, by amount: top less bottom +0.14 in log under
5,500, +0.07 from 5,500 to 19,999, −0.28 from 20,000. The top staff's advantage shows only on the largest loans: it
grows with the amount.

### Priorities direct the choice

`priorities_choice bpic2012`, the staff's work against the turnaround (48 staff-steps).

- The two go together a little: work in one half against turnaround in the other +0.11 (−0.10 to +0.31).
- Chosen on work: work 9% less (−37% to +17%), forecast 71% less. Chosen on turnaround: turnaround 61% less (−94% to
  +48%), forecast 67% less.
- Directed: work 10% less when chosen by it than when chosen by turnaround (−38% to +22%), turnaround 55% less (−95%
  to +100%). Each in the direction asked, none clear, and far short of the forecast.

### Pairs beyond their separate records

`pairs bpic2012`, the completer with the validator, a lead: 191 pairs, 152 on two applications or more. No pair effect:
−0.021 against −0.030 by chance (p 0.24). A spread of 11% would have been found 68% of the time.
