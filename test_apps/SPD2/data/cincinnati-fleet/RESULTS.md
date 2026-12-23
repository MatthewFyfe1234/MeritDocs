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
