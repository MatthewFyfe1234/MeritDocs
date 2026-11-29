# Blueprint proofs (Lean): forecasting results

Turnaround, hours. Three collaborative formalisation projects (the Equational Theories Project, FLT,
PrimeNumberTheorem+), 467 claimed tasks, 449 delivered, 92 contributors (numbered). Each task: drafted by its
claimant (from the claim that delivered to the pull request opened; the wait on the board before the claim a metric
of its own, wait, the self-selection's latency, not in the forecast), awaiting review (reviewers), revised under
review (the claimant), merged (the merger). The specification: the task (project, kind, size) and the Lean modules
its issue names. Typical error: the median of |actual - forecast| / forecast at r 0.5. Over: the share over the
forecast at r, against 1 - r. Full output in prospectingclaude/ and data/prospectingclaude/window.txt. Rebuilt
2026-11-27 so (the draft from the claim, the revision the claimant's, the modules named); figures from the first
build, the draft then from the task posted, are marked "posted".

The cut and the transformation: REPORT.md. 344 tasks tested forward.

## Whole project, against the whole-project baseline

| | Forward | Leave-one-out |
|---|---|---|
| Model | 96% (0.38 over at r 0.8) | 93% (0.22) |
| Baseline | 166% (0.43) | 94% (0.24) |

344 tasks (window.txt). Forward the model well ahead of the baseline, both running long, each month learning from few
finished tasks; leave-one-out both calibrated and level. Posted: forward 135% against 156% on 317, leave-one-out 88%
against 90%.

The typical error saturates here (a quarter of the tasks take under 42 minutes, so a forecast a little high reads
near 100%). On the log scale instead, the ratio error, over and under alike (rescore.txt in data/prospectingclaude/,
on the 344): 394% against 418%, both a median factor of about five off. On the posted build's 317 tasks
(proper-scores.txt, 2026-11-28): the pinball score on the log scale 0.74
against 0.76, the model a little better beyond chance (95% -0.026 to -0.013). Both forecasts are far off; the model's
forward lead on the typical error is mostly not a lead on a score that does not saturate.

## The steps

Medians: the draft from the claim 8 hours of the work, awaiting review 0.9 (129 merged unreviewed), revision 0 for
392 tasks (one review or none), the merge 0.3 after the last review. Before the claim a task waited a median 58 hours
on the board, a median 83% of the time from posting to pull request (319 of 449 mostly waiting).

## What the task builds

The Lean modules, leave-one-out, on the same tasks, the draft from the claim (etp-specification-named.txt,
etp-specification-delivered.txt):

| The forecast reads | Modules the issue names | Modules the delivery changed |
|---|---|---|
| Project and size | 91% (0.18) | 91% (0.18) |
| And the modules' counts | 93% (0.18) | 90% (0.18) |
| And the modules' names, with the fallback | 91% (0.22) | 91% (0.24) |

238 of 467 issues name a module (198 one). Neither the modules named at posting nor those read back from the delivery
tell the work. Posted, the read-back names took the error from 86% to 82% (79% against 87% on the 394 whose modules
had a past): the modules told the wait on the board, which the posted draft held, not the work (as Self-selection
below). The fallback (simulation.hooks.descriptor_fallback): a task whose modules have no past forecast without their
names. The word "blueprint" is in most issues' template, so the blueprint node is left to the delivery's reading.

## The draft's parts

The draft step's own forecast of each part, leave-one-out, with the module names named and the fallback
(etp-parts.txt): the draft from the claim 99% (0.23 over at r 0.8; the plain median of all tasks 99%), the wait on the
board 93% (98%), the work 99% (99%). A quarter of tasks open their pull request within 42 minutes of the claim, many
within minutes, so an error relative to the forecast saturates near 100% for the work and cannot tell forecasts
apart; scored in hours, below for the review's steps, to do for the draft. Posted (the draft from the task posted):
84% (94%), the wait 88% (98%).

## Effort against elapsed time

The timings above are elapsed, between events GitHub records. Effort from the delivering pull request's commits
(importers.import_etp active_hours: commits under 2 hours apart one sitting, each its span plus half an hour before
its first commit; a single commit half an hour, 151 of 449; etp-parts.txt, etp-parts-multi.txt): over all tasks 50%
(0.23 over at r 0.8; the plain median 50%), on the 298 of two or more commits 81% (0.34; the plain median 56%),
against the work's elapsed 99% (99%). Effort is far more forecastable than elapsed time on the same tasks, so much of
the poor forecasting is what is recorded, the waiting and the volunteer's other time; but less than the assigned
sources that record effort (the machine shop 35%, DSLIB about 30%, the tablets 5%), and the descriptors worsen it
against a plain median. Crude: the sittings are read from commit times.

## The review's steps in hours

Scored in hours, not relative to a forecast (etp-hours.txt), leave-one-out with the project and size: awaiting review
off by 1.60 hours (0.20 over at r 0.8) against the plain median's 0.98 (0.20); the merge 0.69 against 0.34 (0.21,
0.20); revision 0 for 392 of 449, so 0 either way (over 0.51 against 0.56). Calibrated, but further off than a plain
median: the steps after the draft add noise, not information.

## Contexts on the wait

The wait on the board, leave-one-out with the module names, each context with the fallback and a placebo (the values
shuffled across the tasks; etp-contexts.txt): none 93% (0.22 over at r 0.8); the hour posted 78% (placebo 98%); the
weekday posted 91% (98%); the project's phase 88% (96%); contributors active in the 14 days before 91% (95%); load
on the project's board when posted 95% (95%). When a task is posted bears on how long it waits, most the hour (129 of
449 posted on a Sunday, perhaps in batches); how busy the board was does not.

