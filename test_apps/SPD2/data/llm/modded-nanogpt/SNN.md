# modded-nanogpt speedrun: tests for the SNN paper

One question each. The NanoGPT speedrun's records (data/llm-training/source/modded-nanogpt), the short track first:
each record a change to the training code, its runs' logs (several seeds a record) and its contributors, accepted only
where it trains to the target loss faster than the record before. A project is an attempt at a record, accepted or
not, its seeds runs of its Train, its agents the contributors (data/modded-nanogpt/RATIONALE.md). Results go below,
each under its own ### heading.

## Predictions

Written 2026-12-22, before the importer, the masters and any run, so the results cannot have shaped them. Each gives
the direction expected and the pass mark. None is edited once the first run starts: a result that misses is reported as
a miss. A test the masters turn out unable to support is dropped and said so here, not reworded.

1. Where the room is (`room`, read over the records): of the time saved from the first record to the last, more from
   records bringing a new method (an optimiser, an architecture change, a new kernel, as the record describes it)
   than from records tuning settings already there (a schedule, a size, a count). Pass if the new methods' share is
   over half.
2. The trace forecasts the work (`evaluation`, each record's runs forecast from the earlier records): a run's time
   within its record forecast to 5% or better, as a record's seeds differ little. Pass if the typical ratio error is
   5% or under.

Written 2026-12-23, after the first importer (one node, one step) and before the master's rework and any run, after a
review: the speedrun's own questions. A technique is one the runs' code shows arriving at a record and kept after:
a part of the model or a tool, an optimiser, a kernel or a precision (made explicit at the rebuild, before any run, so
3 credits Muon and FlashAttention as it credits the value embeddings).

3. Credit for innovation (`credit_innovation`, by technique, an option to be written): each technique credited with its
   record's gain, the record's runs' minutes against the forecast from the earlier records, which have not seen it.
   A record is faster than the one before by acceptance, so the question is whether the gain is clear of the seeds'
   spread. Pass if at least half the techniques are credited with a 95% interval clear of zero.
4. Credit to those built on (the same, carried): a technique's credit counted on every later run that keeps it, the
   taper applied, and each contributor's credit summed so, against each credited at their own record alone. Pass if
   the contributors' order changes, the rank correlation of the two below +0.8.
5. A new technique's risk (`risk`, by record, an option to be written): the spread of a record's runs about their
   median (the interquartile range of their log minutes) wider at records bringing a technique than at the others.
   Pass if the median spread is a fifth or more wider.
6. Contributors' strengths (`effects_hold batch`, a record's runs together in a half): contributors' effects on
   minutes agree between halves at +0.3 or more with p 0.05 or under. Expected to miss, as few contributors have
   several records. Pass if they agree.
7. A new technique's risk, by outcome (written 2026-12-23 at the rebuild, before any run: attempts now include the
   ones not accepted): attempts necessitating Devise accepted less often than those necessitating Tune or Optimise,
   the open ones left out. Pass if their share accepted is 10 points or more lower. A failed attempt's code is not
   here, so its step is read from its title: a floor, on 16 failures.

Written 2026-12-23, after a review, before any run of it. Seen by then: 1 to 7's results and the evaluation's (the model
and its baseline level at 9%).

8. Against the record built on (`techniques rivals`): each record's minutes, its runs' mean, forecast from the earlier
   records (as 3), against two rivals: the copy, the minutes of the record it built on; the copy and shift, the copy
   less the median gain of the five records before, each against its own base. Pass if the model's median ratio error
   is below each rival's, the 95% interval of the difference below zero, on the records the model forecasts. Expected
   to miss against the copy and shift.
9. The link broken, a control (`techniques scrambled`, written with llm-training/SNN.md 13): the copy from a random
   earlier record in place of the one built on. Pass if the copy's median ratio error at least doubles. Passes by
   construction, as every record is faster than those before, so a check of the test, not evidence.

Written 2026-12-28, after a review of 1 to 9's results, before any run of it.

10. SNN's form against the copy (`techniques incoming`): each record's minutes forecast as log y = a + b log x, x the
    minutes of the record built on, a and b least squares over the earlier records and their own bases (10 or more);
    its r 0.8 from the fit's residuals. Pass if its median ratio error is below the copy's and the copy and shift's,
    each 95% interval below zero. Expected to beat the copy and to be level with the copy and shift.

