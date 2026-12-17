# Courts (SCALES): report

Source: SCALES, every closed case of six civil case types filed from 2015 in the Northern District of Illinois: 15,036
cases (consumer credit 4,110, ERISA 2,595, other civil rights 2,485, employment 2,169, contract 1,991, fair labor
standards 1,686).

## Record quality

From trust-*.txt in data/prospectingclaude/.

- Docket entries dated by the court.
- Days unbunched.
- No step begun before one feeding it, entries dated before a step the rules put ahead of them being left out
  (limitation 5).
- Dates by day only, so same-day steps take 0 days.
- 78 cases (0.5%) with no record in the court's integrated database, for jury demand, origin and pro se, are left
  out; the results in RESULTS.md predate it.
- Where no entry is labelled a complaint, the first docket entry stands in: 799 cases (5.3%).

## Preparation

### The cut

Fixed before any forecast was run on the dataset:

- The steps are the stages of the Federal Rules of Civil Procedure that any civil case can pass through, each recorded
  as a dated, labelled docket entry: complaint (Rule 3), answer (Rule 12(a)), motion to dismiss (Rule 12(b)),
  settlement conference (Rule 16), summary judgment (Rule 56), and the case's close.
- Left out: entries that are means rather than stages (notices, scheduling, extensions), discovery (not docketed as
  stages), and trials and appeals (too few to forecast).
- The case type, employment, was the sample pulled before the model was considered. The further case types (other
  civil rights, ERISA, fair labor standards, consumer credit, contract) were chosen for their volume of motions before
  the same judges, to add rulings per judge, after a first test found too few; not by how well they forecast.

### The transformation

The importer (importers/import_scales.py) reads the source in data/scales/ and writes:

1. master_specification.json: the court resolution, cut down from viewer/models/courts to the nodes that necessitate
   the steps below; descriptors on the case: case type, origin (filed, removed), jury demand, pro se plaintiff.
   Added 2026-11-27, the case's makeup at filing: the plaintiffs and defendants counted and the amount demanded
   (numerical), whether a class action and the sub-category (categorical). Added 2026-12-16, the notice to the
   defendant, with its manner, summons or waiver, read at the answer and the motion to dismiss.
2. master_process.json: four jobs, twelve steps, one shared process in the rules' order, metric duration in days.
   Its arcs are each move a case makes between the steps it reached, past those it skipped, since
   the derivation passes a product only through skipped steps of the receiving step's job. Each job's steps are
   chained in turn (2026-11-22), so a job is held and run as one sequence. 8 of the 43 arcs cite the rule they
   follow (RATIONALE.md, 2026-12-16).
   - Plaintiff's attorney: complaint, serving the defendant, response to the motion to dismiss, response to summary
     judgment.
   - Defence attorney: answer, motion to dismiss, motion for summary judgment, reply on summary judgment.
   - District judge: ruling on the motion to dismiss, ruling on summary judgment, close.
   - Magistrate judge: settlement conference.
3. resources.json: 6,312 agents, each disambiguated across cases by SCALES: 56 district judges (the assigned judge),
   the judges named for settlement conferences, 3,540 plaintiff's and 2,713 defence lawyers (each side's first
   listed), and one stand-in for plaintiffs filing pro se.
4. selections.json: one per case, the nodes of the steps its docket reached.
5. trace.json: one record per step reached, 54,989 in all, dated by its docket entry (service by the day the
   entry gives), naming the agent; duration is the days since the latest step before it the case reached.
   - Complaint 14,957, service 9,366, answer 6,503, settlement conference 1,713, close 14,958.
   - Motion to dismiss 3,082, response 1,255, ruling 1,233.
   - Summary judgment 818, response 400, reply 267, ruling 437.
6. dataset.json: duration accumulates along paths; the forecasts read the four descriptors read before the makeup
   was added (uses), and the notice and its manner; the makeup's worth is tested apart (RESULTS.md).

Not done: appeals and trials; agents are shown by id, not name.

### Folds

Forward in time by six months of filing, 2015 to 2017, each block tested on the records dated before it; the first
block is history only. Cases filed from 2018 are left out of testing, as those still open lack their longest.

## Limitations

1. A case is closed by its end date; how it closed (settled, dismissed, judgment) is read from labels and text.
2. Rulings are matched to their motion by its docket number in the text; "denied" is inferred, SCALES labels only grants.
3. A response or reply is found only where it refers to its motion: responses for 1,255 of 3,082 motions to dismiss
   and 400 of 818 for summary judgment, replies for 267 of those 818. 122 of the 267 have no response found, though
   a reply answers one (Local Rule 56.1), 68 of them in cases with a ruling.
