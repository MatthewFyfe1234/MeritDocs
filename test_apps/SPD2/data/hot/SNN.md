# Humanitarian mapping (HOT): tests for the SNN paper

One question each. Results go below, each under its own ### heading.

## Results

### Reading a deviation

`deviation_read hot turnaround`, 3,000 steps of 1,500 tasks, leave-one-out, a lead (2026-12-30).

- Each step runs over r 0.8 23%. Tasks with a step over: 40% against independence's 36%.
- One step's deviation says nothing: after a mapping over, validation runs over 23%; after one within, 24%.
- Judging validation against the mapping it received is worse: typical error 182% against 133%, further on 735 of
  1,276 (p < 0.001).
