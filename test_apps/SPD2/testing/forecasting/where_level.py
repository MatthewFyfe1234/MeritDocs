"""Where the baseline draws level, both arms bounded (2026-12-08). Given running projects too, the baseline caught the
model at the loans and the courts (testing.forecasting.baseline_bound). Here the both-bounded forecasts
(evaluation-<metric>-both-bounded.json) are split by each project's process, as derived from its selection: by each
step the process holds, by its number of steps, and by its shape (its set of steps), the commonest. In each group the
model's and the baseline's typical error, and whose median is the closer, with a sign test: whether the model loses
on particular steps or shapes, or across the board.

   py -m testing.forecasting.where_level <dataset> [metric] [tag]   writes data/<dataset>/prospectingclaude/where-level[tag].txt;
                                                         tag, a saved run's (-cap-only-amount, say; 2026-12-09)"""

import json
import sys

import business
from business.structure.derivation import derive
from simulation import results
from simulation.running_bound import RUNS
from simulation.scoring import error, median, sign_test

SHAPES = 8                                               # the commonest shapes shown
LEAST = 10                                               # the fewest projects a group is shown with


def main(dataset, metric=None, tag=""):
    metric = metric or RUNS[dataset][0]
    M = business.load_model(dataset)
    saved = json.loads((results(dataset) / f"evaluation-{metric}-both-bounded{tag}.json").read_text(encoding="utf-8"))
    ids = {str(i): i for i in M["selections"]}
    rows = []
    for p in saved["projects"]:
        i = ids.get(str(p["project"]))
        if i is None or p["model"].get("0.5") is None or p["baseline"].get("0.5") is None:
            continue
        steps = frozenset(derive(M["selections"][i], M["mu"], M["G"]).steps)
        rows.append((steps, p["actual"], p["model"]["0.5"], p["baseline"]["0.5"]))

    def line(label, group):
        w = sum(abs(a - m) < abs(a - b) for _, a, m, b in group)
        l = sum(abs(a - m) > abs(a - b) for _, a, m, b in group)
        return (f"  {label} (n {len(group)}): model {median([error(a, m) for _, a, m, _ in group]):.0%}, baseline "
                f"{median([error(a, b) for _, a, _, b in group]):.0%}; the model closer in {w}, further in {l}, sign "
                f"test p {sign_test(w, l):.3g}")

    name = lambda s: getattr(M["G"].steps.get(s), "name", None) or str(s)
    lines = [f"{dataset} {metric}, both arms bounded{tag}: {len(rows)} projects", line("all", rows), "by step held:"]
    for s in sorted({s for r in rows for s in r[0]}, key=name):
        group = [r for r in rows if s in r[0]]
        if len(group) >= LEAST:
            lines.append(line(name(s), group))
    lines.append("by number of steps:")
    for n in sorted({len(r[0]) for r in rows}):
        group = [r for r in rows if len(r[0]) == n]
        if len(group) >= LEAST:
            lines.append(line(f"{n} steps", group))
    lines.append("by shape, the commonest:")
    counts = {}
    for r in rows:
        counts[r[0]] = counts.get(r[0], 0) + 1
    for shape, n in sorted(counts.items(), key=lambda t: -t[1])[:SHAPES]:
        if n >= LEAST:
            lines.append(line(", ".join(sorted(map(name, shape))), [r for r in rows if r[0] == shape]))
    text = "\n".join(lines)
    print(text, flush=True)
    (results(dataset) / f"where-level{tag}.txt").write_text(text + "\n", encoding="utf-8")


if __name__ == "__main__":
    main(*sys.argv[1:])
