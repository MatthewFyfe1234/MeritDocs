# Courts (SCALES): rationale of the master

How the master is formed and why (importers/import_scales.py). Basis M2 and M4: the steps are the stages of the Federal Rules of Civil Procedure, the arcs the moves the dockets make. Sources in source/SOURCES.md. Where the dockets depart from a rule, that is a finding, not a reason to change the importer.

## Steps

- The stages any civil case can pass through, each a dated, labelled docket entry: Complaint (Rule 3), Serve the defendant (Rule 4), Motion to dismiss, its response and ruling (Rule 12(b)), Answer (Rule 12(a)), Settlement conference (Rule 16), Motion for summary judgment, its response and ruling (Rule 56), the Reply on summary judgment (Local Rule 56.1: the movant's reply after the response, 267 cases), Close.
- Why service is in (added 2026-12-16): without it Answer and Motion to dismiss, timed from the complaint, held the plaintiff's time to serve (median 7 days, a tenth over 41) as well as the defence's to respond, two parties' work, as MSHA's contest was. The defence's time runs from service by rule (12(a)(1)(A)), and 49% of answers come on the day the docket says they fall due where no more time is asked (RESULTS.md, Answers against their deadline).
- Serve the defendant is done on the first date a returned summons or waiver gives: the day served, or the day the request for the waiver was sent. A choice: the rules treat a waiver as service on the day it is filed (4(d)(4)), but count the defence's 60 days from the request (4(d)(3)), and it is the defence's time that the next step holds.
- 9,366 of 14,958 cases have it (7,281 by summons, 2,085 by waiver), from under half of other civil rights to most of consumer credit. The rest go on from the complaint. Most of those have no return the docket dates: 701 removed from a state court, where the defendant is mostly served already, though service can be completed after (28 USC 1448); the others a summons issued and no return, a return without a date, or nothing on service. Over 2,000 filed here were answered or met with a motion to dismiss all the same, so service took place undated: a limit of the records. Set aside as out of the rules' order, findings: 55 services dated before the complaint, 119 after a stage they come before.
- Left out: entries that are means rather than stages (notices, scheduling, extensions), discovery (not docketed as stages), trials and appeals (too few).
- A step's duration: the days since its inputs arrived, from the latest step before it the case reached.

## Jobs

- The parties' roles: Plaintiff's attorney (complaint, service, the two responses), Defence attorney (motion to dismiss, answer, motion for summary judgment, the reply), District judge (the two rulings, close), Magistrate judge (settlement conference).
- Agents: the case's judge, its lawyers, or the judge a settlement conference was held before, disambiguated by SCALES.

## Specification

- The case, with what is known at filing: case type, sub-category, origin, jury demand, pro se plaintiff, plaintiffs, defendants, class action, demanded.
- Notice to the defendant, under the plaintiff's case: what FRCP 4(c) requires of a case filed here, bringing Serve the defendant. Its one descriptor, manner, summons or waiver (4(d)), sets the time to respond, 21 days or 60, so it informs Answer and Motion to dismiss. The plaintiff chooses it after filing, so the node is added as the case goes, not known at the start.
- One notice a case, whatever the number of defendants: a case is one docket, with one close, and its Answer is the first one, so it waits on the first service. 80% of the cases with service have one date; the number of defendants stays a descriptor of the case.
- Its parts: the plaintiff's case (the notice, the oppositions), the defence case (answer, the motions), the rulings, settlement; a case selects the stages its docket reached.

## Arcs

- The rules' order: Complaint first, then service, the motion to dismiss briefed and ruled before the answer, summary judgment briefed (the reply optional, so the response also leads straight to the ruling) and ruled, settlement and the rulings into Close.
- The moves the dockets make, most of the 43 arcs: a case passes over the stages it skips, so each stage leads to every later one a case went to, the Complaint past service where none is dated. A response, reply or ruling is read from its motion, so it is not taken where the motion is not (25 entries, findings): the rules' order holds no response or ruling without a motion.
- Replies with no response, a finding: 122 of the 267 replies on summary judgment, 68 of them in cases with a ruling on it. Local Rule 56.1 has the reply answer the response. A response is found only where it refers to its motion, so some may be on the docket unlinked; the motion leads straight to the reply in these cases.
- Each job's steps in turn, so a job runs as one sequence: a step skipped passes the product on within its job, so Ruling on the motion to dismiss reaches Close through the summary judgment ruling, with no arc jumping it: the route of the 760 cases (of 1,233 with a ruling) that go straight from one to the other, a dismissal ending the case.
- Cited on the arc (source/SOURCES.md, 8 of 43): FRCP 3 into the Complaint; 4(c) Complaint → Serve the defendant, the summons served with the complaint; 12(b) Serve the defendant → Motion to dismiss; 12(a)(1)(A) Serve the defendant → Answer; 12(a)(4) Ruling on the motion to dismiss → Answer, conditional on the ruling (a motion granted in full ends the case, and the selection then holds no answer); 56(b) Answer → Motion for summary judgment, permitted, not required, so the moves from earlier stages stand; LR 56.1 Motion for summary judgment → Response, and Response → Reply.
- Settlement conference: FRCP 16(a)(5), "appropriate at any time" (1983 note), referred to the magistrate judge; no rule orders it, so its arcs are the dockets' moves, none cited.
- Without a source: the rest, the dockets' moves and the job chains, among them the Reply → Ruling.
- Every arc has both ends in 81 cases or more, but with no step between them the skips from the Complaint and Service to summary judgment are taken by 14 and 4 cases; the rules' arcs, the complaint apart, by 10% (56(b)) to 63% (4(c)) of the cases that could (RESULTS.md, how far the cases follow each arc).

## Proposals

- The limit on the time to serve before the amendment of 1 December 2015 (4(m), 90 days since): to confirm, as the cases begin that year; until then only those filed after are held to it (testing/checks/rule_periods.py).
- More time to answer, as a node the defence adds by asking (FRCP 6(b)): the median answer to a summons comes at 21 days without it and 49 with it, and knowing it takes the typical distance from 12 days to 6. Extensions are left out above as means, not stages, so this would change that rule.
- Judges' standing orders (decided 2026-12-15): part of the case's specification, as WAHIS's protocol is of the outbreak, keeping the rules a case must follow apart from who executes it. Descriptors are rules several judges share, never "this judge's orders", which is confounded with the judge; each dated, as orders change. Known from assignment at filing (random in N.D. Ill.). Then test whether the order of steps differs by judge once the rules are known: what is left is the finding.
  - Shared on the current pages of six judges (source/SOURCES.md): a status hearing or conference before summary judgment (Lefkow; Harjani, Schenkier, Alexakis from search); settlement referred to the magistrate judge, for Lefkow before summary judgment (Blakey, Kendall, Lefkow). No pre-motion conference for a motion to dismiss in any read.
  - To do: the orders as they stood in 2015-2020 (archived pages, not fetchable here), then the other judges.