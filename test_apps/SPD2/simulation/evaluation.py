"""The forecasting test of the paper's evaluation, over the projects a dataset records: each is held out in
   turn and forecast from the others, and its delivered value compared with two forecasts at r; and each
   step's recorded value with its forecast, against the plain one, the step's past values without
   descriptors (scaled against unscaled).

   model      the project's value as the model forecasts it: each step forecast from the others' records
              at that step, then accumulated along the derived process (business.offer)
   baseline   the project's value forecast at the level of the whole project, from the others' delivered
              values, on the same information: its selection's descriptor values and nodes, categorical
              descriptors separating the projects and the rest scaling them, as a step's forecast does

   For each, at each r, the share of projects whose delivered value exceeds the forecast, against the
   nominal 1 - r, and each project's error, its delivered value's difference from the forecast as a share
   of the forecast. Which projects are tested, and on which records, is prepared in folds (see
   preparation): by default each project on all the others', the others standing for the past; where the
   dates are real, each block of projects on the records dated before it, the baseline learning only from
   the projects whole by then, the model from every step recorded by then.

   py -m simulation.evaluation <dataset> [metric] [per_fold] [nocontext]
       runs it and saves the result in data/<dataset>/prospectingclaude/evaluation-<metric>.json
       (evaluation-<metric>-nocontext.json with contexts off), printing the summary"""

import json
import math
import random
import sys

import business
import preparation
from business.analysis.forecasting import SAMPLES, independent, least_squares, percentile
from business.structure.derivation import derive
from simulation import results
from simulation.progress import CAP, Memo, Progress, plan, records_by_project
from simulation.scoring import beyond, error

RS = (0.5, 0.8, 0.9)


def evaluation(dataset_id, rs=RS, given=None, per_fold=None, metric=None, contexts=True, cap=CAP):
    """{rs, metric, projects: [{project, fold, actual, model: {r: value}, baseline: {r: value}}],
       summary, typical, folds: [{name, n, summary, typical}]}: summary {r: {nominal, slack, model: share
       over, baseline: share over}}, typical {model, baseline}, the median of the projects' absolute
       errors against their r = 0.5 forecasts, over all and fold by fold. Only projects with every step
       recorded are tested. given: the preparation, else the dataset's. per_fold: at most this many
       projects tested in each fold, evenly spaced through it, for a large dataset; at most
       cap over all (None for every project). metric: the metric
       tested, else the first by name. contexts: whether a step with a context is forecast in it once ready (see
       business.offer), to compare against forecasts without."""
    M = business.load_model(dataset_id)
    given = preparation.settings(dataset_id) if given is None else given
    done, recorded = {}, {}
    own = records_by_project(M["trace"])
    for i in preparation.projects(M, given):
        d = business.delivered({**M, "trace": own.get(i, [])}, i)
        if d.recorded and len(d.recorded) == len(derive(M["selections"][i], M["mu"], M["G"]).steps) and d.value:
            done[i], recorded[i] = d.value, d.recorded
    if not done:
        return {"rs": list(rs), "metric": None, "projects": [], "summary": {}, "typical": {}, "folds": [],
                "steps": {}}
    metric = metric or sorted(next(iter(done.values())))[0]
    kinds = {(x.id, d.name): d.kind for x in M["T"].nodes.values() for d in x.descriptors}
    inputs = {i: whole(M["selections"][i], M["uses"].get(metric)) for i in done}
    ready = {}                                           # when each step became ready, known once it is: its start,
    for rec in M["trace"]:                               # however the importer dates the records (preparation.began)
        if rec.project in done and rec.time is not None:
            at = ready.setdefault(rec.project, {})
            if rec.step not in at:
                t = preparation.began(M, rec.project, rec.step) or rec.time
                if hasattr(rec.time, "project"):         # a time tagged with its project and step (contexting's
                    t = type(rec.time)(t, rec.project, rec.step, rec.agents)   # Stamp), the tag kept: labels read it
                at[rec.step] = t

    projects, folds, steps = [], [], []
    planned = plan(preparation.folds(M, given), lambda i: i in done and metric in done[i], per_fold, cap)
    bar = Progress(f"{dataset_id} {metric}", sum(len(c) for _, c in planned))
    memo = Memo()
    for fold, chosen in planned:
        past = {**M, "trace": fold.past}
        # sorted: closed is a set, and the fit's resampling follows the order, so a set's order, varying
        # between runs, would vary the baseline
        others = [(inputs[p], done[p][metric]) for p in sorted(fold.closed) if p in done and metric in done[p]]
        at = {}                                          # each step's past values, by project
        for rec in fold.past:
            if rec.metric == metric:
                at.setdefault(rec.step, {}).setdefault(rec.project, 0)
                at[rec.step][rec.project] += rec.value
        tested, tested_steps = [], []
        shared = memo.of(fold.past)                      # the past's working, shared by its projects
        for i in chosen:
            bar.step()
            samples = baseline(inputs[i], others, kinds)
            offered = business.offer(past, M["selections"], i, rs[0], memo=shared,
                                     ready=ready.get(i) if contexts else None)
            model = offered.samples.get(metric)
            tested.append({
                "project": i, "fold": fold.name, "actual": done[i][metric],
                "model": {r: None if model is None else percentile(model, r) for r in rs},
                "baseline": {r: None if samples is None else percentile(samples, r) for r in rs},
            })
            for s, values in recorded[i].items():
                if metric not in values:
                    continue
                own = offered.step_samples.get(s, {}).get(metric)
                plain = sorted(y for p, y in at.get(s, {}).items() if p != i)
                tested_steps.append({
                    "project": i, "fold": fold.name, "step": s, "actual": values[metric],
                    "model": {r: None if own is None else percentile(own, r) for r in rs},
                    "baseline": {r: plain[min(len(plain) - 1, int(r * len(plain)))] if plain else None for r in rs},
                })
        projects += tested
        steps += tested_steps
        if fold.tested and len(fold.tested) > 1:
            folds.append({"name": fold.name, "n": len(tested), "past": len(fold.past), "closed": len(others),
                          **scores(tested, rs), "steps": by_step(tested_steps, rs)})
    return {"rs": list(rs), "metric": metric, "projects": projects, **scores(projects, rs), "folds": folds,
            "steps": by_step(steps, rs)}