4. A case with more than one motion of a kind has its first taken (counted on the employment cases: 224 with more than
   one motion to dismiss, 55 for summary judgment).
5. Entries dated before a step the rules put ahead of them are not taken as their stage (counted on the employment
   cases: 330, 204 of them answers filed before a ruling on dismissal); across all cases, 16 replies and
   8 rulings on summary judgment, 37 rulings on motions to dismiss. A response, reply or ruling whose
   motion is not taken is not taken either (4 and 6 for motions to dismiss, 4, 4 and 7 for summary judgment); one
   case's complaint is dated after its close.
6. Service is dated in 9,366 cases. Over 2,000 filed here without it were answered or met with a motion to dismiss, so
   the defendant was served on a day the docket does not give; their answer is timed from the complaint. 55 services
   are dated before the complaint and 119 after a step they come before, and are not taken.
   Durations include waiting set by the judge's briefing schedule, not only work.
7. Judges are assigned at random, so their exposure is unconfounded; lawyers are chosen by clients.
8. Few lawyers have many cases (on the employment cases, 26 plaintiff's and 18 defence lawyers had 10 or more, against
   40 of 54 judges): experience is mostly the judges'.
9. Each side's first listed lawyer stands for its team; plaintiffs filing pro se are one stand-in, many later given
   counsel.
10. Some records name no agent, most of them settlement conferences whose entry names no judge.
11. Clerks, law clerks and courtroom deputies appear only in docket text: their work is not a step.
12. No self-selection: judges are assigned, lawyers engaged.
13. The complaint's duration is 0 by construction, the step starting at its own date: it adds nothing.
14. Only closed cases are kept: the latest filings lean to the quick ones, which is why cases filed from 2018 are
    left out of testing.
15. No tools or materials.
16. A case reassigned between district judges (15-cv-00010, Darrah to Kennelly) keeps only the assigned judge.
17. Only a case's first settlement conference is taken; further ones are dropped.

## Mapping assumptions

- Complaint: the first entry labelled complaint. Answer: the first entry labelled answer.
- Motion to dismiss and summary judgment: the first entry labelled motion with that attribute, not filed by a plaintiff.
- Response: the first response referring to the motion, not a reply or filed by a defendant.
- Reply on summary judgment: the first reply, or response by a defendant, referring to the motion.
- Ruling: the first order or minute entry naming the motion's number, then granted or denied (not as moot). An
  entry deciding another motion about it (for more time, to withdraw, join or stay it) is passed over, and the next
  read; three or so misread entries may remain.
- Settlement conference: the first minute entry recording one held, by the judge it was held before.
- Close: the case's end date, by the assigned judge.

## Checklist

Status: ✓ shown, ✗ not shown, – not possible here (why), ☐ to do. Each note gives the headline figure; the
tables are in RESULTS.md.

### Mechanics

| Item | Status | Note |
|---|---|---|
| Specification to process mapping | ✓ | 234 distinct processes, each case's recorded steps its derived steps. |
| Extension | ✓ | Every step and order kept in 14,958 of 14,958. |
| Contracts and self-selection | ✓ | Counsel continuing a case take 0.79 times as long, faster for 71%; judges assigned at random. |
| Eligibility, floors and experience | ✓ | A floor on performance admits fewer overruns (0.23 against 0.32 over at r 0.8); on experience the admitted are slower. |
| Accumulation along paths | ✓ | Duration, by the time operators; steps overlapped in 181 of 9,391 cases, elsewhere along paths equals the sum (56%). |
| Dependent metrics | ✗ | The time elapsed so far, depended on in forecasting during progress, does worse. |
| Context in the trace | ✗ | Load, US holidays and the last 90 days level (56-58% against 57-58%). |

### Empirical forecasting

| Item | Status | Note |
|---|---|---|
| Calibration | ✗ | Forward 0.38 over at r 0.8 (baseline 0.42): each block's past holds only the cases already closed, the quick ones. Leave-one-out 0.23. |
| Steps against the whole project | ✗ | Level or a little behind at the start (56% against 54%, on 346 of 500); during progress level with the whole case given the days spent after one to three steps; leave-one-out, before service, the steps closer from the third (84 against 47). |
| More projects of one series | ✓ | The overrun falls as the finished cases grow. |
| Transfer to sparse project types | ✓ | Steps pooled across types forecast every case calibrated, where a type's own few cases do not. |
| Executor-specific forecasts | ✓ | The busiest judges' own records help at the close (77% to 65%); little elsewhere. |
| Context after binding | ✗ | As above. |
| Executor ranking stability | ✓ | Judges keep their places moderately (0.52-0.63). |
| Exposure predicting performance | ✗ | Judges do not change with experience once the years are taken out. |
