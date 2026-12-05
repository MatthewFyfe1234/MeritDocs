"""Prospecting: exploratory tests, each saving what it prints, and its full output where there is one, in
   data/<dataset>/prospectingclaude/. Results worth keeping are checked and copied to prospectingverify by hand.
   This module holds the helpers the tests share and runs them by name, the output in <task>.txt.

   py -m simulation.prospecting <task>

   A dataset's task is named <prefix>-<function>, the function in simulation/<dataset>/prospecting.py (PREFIXES):
   levy-rejected runs simulation/levy/prospecting.py's rejected(), mimic-transfer-mixed-sepsis
   simulation/mimic_iv/prospecting.py's transfer_mixed_sepsis(). Each function's docstring says what it tests. The
   tasks across datasets are in TASKS."""

import contextlib
import importlib
import json
import statistics as st
import sys

import business
from business.analysis import forecasting
from simulation import evaluation, hooks, placebo, results, transfer
from simulation.scoring import beyond, checked, typical


class Tee:
    """Writes to the terminal and a file at once."""
    def __init__(self, *streams):
        self.streams = streams

    def write(self, text):
        for s in self.streams:
            s.write(text)
            s.flush()

    def flush(self):
        for s in self.streams:
            s.flush()


from simulation.hooks import model                     # kept here for the tests that import it from prospecting


pct = lambda x: "-" if x is None else f"{100 * x:.0f}%"
two = lambda x: "-" if x is None else f"{x:.2f}"


def evaluate(dataset_id, name, metric, per_fold=None, contexts=True):
    """Runs the evaluation, saves it as <name>.json and prints its summary."""
    e = evaluation.evaluation(dataset_id, per_fold=per_fold, metric=metric, contexts=contexts)
    (results(dataset_id) / f"{name}.json").write_text(json.dumps(e, indent=1, default=str), encoding="utf-8")
    if "categorical" in e:                               # a categorical metric scored by step (categorical_scores)
        print(f"\n{name}: {dataset_id} {e['metric']}, scored by step: likeliest taken, model / base rate; Brier")
        for s, v in e["categorical"].items():
            print(f"  step {s} (n {v['n']}): {v['likeliest']['model']:.0%} / {v['likeliest']['baseline']:.0%}; "
                  + ", ".join(f"{value} {b['brier']['model']:.3f} / {b['brier']['baseline']:.3f}"
                              for value, b in v["values"].items()))
        return e
    if "every_step" in e:                                # scored by step (evaluation.by_steps): no whole project
        a = e["every_step"]
        print(f"\n{name}: {dataset_id} {e['metric']}, scored by step")
        print(f"  every step (n {a['forecast']['both']}): model {pct(a['typical'].get('model'))}, plain "
              f"{pct(a['typical'].get('baseline'))}, over at r 0.8 {two(a['summary'][0.8]['model'])} / "
              f"{two(a['summary'][0.8]['baseline'])}" + (f"; closer than the plain {a['paired']['closer']}, further "
              f"{a['paired']['further']}, sign test p {a['paired']['p']:.3f}" if "paired" in a else ""))
        for s, v in e["steps"].items():
            print(f"  step {s} (n {v['n']}): model {pct(v['typical'].get('model'))}, plain "
                  f"{pct(v['typical'].get('baseline'))}, over at r 0.8 {two(v['summary'][0.8]['model'])}")
        return e
    print(f"\n{name}: {dataset_id} {e['metric']}, {len(e['projects'])} projects tested")
    c = e["forecast"]
    print(f"  whole project: model {pct(e['typical'].get('model'))}, baseline {pct(e['typical'].get('baseline'))}, "
          f"scored on {c['both'] if c['baseline'] else c['model']} (forecast: model {c['model']}, baseline "
          f"{c['baseline']}, both {c['both']})")
    for r, v in e["summary"].items():
        print(f"  over at r {r} (nominal {v['nominal']:.2f}): model {two(v['model'])}, baseline {two(v['baseline'])}")
    for s, v in e["steps"].items():
        print(f"  step {s} (n {v['n']}): model {pct(v['typical'].get('model'))}, plain "
              f"{pct(v['typical'].get('baseline'))}, over at r 0.5 / 0.8 {two(v['summary'][0.5]['model'])} / "
              f"{two(v['summary'][0.8]['model'])}")
    checks = [checked(arm, e["typical"].get(arm), e["summary"][0.8][arm]) for arm in ("model", "baseline")]
    if any(checks):
        print("  Checks (scores that may be broken rather than poor; look before writing up):")
        print("\n".join(c for c in checks if c))
    return e


