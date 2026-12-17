"""DSLIB IT with the fit's trials combined (2026-11-29): duration, leave-one-out, every arm declared here before any was
run and every one reported, so the best is read knowing how many were tried. The switches are simulation.
fit_trials' (RATIO_FALLBACK, ROBUST, LOG_FIT, STEP_FALLBACK, RIDGE, BAG, CORRELATE) and the plan mixed in (simulation.plan_mix, the
model's share h / (h + M)). descriptors: all, as dataset.json reads them (the planned cost and duration with the
counts), or the planned cost only with the counts (simulation.dslib_it.planned's "cost").

Each arm also calibrated, jackknife style: project i's forecast at r its median times exp(the r-quantile of
log(actual / median)) over the other projects' forecasts in the same arm.

   py -m simulation.dslib_it.combined [dslib-construction]
       writes data/<dataset>/prospectingclaude/combined.txt; the houses on cost, their plan the planned cost
   py -m simulation.dslib_it.combined <dataset> graph
       the second set (GRAPH: ridge and bagging), writes combined-graph.txt"""

import contextlib
import copy
import math
import sys

import business
from simulation import evaluation, fit_trials, hooks, results
from simulation.plan_mix import mix
from simulation.prospecting import model
from simulation.scoring import error, median, ratio_error

DATASET, METRIC, PLANNED = "dslib-it", "duration", "planned duration"     # or the houses' (main's argument)
HOUSES = ("dslib-construction", "cost", "planned cost")
ARMS = [  # name, switches, plan mix M (None for none), descriptors
    ("as is", {}, None, "all"),
    ("ratio", {"RATIO_FALLBACK": True}, None, "all"),
    ("plan M2", {}, 2, "all"),
    ("ratio + plan M2", {"RATIO_FALLBACK": True}, 2, "all"),
    ("ratio + plan M5", {"RATIO_FALLBACK": True}, 5, "all"),
    ("ratio + robust", {"RATIO_FALLBACK": True, "ROBUST": True}, None, "all"),
    ("ratio + robust + plan M2", {"RATIO_FALLBACK": True, "ROBUST": True}, 2, "all"),
    ("ratio + fallback + plan M2", {"RATIO_FALLBACK": True, "STEP_FALLBACK": True}, 2, "all"),
    ("log + ratio + plan M2", {"LOG_FIT": True, "RATIO_FALLBACK": True}, 2, "all"),
    ("cost only + ratio + plan M2", {"RATIO_FALLBACK": True}, 2, "cost"),
]
GRAPH = [  # the second set (2026-11-29), declared before it ran: ridge (lambda 1) and bagging (B 50)
    ("as is", {}, None, "all"),
    ("ridge", {"RIDGE": 1.0}, None, "all"),
    ("bagging", {"BAG": 50}, None, "all"),
    ("ridge + bagging", {"RIDGE": 1.0, "BAG": 50}, None, "all"),
    ("ratio + plan M2", {"RATIO_FALLBACK": True}, 2, "all"),
    ("ridge + plan M2", {"RIDGE": 1.0}, 2, "all"),
    ("ridge + bagging + plan M2", {"RIDGE": 1.0, "BAG": 50}, 2, "all"),
]
ICC = {"dslib-it": 0.12, "dslib-construction": 0.05}   # the steps' log errors' intraclass correlation (claims.txt)
CORR = [  # the third set (2026-11-29), declared before it ran: a project's steps drawn together (CORRELATE)
    ("as is", {}, None, "all"),
    ("shared factor", {"CORRELATE": "factor"}, None, "all"),
    ("one past project", {"CORRELATE": "project"}, None, "all"),
    ("ratio + plan M2", {"RATIO_FALLBACK": True}, 2, "all"),
    ("ratio + plan M2 + shared factor", {"RATIO_FALLBACK": True, "CORRELATE": "factor"}, 2, "all"),
    ("ratio + plan M2 + one past project", {"RATIO_FALLBACK": True, "CORRELATE": "project"}, 2, "all"),
]


def only(name):
    """A wrap for forecasting: the step forecast from the selections with every descriptor but name unbound in each
       instance, each node still counted; a wrap outside it (the plan mix) still reads the selections whole."""
    held = {}                                            # id: (the selections, held so the id is not reused; copy)

    def wrap(forecast):
        def reduced(s, m, i, trace, selections, mu, T, context=None, **kw):
            if id(selections) not in held:
                kept = copy.deepcopy(selections)
                for sel in kept.values():
                    for x in sel.instances.values():
                        for k in [k for k in x.values if k != name]:
                            del x.values[k]
                held[id(selections)] = (selections, kept)
            return forecast(s, m, i, trace, held[id(selections)][1], mu, T, context, **kw)
        return reduced
    return wrap


