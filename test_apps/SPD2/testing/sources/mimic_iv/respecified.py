"""The need re-specified during the stay (2026-12-30, data/mimic-iv-hospital/testing-ideas.md, SPD: Selection and
extension, The need re-specified). Orders are changed and stopped throughout a stay (hosp/poe's transactions: New,
Change, D/C): the selection extended and cut during execution, timed, which no importer reads (re-issue found nothing
scorable, RESULTS.md). Read here as a mark on the stay: whether admissions whose orders are re-specified more run over
the model's forecasts of their steps.

Each admission of the cut, its share re-specified, its Change and D/C transactions over its New orders; its recorded
duration steps, each against the model's forecast (simulation.agent_view readings, leave-one-out at r 0.5 and 0.8,
which reads no order changes): the mean log ratio of actual to forecast median over its steps, and the share of its
steps over r 0.8 (nominal 0.20). By quarter of the share re-specified, and the top quarter less the bottom within each
case type, weighted by the admissions in the top quarter. An association: a change made after a step ended can mark the
stay but not have slowed the step. D/C counts routine stops, an order no longer needed, beside re-specification, so the
share overstates the need re-specified.

window (2026-12-30, after the top quarter ran 1.16 times within case types): the changes timed, as testing.sources.
scales.resets reads the docket. Each step read over the same window, from its start (preparation.step_times) to its
forecast median, on the steps that lasted at least that long; the admission's Change and, apart, D/C transactions
ordered in that window. The share of steps over r 0.8 with one or more against with none, over all and within case
types (weighted by the steps with one), so the change is a mark known at the time, made while the step ran.

   py -m testing.sources.mimic_iv.respecified mimic-iv-hospital [window]
                                   writes data/mimic-iv-hospital/prospectingclaude/respecified[-window].txt"""

import math
import statistics as st
import sys
from collections import defaultdict

import business
from simulation import results
from simulation.agent_view import readings, units
from simulation.outcomes import described
from simulation.scoring import beyond
from testing.sources.mimic_iv.roles_scope import table

DATASET = "mimic-iv-hospital"
METRIC = "duration"
KINDS = {"New": 0, "Change": 1, "D/C": 2}


def transactions(wanted):
    """{admission: [new, changed, stopped]}, from hosp/poe, for the admissions wanted."""
    print("reading hosp/poe", file=sys.stderr, flush=True)
    out = defaultdict(lambda: [0, 0, 0])
    for r in table("hosp/poe"):
        k = KINDS.get(r["transaction_type"])
        if k is not None and r["hadm_id"] in wanted:
            out[r["hadm_id"]][k] += 1
    return out


def timed(wanted):
    """{admission: [(order time, Change or D/C)]}, from hosp/poe, for the admissions wanted."""
    from datetime import datetime
    print("reading hosp/poe, timed", file=sys.stderr, flush=True)
    out = defaultdict(list)
    for r in table("hosp/poe"):
        if r["transaction_type"] in ("Change", "D/C") and r["hadm_id"] in wanted and r.get("ordertime"):
            out[r["hadm_id"]].append((datetime.fromisoformat(r["ordertime"][:19]), r["transaction_type"]))
    return out


