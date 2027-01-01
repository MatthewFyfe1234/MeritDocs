"""Tests of claims the paper makes beyond the headline forecast, over each dataset's evaluation folds (as evaluation:
each project forecast from the past its fold allows, business.offer, contexts off). Per project it keeps each step's
forecast samples and record, the project's accumulated forecast (along paths, the dataset's operators) and its
recorded value, and the steps' total.

   correlation   steps within a project share sources, so their errors correlate and the total, summed as if
                 independent, runs over its forecast more often than single steps do: the intraclass correlation of
                 the steps' log errors within projects; the share of steps, and of projects' totals, over r 0.8
   interaction   co-selected nodes interact, so projects selecting more nodes, or a rarer combination, run over the
                 additive forecast: rank correlation of the project's log error with its distinct nodes, and with
                 how many other projects select the same set of nodes; and with its instances, where a node is
                 selected more than once (2026-12-30)
   order         order inherited from the products passed: the project's elapsed value forecast along paths (the
                 dataset's operators) against the steps' plain sum, for a metric accumulated as time
   percentiles   a percentile of a sum is not a sum of percentiles: the total read at r 0.8 from the summed
                 distributions against the sum of the steps' r 0.8 values, each against the recorded total
   warning       deviations read at the project rather than the step: with the first half of a project's steps done
                 (in the order they became ready), a flag where any of them exceeds its r 0.8 value, against a flag
                 where their sum exceeds the r 0.8 value of their summed distributions; how often each flag is
                 followed by the total exceeding its r 0.8 forecast

   py -m testing.forecasting.claims <dataset>|all|<dataset>+      writes the dataset's section of data/prospectingclaude/claims.txt"""

import math
import statistics as st
from array import array
import sys

import business
import preparation
from business.analysis.accumulation import total
from business.analysis.forecasting import level, overrun, percentile
from business.structure.derivation import derive
from simulation import across
from simulation.descriptors import RUNS
from simulation.progress import CAP, Memo, Progress, plan, records_by_project
from simulation.scoring import beyond, error, shown
from testing.checks.trust import spearman

R = 0.8
EPS = 1e-9


def collect(dataset, metric, per_fold, cap=CAP, medians=False):
    """The model, and each project's row (see report); with medians, each step's and total's samples kept as their
       median alone, for a test that reads no more, so a run over every project fits in memory."""
    M = business.load_model(dataset)
    given = preparation.settings(dataset)
    done = {}
    own = records_by_project(M["trace"])
    for i in preparation.projects(M, given):
        d = business.delivered({**M, "trace": own.get(i, [])}, i)
        if d.recorded and len(d.recorded) == len(derive(M["selections"][i], M["mu"], M["G"]).steps) and d.value:
            if metric in d.value and all(metric in v for v in d.recorded.values()):
                done[i] = (d.value[metric], {s: v[metric] for s, v in d.recorded.items()})
    ready = {}                                           # each step's start, however the records are dated
    for rec in M["trace"]:
        if rec.project in done and rec.time is not None:
            at = ready.setdefault(rec.project, {})
            at.setdefault(rec.step, preparation.began(M, rec.project, rec.step) or str(rec.time))
    nodes = {i: frozenset(x.node for x in M["selections"][i].instances.values()) for i in done}
    sets = {}
    for v in nodes.values():
        sets[v] = sets.get(v, 0) + 1
    rows = []
    planned = plan(preparation.folds(M, given), lambda i: i in done, per_fold, cap)
    bar = Progress(f"{dataset} {metric}", sum(len(c) for _, c in planned))
    memo = Memo()
    for fold, chosen in planned:
        past = {**M, "trace": fold.past}
        shared = memo.of(fold.past)
        for i in chosen:
            bar.step()
            o = business.offer(past, M["selections"], i, 0.5, memo=shared)
            path = o.samples.get(metric)
            steps = {s: o.step_samples.get(s, {}).get(metric) for s in done[i][1]}
            if not path or not all(steps.values()):
                continue
            summed = total(steps, steps)                 # the model's total over the steps, X_m(N_T-hat)
            order = sorted(done[i][1], key=lambda s: (ready.get(i, {}).get(s) or "", s))
            packed = ((lambda v: array("d", [percentile(v, 0.5)])) if medians
                      else (lambda v: array("d", v)))    # the same samples in a quarter of the memory
            rows.append({"project": i, "actual": done[i][0], "recorded": done[i][1], "path": packed(path),
                         "steps": {s: packed(v) for s, v in steps.items()}, "total": packed(summed),
                         "order": order, "nodes": len(nodes[i]), "alike": sets[nodes[i]] - 1,
                         "instances": len(M["selections"][i].instances)})
    return M, rows


