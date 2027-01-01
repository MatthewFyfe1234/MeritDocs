"""The answer's deadline as the court's docket states it, for testing.checks.rule_periods (2026-12-16). The entry returning a
summons or a waiver gives the day the answer falls due ("answer due <date>"): 21 days from service under FRCP
12(a)(1)(A), 60 from the request under a waiver, so the exceptions the rule allows are in it already.

Only the cases where the date can be held against the answer: one due date in the whole case, so whose answer it is
is not in doubt, entered before the answer, and no motion to dismiss, which puts the answer off (12(a)(4)).

The briefing terms, for testing.forecasting.terms (2026-12-30, data/scales/testing-ideas.md, Contract: The court's
dates as terms, Re-issue recorded): the day a judge sets for a response to a motion, or the movant's reply, in a
minute entry or order between the motion and the filing ("Response due by <date>", "Reply due by <date>"), tied to the
motion by being its own entry, referring to it, or naming its docket number just before the date. The term in force
when the brief was filed is the last such date; re-set where an earlier one differed (the contract re-issued, by an
extension granted or the judge's own rescheduling), as first set otherwise."""

import re
from datetime import date

DUE = re.compile(r"answer\s+due\s+(\d{1,2})/(\d{1,2})/(\d{4})", re.I)
RESPONSE_DUE = re.compile(r"\brespons\w*\b[^.;]{0,80}?\bdue\s+(?:by|on)?\s*(\d{1,2})/(\d{1,2})/(\d{4})", re.I)
REPLY_DUE = re.compile(r"\brepl(?:y|ies)\b[^.;]{0,80}?\bdue\s+(?:by|on)?\s*(\d{1,2})/(\d{1,2})/(\d{4})", re.I)
# (the motion's step, its label, the brief's step, the date that sets its term, the steps the term covers from the motion)
BRIEFED = [("mtd", "motion_to_dismiss", "mtd-response", RESPONSE_DUE, ("mtd-response",)),
           ("sj", "motion_for_summary_judgment", "sj-response", RESPONSE_DUE, ("sj-response",)),
           ("sj", "motion_for_summary_judgment", "sj-reply", REPLY_DUE, ("sj-response", "sj-reply"))]
NEAR = 150                                       # characters before a date where the motion's number ties it
# a motion for more time filed by the defendant (not a counter-defendant) and naming the answer
BY_DEFENDANT = re.compile(r"^\s*motion by (defendants?|respondents?)\b", re.I)
FOR_ANSWER = re.compile(r"\banswer|otherwise plead|respond to (the |plaintiff'?s? )?(amended )?complaint", re.I)
_read = {}


def entries():
    """Each case's docket entries, by project, read from the sources once."""
    if not _read:
        import sys
        from importers import import_scales
        print("reading the docket entries", file=sys.stderr, flush=True)
        src = import_scales.Sources()
        _read.update({r["docket_id"].split(":", 1)[-1]: src.entries[c] for c, r in src.cases.items()})
    return _read


def briefing(M):
    """[(project, steps, term in days from the motion, group, met, begun)] for testing.forecasting.terms: each brief
       the trace records, its motion the importer's (import_scales.motion_steps), with a date set for it before it was
       filed; the group the brief's step and whether its term was re-set."""
    from importers.import_scales import motion_steps
    recorded = {(r.project, r.step): date.fromisoformat(str(r.time)[:10]) for r in M["trace"]
                if r.time and r.metric == "duration"}
    out = []
    for p, es in entries().items():
        if p not in M["selections"]:
            continue
        for prefix, kind, step, due, steps in BRIEFED:
            filed = recorded.get((p, step))
            if filed is None or not all((p, s) in recorded for s in steps):
                continue
            m = motion_steps(es, kind, prefix).get(prefix)
            if m is None or recorded.get((p, prefix)) != m["date"]:
                continue                                 # not the motion the trace records
            number = re.compile(rf"(?<![\d/])\b{re.escape(m['adm'])}\b(?![:/\d])")
            set_ = []
            for e in es:
                if e["seq"] < m["seq"] or e["date"] > filed:
                    continue
                tied = e["id"] == m["id"] or m["id"] in e["refs"]
                for x in due.finditer(e["text"]):
                    if tied or number.search(e["text"][max(0, x.start() - NEAR):x.end()]):
                        try:
                            set_.append(date(int(x[3]), int(x[1]), int(x[2])))
                        except ValueError:
                            pass
            if not set_ or set_[-1] < m["date"]:
                continue
            term = set_[-1]
            out.append((p, steps, (term - m["date"]).days,
                        f"{step}, {'re-set' if any(d != term for d in set_) else 'as first set'}",
                        filed <= term, m["date"]))
    return out


def answers(M, extended):
    """[(days from the due date to the answer, no agent)] for the cases where more time was asked for before the
       answer (extended) or not."""
    entries()
    answered = {r.project: date.fromisoformat(str(r.time)[:10]) for r in M["trace"] if r.step == "answer" and r.time}
    moved = {r.project for r in M["trace"] if r.step == "mtd"}
    out = []
    for p, entries in _read.items():
        if p not in answered or p in moved:
            continue
        a = answered[p]
        due = {date(int(m[3]), int(m[1]), int(m[2])) for e in entries
               if e["labels"] & {"summons", "waiver"} and e["date"] <= a and (m := DUE.search(e["text"]))}
        if len(due) != 1:
            continue
        # the defendant's motion for more time to answer (2026-12-16; before, any party's extension for any purpose)
        asked = any("motion_for_time_extension" in e["labels"] and e["date"] <= a and FOR_ANSWER.search(e["text"])
                    and BY_DEFENDANT.search(e["text"]) for e in entries)
        if asked == extended:
            out.append(((a - next(iter(due))).days, set()))
    return out
