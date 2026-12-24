"""The trace tau: execution records (i, s, t, w, g, a, m, y)."""

from dataclasses import dataclass
from sys import intern

UNRECORDED = None                                # the paper's bottom: a field that went unrecorded


@dataclass(slots=True)                           # compact, as a trace holds many
class Record:
    """One record of tau: one metric's value at a step executed in a project, with whichever of the
       time, materials, tools and agents were recorded, in the paper's order (i, s, t, w, g, a, m, y)."""
    project: str                                 # i
    step: str                                    # s
    time: str | None                             # t
    materials: set | None                        # w, the materials drawn on
    tools: set | None                            # g, the tools drawn on
    agents: set | None                           # a, the agents that executed it
    metric: str                                  # m
    value: object                                # y
    run: str | None = None                       # which repeat of the step it records (2026-12-23), None where
                                                 # the step ran once: a speedrun record's seeds, each a run


# --------------------------------------------------------------------------------------------------


def read_trace(data):
    """Builds the trace from its JSON form, [{project, step, time, agents, tools, materials, metric,
       value, run}].

       Project, step, metric and value are always recorded; any other field may be null (UNRECORDED,
       bottom), as distinct from an empty list, which records that none were used. Kept as a list: two
       identical records are two records. Run, optional, names the repeat of the step a record is of."""
    ids = lambda r, field: UNRECORDED if r.get(field) is None else set(r[field])
    return [Record(intern(r["project"]), intern(r["step"]), r.get("time"), ids(r, "materials"), ids(r, "tools"),
                   ids(r, "agents"), intern(r["metric"]), r["value"], r.get("run"))
            for r in data]                                                              # intern: each name held once
