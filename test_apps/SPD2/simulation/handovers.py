"""The shared reading of the tests of what passes between steps (2026-12-20): the pairs of steps a product is handed
across in each source (PAIRS: the metric the later step is read on, then each earlier and later step), those where
different agents do the two often enough to compare among them, what the earlier step records of it beside its time
(PASSED), and who did each."""

from simulation.outcomes import at_step

PAIRS = {"hot": ("work", [("map", "validate")]),
         "moodle": ("work", [("develop", "peer-review"), ("peer-review", "integrate"), ("integrate", "test")]),
         "sf-buildings": ("days", [("foundation", "frame"), ("frame", "close"), ("close", "final"), ("frame", "final")]),
         "nyc-trees": ("days", [("remove", "clear"), ("prune", "clear"), ("bed", "plant")]),
         "scales": ("duration", [("complaint", "answer"), ("serve", "answer"), ("answer", "close"),
                                 ("mtd", "mtd-ruling"), ("mtd-ruling", "answer"), ("sj-ruling", "close")]),
         "taipei": ("days", [("apply", "build")]),       # the designer's drawings, through the city's permit
         "washington": ("days", [("start", "power"), ("start", "plumbing"), ("start", "sheet-metal")]),
         "msha": ("days", [("inspect", "abate")]),
         "bpic2012": ("work", [("leads", "complete"), ("complete", "offers"), ("offers", "validate"),
                               ("validate", "incomplete")])}
PASSED = {"hot": ("outcome",), "sf-buildings": ("failed",), "nyc-trees": ("wood left", "defect found"),
          "scales": ("ruling",)}


def passed(M, metric, step):
    """{project: what the step recorded on the metric}: a value that is a name as it is, a number as none, some (one
       in the units recorded, or part of one) or more."""
    found = {}
    for r in M["trace"]:
        if r.step == step and r.metric == metric:
            found.setdefault(r.project, []).append(r.value)
    out = {}
    for p, v in found.items():
        if all(isinstance(x, (int, float)) for x in v):
            n = sum(v)
            out[p] = "none" if n <= 0 else "some" if n <= 1 else "more"
        else:
            out[p] = str(v[-1])
    return out


def doers(M, steps):
    """{step: {project: the one agent who did it}}."""
    return {s: at_step(M, s) for s in steps}


def handed(dataset, rows, M):
    """Each pair's later work, {(earlier, later): [(time, project, giver, receiver, residual)]} in order of time, the
       two steps done by different agents; rows simulation.dated's, centred."""
    _, pairs = PAIRS[dataset]
    by = doers(M, {u for u, _ in pairs})
    out = {}
    for u, v in pairs:
        out[u, v] = [(t, p, by[u][p], who, e) for p, s, who, t, e in rows
                     if s == v and p in by[u] and by[u][p] != who]
    return out
