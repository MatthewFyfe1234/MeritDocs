"""Sensitivity to the inferred master: how far the whole-project forecast moves when the parts of the master process
   an importer inferred are varied, the data unchanged. Each variant replaces the master in memory only, and is
   evaluated as the descriptor runs are (simulation.evaluation, contexts off), on at most CAP projects.

   as built   the master as imported
   links      half the arcs between steps the importer reasoned (basis "reasoned") dropped, DRAWS times
   grain      each job's steps merged into one step, their records and their plans summed on it; an arc between jobs
              against the order their first steps take in the master is dropped, so no cycle forms
   order      each job's steps chained in a random order, its arcs within the job replaced, DRAWS draws that keep
              the process acyclic

   A project's value is accumulated along its process from its records (business.delivered), so a variant's own
   actual moves with its process as the forecast does, and a variant could gain by making the target easier: each is
   scored against one target for all, on the projects both forecast (the typical error, median |actual - forecast| /
   forecast at r 0.5, and the share over the forecast at r 0.8), its error against its own actual beside it. Where
   the metric is in calendar time (SPAN: the courts, the permits, the mines' days, MIMIC) the target is the elapsed
   time read from the records' timestamps, which no master's arcs shape (it includes the waits between steps, which
   no forecast models, so every variant's error is higher, alike); elsewhere the as built actual, which shares
   the as built master's structure for a time metric (DSLIB's working hours), so there it leans to the master as
   imported; work and cost, summed, are not affected.

   py -m testing.checks.master_sensitivity each <dataset>    each reasoned arc dropped alone, writes
                                                         data/<dataset>/prospectingclaude/master-sensitivity-arcs.txt
   py -m testing.checks.master_sensitivity effort <dataset>  the time metric read as effort, summed over the steps
                                                         (2026-12-08), writes master-sensitivity-effort.txt
   py -m testing.checks.master_sensitivity <dataset>|all [draws]     writes the dataset's section of
                                                         data/prospectingclaude/master-sensitivity.txt"""

import copy
import json
import random
import statistics as st
import sys
from dataclasses import replace

from business import dataset_dir
from business.structure.mapping import Mapping
from business.analysis.forecasting import DrawnOn
from business.structure.process import Arc, MasterProcess, Metric, Step
from business.structure.specification import Descriptor
from simulation import across, evaluation, results
from simulation.descriptors import RUNS
from simulation.plans import step_plans
from simulation.prospecting import model

CAP, DRAWS = 300, 3
DATASETS = ("dslib-it", "dslib-construction", "levy", "pharma", "scales", "sf-buildings", "msha",
            "cincinnati-fleet", "llm-training",                              # these two 2026-12-23
            # (2026-12-30) the sources never given the data report's "master varied" check; LaDe's one step has nothing
            # to vary
            "bpic2012", "etp", "hot", "mimic-iv-hospital", "moodle", "nyc-parks", "nyc-trees", "taipei", "wahis",
            "washington")


def acyclic(steps, arcs):
    """Whether the arcs between steps form no cycle."""
    into = {s: {a.src for a in arcs if a.tgt == s and a.src in steps} for s in steps}
    done = set()
    while len(done) < len(steps):
        free = [s for s in steps if s not in done and into[s] <= done]
        if not free:
            return False
        done |= set(free)
    return True


def rank(G):
    """Each step's place in one topological order of the master, ties broken by id."""
    out, done = {}, set()
    while len(done) < len(G.steps):
        s = min(s for s in G.steps if s not in done
                and all(a.src in done for a in G.arcs if a.tgt == s and a.src in G.steps))
        out[s] = len(done)
        done.add(s)
    return out


def reasoned(dataset):
    data = json.loads((dataset_dir(dataset) / "master_process.json").read_text(encoding="utf-8"))
    return {(a["src"], a["tgt"]) for a in data["arcs"] if a.get("basis") == "reasoned"}


