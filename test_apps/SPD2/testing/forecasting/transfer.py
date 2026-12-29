"""The transfer test: a project type with little history, forecast from steps shared with the other types, against
   forecasts from that type's own projects. For each target type, TESTED of its projects delivered in the dataset's
   years are tested; the training holds k other projects of the type and every project of the other types.

   steps pooled     the model, its steps fitted on all types (the type not used)
   steps by type    the model, its steps fitted on the type's own projects only
   whole by type    the whole-project baseline on the type's own projects
   whole pooled     the whole-project baseline on all types, the type not used

   The type is a categorical descriptor, given as node.name. Prints each forecast's typical error at r 0.5 and share
   over at r 0.8, by k.

   py -m testing.forecasting.transfer <dataset> <node.descriptor> <metric> <type> [<type> ...] [--out=<name>] [--half] [--mix]
       with --out, written to data/<dataset>/prospectingclaude/<name> as well; with --half, at most half of a type's
       projects tested, so a type of fewer than 2 x TESTED keeps half to train on; with --mix, the steps mixed beside
       the other forecasts (MIX); with --forward (2026-11-28), the type's latest projects tested and every project
       trained on, of the type or the others, finished before the first of them, so no later project forecasts an
       earlier one; with --without=<descriptor>[,...] (2026-12-17), those descriptors read by no arm, to see which one
       keeps a type from being forecast from the others"""

import random
import statistics as st
import sys

import business
import preparation
from business.analysis.forecasting import percentile
from simulation.evaluation import baseline, whole
from simulation.progress import Progress, records_by_project
from simulation.scoring import beyond, error

TESTED = 200
KS = (10, 30, 100, 400)
MIX, MIX_K = False, 20       # steps mixed: the type's own records and every type's, own's share h / (h + MIX_K)
HALF = False                 # at most half a type's projects tested, the rest kept to train on (--half)
FORWARD = False              # the type's latest projects tested, trained only on what finished before (--forward)
WITHOUT = ()                 # descriptors read by no arm, by name (--without=<name>[,...])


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


def transfer_steps(M, key, read, kind, metric, target):
    """The step arms for a dataset scored by step (dataset.json "score": "steps", 2026-12-02; mimic-iv-hospital, no
       admission recorded whole): each recorded step of the type's TESTED projects forecast from k of the type's own
       others alone, or from those and every other type's (the type not read), scored on the cases both forecast. No
       whole-project baseline, as no project is whole."""
    import importlib
    project = importlib.import_module("business.project")
    S, mu, T = M["selections"], M["mu"], M["T"]
    own_records = records_by_project(M["trace"])
    have = [i for i in S if any(r.metric == metric for r in own_records.get(i, []))]
    rng = random.Random(0)
    own = sorted(i for i in have if kind(i) == target)
    rng.shuffle(own)
    test, spare = own[:TESTED], own[TESTED:]
    others = [i for i in have if kind(i) != target]
    print(f"\n{target}: {len(own)} projects with records, testing {len(test)}, other types {len(others)}", flush=True)
    bar = Progress(f"{target}", len(KS) * 2 * len(test))
    out = {}
    for k in KS:
        train = set(spare[:k])
        rows = {}
        for name, trained, uses in (("steps pooled", train | set(others), read - {key}),
                                    ("steps by type", train, read)):
            past, memo, got = [r for r in M["trace"] if r.project in trained], {}, []
            for i in test:
                bar.step()
                for key_ in [m for m in memo if m[0] == "records"]:
                    del memo[key_]
                for r in own_records[i]:
                    if r.metric == metric:
                        f = project.distribution(r.step, metric, i, past, S, mu, T, uses=uses, memo=memo)
                        got.append((r.value, (percentile(f, 0.5), percentile(f, 0.8)) if f else None))
            rows[name] = got
        every = [j for j in range(len(rows["steps pooled"])) if all(rs[j][1] is not None for rs in rows.values())]
        out[k] = {}
        for name, rs in rows.items():
            g = [rs[j] for j in every]
            out[k][name] = (st.median(error(a, f[0]) for a, f in g) if g else None,
                            sum(beyond(a, f[1]) for a, f in g) / len(g) if g else None, sum(f is not None for _, f in rs))
        print(f"  k {k:4}, on the {len(every)} step records both forecast: " + " | ".join(
            f"{n} {'-' if e is None else f'{e:.2f}'} ({'-' if o is None else f'{o:.2f}'}, forecast {c})"
            for n, (e, o, c) in out[k].items()), flush=True)
    return out


