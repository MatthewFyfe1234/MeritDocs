# Machine shop (Levy): tests for the SNN paper

One question each. The shop's workers are the agents. The outcome is an order with any part rejected (122 of 225);
like cases by part and quantity (quartiles). Three months and few workers at each step, so most agent tests have too
few. Each test's pass mark is the one it carries in its source file. Results go below, each under its own ### heading.

## Results

Run 2026-12-30.

### Too few workers

`effects_hold levy` (with `alike` and `dates`), `caseload`, `step_specific`, `hard_cases`, `priorities_choice`,
`all_rounder`, `pairs`: 4 to 11 workers with enough records, too few to read. Machining does tell of the later steps'
time (+0.25, +0.09 to +0.40 over projects).

### Matching gain

`matching_gain levy`, 2 steps: the first half's top quarter forecast 50% fewer hours, realised 29%.

### Credit backwards

`credit_backwards levy`, 7 steps: the credits hold between halves +0.50 alone, +0.32 net of the order's other steps,
short of where they hold elsewhere (+0.83 to +1.00). The most credit at the machining check (+0.35, net +0.31) and
machining (+0.27, net +0.10).

### Continuity

`continuity levy`: no pattern. With three steps, 0.95 of the forecast with two workers and 0.82 with three, on 19 and
20 orders.