## The domain's contexts on the work

The draft's work and its effort, leave-one-out, each with the fallback and a placebo (etp-domain.txt): AI-assisted
(the delivering pull request or the task naming an AI prover or assistant, or the prover's label; 115 of 449),
familiar (the claimant had delivered a task in the same first module named before; 113), the claimant's experience
(tasks delivered before: 0, 1-4, 5+), summer (claimed July to September; 31), the weekday claimed. The work, its
typical error saturated (99-100% everywhere), read in hours: none off by 13.9 hours against the plain median's 7.9;
familiar 13.4 (placebo 14.7), AI-assisted 14.6 (15.9), summer 14.6 (14.3), experience 17.2 (16.0), the weekday
claimed 19.6 (22.5). The model's forecast of the work is further off than a plain median, and no context closes the
gap. Effort: none 50% (0.23; off by 0.54 hours, the plain median 0.50); AI-assisted 50% (placebo 56%), familiar 50%
(53%), summer 56% (50%), experience 61% (60%), the weekday claimed 62% (67%). Who does the work, with what help, or
when, tells nothing of how much it takes; the AI-assisted tasks take no more and no less.

How much the effort measure rests on its choices (etp-sittings.txt): the plain median's typical error 50-52% for any
gap ending a sitting from 1 to 4 hours and any work before a first commit from a quarter hour to an hour (59% only at
4 hours and a quarter hour); the work before scales every task's effort alike, moving the median, not the spread.

## Cold start

Each project's first month (105 tasks, history only in the evaluation), the draft's work forecast from the other
projects' tasks alone, size the only descriptor (etp-cold.txt): off by 7.8 hours (0.07 over at r 0.8) against 9.2
(0.12) from every other task, its own project's included (both 99% as a typical error, saturated). A new project is
forecast no worse, a little better, from the other projects.

## Other metrics

At their step, leave-one-out with the module names, against the plain median of every other task's (etp-metrics.txt):
lines changed 83% against 82% (off by 73 lines against 65; median 79), commits 67% against 67% (off by 2 each). Review
rounds, review comments and checks failed are almost all 0 (446, 380 and 447 of 449): nothing to forecast.

## Quality after delivery

As rates, each task's chance its group's rate mixed with the base rate by h / (h + 20), leave-one-out, Brier skill
against the base rate (etp-quality.txt, etp-referenced.txt): referenced by another issue or pull request within 90
days of closing, on the 434 tasks closed 90 days or more before the data end (76, 18%), +0.16 by project, +0.09 by
kind, +0.05 by first module named; counted at any time since, +0.40 by project, the older projects' tasks having had
longer. Reopened 2 of 449: too few.

Misformalisations (etp-misformalised.txt) are PrimeNumberTheorem+'s alone (84 items labelled, none in the other two
projects; 73 of them pull requests). Linked to the delivered task they cite or whose Lean declaration they name: the
task's statement was corrected during its own delivery in 30 of 265 delivered tasks (11%), after it closed in none.
The task as posted states the lemma wrongly, and the proof is what exposes it, the specification corrected in
execution, not a delivered product found faulty later. By kind, BKLNW 6 of 29, RAMANUJAN 3 of 13, Mertens-Mathlib 0
of 21; by claimant a38 9 of 39, a80 8 of 61, a34 1 of 24: few each, untested against chance. The AI prover's tasks 4
of 53 against 26 of 212, as low in 23% of random draws of 53 tasks: chance. Of the 30 links, 29 are the task's own
delivering pull request, 27 of them titled as proofs ("prove `bklnw_lemma_8`"), their descriptions stating the
hypothesis added or the inequality changed, 3 pure fixes of the statement: the delivery a proof that re-states the
lemma, not a fix matched as the delivery. The corrected tasks were delivered sooner: their pull request a median 0.9
hours after the claim against 14.2, the same effort (1.0 hours each), somewhat fewer lines (58 against 79), after a
little longer on the board (72 hours against 59).

