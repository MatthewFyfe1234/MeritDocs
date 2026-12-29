"""How far a context is tied to the descriptors: at each step, each context's value against each descriptor of the
project's selection (a numerical one in thirds of its values), their association as Cramer's V over the steps where
both are known (0 none, 1 one fixes the other). A context tied to a descriptor carries the same information, so a
forecast cannot tell which matters; for attribution (floors, eligibility, contracts) the tie must be low, or the
comparison made within the descriptor's value."""

from collections import defaultdict

from simulation import scoring

MIN = 30                                                  # steps where both are known, for a V to be read
POOL = 10                                                 # values seen fewer times pooled as "other": many rare
                                                          # values (agents) would read as tied by chance

cramers_v = lambda pairs: scoring.cramers_v(pairs, pool=POOL, least=MIN)


def descriptors(M):
    """{project: {node.name: value}}, the numerical in thirds of the dataset's values."""
    raw = defaultdict(dict)
    kinds = {(x.id, d.name): d.kind for x in M["T"].nodes.values() for d in x.descriptors}
    for i, sel in M["selections"].items():
        for x in sel.instances.values():
            for name, v in x.values.items():
                if v is not None:
                    raw[i][f"{x.node}.{name}"] = v
    cuts = {}
    for (node, name), kind in kinds.items():
        if kind == "numerical":
            vs = sorted(r[f"{node}.{name}"] for r in raw.values() if f"{node}.{name}" in r)
            if vs:
                cuts[f"{node}.{name}"] = (vs[len(vs) // 3], vs[2 * len(vs) // 3])
    for r in raw.values():
        for k, (lo, hi) in cuts.items():
            if k in r:
                r[k] = "low" if r[k] < lo else "mid" if r[k] < hi else "high"
    return raw


def report(M, labels):
    """labels: {context: {(project, step): value}}. Prints each context's V with each descriptor, at each step and
       over all steps, highest first."""
    D = descriptors(M)
    names = sorted({k for r in D.values() for k in r})
    for context, values in labels.items():
        steps = sorted({s for _, s in values})
        print(f"\n{context} against the descriptors: Cramer's V over all steps (by step)")
        rows = []
        for d in names:
            every = [(v, D[p][d]) for (p, s), v in values.items() if v not in ("?", None) and d in D.get(p, {})]
            whole = cramers_v(every)
            if whole is None:
                continue
            by = {s: cramers_v([(v, D[p][d]) for (p, st), v in values.items() if st == s and v not in ("?", None)
                                and d in D.get(p, {})]) for s in steps}
            rows.append((whole, d, by))
        for whole, d, by in sorted(rows, reverse=True):
            print(f"  {d}: {whole:.2f} (" + ", ".join(f"{s} {v:.2f}" for s, v in by.items() if v is not None) + ")")
