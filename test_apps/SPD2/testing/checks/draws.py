"""Whether a project's step forecasts are drawn independently, as accumulation assumes: each step's samples are
combined with the others' sample by sample, so steps whose draws line up move together and widen or narrow the
project's total.

   pairs       the share of a project's pairs of steps whose samples correlate above 0.9 (Pearson), each project's
               steps forecast as the model offers them
   spread      the project's total's spread, its r 0.8 less its median, against the same steps' samples each shuffled
               apart (independent draws), as a ratio; 1.00 where the draws are independent

   py -m testing.checks.draws <dataset> [projects]      writes data/<dataset>/prospectingclaude/draws.txt"""

import random
import statistics as st
import sys
from itertools import combinations

import business
from business.analysis.forecasting import percentile
from simulation import evenly, results
from simulation.progress import Progress


def pearson(a, b):
    ma, mb = st.mean(a), st.mean(b)
    num = sum((x - ma) * (y - mb) for x, y in zip(a, b))
    den = (sum((x - ma) ** 2 for x in a) * sum((y - mb) ** 2 for y in b)) ** 0.5
    return num / den if den else 0.0


def main(dataset, most=60):
    M = business.load_model(dataset)
    metric = next(iter(M["operators"]), None)            # the metric accumulated along the process
    projects = evenly(sorted(M["selections"]), int(most))     # evenly spaced (2026-12-16; before, the first by id)
    rng, pairs, high, ratios, lines = random.Random(0), 0, 0, [], []
    say = lambda s="": (print(s, flush=True), lines.append(s))
    bar = Progress(f"{dataset} draws", len(projects))
    for i in projects:
        bar.step()
        offered = business.offer(M, M["selections"], i, 0.8)
        for m, total in offered.samples.items():
            if metric and m != metric:
                continue
            steps = [v[m] for v in offered.step_samples.values() if v.get(m)]
            if len(steps) < 2 or not all(isinstance(x, (int, float)) for x in steps[0][:5]):
                continue
            for a, b in combinations(steps, 2):
                pairs += 1
                high += pearson(a[:2000], b[:2000]) > 0.9
            apart = [sum(xs) for xs in zip(*[rng.sample(s, len(s)) for s in steps])]
            joint = [sum(xs) for xs in zip(*steps)]
            width = lambda xs: percentile(xs, 0.8) - percentile(xs, 0.5)
            if width(apart) > 0:
                ratios.append(width(joint) / width(apart))
    say(f"{dataset}: {len(projects)} projects; step pairs whose samples correlate above 0.9: {high} of {pairs} "
        f"({high / max(pairs, 1):.1%})")
    if ratios:
        say(f"  the steps' samples summed as drawn, against shuffled apart: the spread (r 0.8 less the median) "
            f"{st.median(ratios):.2f} times (median), {min(ratios):.2f} to {max(ratios):.2f}; "
            f"off by more than 10% in {sum(abs(r - 1) > 0.1 for r in ratios)} of {len(ratios)}")
    say("  (the project's total accumulates along the process; here the steps are summed, which isolates the draws)")
    (results(dataset) / "draws.txt").write_text("\n".join(lines) + "\n", encoding="utf-8")


if __name__ == "__main__":
    main(*sys.argv[1:3])
