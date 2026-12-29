"""Contexts tried against contexts that helped, against chance (added 2026-11-28). Contexts are tried at many steps
in many sources and the hits reported; here every time context (the hour, weekday and month a step became ready,
where they vary) at every step of each dataset, and beside each a placebo, its values shuffled among the step's
projects, each step forecast once ready with the fallback below 20 past projects (simulation.contexting.explore).
A hit: a step's typical error 2 points or more below its placebo's, on 30 or more projects; the placebo 2 points or
more below the context's is what chance and the thinning of the records give (2026-12-16; before, each against the
run with no context, which run still makes and nothing reads). Steps timed at zero, their error infinite, left out.

   py -m testing.checks.tally <dataset>          runs the dataset (its evaluations saved as evaluation-<metric>-tally-*.json)
   py -m testing.checks.tally count              counts every dataset run, written to data/prospectingclaude/tally.txt"""

import json
import math
import sys

import business
from simulation import Outdated, results, saved_runs
from simulation.contexting import explore, labels
from testing.forecasting.material_context import shuffled
from simulation.prospecting import evaluate

KINDS = ("hour", "weekday", "month")
PER_FOLD = 40
LEAST, GAIN = 30, 0.02
RUNS = {"levy": "hours", "pharma": "hours", "hot": "work", "moodle": "turnaround", "bpic2012": "turnaround",
        "scales": "duration", "sf-buildings": "days", "msha": "days", "wahis": "days", "lade": "minutes",
        "etp": "turnaround", "taipei": "days", "cincinnati-fleet": "days", "llm-training": "minutes"}   # 2026-12-23


def run(dataset):
    metric = RUNS[dataset]
    M = business.load_model(dataset)
    built = {}
    for kind in KINDS:
        values = labels(M, metric, kind)
        if len(set(values.values())) > 1:
            built[f"tally-{kind}"] = values
            built[f"tally-{kind}-placebo"] = shuffled(values)
    evaluate(dataset, f"evaluation-{metric}-tally-none", metric, PER_FOLD, contexts=False)
    explore(dataset, metric, "hours", PER_FOLD, f"evaluation-{metric}-tally-none.json", [], labels=built)


def count():
    # each context against its own placebo, run the same way (the stamped trace, the fallback, each step once ready),
    # so a hit is the context's alone (2026-12-16; before, against the run with no context, which was not run that
    # way: the setup alone moved the outbreaks, their placebos hits at 11 of 12 steps); both ways, either side ahead
    lines = [f"Time contexts at each step, forecast once ready, each against its placebo run alike; a hit 2 or more "
             f"points better than the placebo, on {LEAST}+ projects; the placebo 2 or more better, the rate chance gives"]
    total = {"context": [0, 0], "placebo": [0, 0]}                # [tried, ahead]
    for dataset, metric in RUNS.items():
        folder = results(dataset)
        cells = []
        for kind in KINDS:
            names = [f"evaluation-{metric}-tally-{kind}{tag}.json" for tag in ("", "-placebo")]
            if not all((folder / n).exists() for n in names):
                continue
            try:
                runs = saved_runs(dataset, names)
            except Outdated as e:
                cells.append(f"{kind} not scored, {e}")
                continue
            own, placebo = (runs[n]["steps"] for n in names)
            tried = ahead = behind = 0
            for s, v in own.items():
                m, b = v["typical"].get("model"), placebo.get(s, {}).get("typical", {}).get("model")
                if m is None or b is None or v["n"] < LEAST or placebo[s]["n"] < LEAST:
                    continue
                if not (math.isfinite(m) and math.isfinite(b)):  # a step timed at zero, its error infinite: on
                    continue                                     # both sides "ahead" (2026-12-17; before, counted)
                tried += 1
                ahead += m <= b - GAIN
                behind += b <= m - GAIN
            total["context"][0] += tried
            total["context"][1] += ahead
            total["placebo"][0] += tried
            total["placebo"][1] += behind
            cells.append(f"{kind} {ahead}/{tried} (placebo ahead {behind})")
        lines.append(f"  {dataset}: " + ", ".join(cells))
    (c_t, c_h), (p_t, p_h) = total["context"], total["placebo"]
    lines.append(f"  all: the contexts ahead of their placebos at {c_h} of {c_t} steps ({c_h / max(c_t, 1):.0%}); "
                 f"the placebos ahead at {p_h} ({p_h / max(p_t, 1):.0%}), the rate chance gives")
    text = "\n".join(lines)
    print(text)
    (results(None) / "tally.txt").write_text(text + "\n", encoding="utf-8")


if __name__ == "__main__":
    count() if sys.argv[1] == "count" else run(sys.argv[1])