@contextlib.contextmanager
def arm(switches, m, descriptors):
    with contextlib.ExitStack() as stack:
        stack.enter_context(fit_trials.trial(**{k: ("factor", ICC[DATASET]) if v == "factor" else v
                                                for k, v in switches.items()}))
        if descriptors == "cost":                        # every other descriptor left unbound (2026-12-17; before, the
            stack.enter_context(hooks.forecasting(only("planned cost")))  # planned cost named in uses, which since
                                                         # 2026-12-08 reads a named node's at every step: none matched)
        if m is not None:
            stack.enter_context(hooks.forecasting(mix(METRIC, PLANNED, m)))
        yield


def scored(rows):
    """rows: [(actual, median, at r 0.8)] -> typical, ratio error, share over at r 0.8."""
    return (median([error(a, f) for a, f, _ in rows]), median([ratio_error(a, f) for a, f, _ in rows]),
            sum(a > q for a, _, q in rows) / len(rows))


def paired(runs, common, best="ratio + plan M2"):
    """The combination of the two that gained alone (ratio scaling and the plan mix), project by project, against the
       model as it is and against the plan scaled by the other projects' median ratio of actual to planned (the
       planner's forecast corrected for bias, simulation.plan_paired): closer on how many, a two-sided sign test."""
    import statistics as st
    from simulation.scoring import sign_test
    M = business.load_model(DATASET)
    plan = {i: next(x.values[PLANNED] for x in M["selections"][i].instances.values()
                    if x.node == M["T"].root and PLANNED in x.values) for i in common}
    actual = {i: runs["as is"][i]["actual"] for i in common}
    scaled = {i: plan[i] * st.median(actual[j] / plan[j] for j in common if j != i) for i in common}
    b = {i: ratio_error(actual[i], runs[best][i]["model"][0.5]) for i in common}
    out = [f"{best}, project by project:"]
    for label, other in (("the model as it is", {i: ratio_error(actual[i], runs["as is"][i]["model"][0.5]) for i in common}),
                         ("the scaled plan", {i: ratio_error(actual[i], scaled[i]) for i in common})):
        w, l = sum(b[i] < other[i] for i in common), sum(b[i] > other[i] for i in common)
        out.append(f"  against {label} ({median(list(other.values())):.0%} ratio error, typical "
                   f"{median([error(actual[i], f) for i, f in ((i, scaled[i] if label == 'the scaled plan' else runs['as is'][i]['model'][0.5]) for i in common)]):.0%}): "
                   f"closer on {w}, further on {l}, sign test p {sign_test(w, l):.2f}")
    return out


def main(dataset=None, which="first"):
    global DATASET, METRIC, PLANNED
    if dataset == HOUSES[0]:
        DATASET, METRIC, PLANNED = HOUSES
    arms = GRAPH if which == "graph" else CORR if which == "corr" else ARMS
    runs = {}
    for name, switches, m, descriptors in arms:
        print(f"{DATASET}: {name}", file=sys.stderr, flush=True)
        with arm(switches, m, descriptors):
            e = evaluation.evaluation(DATASET, metric=METRIC, contexts=False, cap=None)
        runs[name] = {p["project"]: p for p in e["projects"] if p["model"].get(0.5) is not None}
    common = sorted(set.intersection(*(set(ps) for ps in runs.values())))
    lines = [f"{DATASET} {METRIC}, leave-one-out, {len(arms)} arms declared in advance, on the {len(common)} projects "
             "every arm forecast: typical error, ratio error, over at r 0.8; then calibrated (jackknife)"]
    for name, ps in runs.items():
        rows = [(ps[q]["actual"], ps[q]["model"][0.5], ps[q]["model"][0.8]) for q in common]
        cal = []
        for q in common:
            z = sorted(math.log(ps[j]["actual"] / ps[j]["model"][0.5]) for j in common
                       if j != q and ps[j]["model"][0.5] > 0 and ps[j]["actual"] > 0)
            f = ps[q]["model"][0.5]
            cal.append((ps[q]["actual"], f * math.exp(median(z)), f * math.exp(z[min(len(z) - 1, int(0.8 * len(z)))])))
        t, r, o = scored(rows)
        ct, cr, co = scored(cal)
        lines.append(f"  {name:28} forecast {len(ps):>2}: {t:.0%}, {r:.0%}, {o:.2f} | calibrated {ct:.0%}, {cr:.0%}, "
                     f"{co:.2f}")
    lines += paired(runs, common, {"graph": "ridge + plan M2", "corr": "ratio + plan M2 + one past project"}.get(
        which, "ratio + plan M2"))
    text = "\n".join(lines)
    print(text, flush=True)
    (results(DATASET) / {"graph": "combined-graph.txt", "corr": "combined-corr.txt"}.get(which, "combined.txt")).write_text(
        text + "\n", encoding="utf-8")


if __name__ == "__main__":
    main(*sys.argv[1:3])