def transfer(dataset_id, descriptor, metric, target):
    """{k: {forecast: (typical error, share over at r 0.8, n)}} for one target type. The type left out, and any of
       WITHOUT, the rest read where they were (simulation.hooks.bearing_as_given; 2026-12-17, before, every one
       named, so read at every step)."""
    from simulation.hooks import bearing_as_given, reads
    M, key = business.load_model(dataset_id), tuple(descriptor.split(".", 1))
    given = M["uses"].get(metric)
    read = {k for k in reads(M, metric) | {key} if not (isinstance(k, tuple) and k[1] in WITHOUT)}
    with bearing_as_given([(read, given), (read - {key}, given)]):
        return _transfer(M, dataset_id, key, read, metric, target)


def _transfer(M, dataset_id, key, read, metric, target):
    S = M["selections"]
    kind = lambda i: next((x.values.get(key[1]) for x in S[i].instances.values() if x.node == key[0]), None)
    if preparation.settings(dataset_id).get("score") == "steps":
        return transfer_steps(M, key, read, kind, metric, target)
    done, own = {}, records_by_project(M["trace"])     # each project's delivery reads only its own records
    for i in preparation.projects(M, preparation.settings(dataset_id)):
        d = business.delivered({**M, "trace": own.get(i, [])}, i)
        if metric in d.value:
            done[i] = d.value[metric]
    kinds = {(x.id, d.name): d.kind for x in M["T"].nodes.values() for d in x.descriptors}
    pooled_uses = {metric: read - {key}}
    drop = lambda info: ({k: v for k, v in info[0].items() if k != key}, info[1])
    inputs = {i: whole(S[i], read) for i in done}

    rng = random.Random(0)
    own = sorted(i for i in done if kind(i) == target)
    rng.shuffle(own)
    tested = min(TESTED, len(own) // 2) if HALF else TESTED   # half: a small type keeps half its projects to train on
    test, spare = own[:tested], own[tested:]
    others = [i for i in done if kind(i) != target]
    if FORWARD:                                          # the type's latest tested, everything trained on finished first
        filed = preparation.filed(M)
        ended = {}
        for (p, _), (_, e) in preparation.step_times(M).items():
            ended[p] = max(ended.get(p, e), e)
        by_filing = sorted((i for i in own if i in filed), key=lambda i: filed[i])
        test = by_filing[-tested:]
        cutoff = min(filed[i] for i in test)
        before = lambda i: i in ended and ended[i].date() < cutoff
        spare = sorted((i for i in own if before(i)), key=lambda i: filed[i], reverse=True)   # the latest first
        others = [i for i in others if before(i)]
        print(f"  forward: tested from {cutoff}, trained on what finished before", flush=True)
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
        for name, trained, uses in (("steps pooled", train | set(others), pooled_uses),
                                    ("steps by type", train, {metric: read})):
            Mk = {**M, "trace": [r for r in M["trace"] if r.project in trained], "uses": uses}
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
    args = [a for a in sys.argv[1:] if not a.startswith(("--out=", "--without="))
            and a not in ("--half", "--mix", "--forward")]
    WITHOUT = tuple(next((a[10:].split(",") for a in sys.argv[1:] if a.startswith("--without=")), ()))
    HALF, MIX, FORWARD = "--half" in sys.argv[1:], "--mix" in sys.argv[1:], "--forward" in sys.argv[1:]
    out = next((a[6:] for a in sys.argv[1:] if a.startswith("--out=")), None)
    dataset, descriptor, metric = args[:3]
    # with --out=<name>, printed to data/<dataset>/prospectingclaude/<name> as well
    with (open(results(dataset) / out, "w", encoding="utf-8") if out else contextlib.nullcontext()) as f, \
            (contextlib.redirect_stdout(Tee(sys.__stdout__, f)) if f else contextlib.nullcontext()):
        for target in args[3:]:
            transfer(dataset, descriptor, metric, target)
