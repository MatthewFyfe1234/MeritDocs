"""A context with and without the descriptors, on the same projects: four runs of a dataset's evaluation, no
descriptors and no context, the context alone, the descriptors alone, both, each context with the fallback where
fewer than 20 past projects share its value (simulation.contexting); then how far the context is tied to the
descriptors (simulation.coupling). Whether a context stands in where the descriptors are missing, or carries
something of its own.

   py -m simulation.coupled <dataset>               every context in turn, writes
                                                    data/<dataset>/prospectingclaude/coupled-<metric>.txt
   py -m simulation.coupled <dataset> <part>        one part, to run a large dataset's side by side: "none" (the
                                                    coupling and the two runs without context), a context's name,
                                                    "pooled" (the agent's own records mixed with everyone's, with and
                                                    without the descriptors), or "common" (every run scored together);
                                                    writes coupled-<metric>-<part>.txt"""

import contextlib
import sys

import business
from simulation import results
from simulation.contexting import explore, labels
from simulation.coupling import report
from simulation.descriptors import Nothing
from simulation.evaluation import case_mix
from simulation.prospecting import Tee, common, evaluate, model


def generic(kind):
    """A context read from each step's first record (simulation.contexting.labels): hour, weekday or agent."""
    return lambda M, metric: labels(M, metric, kind)


def mimic(name):
    def build(M, metric):
        from simulation.mimic_iv import wholestay as w
        return {"hour": w.hour_labels, "agent": w.agent_labels, "service": w.service_labels, "make": w.make_labels,
                "propofol": w.propofol_labels}[name](M)
    return build


def levy(name):
    def build(M, metric):
        from simulation.levy.prospecting import context_labels
        return context_labels(M)[name]
    return build


# dataset: (metrics, projects a fold, {context: builder(M, metric) -> {(project, step): value}})
RUNS = {"moodle": (["turnaround"], 200, {"weekday": generic("weekday")}),
        "msha": (["days", "hours"], 300, {"office": generic("agent")}),
        "lade": (["minutes"], 500, {"hour": generic("hour"), "courier": generic("agent")}),
        "mimic-iv": (["duration"], None, {n: mimic(n) for n in ("hour", "agent", "service", "make", "propofol")}),
        "levy": (["hours"], None, {n: levy(n) for n in ("worker", "machine", "shift", "weekday")}),
        "sf-buildings": (["days"], 300, {"month": generic("month"), "contractor": generic("agent")}),
        "bpic2012": (["turnaround"], 300, {"hour": generic("hour"), "staff": generic("agent")}),
        "wahis": (["days"], 300, {"month": generic("month"), "reporter": generic("agent")}),
        "hot": (["work"], None, {"hour": generic("hour"), "mapper": generic("agent")}),
        "pharma": (["hours"], None, {"weekday": generic("weekday")})}

# The context that names who did the work, for the pooled part: each agent's own records mixed with everyone's
AGENT = {"levy": "worker", "mimic-iv": "agent", "msha": "office", "lade": "courier", "sf-buildings": "contractor",
         "bpic2012": "staff", "wahis": "reporter", "hot": "mapper"}


def pooled(dataset, metric, per_fold, builders, all_descriptors, M, k=20):
    """The agent's own records mixed with everyone's, own's share h / (h + k) (simulation.hooks.pooled), with and
       without the descriptors, against the two runs without context."""
    from simulation.hooks import forecasting, pooled as mix
    if dataset not in AGENT:                             # Moodle's weekday, the tablets' weekday: no agent context
        print(f"{dataset}: no context naming who did the work, nothing to pool")
        return
    agents = builders[AGENT[dataset]](M, metric)
    for uses, tag in ((all_descriptors, ""), (Nothing(), "-nodesc")):
        with model(uses=uses), forecasting(mix(agents, metric, k)):
            evaluate(dataset, f"evaluation-{metric}-cd-pooled{tag}", metric, per_fold, contexts=False)
    common(dataset, {"none": f"evaluation-{metric}-cd-none-nodesc.json",
                     "pooled": f"evaluation-{metric}-cd-pooled-nodesc.json",
                     "descriptors": f"evaluation-{metric}-cd-none.json",
                     "descriptors and pooled": f"evaluation-{metric}-cd-pooled.json"})


def main(dataset, part=None):
    metrics, per_fold, builders = RUNS[dataset]
    M = business.load_model(dataset)
    # the dataset's own uses, every descriptor where it gives none, the root's where it reads nothing (Moodle's
    # turnaround: the issue's type and priority, see simulation.evaluation.case_mix)
    all_descriptors = lambda M: {**M["uses"], **{m: case_mix(M, m) for m in metrics}}
    for metric in metrics:
        if not any(r.metric == metric for r in M["trace"]):
            continue
        name = f"coupled-{metric}" + (f"-{part}" if part else "")
        with open(results(dataset) / f"{name}.txt", "w", encoding="utf-8") as out, \
                contextlib.redirect_stdout(Tee(sys.__stdout__, out)):
            if part == "common":
                score(dataset, metric, builders)
                continue
            if part == "pooled":
                pooled(dataset, metric, per_fold, builders, all_descriptors, M)
                continue
            names = list(builders) if part is None else [part] if part in builders else []
            built = {n: builders[n](M, metric) for n in (builders if part in (None, "none") else names)}
            if part in (None, "none"):
                report(M, built)
                with model(uses=all_descriptors):
                    evaluate(dataset, f"evaluation-{metric}-cd-none", metric, per_fold, contexts=False)
                with model(uses=Nothing()):
                    evaluate(dataset, f"evaluation-{metric}-cd-none-nodesc", metric, per_fold, contexts=False)
            for n in names:
                with model(uses=all_descriptors):
                    explore(dataset, metric, "days", per_fold, f"evaluation-{metric}-cd-none.json", [],
                            labels={f"cd-{n}": built[n]})
                with model(uses=Nothing()):
                    explore(dataset, metric, "days", per_fold, f"evaluation-{metric}-cd-none-nodesc.json", [],
                            labels={f"cd-{n}-nodesc": built[n]})
            if part is None:
                score(dataset, metric, builders)


def score(dataset, metric, builders):
    common(dataset, {"none": f"evaluation-{metric}-cd-none-nodesc.json",
                     **{n: f"evaluation-{metric}-cd-{n}-nodesc.json" for n in builders},
                     "descriptors": f"evaluation-{metric}-cd-none.json",
                     **{f"descriptors and {n}": f"evaluation-{metric}-cd-{n}.json" for n in builders}})


if __name__ == "__main__":
    main(*sys.argv[1:3])
