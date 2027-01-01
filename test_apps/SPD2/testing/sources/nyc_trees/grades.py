"""Qualifications as recorded (2026-12-30, data/nyc-trees/testing-ideas.md, Qualifications as recorded): each crew task
counts its staff by grade (climbers and pruners, park and city park workers, foresters, gardeners), so the skillsets
present on the crew are in the records. The master's jobs are skillsets (importers.import_nyc_trees JOBS); a step's
qualification is its job's skillset, read here as the grades that carry it (GRADES). Whether crews lacking the step's
grades do the step otherwise against the model's forecast: eligibility by grade read from the records, not set.

Each crew step done by one crew alone (simulation.agent_view units, the agent a crew's id), the grades on its tasks from
the order's work instances; against the model's forecast, leave-one-out (simulation.agent_view readings, at r 0.5 and
0.8). For each step whose job has grades: the share of crew steps with one of them present, and with it against
without, the median ratio of actual to forecast and the share over r 0.8 (nominal 0.20). The grades are descriptors
the forecast may read (dataset.json uses), so what shows is beyond what it reads.

   py -m testing.sources.nyc_trees.grades nyc-trees [metric]
                                writes data/nyc-trees/prospectingclaude/grades-<metric>.txt (metric labour hours by
                                default, the crew's own hours; days the step's span)"""

import math
import statistics as st
import sys
from collections import defaultdict

import business
from importers import import_nyc_trees as T
from simulation import results
from simulation.agent_view import readings, units
from simulation.scoring import beyond

DATASET = "nyc-trees"
GRADES = {"CP": ("climbers and pruners in charge", "climbers and pruners"),
          "GW": ("park service workers", "city park workers"),
          "GA": ("gardeners",)}
JOB = {s: j for s, _, j in T.STEPS}
MIN = 20                                                 # crew steps on each side for a reading


def present(M):
    """{(project, step): whether the step's grades are on any of its crew tasks}, for crew steps with grades."""
    out = {}
    staff = set(T.STAFF.values())
    for p, S in M["selections"].items():
        for x in S.instances.values():
            if not x.node.startswith("work-") or not staff & set(x.values):
                continue                                 # a contract's item, or a task with no staff given
            s = x.node[len("work-"):]
            if JOB.get(s) in GRADES:
                here = any((x.values.get(g) or 0) > 0 for g in GRADES[JOB[s]])
                out[(p, s)] = out.get((p, s), False) or here
    return out


def main(metric="labour hours"):
    M = business.load_model(DATASET)
    has = present(M)
    found = [(p, s, y) for p, s, a, _, y in units(M, metric) if a.startswith("k") and (p, s) in has]
    f = readings(M, metric, [(p, s) for p, s, _ in found], (0.5, 0.8), f"{DATASET} expected {metric}")
    lines = []
    say = lambda x="": (print(x, flush=True), lines.append(x))
    say(f"nyc-trees {metric}: crew steps with the step's grades on the crew against without, each against the "
        "model's forecast (median actual / forecast, over at r 0.8, nominal 0.20)")
    by = defaultdict(lambda: {True: [], False: []})
    for p, s, y in found:
        if (p, s) in f and f[(p, s)][0] > 0:
            m, high = f[(p, s)]
            by[s][has[(p, s)]].append((math.log(y / m), beyond(y, high)))
    for s in sorted(by):
        n = len(by[s][True]) + len(by[s][False])
        cells = []
        for flag, label in ((True, "with"), (False, "without")):
            v = by[s][flag]
            cells.append(f"{label} {len(v)}" + (f": {math.exp(st.median(x for x, _ in v)):.2f}, over "
                                                f"{sum(o for _, o in v) / len(v):.2f}" if len(v) >= MIN else ", too few"))
        say(f"  {s} ({JOB[s]}: {', '.join(GRADES[JOB[s]])}): present on {len(by[s][True]) / n:.0%} of {n}; "
            + " | ".join(cells))
    (results(DATASET) / f"grades-{metric.replace(' ', '-')}.txt").write_text("\n".join(lines) + "\n", encoding="utf-8")


if __name__ == "__main__":
    main(*[a for a in sys.argv[1:] if a != DATASET])     # the dataset named first, for the suite's folders