def by_step(tested, rs):
    """{step: {n, summary, typical}}: each step's forecasts scored as the projects' are, the model's
       against the plain one, the step's past values without descriptors."""
    grouped = {}
    for t in tested:
        grouped.setdefault(t["step"], []).append(t)
    return {s: {"n": len(ts), **scores(ts, rs)} for s, ts in sorted(grouped.items())}


def scores(projects, rs):
    """{summary, typical, forecast} over the projects tested (see evaluation): the model and the baseline scored on
       the projects both forecast, so neither gains by leaving out the hard ones; the model alone where the baseline
       forecasts none. forecast: how many each forecast, and both, at r 0.5 (the first r where 0.5 is not tested)."""
    r0 = 0.5 if 0.5 in rs else rs[0]
    has = lambda p, kind: p[kind].get(r0) is not None
    counts = {"model": sum(has(p, "model") for p in projects), "baseline": sum(has(p, "baseline") for p in projects),
              "both": sum(has(p, "model") and has(p, "baseline") for p in projects)}
    scored = [p for p in projects if has(p, "model") and has(p, "baseline")] if counts["baseline"] else projects

    def over(kind, r):
        judged = [p for p in scored if p[kind][r] is not None]
        return sum(beyond(p["actual"], p[kind][r]) for p in judged) / len(judged) if judged else None

    def typical(kind):
        errors = sorted(error(p["actual"], p[kind][0.5]) for p in scored if p[kind].get(0.5) is not None)
        return errors[len(errors) // 2] if errors else None   # a forecast of 0 or less a miss (scoring.error)

    n = max(len(scored), 1)
    return {
        "summary": {r: {"nominal": 1 - r, "slack": 2 * math.sqrt(r * (1 - r) / n),
                        "model": over("model", r), "baseline": over("baseline", r)} for r in rs},
        "typical": {"model": typical("model"), "baseline": typical("baseline")} if 0.5 in rs else {},
        "forecast": counts,
    }


def whole(selection, uses=None):
    """A project's information as a whole: its descriptor values, {(node, name): [values]}, and the number
       of instances of each node it selects; where the dataset says what influences the metric (uses, see
       forecasting.distribution), only those, so the baseline has the information the model has."""
    D, n = {}, {}
    for x in selection.instances.values():
        if uses is None or x.node in uses:
            n[x.node] = n.get(x.node, 0) + 1
        for name, v in x.values.items():
            if uses is None or (x.node, name) in uses:
                D.setdefault((x.node, name), []).append(v)
    return D, n


def baseline(info, others, kinds, samples=SAMPLES, seed=0):
    """Samples of a project's value from the other projects' values, as a step's distribution is formed
       (see forecasting.distribution): the projects matching it in its categorical values and in which
       descriptors and nodes it has, its numerical values and node counts scaling the value by least
       squares, the spread the fit's residuals resampled; the matching values resampled where they are
       too few to fit. None where no project matches."""
    def describe(D, n):
        group = tuple((d, tuple(sorted(map(str, D[d])))) for d in sorted(D) if kinds[d] == "categorical")
        numerical = [d for d in sorted(D) if kinds[d] == "numerical"]
        counted = sorted(n)
        return (group, tuple(numerical), tuple(counted)), [sum(D[d]) for d in numerical] + [n[x] for x in counted]

    key, x = describe(*info)
    matching = [(px, y) for D, y in others for pkey, px in [describe(*D)] if pkey == key]
    if not matching:
        return None
    rng = random.Random(seed)
    kept = independent([px for px, _ in matching])
    pick = lambda v: [1] + [v[k] for k in kept]
    b = least_squares([pick(px) for px, _ in matching], [y for _, y in matching])
    if b is None:
        return [rng.choice([y for _, y in matching]) for _ in range(samples)]
    fitted = lambda v: sum(bk * vk for bk, vk in zip(b, pick(v)))
    residuals = [y - fitted(px) for px, y in matching]
    return [fitted(x) + rng.choice(residuals) for _ in range(samples)]


def main(dataset_id, metric=None, per_fold=None, contexts=True):
    """Runs the evaluation, saves it beside the dataset and prints its summary: the typical errors over all and by
       step, and the share over at each r, the model's and the baseline's."""
    e = evaluation(dataset_id, per_fold=per_fold, metric=metric, contexts=contexts)
    path = results(dataset_id) / f"evaluation-{e['metric']}{'' if contexts else '-nocontext'}.json"
    path.write_text(json.dumps(e, indent=1, default=str), encoding="utf-8")
    pct = lambda x: "-" if x is None else f"{100 * x:.0f}%"
    over = lambda x: "-" if x is None else f"{x:.2f}"
    print(f"{dataset_id} {e['metric']}: {len(e['projects'])} projects tested, saved in {path.name}")
    c = e["forecast"]
    print(f"  whole project: model {pct(e['typical'].get('model'))}, baseline {pct(e['typical'].get('baseline'))}, "
          f"scored on {c['both'] if c['baseline'] else c['model']} (forecast: model {c['model']}, baseline "
          f"{c['baseline']}, both {c['both']}, of {len(e['projects'])})")
    for r, v in e["summary"].items():
        print(f"  over at r {r} (nominal {v['nominal']:.2f}): model {over(v['model'])}, baseline {over(v['baseline'])}")
    for s, v in e["steps"].items():
        print(f"  step {s} (n {v['n']}): model {pct(v['typical'].get('model'))}, plain {pct(v['typical'].get('baseline'))}, "
              f"over at r 0.5 / 0.8 {over(v['summary'][0.5]['model'])} / {over(v['summary'][0.8]['model'])}")


if __name__ == "__main__":
    main(sys.argv[1], sys.argv[2] if len(sys.argv) > 2 else None, int(sys.argv[3]) if len(sys.argv) > 3 else None,
         contexts=not (len(sys.argv) > 4 and sys.argv[4] == "nocontext"))
