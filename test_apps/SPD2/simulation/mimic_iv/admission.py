"""Forecasting a stay at admission: what is known then (the patient, the admission, whether they came through the ED)
and not which care a stay will need (intensive care, the wards, ventilation after surgery), which both forecasts in
the main evaluation know in advance, nor the billing group, coded at discharge. The case type (bypass, sepsis, renal
failure) is still given: the cohort is chosen by it, from the same discharge coding, so this is at admission given
the case type, for bypass largely known then (a planned operation), for sepsis and renal failure a diagnosis made
during the stay.

   model      a mix of the model's forecasts (business.offer) for each course of care the stay could take, each a
              selection with that course's nodes, weighted by how often past stays of the same case type,
              admission and ED arrival took it: the model forecasting which nodes a project will add, from the
              trace, before it adds them
   baseline   the whole stay forecast from the other stays matched and scaled on what is known at admission only
   known      for reference, both forecasts given the course the stay took, as in the main evaluation

Leave-one-out over a sample of stays; scored by typical error and the share over the forecast at r, against 1 - r.

   py -m simulation.mimic_iv.admission [stays]     writes data/mimic-iv/prospectingclaude/admission.txt"""

import copy
import random
import statistics as st
import sys
from collections import Counter

import business
from simulation import results
import preparation
from business.analysis.forecasting import percentile
from business.structure.specification import read_selection
from simulation.evaluation import baseline, whole
from simulation.progress import Memo, Progress
from simulation.scoring import beyond, error

METRIC = "duration"
UNKNOWN = {"intensive", "wards", "ventilation"}          # nodes not known at admission
UNKNOWN_VALUES = {"billing group"}                         # the DRG, coded at discharge
RS = (0.5, 0.8, 0.9)
SAMPLES = 1000


def nodes(tree):
    yield tree["node"]
    for c in tree.get("children", []):
        yield from nodes(c)


def unbilled(tree):
    """The tree without the billing group (coded at discharge), its course of care kept: the past stays as the
       model matches them, the categorical descriptors separating them only on what the stay forecast knows."""
    t = copy.deepcopy(tree)
    def walk(x):
        x["values"] = {k: v for k, v in x.get("values", {}).items() if k not in UNKNOWN_VALUES}
        x["children"] = [walk(c) for c in x.get("children", [])]
        return x
    return walk(t)


def strip(tree):
    """The tree without the nodes not known at admission, nor the billing group (coded at discharge)."""
    t = unbilled(tree)
    def walk(x):
        x["children"] = [walk(c) for c in x.get("children", []) if c["node"] not in UNKNOWN]
        return x
    return walk(t)


def with_course(tree, i, course):
    """The stripped tree with a course of care's nodes added under care: ventilation, intensive and wards."""
    t = strip(tree)
    def walk(x):
        if x["node"] == "care":
            x["children"] += [{"id": f"{i}-{n}", "node": n, "values": {}, "children": []}
                              for n in ("ventilation", "intensive", "wards") if n in course]
        for c in x.get("children", []):
            walk(c)
        return x
    return walk(t)


def main(limit=300):
    M = business.load_model("mimic-iv")
    trees = business.read(business.dataset_dir("mimic-iv") / "selections.json")
    kinds = {(x.id, d.name): d.kind for x in M["T"].nodes.values() for d in x.descriptors}
    known_key = {i: tuple(sorted(n for n in nodes(t) if n not in UNKNOWN)) for i, t in trees.items()}
    course = {i: frozenset(n for n in nodes(t) if n in UNKNOWN) for i, t in trees.items()}
    reduced = {i: read_selection(strip(t)) for i, t in trees.items()}
    plain = {i: read_selection(unbilled(t)) for i, t in trees.items()}      # the past, for the model's mix
    # each stay's duration, its steps' summed in one pass over the trace (a stay's steps run one after another)
    done = {}
    for r in M["trace"]:
        if r.metric == METRIC:
            done[r.project] = done.get(r.project, 0.0) + r.value
    folds = preparation.folds(M, preparation.settings("mimic-iv"))
    tested = [(f, i) for f in folds for i in f.tested if i in done]
    tested = [tested[k * len(tested) // limit] for k in range(limit)] if len(tested) > limit else tested
    rng, rows = random.Random(0), []
    # read once (2026-11-28): each stay's information as a whole, and the past's working for each set of selections,
    # the mix's (the plain past, the stay's own course varied, never kept: see forecasting.distribution) and the
    # full one's; the folds share one past
    w_reduced, w_full = {}, {}
    of = lambda cache, sels, p: cache[p] if p in cache else cache.setdefault(p, whole(sels[p]))
    memo_mix, memo_full = Memo(), Memo()
    bar = Progress("mimic-iv at admission", len(tested))    # to stderr, the queue's log
    for n, (fold, i) in enumerate(tested):
        bar.step()
        past = {**M, "trace": fold.past}
        # sorted, so courses tied in number are tried in one order every run (a set's order varies between runs)
        peers = Counter(course[p] for p in sorted(fold.closed) if p in done and known_key[p] == known_key[i])
        total = sum(peers.values())
        if not total:
            continue
        mix = []
        for c, k in peers.most_common():
            sels = dict(plain)
            sels[i] = read_selection(with_course(trees[i], i, c))
            f = business.offer(past, sels, i, 0.5, memo=memo_mix.of(fold.past)).samples.get(METRIC)
            if f:
                mix += [rng.choice(f) for _ in range(round(SAMPLES * k / total))]
        others_reduced = [(of(w_reduced, reduced, p), done[p]) for p in sorted(fold.closed) if p in done]   # sorted: see evaluation
        others_full = [(of(w_full, M["selections"], p), done[p]) for p in sorted(fold.closed) if p in done]
        b_reduced = baseline(of(w_reduced, reduced, i), others_reduced, kinds)
        b_full = baseline(of(w_full, M["selections"], i), others_full, kinds)
        m_full = business.offer(past, M["selections"], i, 0.5, memo=memo_full.of(fold.past)).samples.get(METRIC)
        rows.append((done[i], {"model": mix or None, "baseline": b_reduced, "model, course known": m_full,
                               "baseline, course known": b_full}))
        if n % 25 == 0:
            print(f"  {n} of {len(tested)} stays", flush=True)
    lines = [f"MIMIC-IV at admission, {len(rows)} stays, the course of care unknown: typical error and share over the",
             "forecast at r 0.5 / 0.8 / 0.9 (nominal 0.50 / 0.20 / 0.10)"]
    common = [(a, f) for a, f in rows if all(f.values())]     # every forecast on the stays all of them cover
    lines[0] += f" (scored on the {len(common)} every forecast covers)"
    for name in ("model", "baseline", "model, course known", "baseline, course known"):
        scored = [(a, f[name]) for a, f in common]
        err = st.median(error(a, percentile(f, 0.5)) for a, f in scored)          # 0 or less a miss
        over = [sum(beyond(a, percentile(f, r)) for a, f in scored) / len(scored) for r in RS]
        lines.append(f"  {name:<23} n {len(scored):4}  error {err:4.0%}  over {' / '.join(f'{o:.2f}' for o in over)}")
    text = "\n".join(lines)
    print(text)
    (results("mimic-iv") / "admission.txt").write_text(text + "\n", encoding="utf-8")


if __name__ == "__main__":
    main(int(sys.argv[1]) if len(sys.argv) > 1 else 300)
