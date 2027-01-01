# Cincinnati fleet repairs: forecasting results

Days unless said. 33,601 visits of one vehicle in eight, 2008 to 2023, on the visit master (RATIONALE.md). Forward
folds of six months, 500 visits tested. Runs 2026-12-23; outputs in prospectingclaude/. The forecast against the
baseline on labour hours, downtime and days, and the tests for the SNN paper, are in SNN.md.

The work is dated by the day, so most step records are zero days (45,000 of 70,000) and 27% of visits too. The typical
error reads 100% for model and baseline alike throughout, and is not used here; the ratio error, the proper scores
and the over are.

## Whole visit

The model ahead of the baseline: ratio error 890% against 1,772%, closer on 184 visits, further on 114, by-fold p
0.001 (21 folds; baseline_bound). Proper scores (proper_scores), model less baseline: pinball −0.145 to −0.034, log
error −0.35 to +0.01, over 0.25 and 0.26. A regression on the descriptors is calibrated better (over 0.15) but the
model's median is closer on 263 visits against 213, p 0.025 (flat_baseline). Counting the steps still running at a cut
changes nothing (baseline_bound, p 0.50); bounding them in the model's past, ratio 843% against 890% (running_bound).
With both bounded, pinball −0.174 to −0.054, log error −0.415 to −0.035 (proper_scores). Each fold's past held to
visits settled by its start, the model 952%, still ahead of the baseline settled (closer on 248, further on 189, p
0.005; settled). The chosen remedies (bound, calibrate, fallback) leave the median where it was and take the over from
0.24 to 0.19, 0.20 to 0.17 on other visits (per_domain). The estimated hours as descriptors add nothing (over 0.22
each way; new_descriptors). No job's selection grew after it began (0 of 565; reissue).

### Calibration

Over at r 0.8 0.25 with the descriptors, 0.21 without (descriptors). A floor of 20 past visits on the baseline's class
takes it from 0.26 to 0.23, pinball 1.11 to 0.89 (baseline_floor).

### The steps

The step forecasts fall below zero: 29.5% of the step samples, and the median of 104 of 410 step forecasts, mostly at
the zero-day waits and work (negative_samples). No visit's total falls below zero. This is the model's spread meeting
a metric bounded at zero with most records on it, and is a fault to fix before the steps in days are read.

A visit's orders are mostly one kind; where two kinds run, their steps' errors barely go together (intraclass
correlation +0.14), and modelling it changes nothing (correlated, rho 0.08). Along paths equals the span (calendar_span).

### The length of the past

Not readable in days (learning_curve: 100% or infinite at every N). Over at r 0.8 settles from 0.53 at 10 past visits
to 0.26 at 3,000, forward.

### Through the years

Each year's steps against the forecast: an index from 1.0 to 4.0, no trend (rank correlation +0.04; drift forecast).
Each band forecast better from its own records than the one before in most years, by 0.0 to 0.6 in log
(band_stability).

### During the visit

A warning at half the steps done (claims): raised on 24% of visits, followed by an overrun on 41%, catching 39%. The
visit's own record so far (own_record): after one step the over 0.25 fitted against the model's 0.22, closer on 158,
further on 137 (p 0.24); after two, 17 visits. No gain.

### Contexts

Within a shop the weekday explains 0.4% to 5.3% of a step's variance (p 0.01 at most steps); Friday's work runs 1.3 to
1.8 times the shop's usual (within_agent). Within like cases the shops differ little: at repair 2.4% of the variation,
not holding across halves (+0.03; within_week). Working time, Monday to Friday, is 0.73 of elapsed, and forecasting on
it is no better (180% against 139%; working_time).

### The master

Dropping reasoned arcs or chaining each job's steps at random leaves the over at 0.22 to 0.23; each job one step, 0.28
(master_sensitivity).

### The estimate as the shop's plan

On 2,879 steps with an estimate (plan-steps.txt) the estimated hours equal the recorded labour hours on 47% (repair 69%,
maintenance 42%): the records copy the plan, and it wins by that, typical error 1% against the model's 10%, the model
closer than the scaled estimate on 992 and further on 1,844. The model over at r 0.8 0.20. On the 1,491 steps whose
record is more than 1% off the estimate the two are level: model 17%, estimate 24%, scaled estimate 17% (model closer on
764, further on 726, p 0.34); maintenance level (p 0.96), repair the model ahead (92 against 57, p 0.005).

The estimate refined by the records, in logs at the records' weight n / (n + k) (plan-refined.txt, 3,000 steps, every
one with 200 or more past visits, so the weight is near 1): on the 1,744 off the estimate by more than 1%, the estimate
25%, the records and the refined 19% each.

### Labour booked at the estimate

3,956 of 8,204 orders' labour hours equal their estimate within 1% (copied.txt). Against the forecast those run 0.09
over r 0.8 with a median absolute log error of 0.06; the rest 0.31 and 0.17. Fitted with the copied records left out,
the rest are forecast nearer on more orders (1,501 against 1,335, p 0.002) but with a slightly larger median error
(0.179 against 0.164), and a truer upper end (over r 0.8 0.21 against 0.30): mixed at the middle, while the copied
records narrow the spread the model learns.