## Self-selection

What is claimed sooner (etp-selection.txt): the share of the log wait on the board each attribute explains within the
projects, against 200 shuffles within the project. The task's kind 42.8% (shuffles 16.7%, p 0.005), its first module
named 24.3% (7.5%, p 0.005), the modules it names 7.3% (1.3%, p 0.005), its size nothing (nearly every task's size is
1). Contributors choose by what the task is, kind and module, all known when it is posted. Do they claim soonest what
they do fastest (etp-chosen.txt)? Across groups of five or more, each project's median taken out, the rank correlation
of median wait and median work is +0.21 by kind (26 groups) and +0.49 by first module named (16): the modules left
waiting longest are also the slower to do, so contributors pass over the harder work. Within each contributor's own
tasks (27 with five or more; etp-specialise.txt), the ones they left waiting longer took them only a little longer
(the median rank correlation +0.10, positive in 15): the passing over is the crowd's, the harder modules waited on by
everyone, more than each contributor's own. Contributors also stay with what they know: 63% of a contributor's later
tasks share their kind with one of their earlier tasks (366 tasks; shuffles of the claimants within each project
43%, none as high in 200), 66% their first module named (172; 47%). Handed back at least once: 28 of 449, untested
against chance (PrimeNumberTheorem+'s FKS2 8 of 30, BKLNW 0 of 29): too few to tell.

The waits are those of the tasks someone delivered: 331 of 780 issues were never claimed or not done (some still
open at the data's end), their wait on the board open-ended and left out. Across the 18 modules named by five or more
issues, the share left undelivered is unrelated to the delivered tasks' median wait (rank correlation +0.01), so the
modules waited on longest are not also the ones left undone more: the passing over is measured on the delivered,
without a bias either way shown, though the never-claimed would count better as waited at least so long.

## Contributors

Among the 27 contributors with five or more tasks (342 tasks), who did a task explains 21% of the log work hours (200
shuffles 7%, none as high), but a contributor's first half of tasks against their second ranks only 0.24: they differ,
not stably. The executor test (executors.py, work at the draft) has 10 cases, the module names splitting the kinds:
too few.

## Dependencies

From the Equational Theories Project's and FLT's blueprints (\uses, \lean; etp-dependencies.txt; PrimeNumberTheorem+'s
carries none): 110 tasks linked to blueprint nodes by the labels and Lean names their issues name (62 of 124, 48 of
60). Only 8 were posted while a prerequisite was still unproved (its own task merged later), and they waited no
longer (the Equational Theories Project 11 hours against 40, FLT 18 against 105). Tasks are posted once what they build
on is in place, so the wait on the board is not waiting on other proofs.

## Reading

- On a score that does not saturate, the log scale, both forecasts are a median factor of about five off and level
  (1.60 against 1.55), the model a little better on the log-scale pinball (0.74 against 0.76): the forecasts are
  poor here, and the typical error's forward lead (96% against 166%) mostly the saturation. In hours the model's
  forecast of the work is further off than a plain median, a fit to fix (NOTES).
- Most of a task's time is unclaimed on the board, and neither the wait nor the work is told much by what is known.
- Effort read from the commits is more forecastable than elapsed time by a plain median (on the tasks of two or more
  commits 56% against 99%), but the model does worse than that median there (81%): the timing recorded explains part
  of the gap to the assigned sources, the fit not yet.
- What the task builds, the modules, tells the wait on the board, not the work: on the draft from the claim, neither
  the modules named nor those read back add anything.
- Contributors differ but not stably; the dependencies are met before a task is posted.
- When a task is posted, most the hour, sharpens its wait beyond placebos; load does not.
- Contributors choose by the task's kind and module, known at posting: these explain the wait well beyond chance,
  and the modules left waiting longest are also the slower to do, passed over by the crowd more than by each
  contributor; contributors stay with the kinds and modules they have done before.
- The work is not forecastable from what is recorded: in hours the model's forecast is further off than a plain
  median, and no context closes it.
- Neither AI assistance, familiarity with the module, experience nor the season tells the effort a task takes.
- Misformalisations are found and corrected during the delivery (11% of PrimeNumberTheorem+'s delivered tasks), the
  task's statement wrong as posted, the delivering proof re-stating it (27 of the 30 proofs, 3 pure fixes), none
  after.
- The waits are measured on the delivered tasks; the undelivered are no likelier in the modules waited on longest.