def contexted(dataset_id, name, metric, context, n, per_fold=None):
    """Every step forecast in the named context once ready, then in placebos, its values shuffled across the records'
       times (placebo.shuffled), two draws, then with no context. n, the context's number of values, is kept for the
       calls that give it; the shuffle keeps them as they are."""
    trace = business.load_model(dataset_id)["trace"]
    steps = sorted({r.step for r in trace})
    with model(contexts={s: context for s in steps}):
        evaluate(dataset_id, f"{name}-{context}", metric, per_fold)
    for salt in (0, 1):
        forecasting.CONTEXTS[f"placebo-{context}"] = placebo.shuffled(context, trace, salt)
        with model(contexts={s: f"placebo-{context}" for s in steps}):
            evaluate(dataset_id, f"{name}-placebo{salt}", metric, per_fold)
    evaluate(dataset_id, f"{name}-none", metric, per_fold, contexts=False)


def transfers(dataset_id, descriptor, metric, targets, ks, spare):
    """transfer.transfer for each target, testing all but spare of its projects."""
    import preparation
    from simulation.progress import records_by_project
    M = business.load_model(dataset_id)
    node, name = descriptor.split(".", 1)
    own = records_by_project(M["trace"])                 # each project's delivery reads only its own records
    count = {}                                           # the projects of each type delivered whole, as transfer tests:
    for i in preparation.projects(M, preparation.settings(dataset_id)):   # each once, in the dataset's years
        if metric not in business.delivered({**M, "trace": own.get(i, [])}, i).value:
            continue
        kind = next((x.values.get(name) for x in M["selections"][i].instances.values() if x.node == node), None)
        count[kind] = count.get(kind, 0) + 1
    transfer.KS = ks
    for t in targets:
        transfer.TESTED = count[t] - spare
        transfer.transfer(dataset_id, descriptor, metric, t)


def common(dataset_id, runs):
    """Saved runs, {label: file in prospectingclaude}, scored on the projects every run forecast: the whole project's
       typical error and share over at r 0.8, each run first on what it forecast. A context can leave projects with no
       forecast (no past records in its value), and if those are the hard ones the context looks better than it is."""
    d = results(dataset_id)
    missing = [f for f in runs.values() if not (d / f).is_file()]
    if missing:
        print(f"\n{dataset_id}: not scored together, no saved run in {', '.join(missing)}")
    saved = {k: json.loads((d / f).read_text(encoding="utf-8")) for k, f in runs.items() if (d / f).is_file()}
    loaded = {k: {p["project"]: p for p in e["projects"] if p["model"]["0.5"] is not None} for k, e in saved.items()}
    shared = set.intersection(*(set(v) for v in loaded.values())) if loaded else set()
    if not shared:
        print(f"\n{dataset_id}: no project every run forecast")
        return
    err = lambda ps: pct(typical([(p["actual"], p["model"]["0.5"]) for p in ps]))   # 0 or less a miss
    print(f"\n{dataset_id}, whole project: typical error, each run on what it forecast | on the {len(shared)} "
          f"projects every run forecast, with the share over at r 0.8")
    checks = []
    for k, v in loaded.items():
        ps = [v[i] for i in shared]
        over8 = sum(beyond(p['actual'], p['model']['0.8']) for p in ps) / len(ps)
        print(f"  {k}: {len(v)} of {len(saved[k]['projects'])} forecast, {err(v.values())} | {err(ps)}, {two(over8)}")
        checks.append(checked(k, typical([(p["actual"], p["model"]["0.5"]) for p in ps]), over8))
    if any(checks):
        print("  Checks (scores that may be broken rather than poor; look before writing up):")
        print("\n".join(c for c in checks if c))


