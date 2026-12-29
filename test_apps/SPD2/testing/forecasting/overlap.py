"""How far the context factors tested overlap, so that a factor's effect is not another's in disguise: at each step,
   the agent who did it and each context read from the record's time (hour, weekday, month; their coarser bands
   overlap them by construction), paired over the records with one agent, and their association, Cramér's V, 0 for none and 1 where one fixes the
   other. Also each pair of the time contexts. Agents and values with fewer than MIN records are pooled as "other",
   so rare ones do not inflate it.

   py -m testing.forecasting.overlap      writes data/prospectingclaude/overlap.txt"""

import business
from business.implementation.contexts import CONTEXTS
from simulation import across, scoring
from simulation.descriptors import RUNS

MIN = 30
BASE = ("hour", "weekday", "month")                     # the others coarsen these, so overlap them by construction
SHIFTED = {"mimic-iv-hospital": {"weekday", "month"}}   # dates shifted per patient: only the hour is real (until
                                                        # 2026-12-16 named the first mimic-iv, so read as real)

cramers_v = lambda pairs: scoring.cramers_v(pairs, pool=MIN)


def run(dataset, metric, say):
    M = business.load_model(dataset)
    recs = [r for r in M["trace"] if r.metric == metric and r.time and r.agents and len(r.agents) == 1]
    timed = recs and all(len(r.time) > 10 for r in recs[:100])
    names = [c for c in BASE if c not in SHIFTED.get(dataset, set()) and (timed or c != "hour")]
    if not recs:
        say(f"{dataset}: no timed records with one agent")
        return
    cells = []
    for s in sorted({r.step for r in recs}):
        rs = [r for r in recs if r.step == s]
        if len(rs) < 100:
            continue
        read = {c: [CONTEXTS[c](r.time) for r in rs] for c in names}
        agent = [next(iter(r.agents)) for r in rs]
        vs = {f"agent-{c}": cramers_v(list(zip(agent, read[c]))) for c in names}
        vs |= {f"{c}-{d}": cramers_v(list(zip(read[c], read[d]))) for k, c in enumerate(names) for d in names[k + 1:]}
        vs = {k: v for k, v in vs.items() if v is not None}
        if vs:
            top = max(vs, key=vs.get)
            cells.append(f"{s} {top} {vs[top]:.2f}")
    say(f"{dataset} {metric}: the strongest pair at each step: " + ("; ".join(cells) or "too few"))


def main():
    with across("overlap.txt", "overlap", ["overlap"]):
        for dataset, metric, _ in RUNS:
            run(dataset, metric, lambda s="": print(s, flush=True))


if __name__ == "__main__":
    main()
