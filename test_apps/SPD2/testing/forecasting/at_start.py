"""Forecasting from what is known at the start: the provided selection (the root's instance and its descriptors) and
not the nodes added after it, which the main evaluation reads back from the steps that ran and gives both forecasts
in advance. First tried on the first MIMIC-IV (removed 2026-12-05), generalised.

   model      a mix of the model's forecasts (business.offer) over the courses past projects took: each course the
              nodes below the root in a past project of the same categorical root values (all past projects where
              none match), grafted under this project's root, weighted by how often such projects took it (the
              COURSES commonest, reweighted)
   baseline   the whole project forecast from the other projects' roots only (simulation.evaluation.baseline)
   known      for reference, both forecasts given the course the project took, as in the main evaluation
   all but    where a node is known only in hindsight (HINDSIGHT), the model given the course but that node: what
              knowing it gives the forecast
   undescribed
              where a step's descriptors are known only once it is done (UNDESCRIBED), the model given the course,
              that step forecast without them

Over each dataset's evaluation folds, up to LIMIT projects; typical error and the share over at r 0.5 / 0.8 / 0.9.

   py -m testing.forecasting.at_start <dataset>|all     writes the dataset's section of data/prospectingclaude/at-start.txt"""

import copy
import random
import statistics as st
import sys
from collections import Counter

import business
import preparation
from business.analysis.forecasting import percentile
from business.structure.derivation import derive
from business.structure.specification import read_selection
from simulation import across, each
from simulation.hooks import forecasting
from simulation.progress import Progress, records_by_project
from simulation.scoring import beyond, error
from simulation.evaluation import baseline, baseline_reads, case_mix, whole

RUNS = [("scales", "duration"), ("sf-buildings", "days"), ("bpic2012", "turnaround"), ("moodle", "turnaround"),
        ("levy", "hours"), ("dslib-construction", "duration"), ("msha", "days"), ("taipei", "days"),
        ("washington", "days"), ("nyc-parks", "days"), ("cincinnati-fleet", "days"), ("llm-training", "minutes")]
# a node added only once its first step is done, so known in hindsight (RATIONALE.md): an arm with the course known
# but it, so what knowing it gives a forecast shows apart (2026-12-16)
HINDSIGHT = {"msha": "contest"}
# a step whose descriptors are known only once it is done (RATIONALE.md: Taipei's describe the building as approved): an
# arm forecasting it from its past records alone, no descriptor read there (2026-12-17)
UNDESCRIBED = {"taipei": "permit"}
LIMIT, COURSES, SAMPLES = 200, 6, 1000
RS = (0.5, 0.8, 0.9)


def root_of(tree):
    return tree[0] if isinstance(tree, list) else tree


def course(tree):
    """The nodes below the root, with their counts."""
    out = Counter()
    def walk(x):
        for c in x.get("children", []):
            out[c["node"]] += 1
            walk(c)
    walk(tree)
    return frozenset(out.items())


def graft(tree, donor, i):
    """This project's root with a past project's nodes below it, renamed."""
    t = copy.deepcopy(tree)
    def rename(x, k=[0]):
        k[0] += 1
        return {**x, "id": f"{i}-g{k[0]}", "children": [rename(c) for c in x.get("children", [])]}
    t["children"] = [rename(c) for c in donor.get("children", [])]
    return t


def without(tree, node):
    """The tree with every instance of the node, and what lies below it, taken out."""
    return {**tree, "children": [without(c, node) for c in tree.get("children", []) if c["node"] != node]}


def undescribed(step):
    """A wrap for forecasting: step forecast with no descriptor or node count read, every other as it is."""
    def wrap(forecast):
        def plain(s, m, i, trace, selections, mu, T, context=None, **kw):
            return forecast(s, m, i, trace, selections, mu, T, context,
                            **({**kw, "uses": frozenset()} if s == step else kw))
        return plain
    return wrap


