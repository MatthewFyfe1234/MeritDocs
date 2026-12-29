"""The plan mixed into the step forecast (2026-11-29), on the DSLIB sources, whose projects carry each step's planned
work from the baseline schedule, known before the work (simulation.plans): each step's forecast through the model
mixed with its planned value, the model's samples taken with chance h / (h + M) for h past projects with records of
the metric at the step, the plan's otherwise, so the plan counts most where the trace is thin; where the model gives
no forecast, the plan alone (the given forecast). The plan taken as the step's given forecast, refined as the model
refines one (business.project refined; 2026-12-28, before, the same mixing by hand), at k M. As testing.forecasting.cold_start mixes them, here in the main evaluation
(leave-one-out), for M in MIX against the model as it is.

   py -m testing.forecasting.plan_mix <dataset>      dslib-it or dslib-construction; writes
                                            data/<dataset>/prospectingclaude/plan-mix.txt"""

import sys

from business.project import refined
from simulation import evaluation, hooks, results
from simulation.plans import step_plans
from simulation.scoring import error, median, ratio_error

# dataset: (the metric forecast, the planned descriptor, the planner's estimate of it)
RUNS = {"dslib-it": ("duration", "planned duration"), "dslib-construction": ("cost", "planned cost")}
MIX = (2, 5)


def mix(metric, planned, m):
    counts, held = {}, []

    def wrap(forecast):
        def mixing(s, mt, i, trace, selections, mu, T, context=None, **kw):
            f = forecast(s, mt, i, trace, selections, mu, T, context, **kw)
            plan = step_plans(selections[i], T, mu, planned).get(s) if mt == metric else None
            if not plan:
                return f
            if f is None:
                return [plan] * evaluation.SAMPLES
            if id(trace) not in counts:
                held.append(trace)                       # held, so its id is not reused
                c = {}
                for r in trace:
                    if r.metric == metric:
                        c.setdefault(r.step, set()).add(r.project)
                counts[id(trace)] = c
            return refined(f, plan, len(counts[id(trace)].get(s, set()) - {i}), m, f"{i}|{s}")
        return mixing
    return wrap


def main(dataset):
    metric, planned = RUNS[dataset]
    runs = {}
    for name in ["as is"] + [f"mixed, M {m}" for m in MIX]:
        print(f"{dataset}: {name}", file=sys.stderr, flush=True)
        if name == "as is":
            e = evaluation.evaluation(dataset, metric=metric, contexts=False, cap=None)
        else:
            with hooks.forecasting(mix(metric, planned, int(name.split()[-1]))):
                e = evaluation.evaluation(dataset, metric=metric, contexts=False, cap=None)
        runs[name] = {p["project"]: p for p in e["projects"]}
    common = sorted(set.intersection(*({q for q, p in ps.items() if p["model"].get(0.5) is not None}
                                       for ps in runs.values())))
    lines = [f"{dataset} {metric}, leave-one-out, each step's forecast mixed with its plan ({planned}), the model's "
             f"share h / (h + M); on the {len(common)} projects every arm forecast:"]
    for name, ps in runs.items():
        pairs = [(ps[q]["actual"], ps[q]["model"]) for q in common]
        t = median([error(a, f[0.5]) for a, f in pairs])
        r = median([ratio_error(a, f[0.5]) for a, f in pairs])
        o = sum(a > f[0.8] for a, f in pairs) / len(pairs)
        n = sum(p["model"].get(0.5) is not None for p in ps.values())
        lines.append(f"  {name:12} forecast {n:>3}: typical {t:.0%}, ratio {r:.0%}, over at r 0.8 {o:.2f}")
    text = "\n".join(lines)
    print(text, flush=True)
    (results(dataset) / "plan-mix.txt").write_text(text + "\n", encoding="utf-8")


if __name__ == "__main__":
    main(sys.argv[1])
