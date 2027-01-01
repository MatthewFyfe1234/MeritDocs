"""The regulator's criteria against the model's (2026-12-30, data/msha/testing-ideas.md, Eligibility and agents: The
regulator's criteria on exposure). MSHA scores each violator's history when it assesses a penalty: the violations in
the 24 months before (PENALTY_POINTS) and the repeated ones (VIOLATOR_REPEATED_VIOL_POINTS), its criterion on an
operator's past, with a consequence in money. The model's criterion on an operator is its record against the forecast.
Whether the two rank operators alike, and which better foretells how the operator abates later.

The abatements done by one operator alone and running past the inspection's end (simulation.agent_view units keeps
values above zero), each its log ratio to the model's forecast
(expected, leave-one-out), the dates halved at their median. For each operator with LEAST or more abatements in each
half: its first-half record, the median log ratio; MSHA's score, the mean points over its violations in the first
half, each score's history period ending before its violation, so known at the citation; and its second-half median
log ratio. The rank correlation of each criterion with the second half, and of the two criteria with each other.

   py -m testing.sources.msha.history_points msha     writes data/msha/prospectingclaude/history-points.txt"""

import math
import statistics as st
import sys
from collections import defaultdict

import business
from importers import import_msha as I
from simulation import results
from simulation.agent_view import expected, units
from simulation.scoring import spearman

DATASET = "msha"
LEAST = 5
POINTS = {"history": "PENALTY_POINTS", "repeated": "VIOLATOR_REPEATED_VIOL_POINTS"}


def points(numbers):
    """{violation: {criterion: points}}, from AssessedViolations.zip, for the violations given."""
    print("reading the assessed violations", file=sys.stderr, flush=True)
    out = {}
    for r in I.rows("AssessedViolations", lambda r: r["VIOLATION_NO"] in numbers):
        got = {k: float(r[c]) for k, c in POINTS.items() if (r.get(c) or "").strip().replace(".", "", 1).isdigit()}
        if got:
            out[r["VIOLATION_NO"]] = got
    return out


def main(by="operator"):
    """by the operator, or (2026-12-30, after only 9 operators had enough) by the mine: every abatement of the mine's
       inspections, whoever was cited, and the mine's violations' points. Writes history-points[-mine].txt."""
    M = business.load_model(DATASET)
    data = I.extract()
    recs = units(M, "days", steps=["abate"])
    exp = expected(M, "days", [(p, s) for p, s, *_ in recs], f"{DATASET} expected days")
    rows = [(p, a, t, math.log(v / exp[(p, "abate")])) for p, s, a, t, v in recs if (exp.get((p, s)) or 0) > 0 and t]
    if by == "mine":                                     # one row an abatement, keyed by its inspection's mine
        seen, kept = set(), []
        for p, _, t, x in rows:
            if p not in seen and data["inspections"].get(p, {}).get("mine"):
                seen.add(p)
                kept.append((p, data["inspections"][p]["mine"], t, x))
        rows = kept
    cut = sorted(t for _, _, t, _ in rows)[len(rows) // 2]
    mine = {e for e, *_ in rows}
    scored = points({no for no, v in data["violations"].items() if v["event"] in mine})
    first, second, score = defaultdict(list), defaultdict(list), defaultdict(lambda: defaultdict(list))
    for p, a, t, x in rows:
        (first if t < cut else second)[a].append(x)
    for no, v in data["violations"].items():
        e = v["event"]
        if e in mine and no in scored and v["violator"]:
            i = data["inspections"][e]
            if i["end"] < cut[:10]:                      # the abatement's date, as its record's
                for k, y in scored[no].items():
                    score[i["mine"] if by == "mine" else f"p{v['violator']}"][k].append(y)
    ops = [a for a in first if len(first[a]) >= LEAST and len(second[a]) >= LEAST and score.get(a)]
    lines = []
    say = lambda s="": (print(s, flush=True), lines.append(s))
    say(f"msha, by {by}: {len(rows)} abatements, halved at {cut[:10]}; {len(ops)} {by}s with {LEAST}+ in "
        "each half and a score; rank correlation with the operator's second-half median log ratio to the forecast")
    later = [st.median(second[a]) for a in ops]
    own = [st.median(first[a]) for a in ops]
    r = spearman(own, later) if len(ops) >= 5 else None
    say(f"  the model's criterion, its first-half record: {'-' if r is None else f'{r:+.2f}'}")
    for k in POINTS:
        have = [a for a in ops if score[a].get(k)]
        if len(have) < 5:
            say(f"  MSHA's {k} points: {len(have)} operators, too few")
            continue
        s = [st.mean(score[a][k]) for a in have]
        with_later = spearman(s, [st.median(second[a]) for a in have])
        with_own = spearman(s, [st.median(first[a]) for a in have])
        say(f"  MSHA's {k} points ({len(have)} operators): with the second half "
            f"{'-' if with_later is None else f'{with_later:+.2f}'}; with the model's criterion "
            f"{'-' if with_own is None else f'{with_own:+.2f}'}")
    (results(DATASET) / f"history-points{'-mine' if by == 'mine' else ''}.txt").write_text("\n".join(lines) + "\n",
                                                                                         encoding="utf-8")


if __name__ == "__main__":
    main(*[a for a in sys.argv[1:] if a != DATASET])     # the dataset named first, for the suite's folders
