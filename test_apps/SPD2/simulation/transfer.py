"""The transfer test: a project type with little history, forecast from steps shared with the other types, against
   forecasts from that type's own projects. For each target type, TESTED of its projects delivered in the dataset's
   years are tested; the training holds k other projects of the type and every project of the other types.

   steps pooled     the model, its steps fitted on all types (the type not used)
   steps by type    the model, its steps fitted on the type's own projects only
   whole by type    the whole-project baseline on the type's own projects
   whole pooled     the whole-project baseline on all types, the type not used

   The type is a categorical descriptor, given as node.name. Prints each forecast's typical error at r 0.5 and share
   over at r 0.8, by k.

   py -m simulation.transfer <dataset> <node.descriptor> <metric> <type> [<type> ...] [--out=<name>]
       with --out, written to data/<dataset>/prospectingclaude/<name> as well"""

import random
import statistics as st
import sys

import business
import preparation
from business.analysis.forecasting import percentile
from simulation.evaluation import baseline, whole
from simulation.progress import Progress
from simulation.scoring import beyond, error

TESTED = 200
KS = (10, 30, 100, 400)
MIX, MIX_K = False, 20       # steps mixed: the type's own records and every type's, own's share h / (h + MIX_K)


def mixed_rows(M, S, metric, test, trained, uses, kind, target, done, bar):
    """Each step forecast from every type's records and from the type's own, mixed with own's share h / (h + MIX_K),
       h the type's projects with records at the step: a type borrows while it has few and moves to its own."""
    from simulation.hooks import credible, forecasting
    rng, mine = random.Random(0), lambda r: kind(r.project) == target
    count = {}
    for r in M["trace"]:
        if r.project in trained and r.metric == metric and kind(r.project) == target:
            count.setdefault(r.step, set()).add(r.project)

    def wrap(forecast):
        def blend(s, m, i, trace, selections, mu, T, context=None, **kw):
            every = forecast(s, m, i, trace, selections, mu, T, context, **kw)
            h = len(count.get(s, set()) - {i}) if m == metric else 0
            if not every or not h:
                return every
            return credible(forecast(s, m, i, trace, selections, mu, T, mine, **kw), every, h, MIX_K, rng)
        return blend

    Mk = {**M, "trace": [r for r in M["trace"] if r.project in trained], "uses": uses}
    memo, rows = {}, []
    with forecasting(wrap):
        for i in test:
            s = business.offer(Mk, S, i, 0.5, memo=memo).samples.get(metric)
            rows.append((done[i], None if s is None else (percentile(s, 0.5), percentile(s, 0.8))))
            bar.step()
    return rows


def transfer(dataset_id, descriptor, metric, target):
    """{k: {forecast: (typical error, share over at r 0.8, n)}} for one target type."""
    M = business.load_model(dataset_id)
    S = M["selections"]
    key = tuple(descriptor.split(".", 1))
    kind = lambda i: next((x.values.get(key[1]) for x in S[i].instances.values() if x.node == key[0]), None)
    done = {}
    for i in preparation.projects(M, preparation.settings(dataset_id)):
        d = business.delivered(M, i)
        if metric in d.value:
            done[i] = d.value[metric]
    kinds = {(x.id, d.name): d.kind for x in M["T"].nodes.values() for d in x.descriptors}
    pooled_uses = {metric: {k for k in kinds if k != key} | set(M["T"].nodes)}
    drop = lambda info: ({k: v for k, v in info[0].items() if k != key}, info[1])
    inputs = {i: whole(S[i]) for i in done}

    rng = random.Random(0)
    own = sorted(i for i in done if kind(i) == target)
    rng.shuffle(own)
    test, spare = own[:TESTED], own[TESTED:]
    others = [i for i in done if kind(i) != target]
    print(f"\n{target}: {len(own)} projects, testing {len(test)}, other types {len(others)}", flush=True)
    out = {}
    # each k: the two step arms, the steps mixed if MIX, and the baselines, each over the projects tested
    bar = Progress(f"{dataset_id} {target}", len(KS) * len(test) * (4 if MIX else 3))
    for k in KS:
        train = set(spare[:k])
        if len(train) < k:                               # fewer of the type's own left to train on than k
            print(f"  k {k}: only {len(train)} of the type's own projects left to train on, reported as k {k}",
                  flush=True)
        rows = {"steps pooled": [], "steps by type": [], "whole by type": [], "whole pooled": []}
        for name, trained, uses in (("steps pooled", train | set(others), pooled_uses), ("steps by type", train, None)):
            Mk = {**M, "trace": [r for r in M["trace"] if r.project in trained], "uses": uses or {}}
            memo = {}
            for i in test:
                s = business.offer(Mk, S, i, 0.5, memo=memo).samples.get(metric)
                rows[name].append((done[i], None if s is None else (percentile(s, 0.5), percentile(s, 0.8))))
                bar.step()
        if MIX:
            rows["steps mixed"] = mixed_rows(M, S, metric, test, train | set(others), pooled_uses, kind, target, done,
                                             bar)
        for i in test:
            bar.step()
            b = baseline(inputs[i], [(inputs[p], done[p]) for p in train], kinds)
            rows["whole by type"].append((done[i], None if b is None else (percentile(b, 0.5), percentile(b, 0.8))))
            b = baseline(drop(inputs[i]), [(drop(inputs[p]), done[p]) for p in train | set(others)], kinds)
            rows["whole pooled"].append((done[i], None if b is None else (percentile(b, 0.5), percentile(b, 0.8))))
        out[k] = {}
        # every arm scored on the projects all the arms forecast, so none gains by leaving out the hard ones
        every = [j for j in range(len(test)) if all(rs[j][1] is not None for rs in rows.values())]
        for name, rs in rows.items():
            got = [rs[j] for j in every]
            errors = [error(a, f[0]) for a, f in got]                       # 0 or less a miss
            err = st.median(errors) if errors else None
            over = sum(beyond(a, f[1]) for a, f in got) / len(got) if got else None
            out[k][name] = (err, over, sum(f is not None for _, f in rs))
        print(f"  k {k:4}, scored on the {len(every)} every arm forecast: " + " | ".join(
            f"{n} {'-' if e is None else f'{e:.2f}'} ({'-' if o is None else f'{o:.2f}'}, forecast {c})"
            for n, (e, o, c) in out[k].items()), flush=True)
    return out


if __name__ == "__main__":
    import contextlib
    from simulation import results
    from simulation.prospecting import Tee
    args = [a for a in sys.argv[1:] if not a.startswith("--out=")]
    out = next((a[6:] for a in sys.argv[1:] if a.startswith("--out=")), None)
    dataset, descriptor, metric = args[:3]
    # with --out=<name>, printed to data/<dataset>/prospectingclaude/<name> as well
    with (open(results(dataset) / out, "w", encoding="utf-8") if out else contextlib.nullcontext()) as f, \
            (contextlib.redirect_stdout(Tee(sys.__stdout__, f)) if f else contextlib.nullcontext()):
        for target in args[3:]:
            transfer(dataset, descriptor, metric, target)