def links(G, inferred, rng):
    between = [a for a in G.arcs if (a.src, a.tgt) in inferred and a.src in G.steps and a.tgt in G.steps]
    dropped = set(map(id, rng.sample(between, len(between) // 2)))
    return replace(G, arcs=[a for a in G.arcs if id(a) not in dropped])


def named_for_jobs(M, job):
    """The specification, selections and uses with each descriptor that names the steps it informs naming their jobs,
       for the steps merged (2026-12-17; before, the names matched no step, so the houses' forecast lost their plan and
       the courts' and Taipei's a descriptor each). A plan given a step at a time ("planned cost, vent-1") becomes the
       job's: its steps' summed (simulation.plans), on the root, as the job's plan would be given."""
    T, selections = copy.deepcopy(M["T"]), copy.deepcopy(M["selections"])
    uses = {m: None if u is None else set(u) for m, u in M["uses"].items()}
    plans = {}                                           # {plan: {(node, name): the descriptor's jobs}}
    for x in T.nodes.values():
        for k, d in enumerate(x.descriptors):
            if d.steps is None:
                continue
            x.descriptors[k] = replace(d, steps=frozenset(job[s] for s in d.steps))
            base, _, step = d.name.partition(", ")
            if step and d.kind == "numerical":
                plans.setdefault(base, {})[(x.id, d.name)] = x.descriptors[k].steps
    root = T.nodes[T.root]
    for base, parts in plans.items():
        jobs = sorted(set().union(*parts.values()))
        name = {j: f"{base} of the job, {j}" for j in jobs}
        root.descriptors += [Descriptor(name[j], "numerical", steps=frozenset({j})) for j in jobs]
        for i, S in selections.items():
            total = {}
            for s, v in step_plans(M["selections"][i], M["T"], M["mu"], base).items():
                total[job[s]] = total.get(job[s], 0) + v
            top = next(x for x in S.instances.values() if x.node == T.root)
            top.values.update({name[j]: v for j, v in total.items() if j in name})
        for u in uses.values():                          # read where its steps' were, in their place
            if u is not None and (read := set(parts) & u):
                u -= set(parts)
                u |= {(T.root, name[j]) for k in read for j in parts[k]}
        for x in T.nodes.values():
            x.descriptors = [d for d in x.descriptors if (x.id, d.name) not in parts]
        for S in selections.values():
            for x in S.instances.values():
                for node, d in parts:
                    if node == x.node:
                        x.values.pop(d, None)
    return {"T": T, "selections": selections, "uses": uses}


def grain(M):
    G = M["G"]
    job, place = {s: G.steps[s].job for s in G.steps}, rank(G)
    first = {j: min(place[s] for s in G.steps if job[s] == j) for j in set(job.values())}
    to = lambda s: None if s is None else job[s]
    arcs, seen, against = [], set(), 0
    for a in G.arcs:
        u, v = to(a.src), to(a.tgt)
        if u is not None and v is not None and (u == v or first[u] > first[v]):
            against += u != v
            continue
        if (u, v) not in seen:
            seen.add((u, v))
            arcs.append(Arc(a.product, u, v, a.heuristics, a.carries))
        else:                                            # merged arcs carry what each carried (2026-12-29)
            k = next(n for n, b in enumerate(arcs) if (b.src, b.tgt) == (u, v))
            arcs[k] = replace(arcs[k], carries=arcs[k].carries | a.carries)
    steps = {j: Step(j, G.jobs[j].name, j) for j in first}
    metrics = {m: Metric(x.name, x.kind, None if x.steps is None else {job[s] for s in x.steps}, x.depends)
               for m, x in G.metrics.items()}
    # P(s) read at the jobs in place of their steps (2026-12-29: before, it named steps the variant no longer has,
    # so it was lost), the merged arcs' products as they are now named
    G2 = MasterProcess(steps, arcs, metrics, G.jobs)
    renamed = {(job[a.src], a.product): b.product for a in G.arcs if a.src is not None for b in arcs
               if b.src == job[a.src] and b.tgt == to(a.tgt)}
    moved = lambda d: d._replace(step=job[d.step], product=renamed.get((job[d.step], d.product), d.product))
    parts = named_for_jobs(M, job)
    parts["uses"] = {m: None if u is None else {(k[0], moved(k[1])) if isinstance(k, tuple) and len(k) == 2
                                                and isinstance(k[1], DrawnOn) else k for k in u}
                     for m, u in parts["uses"].items()}
    changed = {**parts, "G": G2, "drawn": {m: sorted({moved(d) for d in ds}) for m, ds in M["drawn"].items()},
               "mu": Mapping({n: {job[s] for s in ss} for n, ss in M["mu"].steps.items()}),
               "trace": [replace(r, step=job[r.step]) for r in M["trace"]],
               "contexts": {}, "given": {}, "credited": {}}
    return changed, against


def order(G, rng):
    for tried in range(1, 51):
        arcs = [a for a in G.arcs if not (a.src in G.steps and a.tgt in G.steps
                                          and G.steps[a.src].job == G.steps[a.tgt].job)]
        for j in G.jobs:
            steps = sorted(s for s in G.steps if G.steps[s].job == j)
            rng.shuffle(steps)
            arcs += [Arc(f"{G.steps[u].name} passed on", u, v, {}) for u, v in zip(steps, steps[1:])]
        if acyclic(G.steps, arcs):
            return replace(G, arcs=arcs), tried
    return None, 50


# A metric in calendar time, its records' values in hours (1) or days (24): the target a variant is scored on is then
# the elapsed time read from the records, first start to last end, which no master's arcs shape. Elsewhere (working
# hours with no calendar between them, DSLIB; work or cost, not elapsed) the as built accumulation.
# How each dates its records and in what unit is read from the importer's declaration (dataset.json "records",
# preparation.step_times); MIMIC's value sums a step's stays, so start plus value can fall short of the end where a
# step was split. The machine shop's and tablets' hours are work, not the project's elapsed time, so not listed.
SPAN = {("scales", "duration"), ("sf-buildings", "days"), ("msha", "days"),
        # (2026-12-30) elapsed too; HOT's work and MIMIC's summed stays not
        ("bpic2012", "turnaround"), ("etp", "turnaround"), ("moodle", "turnaround"), ("nyc-parks", "days"),
        ("nyc-trees", "days"), ("taipei", "days"), ("wahis", "days"), ("washington", "days")}


def spans(dataset, metric):
    """{project: elapsed time in the metric's unit, from its first record's start to its last record's end}, where
       every record is dated; {} where the metric is not in calendar time (SPAN)."""
    import business
    import preparation
    if (dataset, metric) not in SPAN:
        return {}
    M = business.load_model(dataset)
    info = M["records"]
    if info.get("elapsed") != metric or not info.get("hours per unit"):
        return {}
    per = info["hours per unit"]
    undated = {r.project for r in M["trace"] if r.metric == metric and not r.time}
    starts, ends = {}, {}
    for (p, _), (a, b) in preparation.step_times(M).items():
        starts[p], ends[p] = min(starts.get(p, a), a), max(ends.get(p, b), b)
    return {i: (ends[i] - starts[i]).total_seconds() / 3600 / per for i in starts if i not in undated}


def neutral(dataset, metric, per_fold):
    """The as built score, the target every variant is scored on, and its name: the elapsed time from the records'
       timestamps where the metric is in calendar time (spans), else the as built actual."""
    from simulation.scoring import beyond, typical
    base = score(dataset, metric, per_fold)
    span = spans(dataset, metric)
    if not span:
        return base, base[4], "the as built actual"
    built = {i: (span[i], f) for i, (_, f) in base[4].items() if i in span}
    hi = base[6]
    over = [beyond(built[i][0], hi[i]) for i in built if hi.get(i) is not None]
    base = (typical(list(built.values())), sum(over) / len(over) if over else None, len(built), base[3], base[4],
            typical(list(built.values())), hi)
    return base, built, "the elapsed time from the records' timestamps"


def score(dataset, metric, per_fold, built=None):
    """(typical error, over at r 0.8, projects scored, typical error against the variant's own actual, the as built
       projects' {project: (actual, r 0.5 forecast)}, the as built error on the same projects): the variant's forecasts
       scored against the as built actuals and beside the as built forecasts (built, from the as built score; the
       variant's own where none is given), on the projects both forecast, so a variant gains neither by making the
       target easier nor by forecasting fewer projects; its error against its own actual for reference."""
    from simulation.scoring import beyond, typical
    e = evaluation.evaluation(dataset, per_fold=per_fold, metric=metric, contexts=False, cap=CAP)
    got = {p["project"]: p for p in e["projects"] if p["model"].get(0.5) is not None}
    mine = {i: (p["actual"], p["model"][0.5]) for i, p in got.items()}
    target = built if built is not None else mine
    hi = {i: p["model"].get(0.8) for i, p in got.items()}
    shared = [i for i in got if i in target]
    if not shared:
        return None, None, 0, None, mine, None, hi
    pairs = [(target[i][0], got[i]["model"][0.5]) for i in shared]
    over = sum(beyond(target[i][0], got[i]["model"][0.8]) for i in shared) / len(shared)
    own = typical([(got[i]["actual"], got[i]["model"][0.5]) for i in shared])
    as_built = typical([target[i] for i in shared])
    return typical(pairs), over, len(shared), own, mine, as_built, hi


def line(label, scores):
    ok = [x for x in scores if x[0] is not None]
    if not ok:
        return f"  {label}: no forecast"
    typ, over, own = [x[0] for x in ok], [x[1] for x in ok], [x[3] for x in ok if x[3] is not None]
    built = [x[5] for x in ok if x[5] is not None]
    span = lambda xs, f: f(min(xs)) if f(min(xs)) == f(max(xs)) else f"{f(min(xs))}-{f(max(xs))}"
    pc = lambda x: f"{100 * x:.0f}%"
    return (f"  {label}: {span(typ, pc)}, over at r 0.8 {span(over, lambda x: f'{x:.2f}')} "
            f"({st.median(x[2] for x in ok):.0f} scored on the target, as built on them "
            f"{span(built, pc) if built else '-'}; against its own actual {span(own, pc) if own else '-'})")


def run(dataset, metric, per_fold, say):
    import business
    M = business.load_model(dataset)
    G, inferred = M["G"], reasoned(dataset)
    base, built, what = neutral(dataset, metric, per_fold)
    say(f"{dataset} {metric}, at most {CAP} projects; each variant scored on {what}")
    say(line("as built", [base]))
    between = sum((a.src, a.tgt) in inferred and a.src in G.steps and a.tgt in G.steps for a in G.arcs)
    if between >= 2:
        out = []
        for k in range(DRAWS):
            with model(G=links(G, inferred, random.Random(k))):
                out.append(score(dataset, metric, per_fold, built))
        say(line(f"links, {between // 2} of {between} reasoned arcs between steps dropped ({DRAWS} draws)", out))
    if any(sum(G.steps[s].job == j for s in G.steps) > 1 for j in G.jobs):
        changed, against = grain(M)
        with model(**changed):
            say(line(f"grain, each job one step ({against} arcs against the jobs' order dropped)",
                     [score(dataset, metric, per_fold, built)]))
        out, tries = [], []
        for k in range(DRAWS):
            H, tried = order(G, random.Random(k))
            tries.append(tried)
            if H is not None:
                with model(G=H):
                    out.append(score(dataset, metric, per_fold, built))
        say(line(f"order, each job's steps chained at random ({len(out)} draws, {sum(tries)} tried)", out)
            if out else "  order: no random chain kept the process acyclic")


def each(dataset):
    """Each reasoned arc between steps dropped alone: the arcs whose dropping most improves the whole project's
       typical error, those the forecasts are better without."""
    import business
    metric, per_fold = next((m, p) for d, m, p in RUNS if d == dataset)
    G, inferred = business.load_model(dataset)["G"], reasoned(dataset)
    base, built, what = neutral(dataset, metric, per_fold)
    rows = []
    arcs = [a for a in G.arcs if (a.src, a.tgt) in inferred and a.src in G.steps and a.tgt in G.steps]
    for k, a in enumerate(arcs, 1):
        with model(G=replace(G, arcs=[b for b in G.arcs if b is not a])):
            s = score(dataset, metric, per_fold, built)
        print(f"  arc {k} of {len(arcs)} ({a.src} -> {a.tgt}) done", flush=True)
        if s[0] is not None:
            rows.append((s[0] - s[5], a.src, a.tgt, s[0], s[1], s[3]))   # against as built on the same projects
    rows.sort()
    lines = [f"{dataset} {metric}: as built {100 * base[0]:.0f}% (over at r 0.8 {base[1]:.2f}); each reasoned arc "
             f"between steps dropped alone, the whole project's typical error on {what} (over at r 0.8; "
             f"against the variant's own actual):"]
    lines += [f"  {u} -> {v}: {100 * e:.0f}% ({o:.2f}; {'-' if w is None else f'{100 * w:.0f}%'}), {100 * d:+.0f} points"
              for d, u, v, e, o, w in rows]
    print("\n".join(lines))
    (results(dataset) / "master-sensitivity-arcs.txt").write_text("\n".join(lines) + "\n", encoding="utf-8")


def effort(dataset):
    """The metric read as effort rather than time (2026-12-08): the dataset's time operator set aside (the model's
       operators empty), so a project's value and forecast are the sum over its steps, as cost is, whatever their
       order; then again with every reasoned arc between steps dropped, which a sum should not feel. Each scored on its
       own actual, the value as that operator reads it. For a source whose time metric records hours worked (the
       machine shop's, a median 0.12 of an order's span, calendar-span.txt), whether the forecast holds without
       resting on the order the importer reasoned."""
    import business
    metric, per_fold = next((m, p) for d, m, p in RUNS if d == dataset)
    G, inferred = business.load_model(dataset)["G"], reasoned(dataset)
    loose = replace(G, arcs=[a for a in G.arcs if not ((a.src, a.tgt) in inferred and a.src in G.steps
                                                       and a.tgt in G.steps)])
    show = lambda s: (f"{100 * s[3]:.0f}% (over at r 0.8 {s[1]:.2f}, {s[2]} projects)" if s[3] is not None
                      else "no forecast")
    lines = [f"{dataset} {metric}, at most {CAP} projects, contexts off; typical error against each arm's own actual"]
    lines.append(f"  time, as built: {show(score(dataset, metric, per_fold))}")
    print(lines[-1], flush=True)
    with model(operators={}):
        lines.append(f"  effort, summed over the steps: {show(score(dataset, metric, per_fold))}")
        print(lines[-1], flush=True)
        with model(operators={}, G=loose):
            lines.append(f"  effort, every reasoned arc between steps dropped: {show(score(dataset, metric, per_fold))}")
            print(lines[-1], flush=True)
    with model(G=loose):
        lines.append(f"  time, every reasoned arc between steps dropped: {show(score(dataset, metric, per_fold))}")
        print(lines[-1], flush=True)
    (results(dataset) / "master-sensitivity-effort.txt").write_text("\n".join(lines) + "\n", encoding="utf-8")


def main(which):
    for dataset, metric, per_fold in RUNS:
        if dataset in DATASETS and which in ("all", dataset):
            with across("master-sensitivity.txt", dataset, list(DATASETS)):
                run(dataset, metric, per_fold, lambda s="": print(s, flush=True))


if __name__ == "__main__":
    if sys.argv[1] == "each":
        each(sys.argv[2])
    elif sys.argv[1] == "effort":
        effort(sys.argv[2])
    else:
        DRAWS = int(sys.argv[2]) if len(sys.argv) > 2 else DRAWS
        main(sys.argv[1])