# coarser contexts, fewer values than the hour, weekday or month
forecasting.CONTEXTS.update({
    "season": lambda time: "DJF MAM JJA SON".split()[(int(time[5:7]) % 12) // 3],
    "hourband": lambda time: "night morning afternoon evening".split()[int(time[11:13]) // 6],
    "daynight": lambda time: "day" if 6 <= int(time[11:13]) < 18 else "night",
    "weekpart": lambda time: "weekend" if forecasting.CONTEXTS["weekday"](time) in ("Sat", "Sun") else "weekday",
})


def fallback(least=20):
    """A step forecast in its context only where at least least past projects have records there, and without it
       where the context holds none matching the project's categories: a context then leaves no project without a
       forecast the plain one would give, nor forecasts on a handful of records."""
    def wrap(forecast):
        counts, kept = {}, []

        def thinned(s, m, i, trace, selections, mu, T, context=None, **kw):
            if context is not None:
                key = (id(trace), s, m, context)
                if key not in counts:
                    kept.append(trace)                   # held, so its id is not reused
                    counts[key] = {r.project for r in trace if r.step == s and r.metric == m and context(r)}
                if len(counts[key] - {i}) < least:        # the project forecast not counted among its past
                    context = None
            samples = forecast(s, m, i, trace, selections, mu, T, context, **kw)
            if samples is None and context is not None:  # none in the context matching the project's categories
                samples = forecast(s, m, i, trace, selections, mu, T, None, **kw)
            return samples
        return thinned
    return hooks.forecasting(wrap)


def coarser(dataset_id, metric, steps, fine, coarse, prefix, per_fold, saved):
    """The coarse context, then the fine and the coarse with the fallback, all scored on common projects with the
       saved runs, {label: file}."""
    with model(contexts={s: coarse for s in steps}):
        evaluate(dataset_id, f"{prefix}-{coarse}", metric, per_fold)
    for c in (fine, coarse):
        with fallback(), model(contexts={s: c for s in steps}):
            evaluate(dataset_id, f"{prefix}-{c}-fallback", metric, per_fold)
    common(dataset_id, {**saved, coarse: f"{prefix}-{coarse}.json", f"{fine}, fallback": f"{prefix}-{fine}-fallback.json",
                        f"{coarse}, fallback": f"{prefix}-{coarse}-fallback.json"})


# A task's name's first part, the dataset its function's folder holds: (dataset, package in simulation)
PREFIXES = {"levy": ("levy", "levy"), "pharma": ("pharma", "pharma"), "lade": ("lade", "lade"),
            "dslib": ("dslib-it", "dslib_it"), "housing": ("dslib-construction", "dslib_construction"),
            "sf": ("sf-buildings", "sf_buildings"), "bpic": ("bpic2012", "bpic2012"), "scales": ("scales", "scales"),
            "moodle": ("moodle", "moodle"), "msha": ("msha", "msha"), "hot": ("hot", "hot"),
            "wahis": ("wahis", "wahis"), "mimic": ("mimic-iv", "mimic_iv")}

# The tasks across datasets, which no dataset's folder holds: (dataset or None, "module:function" in simulation)
TASKS = {**{f"trust-{t}": (None, f"trust:{t}") for t in ("gates", "rounding", "consistency", "deliveries")},
         **{f"order-{d}": (d, (lambda d: lambda: importlib.import_module("simulation.trust").order(d))(d))
            for d in ("levy", "mimic-iv", "msha", "dslib-construction", "dslib-it", "wahis", "moodle", "bpic2012",
                      "sf-buildings", "scales", "hot", "pharma", "lade", "etp", "mimic-iv-hospital")},   # every dataset
         **{f"hardening-{t}": (None, f"hardening:{t.replace('-', '_')}") for t in ("executors-k", "transfer-alike")}}


def task(name):
    """The task's dataset and function: one across datasets from TASKS, a dataset's own by its name,
       <prefix>-<function>, the function in simulation/<package>/prospecting.py with its dashes as underscores (or
       with a trailing underscore, where the name is taken by a module the function uses)."""
    if name in TASKS:
        dataset_id, run = TASKS[name]
        if isinstance(run, str):
            module, function = run.split(":")
            run = getattr(importlib.import_module(f"simulation.{module}"), function)
        return dataset_id, run
    prefix, _, rest = name.partition("-")
    dataset_id, package = PREFIXES[prefix]
    module = importlib.import_module(f"simulation.{package}.prospecting")
    function = rest.replace("-", "_")
    return dataset_id, next(f for f in (getattr(module, n, None) for n in (function, function + "_")) if callable(f))


if __name__ == "__main__":
    name = sys.argv[1]
    dataset_id, run = task(name)
    with open(results(dataset_id) / f"{name}.txt", "w", encoding="utf-8") as out, \
            contextlib.redirect_stdout(Tee(sys.__stdout__, out)):
        run()
