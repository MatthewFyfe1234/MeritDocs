"""Who hired whom in Washington's public works, shared by the tests of hiring (testing.trace.switching, testing.trace.rehired):
each component of each project, the firms that worked on it and the firm each was hired by (its intent), the dates of
the work, and, where one firm did it alone on a project modelled, its days against the model's forecast
(simulation.dated, centred by step)."""

from collections import namedtuple

from importers.import_washington import component, read
from simulation.dated import centred, dated

# firms {ubi: hirer}; firm, who did it alone, hired by the prime itself, else None; residual None where not modelled
Job = namedtuple("Job", "project component prime firms firm start end residual")


def jobs():
    """Every component of every project with a prime and dated work, in order of its start."""
    _, rows = dated("washington", "days")
    residual = {(p, s): e for p, s, _, _, e in centred(rows)}
    out = []
    for pid, o in read()["projects"].items():
        by = {}                                          # component: [(firm, hirer, start, end)]
        for a in o["affidavits"]:
            if a["start"] and a["end"] and a["start"] <= a["end"]:
                hirer = (o["intents"].get(a["intent"]) or {}).get("hirer")
                for c in {component(t) for t in a["trades"]}:
                    by.setdefault(c, []).append((a["ubi"], hirer, a["start"], a["end"]))
        for c, v in by.items():
            if o["prime"]:
                firms = {u: h for u, h, _, _ in v}
                lone = next(iter(firms)) if len(firms) == 1 else None
                hired = lone if lone and firms[lone] == o["prime"] != lone else None
                out.append(Job(pid, c, o["prime"], firms, hired, min(x[2] for x in v), max(x[3] for x in v),
                               residual.get((f"p{pid}", c)) if lone else None))
    return sorted(out, key=lambda j: (j.start, j.project, j.component))
