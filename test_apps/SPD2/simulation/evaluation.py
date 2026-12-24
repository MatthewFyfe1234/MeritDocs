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

   py -m simulation.evaluation <dataset> [metric] [per_fold] [nocontext] [filed] [offset=<n>] [sample=<n>|all]
       runs it and saves the result in data/<dataset>/prospectingclaude/evaluation-<metric>.json
       (evaluation-<metric>-nocontext.json with contexts off, -filed with each project's selection at filing,
       -offset<n> with an offset, -sample<n> with the preparation's sample replaced), printing the summary. Run
       from the command line, contexts are on unless nocontext is given; called, off unless asked."""

import importlib
import json
import math
import random
import sys

import business
import preparation
from business.analysis.fitting import independent, least_squares
from business.analysis.forecasting import SAMPLES, percentile
from business.structure.derivation import derive
from simulation import results
from simulation.progress import CAP, Memo, Progress, plan, records_by_project
from simulation.scoring import beyond, error, ratio_error

RS = (0.5, 0.8, 0.9)
OFFSET = 0      # the tested projects' offset in the cap's spacing (progress.plan): 1 or 2 a replication on others
SAMPLE = None   # the preparation's sample replaced (sample=<n>, or sample=all for every project): where the sample holds
                # fewer of a metric's records than the cap, an offset tests the same projects
FILED = None    # (2026-12-09) {project: its selection at filing} (simulation.at_filing): the project tested forecast
                # from it, by the model and the baseline, the baseline's reference class read from it too


def leaving_out(M, steps):
    """M without the steps a dataset's preparation leaves out of the test ("leave out", 2026-12-17: nyc-trees'
       later inspection, feedback on the work rather than part of it): gone from the master, from what each node
       brings, and from the trace. M as it is where none are named."""
    from dataclasses import replace
    from business.structure.mapping import Mapping
    steps = set(steps or ())
    if not steps:
        return M
    G = M["G"]
    return {**M, "G": replace(G, steps={s: v for s, v in G.steps.items() if s not in steps},
                              arcs=[a for a in G.arcs if a.src not in steps and a.tgt not in steps]),
            "mu": Mapping({n: {s for s in ss if s not in steps} for n, ss in M["mu"].steps.items()}),
            "trace": [r for r in M["trace"] if r.step not in steps]}


def timed_only(M):
    """M with each project's untimed work out of its selection: the instances whose steps the project records nothing
       at ("timed only", 2026-12-17: nyc-trees' contract work with no work date, its time the order's closing's), so
       the project is tested on the steps it times. The work stays in the dataset; only the test leaves it out."""
    from business.structure.specification import Selection
    recorded = {}
    for r in M["trace"]:
        recorded.setdefault(r.project, set()).add(r.step)
    out = {}
    for i, S in M["selections"].items():
        has = recorded.get(i, set())
        gone = {x.id for x in S.instances.values() if M["mu"].steps.get(x.node) and not M["mu"].steps[x.node] & has
                and not any(y.parent == x.id for y in S.instances.values())}
        out[i] = S if not gone else Selection(S.roots, {k: x for k, x in S.instances.items() if k not in gone})
    return {**M, "selections": out}


def step_values(records, metric):
    """Each step's past values of metric by project, {step: {project: value}}, as business recorded_value reads
       them: a project's records summed, and where the step was repeated, its runs' sums averaged (2026-12-23;
       before, the runs summed too, so the plain forecast of a repeated step read several times its value)."""
    runs = {}
    for r in records:
        if r.metric == metric:
            at = runs.setdefault(r.step, {}).setdefault(r.project, {})
            at[r.run] = at.get(r.run, 0) + r.value
    return {s: {p: sum(v.values()) / len(v) for p, v in ps.items()} for s, ps in runs.items()}


def evaluation(dataset_id, rs=RS, given=None, per_fold=None, metric=None, contexts=False, cap=CAP, keep_steps=False):
    """{rs, metric, projects: [{project, fold, actual, model: {r: value}, baseline: {r: value}}],
       summary, typical, folds: [{name, n, summary, typical}]}: summary {r: {nominal, slack, model: share
       over, baseline: share over}}, typical {model, baseline}, the median of the projects' absolute
       errors against their r = 0.5 forecasts, over all and fold by fold. Only projects with every step
       recorded are tested. given: the preparation, else the dataset's. per_fold: at most this many
       projects tested in each fold, evenly spaced through it, for a large dataset; at most
       cap over all (None for every project). metric: the metric
       tested, else the first by name. contexts: whether a step with a context is forecast in it once ready (see
       business.offer), to compare against forecasts without; off unless asked (2026-12-21; before, on), as a later
       step's context is not known when the project is forecast whole, so on, the whole project's score has
       hindsight. keep_steps (2026-12-18): each step's forecast kept too,
       as "step records", so two runs' steps can be compared on the same records."""
    given = preparation.settings(dataset_id) if given is None else given
    M = leaving_out(business.load_model(dataset_id), given.get("leave out"))
    if given.get("timed only"):
        M = timed_only(M)
    if SAMPLE is not None:
        given = {**given, "sample": SAMPLE or None}
    if given.get("score") == "steps":
        return by_steps(M, given, rs, per_fold, metric, contexts, cap, OFFSET)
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
    known = M["selections"] if FILED is None else {**M["selections"], **FILED}   # see FILED
    reads = baseline_reads(M, given, metric)
    inputs = {i: whole(known[i], reads, M.get("combine", {}).get(metric)) for i in done}
    ready = {}                                          # when each step became ready, known once it is: its start,
    for rec in M["trace"]:                               # however the importer dates the records (preparation.began)
        if rec.project in done and rec.time is not None:
            at = ready.setdefault(rec.project, {})
            if rec.step not in at:
                t = preparation.began(M, rec.project, rec.step) or rec.time
                if hasattr(rec.time, "project"):         # a time tagged with its project and step (contexting's
                    t = type(rec.time)(t, rec.project, rec.step, rec.agents)   # Stamp), the tag kept: labels read it
                at[rec.step] = t

    projects, folds, steps = [], [], []
    planned = plan(preparation.folds(M, given), lambda i: i in done and metric in done[i], per_fold, cap, OFFSET)
    bar = Progress(f"{dataset_id} {metric}", sum(len(c) for _, c in planned))
    memo = Memo()
    last, at, ordered = None, None, None                 # read once for each past (2026-11-28): leave-one-out folds
    for fold, chosen in planned:                         # share one, each fold differing by the project held out
        past = {**M, "trace": fold.past}
        if fold.past is not last:
            last, ordered = fold.past, None
            at = step_values(fold.past, metric)          # each step's past values, by project
        # sorted: closed is a set, and the fit's resampling follows the order, so a set's order, varying
        # between runs, would vary the baseline; sorted once for the past, each fold's closed taken in that order
        if ordered is None or not fold.closed <= ordered[1]:
            ordered = (sorted(fold.closed | set(fold.tested)), fold.closed | set(fold.tested))
        others = [(inputs[p], done[p][metric]) for p in ordered[0]
                  if p in fold.closed and p in done and metric in done[p]]
        tested, tested_steps = [], []
        shared = memo.of(fold.past)                      # the past's working, shared by its projects
        for i in chosen:
            bar.step()
            samples = baseline(inputs[i], others, kinds)
            offered = business.offer(past, M["selections"] if FILED is None else {**M["selections"], i: known[i]},
                                     i, rs[0], memo=shared,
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
    # the settings that pick the sample (2026-11-29): a rerun with others tests other projects (simulation.progress.plan)
    settings = {"per_fold": per_fold, "cap": cap, "contexts": contexts, "preparation": given}
    return {"rs": list(rs), "metric": metric, "settings": settings, "projects": projects, **scores(projects, rs),
            "paired": paired(projects), "folds": folds, "steps": by_step(steps, rs),
            **({"step records": steps} if keep_steps else {})}


def by_steps(M, given, rs, per_fold, metric, contexts, cap, offset=0):
    """The evaluation for a dataset whose projects cannot be scored whole (dataset.json's preparation "score": "steps",
       2026-12-01: mimic-iv-hospital, whose admissions all run steps the data does not time, and the model offers a
       project's forecast only where every step has one). Each project with a record of the metric is held out in
       its fold, as evaluation plans them, and each step it has a record of forecast from the fold's past at that
       step (business.project.distribution, so the tests' hooks and trials apply; in its context once ready, where
       contexts are on) and scored as the evaluation's step table is, against the plain one, the step's past values
       without descriptors. No whole project is scored: projects, summary and typical are empty, steps holds the
       scores, and every_step them all together."""
    project = importlib.import_module("business.project")
    from business.analysis.forecasting import CONTEXTS, in_context
    own = records_by_project(M["trace"])
    metric = metric or sorted({r.metric for r in M["trace"]})[0]
    uses = M["uses"].get(metric)
    combine = M.get("combine", {}).get(metric)               # as the offer combines (2026-12-23: left out before)
    have = {i for i in preparation.projects(M, given) if any(r.metric == metric for r in own.get(i, []))}
    planned = plan(preparation.folds(M, given), lambda i: i in have, per_fold, cap, offset)
    bar = Progress(f"{M.get('id', '')} {metric}, steps", sum(len(c) for _, c in planned))
    S, mu, T = M["selections"], M["mu"], M["T"]
    named = M.get("contexts", {}) if contexts else {}
    categorical = M["G"].metrics[metric].kind == "categorical"   # scored by its values' shares (categorical_scores)
    depends = M["G"].metrics[metric].depends                 # a metric read at another's value (2026-12-02)
    tested, last, memo, at = [], None, {}, {}
    for fold, chosen in planned:
        if fold.past is not last:
            last, memo, at = fold.past, {}, {}
            if categorical:
                for r in fold.past:
                    if r.metric == metric:
                        at.setdefault(r.step, {})[r.project] = r.value
            else:
                at = step_values(fold.past, metric)
        for i in chosen:
            bar.step()
            for key in [k for k in memo if k[0] == "records"]:
                del memo[key]                            # the records each forecast read, per project
            for r in own[i]:
                if r.metric != metric:
                    continue
                context = None
                if r.step in named:
                    t = preparation.began(M, i, r.step) or r.time
                    context = in_context(named[r.step], CONTEXTS[named[r.step]](t)) if t else None
                level = None
                if depends:                              # a dependent metric read at the value it depends on at the
                    level = next((x.value for x in own[i] if x.step == r.step and x.metric == depends), None)
                    if level is None:
                        continue
                f = project.distribution(r.step, metric, i, fold.past, S, mu, T, context, uses=uses, memo=memo,
                                         depends=depends, at=level, combine=combine)
                if categorical:                          # the values' shares, the model's and the step's past's
                    others = [y for p, y in at.get(r.step, {}).items() if p != i]
                    tested.append({"project": i, "step": r.step, "actual": r.value,
                                   "model": {v: f.count(v) / len(f) for v in set(f)} if f else None,
                                   "baseline": {v: others.count(v) / len(others) for v in set(others)} if others
                                   else None})
                    continue
                plain = sorted(y for p, y in at.get(r.step, {}).items() if p != i)
                tested.append({"project": i, "fold": fold.name, "step": r.step, "actual": r.value,
                               "model": {q: None if not f else percentile(f, q) for q in rs},
                               "baseline": {q: plain[min(len(plain) - 1, int(q * len(plain)))] if plain else None
                                            for q in rs}})
    settings = {"per_fold": per_fold, "cap": cap, "contexts": contexts, "preparation": given}
    if categorical:
        return {"rs": list(rs), "metric": metric, "settings": settings, "projects": [], "summary": {}, "typical": {},
                "folds": [], "steps": {}, "categorical": categorical_scores(tested)}
    return {"rs": list(rs), "metric": metric, "settings": settings, "projects": [], "summary": {}, "typical": {},
            "folds": [], "steps": by_step(tested, rs), "every_step": {**scores(tested, rs), "paired": paired(tested)}}


def paired(tested):
    """The model against the other forecast case by case, on the cases both forecast (2026-12-01): how many the model's
       median is closer to on ratio error (over and under alike), how many further, the sign test's p, and its p with
       the folds as the units (scoring.fold_sign_test, 2026-12-21), as a fold's cases share one past."""
    from simulation.scoring import fold_sign_test, sign_test, win
    both = [t for t in tested if t["model"].get(0.5) is not None and t["baseline"].get(0.5) is not None]
    signs = [(t.get("fold"), win(ratio_error(t["actual"], t["model"][0.5]),
                                 ratio_error(t["actual"], t["baseline"][0.5]))) for t in both]
    closer, further = sum(s > 0 for _, s in signs), sum(s < 0 for _, s in signs)
    return {"closer": closer, "further": further, "p": sign_test(closer, further), "fold p": fold_sign_test(signs),
            "folds": len({f for f, _ in signs})}


def categorical_scores(tested, least=50):
    """{step: {n, values: {value: {share, brier: {model, baseline}}}, likeliest: {model, baseline}}}: a categorical
       metric's forecasts by step, on the cases both forecast, for each value taken by least or more: the share taking
       it and the Brier score (the mean squared gap between the forecast share and taking it) of the model and of the
       base rate, the step's past values' shares; and how often each one's likeliest value is the one taken."""
    out = {}
    for s in sorted({t["step"] for t in tested}):
        ts = [t for t in tested if t["step"] == s and t["model"] and t["baseline"]]
        if not ts:
            continue
        taken = {}
        for t in ts:
            taken[t["actual"]] = taken.get(t["actual"], 0) + 1
        brier = lambda t, kind, v: (t[kind].get(v, 0) - (t["actual"] == v)) ** 2
        top = lambda d: max(d, key=d.get)
        out[s] = {"n": len(ts),
                  "values": {v: {"share": n / len(ts), "brier": {k: sum(brier(t, k, v) for t in ts) / len(ts)
                                                                for k in ("model", "baseline")}}
                             for v, n in sorted(taken.items(), key=lambda kv: -kv[1]) if n >= least},
                  "likeliest": {k: sum(top(t[k]) == t["actual"] for t in ts) / len(ts) for k in ("model", "baseline")}}
    return out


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

    def typical(kind, measure=error):
        errors = sorted(measure(p["actual"], p[kind][0.5]) for p in scored if p[kind].get(0.5) is not None)
        # the median as scoring.typical takes it, the two middle values averaged where even (2026-11-28; before, the
        # upper of the two, a fraction of a point apart); a forecast of 0 or less a miss (scoring.error)
        if not errors:
            return None
        n = len(errors)
        return errors[n // 2] if n % 2 else (errors[n // 2 - 1] + errors[n // 2]) / 2

    n = max(len(scored), 1)
    return {
        "summary": {r: {"nominal": 1 - r, "slack": 2 * math.sqrt(r * (1 - r) / n),
                        "model": over("model", r), "baseline": over("baseline", r)} for r in rs},
        "typical": {"model": typical("model"), "baseline": typical("baseline")} if 0.5 in rs else {},
        # the ratio error, over and under alike (scoring.ratio_error; 2026-11-29)
        "ratio": {"model": typical("model", ratio_error), "baseline": typical("baseline", ratio_error)}
        if 0.5 in rs else {},
        "forecast": counts,
    }


def baseline_reads(M, given, metric):
    """What the baseline matches projects on: the preparation's "baseline", "node.descriptor" each, where the dataset
       gives it (2026-12-18, washington: matched on the components too, it finds a past project only where it had the
       very same ones), else what the model reads."""
    if given.get("baseline"):
        return {tuple(k.split(".", 1)) for k in given["baseline"]}
    return M["uses"].get(metric)


def whole(selection, uses=None, combine=None):
    """A project's information as a whole: its descriptor values, {(node, name): [values]}, and the number
       of instances of each node it selects; where the dataset says what influences the metric (uses, see
       forecasting.distribution), only those, so the baseline has the information the model has; a descriptor the
       metric combines otherwise than by sum (combine, dataset.json's, 2026-12-23) as the model combines it."""
    D, n = {}, {}
    for x in selection.instances.values():
        if uses is None or x.node in uses:
            n[x.node] = n.get(x.node, 0) + 1
        for name, v in x.values.items():
            if uses is None or (x.node, name) in uses:
                D.setdefault((x.node, name), []).append(v)
    for d, f in (combine or {}).items():
        if d in D:
            D[d] = [f(D[d])]
    return D, n


def case_mix(M, metric):
    """What a test takes like projects by: what the forecast reads (dataset.json's uses), all where none is given,
       and where the forecast reads nothing (Moodle) the root's descriptors, the case as given at the start."""
    given = M["uses"].get(metric)
    if given is not None and not given:
        return {(M["T"].root, d.name) for d in M["T"].nodes[M["T"].root].descriptors}
    return given


def like(selection, kinds, uses=None):
    """A project's categorical values, of those the metric uses (see whole), as a key: projects alike to the
       forecast share it. kinds: {(node, descriptor): kind}."""
    return tuple(sorted((k, str(v)) for k, vs in whole(selection, uses)[0].items() for v in vs
                        if kinds.get(k) == "categorical"))


def described(info, kinds):
    """A project's information (see whole) as the baseline matches it: (key, numerical values), the key its
       categorical values and which descriptors and nodes it has."""
    D, n = info
    group = tuple((d, tuple(sorted(map(str, D[d])))) for d in sorted(D) if kinds[d] == "categorical")
    numerical = [d for d in sorted(D) if kinds[d] == "numerical"]
    counted = sorted(n)
    return (group, tuple(numerical), tuple(counted)), [sum(D[d]) for d in numerical] + [n[x] for x in counted]


def matches(info, others, kinds):
    """How many of the other projects the baseline would match the project with."""
    key = described(info, kinds)[0]
    return sum(described(D, kinds)[0] == key for D, _ in others)


_last = [None, None, 0, None]                    # the other projects last described: (list, kinds, length, described)
_seen = {}                                       # each project's information described, by its object and kinds'


def _described_all(others, kinds):
    """Each of the other projects described (see described), kept for the list last given (2026-11-28): a fold's
       projects are each forecast from the same list, so it is described once a fold, not once a project; and each
       project's information kept by the object, as the folds' lists hold the same ones (cleared when large, as a
       hook's lists are new each call)."""
    if _last[0] is not others or _last[1] is not kinds or _last[2] != len(others):
        if len(_seen) > 200_000:
            _seen.clear()

        def one(D):
            k = (id(D), id(kinds))
            hit = _seen.get(k)
            if hit is None or hit[0] is not D or hit[1] is not kinds:
                hit = _seen[k] = (D, kinds, described(D, kinds))
            return hit[2]
        _last[:] = [others, kinds, len(others), [one(D) for D, _ in others]]
    return _last[3]


def baseline(info, others, kinds, samples=SAMPLES, seed=0, least=1, widen=False):
    """Samples of a project's value from the other projects' values, as a step's distribution is formed
       (see forecasting.distribution): the projects matching it in its categorical values and in which
       descriptors and nodes it has, its numerical values and node counts scaling the value by least
       squares, the spread the fit's residuals resampled; the matching values resampled where they are
       too few to fit. None where no project matches. Off unless asked (2026-11-28, simulation.baseline_floor):
       least, where fewer past projects than this match, the categorical values dropped from the match, as a context
       falls back below 20, so a class of two or three is not the forecast; widen, the residuals scaled by
       sqrt(n / (n - p)) for the fit's p terms on n points, as a fit's own residuals understate its spread where n
       is little more than p."""
    key, x = described(info, kinds)
    every = _described_all(others, kinds)
    matching = [(px, y) for (pkey, px), (_, y) in zip(every, others) if pkey == key]
    D_i, n_i = info
    present = {node for node, c in n_i.items() if c}
    mine = dict(key[0])
    unbound = lambda names: all(d[0] in present and d not in D_i for d in names)
    widened = []                                         # as forecasting.distribution (2026-11-29): a descriptor
    for (pkey, px), (_, y) in zip(every, others):        # this project leaves unbound on an instance it has is
        if pkey == key or pkey[2] != key[2]:             # read nowhere, so a project binding it can match
            continue
        theirs = dict(pkey[0])
        extra = (set(theirs) - set(mine)) | (set(pkey[1]) - set(key[1]))
        if extra and unbound(extra) and set(key[1]) <= set(pkey[1]) \
                and all(theirs.get(d) == v for d, v in mine.items()):
            at = [pkey[1].index(d) for d in key[1]] + [len(pkey[1]) + k for k in range(len(pkey[2]))]
            widened.append(([px[k] for k in at], y))
    matching += widened
    if least > 1 and len(matching) < least and any(kinds.get(d) == "categorical" for d in info[0]):
        drop = lambda inf: ({d: v for d, v in inf[0].items() if kinds.get(d) != "categorical"}, inf[1])
        return baseline(drop(info), [(drop(D), y) for D, y in others], kinds, samples, seed, 1, widen)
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
    if widen:
        n, p = len(matching), len(b)
        if n <= p + 1:                                   # a fit through nearly every point: no spread to read
            return [rng.choice([y for _, y in matching]) for _ in range(samples)]
        residuals = [e * math.sqrt(n / (n - p)) for e in residuals]
    return [fitted(x) + rng.choice(residuals) for _ in range(samples)]


def main(dataset_id, metric=None, per_fold=None, contexts=True, filed=False):
    """Runs the evaluation, saves it beside the dataset and prints its summary: the typical errors over all and by
       step, and the share over at each r, the model's and the baseline's. filed (2026-12-21): each project forecast
       from its selection at filing (simulation.at_filing), the baseline's reference class too, saved with -filed."""
    if filed:
        from simulation.at_filing import at_filing
        with at_filing(dataset_id):
            e = evaluation(dataset_id, per_fold=per_fold, metric=metric, contexts=contexts)
    else:
        e = evaluation(dataset_id, per_fold=per_fold, metric=metric, contexts=contexts)
    e["settings"]["filed"] = filed
    path = results(dataset_id) / (f"evaluation-{e['metric']}{'' if contexts else '-nocontext'}"
                                  f"{'-filed' if filed else ''}"
                                  f"{f'-offset{OFFSET}' if OFFSET else ''}"
                                  f"{'' if SAMPLE is None else '-sample' + str(SAMPLE or 'all')}.json")
    path.write_text(json.dumps(e, indent=1, default=str), encoding="utf-8")
    pct = lambda x: "-" if x is None else f"{100 * x:.0f}%"
    over = lambda x: "-" if x is None else f"{x:.2f}"
    if "categorical" in e:                               # a categorical metric scored by step (categorical_scores)
        print(f"{dataset_id} {e['metric']}: scored by step, saved in {path.name}; Brier score, model against the base "
              f"rate, and how often the likeliest value is taken")
        for s, v in e["categorical"].items():
            print(f"  step {s} (n {v['n']}): likeliest taken, model {v['likeliest']['model']:.0%}, base rate "
                  f"{v['likeliest']['baseline']:.0%}")
            for value, b in v["values"].items():
                print(f"    {value} ({b['share']:.0%}): {b['brier']['model']:.3f} against {b['brier']['baseline']:.3f}")
    elif "every_step" in e:                              # scored by step (by_steps)
        a = e["every_step"]
        print(f"{dataset_id} {e['metric']}: scored by step, saved in {path.name}")
        print(f"  every step (n {a['forecast']['both']}): model {pct(a['typical'].get('model'))}, plain "
              f"{pct(a['typical'].get('baseline'))}, over at r 0.8 {over(a['summary'][0.8]['model'])} / "
              f"{over(a['summary'][0.8]['baseline'])}; closer than the plain {a['paired']['closer']}, further "
              f"{a['paired']['further']}, sign test p {a['paired']['p']:.3f}, by fold p {a['paired']['fold p']:.3f}")
    else:
        print(f"{dataset_id} {e['metric']}: {len(e['projects'])} projects tested, saved in {path.name}")
        c = e["forecast"]
        print(f"  whole project: model {pct(e['typical'].get('model'))}, baseline {pct(e['typical'].get('baseline'))}, "
              f"scored on {c['both'] if c['baseline'] else c['model']} (forecast: model {c['model']}, baseline "
              f"{c['baseline']}, both {c['both']}, of {len(e['projects'])})")
        if c["baseline"]:
            a = e["paired"]
            print(f"  ratio error: model {pct(e['ratio'].get('model'))}, baseline {pct(e['ratio'].get('baseline'))}; "
                  f"the model closer on {a['closer']}, further on {a['further']}, sign test p {a['p']:.3g}, by fold "
                  f"p {a['fold p']:.3g} ({a['folds']} folds)")
    for r, v in e["summary"].items():
        print(f"  over at r {r} (nominal {v['nominal']:.2f}): model {over(v['model'])}, baseline {over(v['baseline'])}")
    for s, v in e["steps"].items():
        print(f"  step {s} (n {v['n']}): model {pct(v['typical'].get('model'))}, plain {pct(v['typical'].get('baseline'))}, "
              f"over at r 0.5 / 0.8 {over(v['summary'][0.5]['model'])} / {over(v['summary'][0.8]['model'])}")


if __name__ == "__main__":
    OFFSET = next((int(a.split("=", 1)[1]) for a in sys.argv[1:] if a.startswith("offset=")), 0)
    SAMPLE = next((0 if a.split("=", 1)[1] == "all" else int(a.split("=", 1)[1]) for a in sys.argv[1:]
                   if a.startswith("sample=")), None)
    filed = "filed" in sys.argv[1:]
    args = [a for a in sys.argv[1:] if not a.startswith(("offset=", "sample=")) and a != "filed"]
    main(args[0], args[1] if len(args) > 1 else None, int(args[2]) if len(args) > 2 else None,
         contexts=not (len(args) > 3 and args[3] == "nocontext"), filed=filed)