def window():
    from datetime import timedelta
    import preparation
    M = business.load_model(DATASET)
    value = {(i, s): v for i, s, _, _, v in units(M, METRIC, field=None)}
    times = preparation.step_times(M)
    f = readings(M, METRIC, sorted(value), (0.5, 0.8), f"{DATASET} {METRIC}")
    changes = timed({i for i, _ in value})
    rows = []                                            # (case type, over r 0.8, {kind: any in the window})
    for (i, s), v in value.items():
        if (i, s) not in f or (i, s) not in times:
            continue
        median, high = f[(i, s)]
        if median <= 0 or v < median:
            continue                                     # ended before its window closed
        start = times[(i, s)][0]
        until = start + timedelta(hours=median)
        seen = {k for t, k in changes.get(i, ()) if start < t <= until}
        rows.append((described(M, i, "case type"), beyond(v, high), {k: k in seen for k in ("Change", "D/C")}))
    lines = []
    say = lambda t="": (print(t, flush=True), lines.append(t))
    say(f"{DATASET} {METRIC}: {len(rows)} steps that lasted their forecast median; share over r 0.8 with a transaction "
        "of the kind ordered before the median elapsed | with none")
    for kind in ("Change", "D/C"):
        a = [o for _, o, k in rows if k[kind]]
        b = [o for _, o, k in rows if not k[kind]]
        if len(a) < 30 or len(b) < 30:
            say(f"  {kind}: {len(a)} with, {len(b)} without, too few")
            continue
        cells = defaultdict(lambda: ([], []))
        for c, o, k in rows:
            cells[c][k[kind]].append(o)
        used = [(x, y) for x, y in cells.values() if len(x) >= 10 and len(y) >= 10]
        w = sum(len(y) for _, y in used)
        within = sum(len(y) * (st.mean(y) - st.mean(x)) for x, y in used) / w if w else None
        say(f"  {kind}: {st.mean(a):.2f} of {len(a)} | {st.mean(b):.2f} of {len(b)}; within case types ({len(used)} "
            f"with 10+ of each) {'-' if within is None else f'{within:+.3f}'}")
    (results(DATASET) / "respecified-window.txt").write_text("\n".join(lines) + "\n", encoding="utf-8")


def main(test=None):
    if test == "window":
        return window()
    M = business.load_model(DATASET)
    value = {(i, s): v for i, s, _, _, v in units(M, METRIC, field=None)}
    n = transactions({i for i, _ in value})
    f = readings(M, METRIC, sorted(value), (0.5, 0.8), f"{DATASET} {METRIC}")
    steps = defaultdict(list)
    for (i, s), v in value.items():
        if (i, s) in f and f[(i, s)][0] > 0 and n.get(i, [0])[0]:
            m, high = f[(i, s)]
            steps[i].append((math.log(v / m), beyond(v, high)))
    rows = [(i, (n[i][1] + n[i][2]) / n[i][0], st.mean(r for r, _ in v), st.mean(o for _, o in v),
             described(M, i, "case type")) for i, v in steps.items()]
    lines = []
    say = lambda s="": (print(s, flush=True), lines.append(s))
    say(f"{DATASET} {METRIC}: {len(rows)} admissions with New orders and a forecast step; the share re-specified "
        f"(Change and D/C over New) by quarter, each admission's steps against their forecast")
    cuts = sorted(r[1] for r in rows)
    quarter = lambda x: sum(x > cuts[len(cuts) * q // 4] for q in (1, 2, 3))
    for q in range(4):
        v = [r for r in rows if quarter(r[1]) == q]
        if len(v) < 30:
            say(f"  quarter {q + 1}: {len(v)}, too few")
            continue
        say(f"  quarter {q + 1} ({len(v)}, share {min(r[1] for r in v):.2f} to {max(r[1] for r in v):.2f}): "
            f"actual / forecast {math.exp(st.median(r[2] for r in v)):.2f}, steps over at r 0.8 "
            f"{st.mean(r[3] for r in v):.2f}")
    cells = defaultdict(lambda: ([], []))
    for r in rows:
        if quarter(r[1]) in (0, 3):
            cells[r[4]][quarter(r[1]) == 3].append(r)
    used = [(a, b) for a, b in cells.values() if len(a) >= 10 and len(b) >= 10]
    w = sum(len(b) for _, b in used)
    if w:
        ratio = sum(len(b) * (st.median(r[2] for r in b) - st.median(r[2] for r in a)) for a, b in used) / w
        over = sum(len(b) * (st.mean(r[3] for r in b) - st.mean(r[3] for r in a)) for a, b in used) / w
        say(f"  within case types ({len(used)} with 10+ in each end quarter, {w} admissions in the top): top quarter "
            f"less bottom, actual / forecast {math.exp(ratio):.2f} times, steps over at r 0.8 {over:+.3f}")
    else:
        say("  within case types: none with 10+ in each end quarter")
    (results(DATASET) / "respecified.txt").write_text("\n".join(lines) + "\n", encoding="utf-8")


if __name__ == "__main__":
    main(*[a for a in sys.argv[1:] if a != DATASET])     # the dataset named first, for the suite's folders