def run(dataset, metric, say):
    M = business.load_model(dataset)
    given = preparation.settings(dataset)
    trees = {i: root_of(t) for i, t in business.read(business.dataset_dir(dataset) / "selections.json").items()}
    kinds = {(x.id, d.name): d.kind for x in M["T"].nodes.values() for d in x.descriptors}
    root = M["T"].root
    uses = case_mix(M, metric)                           # those the forecast reads (dataset.json)
    cats = [d.name for d in M["T"].nodes[root].descriptors if d.kind == "categorical"
            and (uses is None or (root, d.name) in uses)]
    key = {i: tuple(str(t.get("values", {}).get(c)) for c in cats) for i, t in trees.items()}
    paths = {i: course(t) for i, t in trees.items()}
    reduced = {i: read_selection({**copy.deepcopy(t), "children": []}) for i, t in trees.items()}
    done, own = {}, records_by_project(M["trace"])     # each project's delivery reads only its own records
    for i in preparation.projects(M, given):
        d = business.delivered({**M, "trace": own.get(i, [])}, i)
        if i in trees and d.value and metric in d.value and d.recorded \
                and len(d.recorded) == len(derive(M["selections"][i], M["mu"], M["G"]).steps):
            done[i] = d.value[metric]
    folds = preparation.folds(M, given)
    tested = [(f, i) for f in folds for i in f.tested if i in done]
    tested = [tested[k * len(tested) // LIMIT] for k in range(LIMIT)] if len(tested) > LIMIT else tested
    rng, rows, varied = random.Random(0), [], 0
    bar = Progress(f"{dataset} {metric}", len(tested))   # to stderr, the queue's log
    read = baseline_reads(M, given, metric)              # what the model reads, unless the dataset gives its own
    roots, wholes = {}, {}                               # each project's, read once: from its root alone, and whole
    from_root = lambda p: roots[p] if p in roots else roots.setdefault(p, whole(reduced[p], read))
    from_all = lambda p: wholes[p] if p in wholes else wholes.setdefault(p, whole(M["selections"][p], read))
    now, past, memo = None, None, {}                     # one memo a fold, its past the same for every project in it
    for fold, i in tested:
        bar.step()
        if fold is not now:
            now, past, memo = fold, {**M, "trace": fold.past}, {}
        closed = [p for p in sorted(fold.closed) if p in done]
        peers = [p for p in closed if key[p] == key[i]] or closed
        counts = Counter(paths[p] for p in peers)
        if not counts:
            continue
        top = counts.most_common(COURSES)
        total = sum(k for _, k in top)
        varied += len(counts) > 1
        donor = {}
        for p in peers:
            donor.setdefault(paths[p], p)
        mix = []
        for c, k in top:
            sels = dict(M["selections"])
            sels[i] = read_selection(graft(trees[i], trees[donor[c]], i))
            f = business.offer(past, sels, i, 0.5, memo=memo).samples.get(metric)
            if f:
                mix += [rng.choice(f) for _ in range(round(SAMPLES * k / total))]
        b0 = baseline(from_root(i), [(from_root(p), done[p]) for p in closed], kinds)
        b1 = baseline(from_all(i), [(from_all(p), done[p]) for p in closed], kinds)
        m1 = business.offer(past, M["selections"], i, 0.5, memo=memo).samples.get(metric)
        arms = {"model": mix or None, "baseline": b0, "model, course known": m1, "baseline, course known": b1}
        if dataset in HINDSIGHT:
            sels = {**M["selections"], i: read_selection(without(trees[i], HINDSIGHT[dataset]))}
            arms[f"model, all but {HINDSIGHT[dataset]}"] = business.offer(past, sels, i, 0.5, memo=memo).samples.get(
                metric)
        if dataset in UNDESCRIBED:
            with forecasting(undescribed(UNDESCRIBED[dataset])):
                arms[f"model, {UNDESCRIBED[dataset]} undescribed"] = business.offer(
                    past, M["selections"], i, 0.5, memo=memo).samples.get(metric)
        rows.append((done[i], arms))
    say(f"{dataset} {metric}: {len(rows)} projects forecast from the root alone; {varied} of them with peers taking "
        f"more than one course")
    common = [r for r in rows if all(r[1].values())]
    say(f"  on the {len(common)} every forecast covers: typical error and over at r 0.5 / 0.8 / 0.9 (nominal "
        f"0.50 / 0.20 / 0.10)")
    for name in ("model", "baseline", "model, course known", "baseline, course known",
                 *([f"model, all but {HINDSIGHT[dataset]}"] if dataset in HINDSIGHT else []),
                 *([f"model, {UNDESCRIBED[dataset]} undescribed"] if dataset in UNDESCRIBED else [])):
        scored = [(a, f[name]) for a, f in common]
        if not scored:
            continue
        err = st.median(error(a, percentile(f, 0.5)) for a, f in scored)       # 0 or less a miss
        over = [sum(beyond(a, percentile(f, r)) for a, f in scored) / len(scored) for r in RS]
        say(f"    {name:<23} error {err:4.0%}  over {' / '.join(f'{o:.2f}' for o in over)}")


def main(which):
    names = [d for d, _ in RUNS]

    def act(item):
        dataset, metric = item
        with across("at-start.txt", dataset, names):
            run(dataset, metric, lambda s="": print(s, flush=True))
    each([r for r in RUNS if which in ("all", r[0])], act)


if __name__ == "__main__":
    main(sys.argv[1])
