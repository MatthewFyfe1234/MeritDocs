"""MSHA: exploratory tests, run through simulation.prospecting (py -m simulation.prospecting msha-...)."""

import copy
import statistics as st
from datetime import date

import business
from business.structure.specification import Descriptor
from simulation import evaluation
from simulation.prospecting import model
from simulation.scoring import beyond


def contexts():
    """Load as context, and the last 90 days (simulation.contexting)."""
    from simulation.contexting import explore
    explore("msha", "days", "days", 300, "evaluation-days.json", ["load"], days=90)


def teams():
    """Offices on an inspection (testing.agents.teams)."""
    from testing.agents.teams import main
    main("msha", "days", None, size=("inspection", "employees"))


def scored(e_steps, step):
    """The step's forecasts scored in days, its abatements mostly 0: median absolute error, the share over at r 0.8,
       and the median relative error where the actual is above 0."""
    ts = [t for t in e_steps if t["step"] == step and t["model"][0.5] is not None]
    abs_err = st.median(abs(t["actual"] - t["model"][0.5]) for t in ts)
    over = sum(beyond(t["actual"], t["model"][0.8]) for t in ts) / len(ts)
    late = [abs(t["actual"] - t["model"][0.5]) / t["actual"] for t in ts if t["actual"] > 0]
    return (f"n {len(ts)}, median error {abs_err:.1f} days, over at r 0.8 {over:.2f}; where it ran past the "
            f"inspection (n {len(late)}): median error {100 * st.median(late):.0f}% of the actual")


def deadline():
    """The deadline the inspector set for abatement (the violations' ORIG_TERM_DUE_DT, set when each is cited; the
       latest due date, extended later, is not used), as a descriptor of the inspection: the days from its end to the
       last original due date, unbound without one. Known once the citations are issued, so fair for the abatement
       step forecast then, not for the inspection forecast at its start: scored at the abatement step."""
    from importers.import_msha import day, rows
    M = business.load_model("msha")
    end = {r.project: r.time[:10] for r in M["trace"] if r.step == "abate" and r.time}
    due = {}
    for r in rows("Violations", lambda r: r["EVENT_NO"] in end):
        d = day(r["ORIG_TERM_DUE_DT"])
        if d:
            gap = max(0, (date.fromisoformat(d) - date.fromisoformat(end[r["EVENT_NO"]])).days)
            due[r["EVENT_NO"]] = max(due.get(r["EVENT_NO"], 0), gap)
    print(f"{len(due)} of {len(end)} inspections with violations have an original due date; days to it, median "
          f"{st.median(due.values())}, quartiles {st.quantiles(due.values(), n=4)}")
    T = copy.deepcopy(M["T"])
    # read at Abate alone, and named in what the days read: until 2026-12-16 left out of uses, so the forecast never
    # read it and both arms were the same run
    T.nodes["inspection"].descriptors.append(Descriptor("deadline days", "numerical", steps=frozenset({"abate"})))
    reads = lambda M: {**M["uses"], "days": set(M["uses"]["days"]) | {("inspection", "deadline days")}}
    selections = copy.deepcopy(M["selections"])
    for i, sel in selections.items():
        for x in sel.instances.values():
            if x.node == "inspection" and i in due:      # none set left unbound, not 0, which reads as due at once
                x.values["deadline days"] = due[i]       # (2026-12-16)
    captured = []
    by_step = evaluation.by_step
    evaluation.by_step = lambda tested, rs: (captured.append(tested), by_step(tested, rs))[1]
    try:
        arms = (("without the deadline", {}),
                ("with the deadline", {"T": T, "selections": selections, "uses": reads}))
        for label, change in arms:
            captured.clear()
            with model(**change):
                evaluation.evaluation("msha", per_fold=300, metric="days")
            print(f"  abatement, {label}: {scored(captured[-1], 'abate')}")
    finally:
        evaluation.by_step = by_step
