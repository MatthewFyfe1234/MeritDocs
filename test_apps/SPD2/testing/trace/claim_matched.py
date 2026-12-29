"""Why the model reads a claim worse beside its other descriptors than alone (2026-12-19; testing.trace.claim_or_record). The
past projects a forecast is fitted on must share every categorical value with the project, so each descriptor more
leaves fewer, and the claim is scaled on those alone.

The projects and the cut as testing.trace.claim_or_record, the claim among what the model reads, with:

   alone            nothing else
   numerical        the dataset's own numerical descriptors
   categorical      its categorical ones
   all              both
   all but <name>   all, one categorical left out, each in turn
   all, backing off   all where LEAST or more past projects match, the claim alone where fewer

Each one's typical ratio error, its difference from alone and its 95% interval over the agents, and its rank correlation
with the actual. Then alone against all by how many past projects matched (BANDS): if too few is the cause, the loss
falls as more match.

   py -m testing.trace.claim_matched <dataset>|all     writes the dataset's section of
                                                    data/prospectingclaude/claim-matched.txt"""

import sys

from business.analysis.forecasting import bearing, descriptor_values, distribution, percentile
from business.structure.derivation import served
from simulation import across, evenly
from simulation.agent_view import View
from testing.trace.claim_or_record import CAP, CLAIMS, READ, claimed_only
from simulation.progress import Progress
from simulation.scoring import interval, ratio, shown, spearman

LEAST, BANDS = 50, (0, 5, 20, 50, 200, None)


def run(dataset, say):
    step, of, what = CLAIMS[dataset]
    view = View(dataset, "days")
    M, T, mu, claims = view.M, view.M["T"], view.M["mu"], of(view.M)
    S, claim = claimed_only(M, READ[dataset], claims), (T.root, READ[dataset])
    kinds = {(x.id, d.name): (d.kind, d.steps) for x in T.nodes.values() for d in x.descriptors}
    base = set(M["uses"]["days"])
    here = {k for k in base if k in kinds and (kinds[k][1] is None or step in kinds[k][1])}
    tested = evenly([w for w in view.work if w[1] == (step,) and w[0] in claims and w[3] > claims[w[0]][1]], CAP)
    # of those the step could read, the ones any tested project has there
    also = bearing(step, T, base) - {x.node for p, *_ in tested[:1] for x in served(step, S[p], mu)}
    D = {}

    def values(p):
        if p not in D:
            D[p] = descriptor_values(step, p, S, mu, also)
        return D[p]
    present = {k for p, *_ in tested for k in values(p)}
    cats = sorted(k for k in here & present if kinds[k][0] == "categorical")
    nums = {k for k in here if kinds[k][0] == "numerical"}
    ways = {"alone": {claim}, "numerical": nums | {claim}, "categorical": set(cats) | {claim}, "all": base | {claim},
            **{f"all but {k[1]}": (base | {claim}) - {k} for k in cats}}
    past = sorted({r.project for r in view.past if r.step == step and r.metric == "days"})
    match = lambda p: tuple(tuple(sorted(values(p).get(k, ()), key=str)) for k in cats) + (claim in values(p),)
    matched = {}
    for p in past:
        matched[match(p)] = matched.get(match(p), 0) + 1
    memo, rows, bar = {w: {} for w in ways}, [], Progress(f"{dataset} {step}", len(tested))
    for p, _, who, v in tested:
        bar.step()
        floor, f = claims[p][1], {}
        for way, uses in ways.items():
            g = distribution(step, "days", p, view.past, S, mu, T, uses=uses, memo=memo[way], samples=2001)
            left = [x for x in g or () if x > floor]
            f[way] = None if g is None else max(percentile(left, 0.5) if len(left) >= 20 else floor + 1, 1)
        if None in f.values():
            continue
        n = matched.get(match(p), 0)
        f["all, backing off"] = f["all"] if n >= LEAST else f["alone"]
        rows.append((who, n, v, f))
    by = {}
    for r in rows:
        by.setdefault(r[0], []).append(r)
    cases = list(by.values())
    err = lambda way, rs: ratio([(r[2], r[3][way]) for r in rs])
    flat = lambda cs: [r for c in cs for r in c]
    counts = sorted(r[1] for r in rows)
    say(f"{dataset}: {what}, {len(rows)} of {len(tested)} projects every way forecasts, {len(cases)} agents; matching on "
        f"{', '.join(k[1] for k in cats) or 'nothing'}, a median of {counts[len(counts) // 2]} of {len(past)} past projects")
    for way in [*ways, "all, backing off"]:
        cell = f"  {way}: {err(way, rows):.0%} off, rank correlation {shown(spearman([r[2] for r in rows], [r[3][way] for r in rows]))}"
        if way != "alone":
            gap = lambda cs: err(way, flat(cs)) - err("alone", flat(cs))
            low, high = interval(cases, gap, draws=500)
            cell += f"; less alone {100 * gap(cases):+.1f} points ({100 * low:+.1f} to {100 * high:+.1f})"
        say(cell)
    for a, b in zip(BANDS, BANDS[1:]):
        rs = [r for r in rows if r[1] >= a and (b is None or r[1] < b)]
        if len(rs) >= 30:
            say(f"  {a} to {b - 1} matching" if b else f"  {a}+ matching", )
            say(f"    {len(rs)} projects: alone {err('alone', rs):.0%}, all {err('all', rs):.0%}; rank correlation "
                f"{shown(spearman([r[2] for r in rs], [r[3]['alone'] for r in rs]))} and "
                f"{shown(spearman([r[2] for r in rs], [r[3]['all'] for r in rs]))}")


def main(which):
    if which not in ("all", *CLAIMS):
        sys.exit(f"claim_matched: {which} is not one of {', '.join(CLAIMS)}")
    for dataset in CLAIMS:
        if which in ("all", dataset):
            with across("claim-matched.txt", dataset, list(CLAIMS)):
                run(dataset, lambda s="": print(s, flush=True))


if __name__ == "__main__":
    main(sys.argv[1])
