"""The shared reading of the TBP tests of 2026-12-19: every project step one agent did alone, dated, with its log ratio
to the model's forecast of it (simulation.outcomes residuals), in order of time, on the metric METRIC names."""

from simulation.agent_view import units
from simulation.outcomes import load, residuals

# the metric each source's work is read on: the work itself where it is recorded apart from waiting
METRIC = {"washington": "days", "scales": "duration", "moodle": "work", "hot": "work", "bpic2012": "work",
          "sf-buildings": "days", "taipei": "days", "mimic-iv-hospital": "duration", "levy": "hours",
          "msha": "days", "nyc-trees": "days",                   # 2026-12-22
          # the shops' work on its downtime, as predicted (data/cincinnati-fleet/SNN.md); MLPerf's runs (2026-12-23)
          "cincinnati-fleet": "downtime hours", "llm-training": "minutes"}


def dated(dataset, metric=None):
    """(the model, [(project, step, agent, time, residual)]) in order of time."""
    M, metric = load(dataset), metric or METRIC[dataset]
    time = {(p, s): t for p, s, _, t, _ in units(M, metric)}
    rows = [(p, s, who, time[(p, s)], e) for p, s, who, e in residuals(M, dataset, metric=metric) if time.get((p, s))]
    return M, sorted(rows, key=lambda r: (r[3], r[:3]))


def centred(rows):
    """The rows' residuals less their step's median, the furthest twentieth at each end of a step pulled in to it, so
       a few wild records do not stand for an effect."""
    by = {}
    for r in rows:
        by.setdefault(r[1], []).append(r[4])
    ends = {}
    for s, v in by.items():
        v = sorted(v)
        ends[s] = (v[len(v) // 2], v[len(v) // 20], v[-1 - len(v) // 20])
    return [(*r[:4], min(max(r[4], ends[r[1]][1]), ends[r[1]][2]) - ends[r[1]][0]) for r in rows]
