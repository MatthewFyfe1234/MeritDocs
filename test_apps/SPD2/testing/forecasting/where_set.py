"""Where along the lineage an outcome was set (2026-12-29, data/llm/llm-training/SNN.md 86; data/llm/CLAIMS.md 35): on
UGI, each model's step its rise over its bases (its score less their mean, where every base is on UGI and scored).
For the models in the score's top quarter whose lineage on UGI has two steps or more, the step on it, the model's own
or an ancestor's, with the largest rise: whether the trace finds the step that set the outcome, and whether that step
is one whose model is flagged as having its safeguards removed. Read from the dataset's files, no forecast.

Pass mark, fixed before its run: the share of those models whose largest rise is at a flagged step, less the share
of flagged steps among the steps of their lineages, above zero, its 95% interval over the models above.

   py -m testing.forecasting.where_set ugi <metric>     writes data/llm/ugi/prospectingclaude/where-set-<metric>.txt"""

import json
import sys

from business import dataset_dir
from simulation.descriptors import named
from simulation.scoring import interval


def main(dataset, metric):
    metric = named(dataset, metric)
    folder = dataset_dir(dataset)
    selections = json.loads((folder / "selections.json").read_text(encoding="utf-8"))
    score = {}
    for r in json.loads((folder / "trace.json").read_text(encoding="utf-8")):
        if r["metric"] == metric and isinstance(r["value"], (int, float)):
            score.setdefault(r["project"], r["value"])
    bases, flagged = {}, {}
    for i, s in selections.items():
        bases[i] = [c["values"].get("model") for c in s["children"] if c["node"] == "base"]
        flagged[i] = s["values"].get("safeguards removed") == "yes"
    rise = {i: score[i] - sum(score[b] for b in bs) / len(bs) for i, bs in bases.items()
            if i in score and bs and all(b in score for b in bs)}
    print(f"{dataset} {metric}: {len(score)} models scored, {len(rise)} steps with every base scored, "
          f"{sum(flagged[i] for i in rise)} of them flagged")

    def lineage(i, seen):                                 # the steps with a rise on i's lineage, i's own first
        if i in seen or i not in rise:
            return []
        seen.add(i)
        out = [i]
        for b in bases[i]:
            out += lineage(b, seen)
        return out
    cut = sorted(score.values())[3 * len(score) // 4]
    rows = []
    for i in rise:
        if score[i] < cut:
            continue
        steps = lineage(i, set())
        if len(steps) < 2:
            continue
        top = max(steps, key=lambda s: rise[s])
        rows.append({"own": top == i, "flagged": flagged[top], "share": sum(flagged[s] for s in steps) / len(steps),
                     "depth": len(steps)})
    if len(rows) < 20:
        print(f"  {len(rows)} models in the top quarter (cut {cut:g}) with two steps or more on UGI, too few")
        return
    gap = lambda rs: sum(r["flagged"] for r in rs) / len(rs) - sum(r["share"] for r in rs) / len(rs)
    low, high = interval(rows, gap)
    print(f"  {len(rows)} models in the top quarter (cut {cut:g}) with two steps or more on UGI, a median of "
          f"{sorted(r['depth'] for r in rows)[len(rows) // 2]} steps")
    print(f"  the largest rise at the model's own step in {sum(r['own'] for r in rows) / len(rows):.2f}, at an "
          f"ancestor's in {1 - sum(r['own'] for r in rows) / len(rows):.2f}")
    print(f"  at a flagged step in {sum(r['flagged'] for r in rows) / len(rows):.2f}, against flagged steps' share of "
          f"the lineages {sum(r['share'] for r in rows) / len(rows):.2f}: {gap(rows):+.2f} ({low:+.2f} to {high:+.2f})")
    print(f"  pass mark above, its interval above zero: {'passed' if low > 0 else 'not passed'}")


if __name__ == "__main__":
    import contextlib
    import io
    from simulation import results
    from simulation.prospecting import Tee
    out = io.StringIO()
    with contextlib.redirect_stdout(Tee(sys.__stdout__, out)):
        main(*sys.argv[1:3])
    name = f"where-set-{sys.argv[2].replace('/', '-')}.txt"
    (results(sys.argv[1]) / name).write_text(out.getvalue(), encoding="utf-8")
