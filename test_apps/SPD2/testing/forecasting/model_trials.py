"""Changes to the model tried through the hooks, not in business/ (2026-12-18): the dataset's evaluation
(simulation.evaluation, contexts off, its own folds and cap) as it is and with the change, scored on the projects both
forecast: the whole project's typical error and share over at r 0.8, each run's coverage, the sign test of which is
closer, and each step's typical error where they differ by a point or more.

   fallback      a categorical descriptor whose value has no past match at a step dropped there, in turn, so the step
                 keeps the forecast it would have without it (simulation.hooks descriptor_fallback, each the metric
                 reads), where descriptors now cost coverage
   informs=<node.descriptor>:<step>   the descriptor also read at that step (Washington: the contract amount at the
                 agency's bid, which reads no numerical descriptor)
   without=<descriptor>   the descriptor not read (the parks' funding, 2026-12-18: a total perhaps revised as the
                 project ran, so carrying its outcome; a gain from it mostly at construction, the last phase, would
                 say so)

   py -m testing.forecasting.model_trials <dataset> <trial>     writes the dataset's section (with the trial named) of
                                                       data/prospectingclaude/model-trials.txt"""

import dataclasses
import sys

from simulation import across
from simulation.descriptors import RUNS
from simulation.evaluation import evaluation
from simulation.hooks import descriptor_fallback, leaving_out, model, reads
from simulation.scoring import beyond, error, sign_test, typical


def fallback(M, metric):
    kinds = {(x.id, d.name): d.kind for x in M["T"].nodes.values() for d in x.descriptors}
    return descriptor_fallback(sorted(k for k in reads(M, metric) if kinds.get(k) == "categorical"))


def informs(key, step):
    node, name = key.split(".", 1)

    def widened(M):
        T = M["T"]
        x = T.nodes[node]
        ds = [dataclasses.replace(d, steps=d.steps | {step}) if d.name == name and d.steps is not None else d
              for d in x.descriptors]
        return dataclasses.replace(T, nodes={**T.nodes, node: dataclasses.replace(x, descriptors=ds)})
    return model(T=widened)


def run(dataset, trial, say):
    import business
    metric, per_fold = next((m, p) for d, m, p in RUNS if d == dataset)
    M = business.load_model(dataset)
    runs = {"as it is": evaluation(dataset, metric=metric, per_fold=per_fold, contexts=False, keep_steps=True)}
    if trial == "fallback":
        change = fallback(M, metric)
    elif trial.startswith("informs="):
        change = informs(*trial.split("=", 1)[1].split(":"))
    elif trial.startswith("without="):
        change = leaving_out(metric, trial.split("=", 1)[1])
    else:
        sys.exit(f"model_trials: no trial {trial}")
    with change:
        runs[trial] = evaluation(dataset, metric=metric, per_fold=per_fold, contexts=False, keep_steps=True)
    got = {k: {p["project"]: p for p in e["projects"] if p["model"][0.5] is not None} for k, e in runs.items()}
    both = sorted(set.intersection(*map(set, got.values())))
    say(f"{dataset} {metric}, {trial}: {len(both)} projects both forecast, of {len(runs['as it is']['projects'])} tested")
    for k, v in got.items():
        ps = [v[p] for p in both]
        say(f"  {k}: {len(v)} forecast; on both, typical error {typical([(p['actual'], p['model'][0.5]) for p in ps]):.0%},"
            f" over at r 0.8 {sum(beyond(p['actual'], p['model'][0.8]) for p in ps) / len(ps):.2f}")
    miss = lambda k, p: error(got[k][p]["actual"], got[k][p]["model"][0.5])
    won = sum(miss(trial, p) < miss("as it is", p) for p in both)
    lost = sum(miss(trial, p) > miss("as it is", p) for p in both)
    say(f"  {trial} closer on {won}, further on {lost}, sign test p {sign_test(won, lost):.3f}")
    # the projects the trial alone forecasts, against the baseline on them (2026-12-18): what coverage it adds is worth
    new = [got[trial][p] for p in sorted(set(got[trial]) - set(got["as it is"]))
           if got[trial][p]["baseline"][0.5] is not None]
    if new:
        on = lambda k: typical([(p["actual"], p[k][0.5]) for p in new])
        won = sum(error(p["actual"], p["model"][0.5]) < error(p["actual"], p["baseline"][0.5]) for p in new)
        lost = sum(error(p["actual"], p["model"][0.5]) > error(p["actual"], p["baseline"][0.5]) for p in new)
        say(f"  the {len(new)} projects only {trial} forecasts: typical error {on('model'):.0%} against the baseline's "
            f"{on('baseline'):.0%}, over at r 0.8 {sum(beyond(p['actual'], p['model'][0.8]) for p in new) / len(new):.2f} "
            f"against {sum(beyond(p['actual'], p['baseline'][0.8]) for p in new) / len(new):.2f}; closer on {won}, "
            f"further on {lost}, sign test p {sign_test(won, lost):.3f}")
    # the steps on the records both runs forecast, so like is compared with like; a forecast of 0 against a positive
    # actual (an infinite ratio) counted apart
    each = {k: {(t["project"], t["step"]): t for t in runs[k]["step records"] if t["model"][0.5] is not None}
            for k in runs}
    common = set.intersection(*map(set, each.values()))
    moved, zero = [], {}
    for s in sorted({s for _, s in common}):
        ks = [k for k in common if k[1] == s]
        fine = [k for k in ks if all(each[r][k]["model"][0.5] > 0 or each[r][k]["actual"] == 0 for r in runs)]
        zero[s] = len(ks) - len(fine)
        if len(fine) < 10:
            continue
        a, b = (typical([(each[r][k]["actual"], each[r][k]["model"][0.5]) for k in fine]) for r in runs)
        if abs(a - b) >= 0.01:
            moved.append(f"{s} {a:.0%} to {b:.0%} ({len(fine)})")
    say(f"  steps on the {len(common)} records both forecast, moved a point or more: "
        + (", ".join(moved) if moved else "none"))
    if any(zero.values()):
        say("  forecasts of 0 against a positive actual, left out above: "
            + ", ".join(f"{s} {n}" for s, n in zero.items() if n))


def main(dataset, trial):
    with across("model-trials.txt", f"{dataset} {trial}", [d for d, *_ in RUNS]):
        run(dataset, trial, lambda s="": print(s, flush=True))


if __name__ == "__main__":
    main(*sys.argv[1:])
