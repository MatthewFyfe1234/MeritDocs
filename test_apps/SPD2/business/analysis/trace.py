"""The trace tau: execution records (i, s, t, l, w, g, a, m, y)."""

from dataclasses import dataclass
from sys import intern

UNRECORDED = None                                # the paper's bottom: a field that went unrecorded


@dataclass(slots=True)                           # compact, as a trace holds many
class Record:
    """One record of tau: one metric's value at a step executed in a project, with whichever of the
       time, place, materials, tools and agents were recorded, in the paper's order (i, s, t, l, w, g, a, m,
       y), the place last here, as it was added after the others."""
    project: str                                 # i
    step: str                                    # s
    time: str | None                             # t
    materials: set | None                        # w, the materials drawn on
    tools: set | None                            # g, the tools drawn on
    agents: set | None                           # a, the agents that executed it
    metric: str                                  # m
    value: object                                # y
    replicate: str | None = None                 # which replicate of one execution it measures (2026-12-23), None
                                                 # where measured once: a speedrun record's seeds, each a
                                                 # replicate of its Train, their mean the step's value; not
                                                 # repeated work, whose records sum
    place: str | None = None                     # l, where it was executed
    product: str | None = None                   # the product delivered at the step whose metric it records,
                                                 # y_m(e); None for the step's own, y_m(s)


# --------------------------------------------------------------------------------------------------


def read_trace(data):
    """Builds the trace from its JSON form, [{project, step, time, place, agents, tools, materials, metric,
       value, run, product}].

       Project, step, metric and value are always recorded; any other field may be null (UNRECORDED,
       bottom), as distinct from an empty list, which records that none were used. Kept as a list: two
       identical records are two records. Run, optional, names the replicate a record measures; product,
       optional, the product delivered at the step whose metric it records."""
    ids = lambda r, field: UNRECORDED if r.get(field) is None else set(r[field])
    return [Record(intern(r["project"]), intern(r["step"]), r.get("time"), ids(r, "materials"), ids(r, "tools"),
                   ids(r, "agents"), intern(r["metric"]), r["value"], r.get("run"), r.get("place"),
                   r.get("product"))
            for r in data]                                                              # intern: each name held once
