"""Which steps a result weighs on (2026-12-24, the SNN paper's LLM example, "at release, the tuning steps weigh most":
data/llm-training/SNN.md 28): a score forecast three times, backing off to K like cases, with every descriptor it
reads, with the tuning's left out and with the base's left out (GROUPS, each use as node.descriptor or a bare node).
On the models all three forecast, the median absolute error in points of each, and the difference between the two
left out, with its bootstrap interval over the models. Pass mark, fixed before its first run: leaving out the tuning's
raises the error more than leaving out the base's, the difference's interval above zero.

   py -m testing.forecasting.step_weight <dataset> <metric>     writes its section of data/prospectingclaude/step-weight.txt"""

import json
import sys

import business
from simulation import across, results
from simulation.descriptors import named
from simulation.hooks import backing_off, leaving_out, reads
from simulation.prospecting import evaluate
from simulation.scoring import interval, median

GROUPS = {"llm-training": {
    "tuning": {"finetuning", "finetuning.kind", "finetuning.tagged", "merge", "merge.method",
               "publication.chat template", "model.datasets"},
    "base": {"base.{metric}", "model.parameters", "model.architecture", "model.generation",
             "model.mixture of experts", "scratch", "continued"}}}
K = 20


def key(k):
    return f"{k[0]}.{k[1]}" if isinstance(k, tuple) else k


def run(dataset, metric):
    groups = {g: {u.format(metric=metric) for u in us} for g, us in GROUPS[dataset].items()}
    M = business.load_model(dataset)
    read = {key(k) for k in reads(M, metric)}
    for g, us in groups.items():
        print(f"{g}: leaves out {', '.join(sorted(us & read)) or 'nothing read'}"
              + (f"; not read, so no change: {', '.join(sorted(us - read))}" if us - read else ""), flush=True)
    labels = {"every descriptor": None, **{f"less the {g}'s": g for g in groups}}
    files = {}
    for n, (label, g) in enumerate(labels.items(), 1):
        name = f"step-weight-{'on' if g is None else 'less-' + g}-{metric}"
        print(f"\n{n} of {len(labels)}: {label}", flush=True)
        with backing_off(K):
            if g is None:
                evaluate(dataset, name, metric, contexts=False)
            else:
                with leaving_out(metric, lambda M, g=g: {**M["uses"], metric: {
                        k for k in reads(M, metric) if key(k) not in groups[g]}}):
                    evaluate(dataset, name, metric, contexts=False)
        files[label] = results(dataset) / f"{name}.json"
    got = {}
    for label, f in files.items():
        e = json.loads(f.read_text(encoding="utf-8"))
        got[label] = {p["project"]: (p["actual"], p["model"]["0.5"]) for p in e["projects"]
                      if isinstance(p["actual"], (int, float)) and p["model"].get("0.5") is not None}
    shared = sorted(set.intersection(*(set(v) for v in got.values())))
    err = lambda label, ids: median([abs(got[label][i][0] - got[label][i][1]) for i in ids])
    print(f"\n{dataset} {metric}, backing off to {K}: the median absolute error in points, each run on what it "
          f"forecast | on the {len(shared)} models all three forecast")
    for label in got:
        print(f"  {label}: {len(got[label])} forecast, {err(label, got[label]):.2f} | {err(label, shared):.2f}")
    if not shared:
        print("pass mark: not readable")
        return
    a, b = (f"less the {g}'s" for g in groups)
    gap = lambda ids: err(a, ids) - err(b, ids)
    span = interval(shared, gap)
    print(f"  {a} less {b}: {gap(shared):+.2f} ({span[0]:+.2f} to {span[1]:+.2f})")
    print(f"pass mark the tuning's raising it more, the interval above zero: "
          f"{'passed' if span[0] > 0 else 'not passed'}")


def main(dataset, metric):
    if dataset not in GROUPS:
        sys.exit(f"step_weight: one of {', '.join(GROUPS)}, then a metric")
    metric = named(dataset, metric)
    with across("step-weight.txt", f"{dataset} {metric}", [f"{d}" for d in GROUPS]):
        run(dataset, metric)


if __name__ == "__main__":
    main(*sys.argv[1:])
