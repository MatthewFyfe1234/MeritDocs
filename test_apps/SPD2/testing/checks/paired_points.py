"""Two saved runs compared in the metric's own units (2026-12-30, after sf-buildings' inspector context: the failed
inspections are mostly 0, so the typical error, which divides by the forecast, was infinite on both runs and read
nothing). For counts and shares with zeros, where a ratio cannot be read. On the projects (or project steps) both runs
forecast, from their saved json, nothing rerun:

   points    the mean and median |actual - forecast at r 0.5|, in the metric's units
   pinball   the mean quantile score over the saved r, on the raw scale (zeros allowed), a proper score: lower better
   over      the share over r 0.8 (nominal 0.20)
   paired    the second run closer at r 0.5 than the first, closer and further (sign test), and the pinball
             difference's 95% interval, the cases resampled 1,000 times

   py -m testing.checks.paired_points <dataset> <first run> <second run>
                        each run a saved evaluation in data/<dataset>/prospectingclaude/, e.g.
                        evaluation-failed-inspector-none.json evaluation-failed-inspector.json;
                        writes paired-points-<second run's name>.txt beside them"""

import json
import random
import statistics as st
import sys

from simulation import results
from simulation.scoring import sign_test

DRAWS = 1000


def cases(path):
    """{(project, step or None): (actual, {r: forecast})} of a saved run, the cases with a forecast at every r."""
    e = json.loads(path.read_text(encoding="utf-8"))
    out = {}
    for p in e["projects"]:
        f = {float(r): v for r, v in p["model"].items() if v is not None}
        if f and isinstance(p.get("actual"), (int, float)):
            out[(p["project"], p.get("step"))] = (p["actual"], f)
    return out


def pinball(y, f):
    return st.mean(max(r * (y - q), (r - 1) * (y - q)) for r, q in f.items())


def main(dataset, first, second):
    a, b = cases(results(dataset) / first), cases(results(dataset) / second)
    both = sorted(set(a) & set(b), key=str)
    lines = [f"{dataset}: {first} against {second}, on the {len(both)} cases both forecast"]
    if len(both) < 20:
        lines.append("  too few")
    else:
        for name, run in ((first, a), (second, b)):
            off = [abs(run[k][0] - run[k][1][0.5]) for k in both if 0.5 in run[k][1]]
            over = [run[k][0] > run[k][1][0.8] for k in both if 0.8 in run[k][1]]
            lines.append(f"  {name}: |actual - r 0.5| mean {st.mean(off):.3f}, median {st.median(off):.3f}; pinball "
                         f"{st.mean(pinball(*run[k]) for k in both):.4f}"
                         + (f"; over at r 0.8 {st.mean(over):.2f}" if over else ""))
        gap = lambda run, k: abs(run[k][0] - run[k][1].get(0.5, run[k][0]))
        w = sum(gap(b, k) < gap(a, k) for k in both)
        l = sum(gap(b, k) > gap(a, k) for k in both)
        d = [pinball(*b[k]) - pinball(*a[k]) for k in both]
        rng = random.Random(0)
        draws = sorted(st.mean(rng.choice(d) for _ in d) for _ in range(DRAWS))
        lines.append(f"  the second closer at r 0.5 on {w}, further on {l} (ties {len(both) - w - l}), p "
                     f"{sign_test(w, l):.3g}; pinball, second less first, {st.mean(d):+.4f} "
                     f"({draws[int(0.025 * DRAWS)]:+.4f} to {draws[int(0.975 * DRAWS)]:+.4f})")
    text = "\n".join(lines)
    print(text, flush=True)
    stem = second.removesuffix(".json")
    (results(dataset) / f"paired-points-{stem}.txt").write_text(text + "\n", encoding="utf-8")


if __name__ == "__main__":
    main(*sys.argv[1:])
