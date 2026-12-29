"""The answer's deadline as the court's docket states it, for testing.checks.rule_periods (2026-12-16). The entry returning a
summons or a waiver gives the day the answer falls due ("answer due <date>"): 21 days from service under FRCP
12(a)(1)(A), 60 from the request under a waiver, so the exceptions the rule allows are in it already.

Only the cases where the date can be held against the answer: one due date in the whole case, so whose answer it is
is not in doubt, entered before the answer, and no motion to dismiss, which puts the answer off (12(a)(4))."""

import re
from datetime import date

DUE = re.compile(r"answer\s+due\s+(\d{1,2})/(\d{1,2})/(\d{4})", re.I)
# a motion for more time filed by the defendant (not a counter-defendant) and naming the answer
BY_DEFENDANT = re.compile(r"^\s*motion by (defendants?|respondents?)\b", re.I)
FOR_ANSWER = re.compile(r"\banswer|otherwise plead|respond to (the |plaintiff'?s? )?(amended )?complaint", re.I)
_read = {}


def answers(M, extended):
    """[(days from the due date to the answer, no agent)] for the cases where more time was asked for before the
       answer (extended) or not."""
    if not _read:
        from importers import import_scales
        src = import_scales.Sources()
        _read.update({r["docket_id"].split(":", 1)[-1]: src.entries[c] for c, r in src.cases.items()})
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
