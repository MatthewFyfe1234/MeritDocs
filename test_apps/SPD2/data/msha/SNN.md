# Mines (MSHA): tests for the SNN paper

One question each. Results go below, each under its own ### heading.

## Results

### Pairs beyond their separate records

`pairs msha`, the inspector with the operator who abates, a lead (2026-12-30): 3,335 pairs, 1,058 on two inspections
or more. No pair effect (p 0.48), but the test is weak here: a spread of 22% would have been found only 12% of the
time.

### Reading a deviation

`deviation_read msha days`, 4,993 steps of 1,500 inspections, leave-one-out, a lead (2026-12-30).

- Each step runs over r 0.8 20%, as nominal. Inspections with a step over run at independence's share at 4 steps (59%
  against 59%), above it at 6 or more (84% against 74%, 92 inspections).
- One step's deviation says little: after a step over the next runs over 21%, after one within 19%.
- Judging the next step against what it received: no gain (typical error 22% both, p 0.19).
