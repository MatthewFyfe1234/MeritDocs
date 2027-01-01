# Moodle: tests for the SNN paper

One question each. Results go below, each under its own ### heading.

## Results

### Pairs beyond their separate records

`pairs moodle`, the developer with the reviewer, integrator and tester, a lead (2026-12-30): 2,515 pairs, 1,493 on two
issues or more. Pairs differ: +0.001 against −0.010 by chance (p 0.005), a spread of about 25%. A spread of 22% would
have been found 88% of the time.

### Reading a deviation

`deviation_read moodle turnaround`, 4,698 steps of 1,500 issues, leave-one-out, a lead (2026-12-30).

- Each step runs over r 0.8 20%, as nominal. Issues with a step over run at independence's share (2 steps 38%
  against 36%, 3 51% against 49%, 4 54% against 59%).
- One step's deviation says little: after a step over the next runs over 21%, after one within 17%.
- Judging the next step against what it received: no gain (typical error 139% against 141%, p 0.11).