Added 2026-12-29, after llm-training/SNN.md 74 (the measurement's floor), before any run of it.

11. A record's runs as a floor (`noise_floor modded-nanogpt minutes repeats`): the runs of a record, their standard
    deviation over √n, as the floor of a forecast of its mean minutes, against the evaluation's error. Pass if the
    model's median error is twice its floor or more, the interval's lower end too. Expected to pass by far: runs of a
    record differ by seconds, the forecast of a new record by much more.

Added 2026-12-29, before any run of it (data/llm/CLAIMS.md 52).

12. Competitive pressure (`conditions pressure`): each accepted record, the days since the record before against the
    share of the time it cut, by rank. Pass if above zero, its interval above. Expected to pass: a quick follow-up
    takes a small gain left open, a long wait ends with a larger idea.

Added 2026-12-29, before any run of it (data/llm/CLAIMS.md 45). Seen by then: GitHub's author association is as of
the download, so a merged pull request makes its author a contributor by construction; it is not read.

13. An agent's standing (`conditions association`): the closed pull requests, accepted or not, by whether the author
    had one merged before it was opened. Pass if those authors are accepted more, the interval above zero. Expected
    to pass: the regulars know what the review asks.

Added 2026-12-29, after 13's result, before any run of it. Seen by then: the request's author is a descriptor of the
86 decided requests' models (70 accepted, 16 not).

14. The author in the acceptance forecast (`categorical accepted review:yes uses=model.author`, beside the dataset's
    uses): 13 through the model. Pass if the skill with the author is above without by 0.05 or more. Expected not to
    pass: 16 refusals among 201 people leave too few like cases per author.

Added 2026-12-29, after 14's result, before any run of it. Seen by then: of the 121 projects with a request, 44 were
opened by an author with one merged before, 77 not.

15. An author's standing in the acceptance forecast (`categorical accepted review:yes uses=model.merged_before`,
    beside the dataset's uses): 13 through the model, two values in place of 14's authors. Pass if the skill is above
    without by 0.05 or more. Expected to pass: 13 found +0.32 in acceptance between the two.

Not predicted: whether a record keeps what earlier records showed to pay, as a record is accepted only if faster and
builds on the one before, so it holds by construction; whether records building on the largest gains gain most, as
gains shrink as the time falls, which would read the wrong way by that alone.

## Results

Run 2026-12-23 on the rebuilt master (components and their descriptors read by Train, the option nodes by the days).
Output in data/prospectingclaude/techniques.txt and data/modded-nanogpt/prospectingclaude.

"New technique" has two sources. Test 1 reads the README's kind of change, as prediction 1 says. Tests 3 to 5 read
what the code shows arriving, a component, a descriptor value or a tool. Test 7 reads the necessitated step, from the
code for records (the README where the code shows nothing new) and from the title for failed attempts.

### 1. Where the room is: passed, by count

`room` could not read it (too few contributors with 10 or more records), so `techniques saved` reads it by the README's
kind of change: of the 21.65 minutes saved from record 4 to 92, new methods 19.81 (91%), software 5%, tuning 3%.
"New method" is every record not listed as tuning or software, 72 of 84, so the share is mostly count. A record's
saving, in log minutes, has median 0.015 for new methods against 0.017 for tuning; the new methods' mean, 0.044, comes
from a few large gains.

### 2. The trace forecasts the work: not passed

`evaluation minutes`: typical ratio error 9% for the model and the baseline alike, against 5%; the model closer on 25
records, further on 5 (p 0.0003). At Train alone 7% against the plain 37%. Every record is faster than the forecast
by acceptance, so the error is at least each record's gain.

### 3. Credit for innovation: not passed

`techniques credit` (rerun 2026-12-29, the record built on read as a node): 1 of 23 credited (4%), cautious weight
decay. Polar express, credited before the forecast read the record built on, now falls short of it (+0.012), as it
gains nothing against its base (+0.002). A technique that is a new
component or descriptor value has no earlier records sharing it, so the forecast has nothing to read: 14 of the 23 have
no forecast. The forecast cannot credit what it has not seen. The tools, which the forecast does not read, get one.
Muon is in record 3, before the first logs, so is never tested. FlashAttention 3 arrives with the attention gate, so it
has no forecast.

Beside it (added after a review, the pass mark unchanged): each record's runs against the record it built on, Welch's
95% interval. 12 of 23 credited (52%), passed: the value embeddings, the attention gate with FlashAttention 3, YaRN,
smear, backout, cautious weight decay, multi-token prediction, paired heads, the bigram hash embedding, MUDD and XSA.
Every accepted record is faster than its base, so this asks only whether the gain clears the seeds' spread. The other
11 have a single run on one side (records 5 to 27, among them QK-norm, sliding window and low precision) or no gain
(polar express, normuon). The largest gains are in those single-run records, so the 52% are the later, smaller gains.
This reading is a before-and-after comparison, the credit rule, not the model's forecast.

### 4. Credit to those built on: not passed

`techniques carried`, on the gains against the record built on: 11 contributors credited, rank correlation +0.88. Every
later record keeps every technique, so counting credit forward reweights early contributors without reordering most.

### 5. A new technique's risk: not passed

`techniques spread`: 13 records bringing a technique against 53 not, median interquartile range of the runs' log
minutes 0.0008 each (the seeds within 0.1% of each other), ratio 1.04.

### 6. Contributors' strengths: not readable

`effects_hold`: no contributor has 10 or more records in each half, as expected.

### 7. A new technique's risk, by outcome: not passed

`techniques accepted`: Devise accepted at 81% of 53, Tune or Optimise alone at 89% of 55, 8 points lower. Read from
titles for the 16 failures, so a floor.

### 8. Against the record built on: not passed

`techniques rivals` (rerun 2026-12-29), 63 records the model forecasts: median ratio error in log minutes, model 0.019,
the copy 0.014, the copy and shift 0.011. The model is behind both (+0.005, +0.000 to +0.008; +0.008, +0.001 to
+0.013). Reading the record built on, its minutes and final loss, as a node since that day, takes the model from
0.047 to 0.019, most of the way to the copy, still short of it.

### 9. The link broken, a control: passed

`techniques scrambled`: the copy's error from the record built on 0.020, from a random earlier record 0.410.

### 10. SNN's form against the copy (`techniques incoming`): not passed

Run 2026-12-28, the model rerun 2026-12-29, 74 records: median ratio error in log minutes, the fitted form 0.023, the
copy 0.015, the copy and shift 0.013, the model 0.019. The fitted form is behind the copy (+0.009, +0.000 to +0.012) and
the copy and shift (+0.010, +0.001 to +0.015), and level with the model (+0.003, −0.003 to +0.007). Its r 0.8 is too wide: 3% of actuals
fall outside, against 20%. Reading the record built on is what counts, and a fitted weight only adds noise to it.

### 11. A record's runs as a floor (`noise_floor modded-nanogpt minutes repeats`): passed, by far

Run 2026-12-29, 42 records forecast with two or more runs: the forecast's median error 0.053 minutes against a floor
of 0.0004, 150 times it (80 to 215). A record's runs agree to a fraction of a second, so the forecast's misses are
all in telling one record's change from another's, none in the runs' noise.

### 12. Competitive pressure (`conditions pressure`): not passed, narrowly

Run 2026-12-29, 85 accepted records, a median of 4 days apart and 1.5% cut each. The days since the record before
against the share cut: +0.22 (−0.03 to +0.44). In the direction expected, a longer wait ending with a larger cut, but
not clear on 85 records.

### 13. An agent's standing (`conditions association`): passed

Run 2026-12-29, 235 closed pull requests. By authors with one merged before, 69, accepted 0.84; by the rest, 166,
accepted 0.52; +0.32 (+0.21 to +0.43). An agent's record at the review step carries forward: the regulars' attempts
pass the review far more often.

### 14. The author in the acceptance forecast (`categorical accepted review:yes uses=model.author`): not passed, as expected

Run 2026-12-29. Skill with the author +0.03 (63 forecast, 92% accepted), with the dataset's uses +0.07 (52, 90%).
13's standing does not pass through the model as the author's identity: too few requests per author to match on.
