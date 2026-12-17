# MSHA: rationale of the master

How the master is formed and why (importers/import_msha.py). Basis M2: the steps and order reasoned from the Mine Act's enforcement process. Sources in source/SOURCES.md. Where the records depart from the rules, that is a finding, not a reason to change the importer.

## Steps

- Inspect: a regular safety and health inspection, its hours logged by the MSHA field office.
- For each violation cited: Abate violations (cited until terminated), Assess penalties (to the bill printed), Final order (the assessment final).
- For each violation whose penalty is contested, two steps, each party's time in its own: Request hearing, the operator's, from the bill to the request (CONTEST_DT), and Contest, the Review Commission's, from the request to the judge's decision (DECISION_DT). Both read from ContestedViolations by citation number; CONTESTED_IND in Violations marks only contests still open, none here. Median 21 and 134 days an inspection.
- Why the contest is in (added 2026-12-15): 2,332 of the 26,645 inspections with violations have one (8.8%; underground 27%, coal 24%), and without it Final order held two processes, a median of 196 days with a contest and 45 without (the second mode in RESULTS.md). Not cut instead: a contest is known only after the bill, so cutting would choose inspections by how they turned out.
- A project's step after the inspection is done once its last violation is through it, so its time runs from the inspection's end, the last bill or the last decision to the last violation's date.
- Final order is a set period, not work: uncontested, the penalty is final 30 days after its receipt (30 CFR 100.7(c)), so the step, timed from the bill, is the mailing gap plus 30 days (median 45 an inspection); contested, it follows the decision by 41 days almost always, a judge's decision becoming final 40 days after its issue (Mine Act 113(d)(1)). Its forecast is easy for that reason; state it wherever its figures are read.
- Left out: contest of the citation itself, before any penalty. The records do not hold it: ContestedViolations dates the hearing requests received at the Assessments office, all but 5 of the 16,223 after the bill.

## Jobs

- Inspecting office (inspect), Operator (abate, request hearing), Assessments (assess, final order), Review Commission (contest: its judges, named in the records, decide it, most often by approving a settlement).

## Specification

- The inspection, with the mine: mine type, commodity, employees, active sections.
- What the inspection has to cover (2026-12-15), read by the forecasts: the mine employee hours, all its employees' hours the quarter before (a metric of the mine's work, so a descriptor of its inspection), and the mine parts worked then (underground, surface, mill and so on, the office staff left out), from the quarterly employment table; the miles from the office, from the Mines table, as a mine does not move.
- Left out: the Mines table's shifts and days a week, which are today's, not those of 2017: 28% of inspections would read 0, mostly mines since stopped, so they would tell the forecast what came later.
- A violation node for each cited, added as it is cited: significant and substantial, standard, likelihood, injury, negligence, citation type, abatement time.
- Abatement time (added 2026-12-15): the days the inspector gave, issue to ORIG_TERM_DUE_DT (Mine Act 104(a)), known when the violation is cited and bound on 99%, unbound where none was set (orders, nearly all). Not LATEST_TERM_DUE_DT, whose extensions are granted later (8,866 violations). In the specification as it states the work, not for accuracy; whether it helps Abate's forecast is not yet tested (RESULTS.md), most being given the day itself.
- 31% are terminated after the original time, 29% after the latest: a finding to read with care, as TERMINATION_DT may be the inspector's return, not the repair.
- A contest node on each violation contested, added when the hearing is requested. It brings Request hearing, finished by then, so that step is forecast only in hindsight; Contest is forecast from when the node is added.

## Arcs

- All 10 reasoned, the 6 between steps citing the rule they follow (source/SOURCES.md):
  - Inspect → Abate violations: the citation fixes the time for abatement (Mine Act 104(a)); Inspect → Assess penalties: the penalty proposed after the citation (105(a)).
  - Assess penalties → Request hearing and Assess penalties → Final order: 30 days to contest, else final (105(a), 30 CFR 100.7).
  - Request hearing → Contest: the Commission advised, a hearing afforded (105(d)); Contest → Final order: 40 days after the judge's decision (113(d)(1)).
- The mine in; the report, the abated violation and the final order out.
- No departures by the cut: an inspection is kept only with every violation terminated, billed and final, so the 26,645 with violations take every arc but the contest's, the 10,064 without take Inspect's alone.

## Proposals

- To read: Mine Act 110; 29 CFR Part 2700; the Program Policy Manual (how soon an inspector returns to terminate a citation).