def report(dataset, metric, rows, timed, say):
    say(f"{dataset} {metric}: {len(rows)} projects")
    better = business.load_model(dataset)["G"].metrics[metric].better     # which way overruns (business)
    if not rows:
        return
    # correlation
    groups = []
    for r in rows:
        g = [math.log((y + EPS) / (percentile(r["steps"][s], 0.5) + EPS)) for s, y in r["recorded"].items()
             if y > 0 and percentile(r["steps"][s], 0.5) > 0]
        if len(g) >= 2:
            groups.append(g)
    if len(groups) >= 10:
        allv = [x for g in groups for x in g]
        grand = st.mean(allv)
        k = st.mean(len(g) for g in groups)
        msb = sum(len(g) * (st.mean(g) - grand) ** 2 for g in groups) / (len(groups) - 1)
        msw = sum((x - st.mean(g)) ** 2 for g in groups for x in g) / (len(allv) - len(groups))
        icc = (msb - msw) / (msb + (k - 1) * msw) if msb + (k - 1) * msw > 0 else float("nan")
        step_over = st.mean(beyond(y, percentile(r["steps"][s], R)) for r in rows for s, y in r["recorded"].items())
        total_over = st.mean(beyond(sum(r["recorded"].values()), percentile(r["total"], R)) for r in rows)
        say(f"  correlation: intraclass correlation of the steps' log errors within projects {icc:+.2f} "
            f"({len(groups)} projects with 2+ steps); over r 0.8: steps {step_over:.2f}, totals {total_over:.2f}")
    # interaction
    pos = [r for r in rows if r["actual"] > 0 and percentile(r["path"], 0.5) > 0]   # a fit can dip below zero
    err = [math.log(r["actual"] / percentile(r["path"], 0.5)) for r in pos]
    if len({r["nodes"] for r in pos}) > 1:
        say(f"  interaction: rank correlation of the project's log error with its distinct nodes "
            f"{shown(spearman([r['nodes'] for r in pos], err))}, with how many others select the same nodes "
            f"{shown(spearman([r['alike'] for r in pos], err))}; over r 0.8 for the quarter with most nodes "
            f"{st.mean(beyond(r['actual'], percentile(r['path'], R)) for r in sorted(rows, key=lambda r: -r['nodes'])[:max(1, len(rows) // 4)]):.2f}"
            f", the rarest quarter "
            f"{st.mean(beyond(r['actual'], percentile(r['path'], R)) for r in sorted(rows, key=lambda r: r['alike'])[:max(1, len(rows) // 4)]):.2f}")
    # the selection's size (2026-12-30, data/<dataset>/testing-ideas.md, From EVIDENCE.md): its instances, where a
    # node is selected many times (the mines' violations), which distinct nodes do not count
    if len({r["instances"] for r in pos}) > 1 and any(r["instances"] != r["nodes"] for r in pos):
        say(f"  interaction, by the selection's instances: rank correlation {shown(spearman([r['instances'] for r in pos], err))}"
            f"; over r 0.8 for the quarter with most instances "
            f"{st.mean(beyond(r['actual'], percentile(r['path'], R)) for r in sorted(rows, key=lambda r: -r['instances'])[:max(1, len(rows) // 4)]):.2f}")
    # order
    if timed:
        typical = lambda f: st.median(error(r["actual"], percentile(f(r), 0.5)) for r in rows)   # 0 or less a miss
        over = lambda f: st.mean(beyond(r["actual"], percentile(f(r), R)) for r in rows)
        parallel = st.mean(sum(r["recorded"].values()) > r["actual"] * 1.01 for r in rows)
        say(f"  order: the elapsed value, along paths {typical(lambda r: r['path']):.0%} (over {over(lambda r: r['path']):.2f})"
            f" against the steps' sum {typical(lambda r: r['total']):.0%} (over {over(lambda r: r['total']):.2f}); "
            f"projects whose steps overlapped {parallel:.0%}")
    # percentiles
    tot = [sum(r["recorded"].values()) for r in rows]
    of_sum = [percentile(r["total"], R) for r in rows]
    sum_of = [sum(percentile(v, R) for v in r["steps"].values()) for r in rows]
    say(f"  percentiles: totals over the r 0.8 of the sum {st.mean(beyond(a, f) for a, f in zip(tot, of_sum)):.2f}, over the "
        f"sum of r 0.8s {st.mean(beyond(a, f) for a, f in zip(tot, sum_of)):.2f} (nominal 0.20); the sum of r 0.8s "
        f"{st.median(f / max(EPS, g) for f, g in zip(sum_of, of_sum)):.2f} times the r 0.8 of the sum (median)")
    # warning, at half the steps done and (2026-12-05) at a third, the earlier the more use
    for share, label in ((2, "half"), (3, "a third of")):
        flags = []
        for r in rows:
            k = len(r["order"]) // share
            if k < 1 or len(r["order"]) < 2:
                continue
            first = r["order"][:k]
            # the model's own reading (2026-12-07; before, summed and compared here): a step deviates where its
            # record lies beyond its forecast at the tolerated risk (business overrun, the metric's direction), and
            # a set of steps' forecast is the model's total over them, X_m(S)
            beyond_r = lambda y, f: overrun(y, percentile(f, level(R, better)), better)
            part = total(r["steps"], first)
            step_flag = any(beyond_r(r["recorded"][s], r["steps"][s]) for s in first)
            proj_flag = beyond_r(sum(r["recorded"][s] for s in first), part)
            outcome = beyond_r(sum(r["recorded"].values()), r["total"])
            past = beyond_r(sum(r["recorded"][s] for s in first), r["total"])   # the overrun already certain
            # the clean outcome (2026-12-05): the steps still to come over their own summed forecast at r, no flagged
            # step inside it, so a flag cannot contain its own outcome
            rest = r["order"][k:]
            clean = bool(rest) and beyond_r(sum(r["recorded"][s] for s in rest), total(r["steps"], rest))
            flags.append((step_flag, proj_flag, outcome, past, clean))
        if len(flags) < 10:
            continue
        base = st.mean(f[2] for f in flags)

        def cell(k, flags=flags):
            hit = [f for f in flags if f[k]]
            caught = sum(1 for f in flags if f[k] and f[2]) / max(1, sum(1 for f in flags if f[2]))
            return (f"raised {len(hit) / len(flags):.0%}, followed by an overrun {st.mean(f[2] for f in hit) if hit else float('nan'):.0%}"
                    f", catching {caught:.0%} of overruns")
        say(f"  warning, {label} the steps done ({len(flags)} projects, overruns {base:.0%}): any step over: {cell(0)}; "
            f"their sum over: {cell(1)}")
        # 2026-12-05: where the time so far is already past the whole project's r 0.8, the overrun is certain, so
        # the flag foretells nothing; the same read on the projects not yet past it
        kept = [f for f in flags if not f[3]]
        if len(kept) >= 10:
            say(f"  warning, {label} the steps done, the {len(flags) - len(kept)} already past the whole's r 0.8 left out "
                f"({len(kept)} projects, overruns {st.mean(f[2] for f in kept):.0%}): any step over: {cell(0, kept)}; "
                f"their sum over: {cell(1, kept)}")
        # the clean test: the outcome is the steps still to come over their own forecast, none of the flagged inside
        clean = [(f[0], f[1], f[4]) for f in flags]
        if len(clean) >= 10:
            base = st.mean(c[2] for c in clean)
            def follow(k):
                hit = [c for c in clean if c[k]]
                caught = sum(1 for c in clean if c[k] and c[2]) / max(1, sum(1 for c in clean if c[2]))
                return (f"raised {len(hit) / len(clean):.0%}, followed {st.mean(c[2] for c in hit) if hit else float('nan'):.0%}"
                        f", catching {caught:.0%}")
            say(f"  warning, {label} the steps done, clean: the steps still to come over their own r 0.8 ({len(clean)} "
                f"projects, {base:.0%} of them): any step over: {follow(0)}; their sum over: {follow(1)}")


def main(which):
    runs = RUNS + [("etp", "turnaround", 300)]          # the blueprint proofs, verified (2026-12-05)
    names = [d for d, *_ in runs]
    for dataset, metric, per_fold in runs:
        if dataset == "lade" or not (which in ("all", dataset) or
                                     (which.endswith("+") and names.index(dataset) >= names.index(which[:-1]))):
            continue
        with across("claims.txt", dataset, names):
            M, rows = collect(dataset, metric, per_fold)
            timed = M["operators"].get(metric) is not None and M["operators"][metric].merge is max
            report(dataset, metric, rows, timed, lambda s="": print(s, flush=True))


if __name__ == "__main__":
    main(sys.argv[1])
