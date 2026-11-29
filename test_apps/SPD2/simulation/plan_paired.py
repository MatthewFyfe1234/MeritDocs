"""The model against the planner, project by project (2026-11-29): on the DSLIB sources, where no two projects select
the same nodes and so no whole-project baseline matches, the planner's own forecast corrected for bias stands in:
the project's planned total scaled by the other projects' median ratio of actual to planned (as
simulation.dslib_it.planned's plan). On each project the model's median (its saved evaluation, leave-one-out) and the
scaled plan: the typical error of each, how many projects each is the closer on, a two-sided sign test, and the
difference in typical error resampled over projects (2,000 draws, the middle 95%). Reads saved evaluations; forecasts
nothing.

   py -m simulation.plan_paired      writes data/prospectingclaude/plan-paired.txt"""

import json
import math
import random
import statistics as st

import business
from simulation import results
from simulation.scoring import error, typical

RUNS = {"dslib-it": ("evaluation-duration-planned-cost.json", "planned duration"),   # the planner's estimate of hours
        "dslib-construction": ("evaluation-cost.json", "planned cost")}
DRAWS = 2000


def sign_test(wins, losses):
    """Two-sided exact binomial p of wins against losses at even odds."""
    n, k = wins + losses, min(wins, losses)
    if not n:
        return 1.0
    return min(1.0, 2 * sum(math.comb(n, j) for j in range(k + 1)) / 2 ** n)


def run(dataset, saved, planned):
    M = business.load_model(dataset)
    e = json.loads((results(dataset) / saved).read_text(encoding="utf-8"))
    model = {p["project"]: (p["actual"], p["model"]["0.5"]) for p in e["projects"] if p["model"].get("0.5")}
    plan_of = {i: next(x.values[planned] for x in M["selections"][i].instances.values()
                       if x.node == M["T"].root and planned in x.values) for i in model}
    ids = sorted(model)
    scaled = {}
    for i in ids:                                        # the median as simulation.dslib_it.planned takes it
        scaled[i] = plan_of[i] * st.median(model[j][0] / plan_of[j] for j in ids if j != i and plan_of[j])
    m_err = {i: error(model[i][0], model[i][1]) for i in ids}
    p_err = {i: error(model[i][0], scaled[i]) for i in ids}
    wins = sum(m_err[i] < p_err[i] for i in ids)
    losses = sum(m_err[i] > p_err[i] for i in ids)
    rng, diffs = random.Random(0), []
    for _ in range(DRAWS):
        draw = [rng.choice(ids) for _ in ids]
        diffs.append(typical([(model[i][0], model[i][1]) for i in draw])
                     - typical([(model[i][0], scaled[i]) for i in draw]))
    diffs.sort()
    lo, hi = diffs[int(0.025 * DRAWS)], diffs[int(0.975 * DRAWS) - 1]
    return [f"{dataset} ({len(ids)} projects; the plan: {planned}, scaled by the others' median ratio of actual to "
            f"planned):",
            f"  typical error: model {typical([model[i] for i in ids]):.0%}, the scaled plan "
            f"{typical([(model[i][0], scaled[i]) for i in ids]):.0%}",
            f"  closer: the model on {wins}, the plan on {losses}, tied {len(ids) - wins - losses}; sign test p "
            f"{sign_test(wins, losses):.2f}",
            f"  the model less the plan, resampled over projects: {lo:+.0%} to {hi:+.0%} (95%)"]


def main():
    lines = ["The model against the planner's forecast corrected for bias, project by project"]
    for dataset, (saved, planned) in RUNS.items():
        lines += run(dataset, saved, planned)
    text = "\n".join(lines)
    print(text)
    (results(None) / "plan-paired.txt").write_text(text + "\n", encoding="utf-8")


if __name__ == "__main__":
    main()