### The maintenance schedule

77,489 maintenance orders with a scheduled date (schedule-plan.txt): the vehicle came in 8 or more days early on 44%,
within 7 days on 22%, 8 to 60 days late on 21%, later on 13%; every one finished. In the sample, maintenance waits over
r 0.8 0.13 when early or on time, 0.15 at 8 to 60 days late, 0.22 later; the work 0.14 to 0.15, then 0.18 and 0.21.
Maintenance that comes in late runs over its forecast a little more often.

A repair followed within 30 days of 31.4% of 72,285 maintenance orders (schedule-repair-chance.txt): 39.4% when 8 or
more days early, 27.3% within 7, 23.8% at 8 to 60 days late, 21.1% later. Held to the vehicle's use (quarters of its
meter and of its orders a year, 16 cells), the gap closes to 1 to 2 points: Brier 0.2154 at the base rate, 0.2097 by
lateness, 0.1691 by use, 0.1689 by both. Early maintenance marks heavy use, not a cause of repairs.

### A comeback as the work runs

20,939 repairs with a comeback recorded (outcome-chance-comeback.txt): the chance of a comeback, read again once the
repair has run past half, all or twice its forecast median, scores the same as the chance at the start (Brier 0.250
each time). How long the repair runs says nothing of a comeback.

### Outside work

3,670 of 36,538 orders have outside work, a vendor's cost (outside-work-days.txt, outside-work-labour hours.txt).
Within 17 shops and steps they run over r 0.8 more often, +8.9 points in days and +8.1 in labour hours; in days 1.44
times the forecast against the shop's own (slower in 12 cells, quicker in 5, p 0.14), in labour hours 1.12 (p 0.63).

### Terms

2,875 terms, nearly all priority 3 (terms.txt): met 55%, the model's chance 49%, Brier 0.266 against the base rate's
0.248 (skill −0.07). The chance runs too low at the bottom and too high at the top: chances under 0.2 met 37%, over
0.8 met 73%.

The actual over the term (terms-ratio.txt, 36,030 orders, no forecast): 46% under half the term, 4.5% on the due day,
37% over twice it; priority 1, 16% on the day (217). The terms are a few days and the records whole days, so the bins
near the term are empty; little sign of work paced to the due day. With the forecast held (terms.txt, "paced", 1,638
terms), the slope on the log term is 0.05 (−3.09 to 0.87): the terms barely vary, so it cannot be read.

### Nodes chosen together

476 visits (claims.txt): the visit's log error against its distinct nodes −0.28, against its instances (orders of a
kind counted each) −0.27; over r 0.8 0.35 in the quarter with most nodes and 0.32 in the rarest. Counting instances
changes nothing; more orders in a visit do not make it run over more often.

### The whole visit

The whole visit's days against its forecast, 2,841 visits of a 3,000 sample (converging-days-whole.txt): the model over
r 0.5, 0.8, 0.9 0.48, 0.23, 0.14, typical error 100%; the medians along the paths 0.52 over, 100%. Level on error, the
model near calibration; on visits of four steps (289) the model 87% against 96%.

### Not usable

The other order kinds as context (node_presence), the next order's kind (next_nodes: 14 of 16,801 visits add one after
the cut) and the weekday and shop (modality: every step unimodal once the descriptors are read) give nothing.

## Skills in demand

The starts at each step forecast a quarter ahead (demand_steps, 56 quarters): the work under way 17%, last year's 17%,
the two with last quarter's 14%, below last year's by −0.024 in log (−0.038 to −0.012). The pass mark, the work under
way alone beating last year's: not passed.

## For the TBP paper

- Planted allocation (allocated_share), 23 shops: ranks read back +0.72 with none allocated, +0.84 with all; the
  allocated alone +0.31 at 2%, +0.76 at half.
- Described against bare ratings (described_rating), the department as the client: the descriptors widen the spread
  (2.93 described against 2.84 bare). Rated on their other departments and read on the main one, no difference
  (+0.03, −0.23 to +0.38); between random halves the bare rating holds better (−0.48, −0.92 to −0.10).
- Group rating (group_rating): one shop a visit in 26,616 of 26,843; −0.11 against +0.19 planted alike.
- Linkage (linkage), the department as the other party: 23 shops and 9 departments, all in one linked set; read
  together +0.84, plain +0.72.
- Records delayed or averaged (restricted), the department as the party: every way within 0.1 points of its own past,
  as the forecast reads the department.

## Allocation and criteria

- The trace's pick (allocation), 1,143 jobs: the top pick against the others within like cases 0.80 times as long,
  quicker in 2 groups of 4, slower in 2 (p 1.0); placebo picks as quick 14 of 50. Not shown.
- An experience floor at the shops' steps (floors), set at the cut: those excluded run over r 0.8 0.61 against the
  admitted 0.36, no placebo draw of 50 as wide (34 and 22 shop-steps). A level floor and an r 0.8 floor give nothing.
