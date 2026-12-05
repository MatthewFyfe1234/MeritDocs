"""Does the hospital model's care tree improve the first mimic-iv's forecasts? (2026-12-01) mimic-iv's steps are timed
well, its specification coarse (a case type and the care settings); the hospital model's tree is fine (anatomy,
structure, intervention) but its steps are not timed (mimic-iv-hospital). Here the two meet on the admissions both
hold, the sepsis stays mimic-iv-hospital samples: mimic-iv's own model limited to them, forecast as it is and with
the care tree: for each of its nodes (the tree mimic-iv-hospital's importer built) reached by MIN_CASES or more of
those stays and missed by as many, whether the stay reached it, a numerical descriptor on the patient, 1 or 0, read
by every metric, as the patient's age is. (A node added beside the case type instead serves no step, so no step's
forecast reads it, and the baseline then matches stays only on the exact set of nodes: 16 of 500, care-tree run
of 2026-12-01.) Both arms
leave-one-out among the same stays, contexts off (simulation.evaluation): the whole stay's typical and ratio error
against the whole-stay baseline (which reads the nodes too), and the arms against each other stay by stay.

   py -m simulation.mimic_iv.care_tree [within=<hours>]      writes data/mimic-iv/prospectingclaude/care-tree.txt,
                                                             or care-tree-<hours>h.txt

   within (2026-12-01): a node counts as reached only if the stay reached it within that many hours of its first
   step's start, so the forecast reads what is known then, not the whole stay's nodes, which grow with its length."""

import contextlib
import dataclasses
import json
import sys
from collections import Counter

import business
from business.structure.specification import Descriptor, MasterSpecification, Node, Selection
from simulation import evaluation, results
from simulation.hooks import model
from simulation.scoring import ratio_error, sign_test

DATASET = "mimic-iv"
TREE = business.DATA / "mimic-iv-hospital" / "source" / "tree"
MIN_CASES = 30


def arms(within=None):
    """(as is, with the tree): the parts of mimic-iv's model each arm replaces."""
    from datetime import datetime, timedelta
    M = business.load_model(DATASET)
    events = json.loads((TREE / "node_events.json").read_text(encoding="utf-8"))
    sepsis = {i.split("-", 1)[1]: i for i in M["selections"] if i.startswith("sepsis-")}
    every = {h for evs in events.values() for h, _ in evs if h in sepsis}
    stays = {sepsis[h] for h in every}
    if within:                                           # known by then: the stay's first step's start, plus within
        start = {}
        for r in M["trace"]:
            if r.project in stays and r.time:
                start[r.project] = min(start.get(r.project, str(r.time)), str(r.time))
        until = {h: (datetime.fromisoformat(start[i][:19]) + timedelta(hours=within)).isoformat(sep=" ")
                 for h, i in sepsis.items() if i in start}
        events = {p: [(h, t) for h, t in evs if h in until and t[:19] <= until[h]] for p, evs in events.items()}
    reached = {}
    for path, evs in events.items():
        hs = {h for h, _ in evs if h in sepsis}
        if MIN_CASES <= len(hs) <= len(every) - MIN_CASES:
            reached[path] = hs
    keep = lambda d: {i: v for i, v in d.items() if i in stays}
    trace = [r for r in M["trace"] if r.project in stays]
    plain = {"selections": keep(M["selections"]), "trace": trace}
    name = {p: f"tree {k}" for k, p in enumerate(sorted(reached))}
    T, root = M["T"], M["T"].root
    patient = T.nodes[root]
    nodes = {**T.nodes, root: Node(root, patient.name, patient.descriptors + [Descriptor(n, "numerical")
                                                                             for n in name.values()])}
    spec = MasterSpecification(root, nodes, T.relations)
    selections = {}
    for i, S in plain["selections"].items():
        h = i.split("-", 1)[1]
        instances = dict(S.instances)
        x = next(x for x in instances.values() if x.node == root)
        instances[x.id] = dataclasses.replace(x, values={**x.values, **{n: int(h in reached[p])
                                                                        for p, n in name.items()}})
        selections[i] = Selection(S.roots, instances)
    uses = {m: (None if u is None else set(u) | {(root, n) for n in name.values()}) for m, u in M["uses"].items()}
    tree = {**plain, "selections": selections, "T": spec, "uses": uses}
    return plain, tree, len(stays), len(name)


def main(within=None):
    plain, tree, n, k = arms(within)
    runs = {}
    for name, change in (("as is", plain), ("with the care tree", tree)):
        print(f"{DATASET}: {name}", file=sys.stderr, flush=True)
        with model(**change):
            runs[name] = evaluation.evaluation(DATASET, metric="duration", contexts=False)
    print(f"{DATASET} duration, the {n} sepsis stays mimic-iv-hospital samples, leave-one-out among them, contexts off; "
          f"with the care tree, whether each stay reached each of {k} of its nodes"
          f"{f' within {within} hours of its start' if within else ''}, on the patient")
    for name, e in runs.items():
        t, r = e["typical"], e["ratio"]
        print(f"  {name:20} model {t['model']:.0%} (ratio {r['model']:.0%}), baseline {t['baseline']:.0%} "
              f"(ratio {r['baseline']:.0%}), over at r 0.8 {e['summary'][0.8]['model']:.2f} / "
              f"{e['summary'][0.8]['baseline']:.2f}, forecast {e['forecast']['both']}")
    a, b = ({p["project"]: p for p in runs[k]["projects"] if p["model"].get(0.5)} for k in runs)
    common = sorted(set(a) & set(b))
    closer = sum(ratio_error(b[i]["actual"], b[i]["model"][0.5]) < ratio_error(a[i]["actual"], a[i]["model"][0.5])
                 for i in common)
    further = sum(ratio_error(b[i]["actual"], b[i]["model"][0.5]) > ratio_error(a[i]["actual"], a[i]["model"][0.5])
                  for i in common)
    print(f"  with the tree against as is, stay by stay on {len(common)}: closer {closer}, further {further}, "
          f"sign test p {sign_test(closer, further):.3f}")
    steps = Counter()
    for name, e in runs.items():
        for s, v in e["steps"].items():
            steps[(s, name)] = v["typical"].get("model")
    print("  steps, as is / with the tree: " + ", ".join(
        f"{s} {steps[(s, 'as is')]:.0%} / {steps[(s, 'with the care tree')]:.0%}" for s in runs["as is"]["steps"]
        if steps[(s, "as is")] is not None and steps[(s, "with the care tree")] is not None))


if __name__ == "__main__":
    from simulation.prospecting import Tee
    within = next((float(a.split("=", 1)[1]) for a in sys.argv[1:] if a.startswith("within=")), None)
    name = f"care-tree-{within:g}h.txt" if within else "care-tree.txt"
    with open(results(DATASET) / name, "w", encoding="utf-8") as out, \
            contextlib.redirect_stdout(Tee(sys.__stdout__, out)):
        main(within)
