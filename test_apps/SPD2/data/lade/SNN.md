# Parcel pickups (LaDe): tests for the SNN paper

One question each. Region 108's pickups, each one step by its courier. No outcome: late pickups are too rare to read
(60 of 31,391). Like cases by area type and the window's quartiles. Each test's pass mark is the one it carries in its
source file. Results go below, each under its own ### heading.

## Results

Run 2026-12-30.

### Courier strengths hold

`effects_hold lade`, with `alike` and `dates`: passed.

- 37 couriers with 10 or more in each random half: +0.55 between halves (p 0.01).
- Shuffled only within like cases: the same (+0.55, p 0.03).
- Early against late: +0.95 over 11 (p 0.01).

### Matching gain

`matching_gain lade`: the first half's top quarter forecast 45% fewer minutes, realised 12%.
