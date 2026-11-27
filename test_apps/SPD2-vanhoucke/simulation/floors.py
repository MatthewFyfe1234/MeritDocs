"""Experience floors improving allocation: whether admitting only agents above a floor at a step, set from the first half
of the dates (random halves where the dates are shifted, MIMIC-IV), gets faster or steadier work in the second half than
admitting everyone. Each record naming one agent has its log ratio to the step's median in the first half. Each floor
is set from the first half alone, what is known at the cut, at steps with at least FEW agents in each half; every
agent at work in the second half then counts, on whatever records they have there.

   experience    first-half records at the step at or above the median of the agents with any there (newcomers, with
                 none, excluded)
   level         of the agents with MIN or more first-half records, a median log ratio at or below their median
   r 0.8         of those, an r 0.8 log ratio at or below their median (performance with its risk)

For each floor, the second-half records of the admitted, the excluded and everyone: the typical value against the
step's median (exp of the median log ratio), the share over the step's first-half r 0.8 value, and the spread (the
interquartile range, as a ratio).

   py -m simulation.floors <dataset>|all     writes the dataset's section of data/prospectingclaude/floors.txt"""

import math
import statistics as st
import sys
import zlib

import business
from simulation import across
from simulation.risk import iqr, q

MIN, FEW = 10, 4
RUNS = [("levy", "hours"), ("mimic-iv", "duration"), ("lade", "minutes"), ("hot", "work"), ("msha", "hours"),
        ("sf-buildings", "days"), ("bpic2012", "work"), ("moodle", "work"), ("scales", "duration"), ("wahis", "days")]


def run(dataset, metric, say):
    M = business.load_model(dataset)
    recs = [r for r in M["trace"] if r.metric == metric and isinstance(r.value, (int, float)) and r.value > 0
            and r.agents and len(r.agents) == 1]
    if dataset == "mimic-iv":
        first = lambda r: zlib.crc32(r.project.encode()) % 2 == 0
    else:
        timed = sorted(r.time for r in recs if r.time)
        cut = timed[len(timed) // 2] if timed else None
        first = lambda r: r.time is not None and r.time < cut
    med = {}
    for r in recs:
        if first(r):
            med.setdefault(r.step, []).append(r.value)
    p80 = {s: math.log(q(v, 0.8) / st.median(v)) for s, v in med.items()}
    med = {s: st.median(v) for s, v in med.items()}
    by = {}                                              # step -> agent -> ([first half], [second half])
    for r in recs:
        if r.step in med:
            a = next(iter(r.agents))
            by.setdefault(r.step, {}).setdefault(a, ([], []))[0 if first(r) else 1].append(math.log(r.value / med[r.step]))
    out = {f: {"admitted": [], "excluded": [], "everyone": []} for f in ("experience", "level", "r 0.8")}
    steps = 0
    for s, agents in by.items():
        # each floor set from what is known at the cut, the first half: picking agents by their second-half work
        # (who stayed active) would choose on the future. Every agent then counts on the second-half work they did.
        pool = {a: v for a, v in agents.items() if v[0]}            # known at the cut
        later = {a: v for a, v in agents.items() if v[1]}           # at work in the second half, newcomers included
        if len(pool) < FEW or len(later) < FEW:
            continue
        steps += 1
        tag = lambda x: [(y, y > p80[s]) for y in x]
        cut_n = st.median(len(v[0]) for v in pool.values())
        for a, v in later.items():
            out["experience"]["admitted" if len(v[0]) >= cut_n else "excluded"] += tag(v[1])
            out["experience"]["everyone"] += tag(v[1])
        known = {a: v for a, v in pool.items() if len(v[0]) >= MIN and v[1]}
        judged = [v for v in pool.values() if len(v[0]) >= MIN]           # the floor's level, set at the cut
        if len(known) >= FEW:
            lv = st.median(st.median(v[0]) for v in judged)
            rv = st.median(q(v[0], 0.8) for v in judged)
            for a, v in known.items():
                out["level"]["admitted" if st.median(v[0]) <= lv else "excluded"] += tag(v[1])
                out["r 0.8"]["admitted" if q(v[0], 0.8) <= rv else "excluded"] += tag(v[1])
                out["level"]["everyone"] += tag(v[1])
                out["r 0.8"]["everyone"] += tag(v[1])
    say(f"{dataset} {metric}: {len(recs)} records with one agent; {steps} steps with {FEW}+ agents in each half, "
        f"each floor set from the first half")
    if not steps:
        return
    for f, groups in out.items():
        if not groups["admitted"] or not groups["excluded"]:
            continue
        cells = []
        for g in ("admitted", "excluded", "everyone"):
            ys = [y for y, _ in groups[g]]
            cells.append(f"{g} ({len(ys)}) typical {math.exp(st.median(ys)):.2f}, over r 0.8 "
                         f"{st.mean(o for _, o in groups[g]):.2f}, spread {math.exp(iqr(ys)):.2f}")
        say(f"  {f}: " + " | ".join(cells))


def main(which):
    names = [d for d, _ in RUNS]
    for dataset, metric in RUNS:
        if which not in ("all", dataset):
            continue
        with across("floors.txt", dataset, names):
            try:
                run(dataset, metric, lambda s="": print(s, flush=True))
            except Exception as e:
                print(f"{dataset}: failed, {type(e).__name__}: {e}")


if __name__ == "__main__":
    main(sys.argv[1])
