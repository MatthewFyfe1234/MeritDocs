"""Contexts tried against contexts that helped, against chance (added 2026-11-28). Contexts are tried at many steps
in many sources and the hits reported; here every time context (the hour, weekday and month a step became ready,
where they vary) at every step of each dataset, and beside each a placebo, its values shuffled among the step's
projects, each step forecast once ready with the fallback below 20 past projects (simulation.contexting.explore).
A hit: a step's typical error 2 points or more below its error with no context, on 30 or more projects. The
placebos' hits are what chance and the thinning of the records give; the contexts' hits beyond that are the
contexts'.

   py -m simulation.tally <dataset>          runs the dataset (its evaluations saved as evaluation-<metric>-tally-*.json)
   py -m simulation.tally count              counts every dataset run, written to data/prospectingclaude/tally.txt"""

import json
import sys

import business
from simulation import results
from simulation.contexting import explore, labels
from simulation.material_context import shuffled
from simulation.prospecting import evaluate

KINDS = ("hour", "weekday", "month")
PER_FOLD = 40
LEAST, GAIN = 30, 0.02
RUNS = {"levy": "hours", "pharma": "hours", "hot": "work", "moodle": "turnaround", "bpic2012": "turnaround",
        "scales": "duration", "sf-buildings": "days", "msha": "days", "wahis": "days", "lade": "minutes",
        "etp": "turnaround"}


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
    lines = [f"Time contexts at each step, forecast once ready, against no context and against a placebo; a hit 2 or "
             f"more points better than no context, on {LEAST}+ projects"]
    total = {"context": [0, 0], "placebo": [0, 0]}                # [tried, hits]
    for dataset, metric in RUNS.items():
        folder = results(dataset)
        none_path = folder / f"evaluation-{metric}-tally-none.json"
        if not none_path.exists():
            continue
        none = json.loads(none_path.read_text(encoding="utf-8"))["steps"]
        cells = []
        for kind in KINDS:
            for arm, tag in (("context", ""), ("placebo", "-placebo")):
                path = folder / f"evaluation-{metric}-tally-{kind}{tag}.json"
                if not path.exists():
                    continue
                steps = json.loads(path.read_text(encoding="utf-8"))["steps"]
                tried = hits = 0
                for s, v in steps.items():
                    m, b = v["typical"].get("model"), none.get(s, {}).get("typical", {}).get("model")
                    if m is None or b is None or v["n"] < LEAST or none[s]["n"] < LEAST:
                        continue
                    tried += 1
                    hits += m <= b - GAIN
                total[arm][0] += tried
                total[arm][1] += hits
                cells.append(f"{kind}{tag} {hits}/{tried}")
        lines.append(f"  {dataset}: " + ", ".join(cells))
    (c_t, c_h), (p_t, p_h) = total["context"], total["placebo"]
    lines.append(f"  all: the contexts helped at {c_h} of {c_t} steps tried ({c_h / max(c_t, 1):.0%}); their placebos "
                 f"at {p_h} of {p_t} ({p_h / max(p_t, 1):.0%}), the rate chance gives")
    text = "\n".join(lines)
    print(text)
    (results(None) / "tally.txt").write_text(text + "\n", encoding="utf-8")


if __name__ == "__main__":
    count() if sys.argv[1] == "count" else run(sys.argv[1])
