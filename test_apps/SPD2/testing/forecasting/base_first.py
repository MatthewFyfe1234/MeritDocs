"""Siblings in the model (2026-12-31, data/llm/llm-training/SNN.md 132; after 121, where the earlier siblings' shift
beat the copy, and 122, where the model did not): one score of llm-training forecast through the model with the
base's id read too (base.model, which no score reads), backing off to the dataset's like cases with the base's id let
go last, so a fine-tune's like cases are its siblings wherever any exist, and the change over the base fitted, each
weight shrunk (fit=shrunk, 62). The back-off rule is changed for this run alone (matching.let_go), not in
business/, which would leave every result out of date; if it passes, the change belongs there.

Scored against the copy, the bases' mean score: each model's |actual - forecast median| less the copy's, the median
over the models and its 95% interval.

Pass mark, fixed before its run (SNN.md 132): below the copy, its interval below zero, on 4 or more of the six scores
(each run reads one; the count across them in SNN.md).

siblings=<n> (2026-12-31, SNN.md 135, after 132 found the base let go too: most bases have under 20 fine-tunes, so
with the rest let go the like cases still fell short and the base went last): the base's id kept wherever n or more
of the step's past projects share it, the like cases then its siblings however few. Scored too on 121's set, the
fine-tunes (not merges) of one base with a sibling submitted before them, and the share of forecasts where the base
was the last left and kept is counted. Pass mark, fixed before its run: on 121's set, below the copy, its interval
below zero, on 4 or more of the six.

only=siblings (2026-12-31, after 135's first run: the usual sample held 5 of 121's 79 fine-tunes, and in all 324
forecasts where the base was the last left fewer than 2 past projects shared it, so nothing was kept): every project
of the dataset sampled, and only 121's set forecast, so their earlier siblings are in each one's past.

   py -m testing.forecasting.base_first <score> [siblings=<n>] [only=siblings]
                                    writes data/llm/llm-training/prospectingclaude/
                                    descriptors-base-first[-siblings<n>][-only]-<score>.json and base-first[...]-<score>.txt
   A name's spaces may be written as underscores (MATH_Lvl_5)."""

import json
import sys

import business
from business.implementation.fitting import matching
from simulation import evaluation as ev
from simulation import results
from simulation.descriptors import named
from simulation.hooks import implementation
from simulation.prospecting import evaluate, model
from simulation.scoring import interval, median

DATASET, LAST = "llm-training", ("base", "model")
SEEN = {"kept": 0, "let go": 0}                          # forecasts where the base was the last left (siblings=)


def let_go_last(rule, least=None):
    """The dataset's back-off rule with the base's id let go only once nothing else is left to let go; with least,
       not even then where least or more past projects share the base (None: no more is let go)."""
    def let_go(bound, shares, own):
        rest = [d for d in bound if tuple(d) != LAST]
        SEEN["calls"] = SEEN.get("calls", 0) + 1
        SEEN["base bound"] = SEEN.get("base bound", 0) + (len(rest) < len(bound))
        if rest or least is None:
            return rule(rest or bound, shares, own)
        base = next(d for d in bound if tuple(d) == LAST)
        if shares(base, tuple(sorted(own[base]))) >= least:
            SEEN["kept"] += 1
            return None
        SEEN["let go"] += 1
        return base
    return let_go


def score(rows, label):
    if len(rows) < 20:                                   # 2026-12-31: 121's set held 5 of the run's 500, and crashed it
        return False, f"  {label}: {len(rows)} models, too few"
    diffs = [a - b for a, b, _ in rows]
    ci = interval(diffs, median)
    below = ci is not None and ci[1] < 0
    return below, (f"  {label} ({len(rows)}): model {median([a for a, _, _ in rows]):.2f}, the copy "
                   f"{median([b for _, b, _ in rows]):.2f} points; less the copy {median(diffs):+.2f} ({ci[0]:+.2f} to "
                   f"{ci[1]:+.2f}), mean {sum(diffs) / len(diffs):+.2f}; closer on {sum(d < 0 for d in diffs)}, further "
                   f"on {sum(d > 0 for d in diffs)}; below the copy with its interval: {'yes' if below else 'no'}")


def earlier_sibling(M):
    """The fine-tunes (not merges) of one base with another project of that base made before them."""
    when = {}
    for r in M["trace"]:
        if r.time:
            when[r.project] = min(when.get(r.project, str(r.time)), str(r.time))
    base, kind = {}, {}
    for p, sel in M["selections"].items():
        nodes = [x.node for x in sel.instances.values()]
        bases = [x.values.get("model") for x in sel.instances.values() if x.node == "base"]
        if len(bases) == 1 and "finetuning" in nodes and "merge" not in nodes:
            base[p] = bases[0]
    by = {}
    for p, b in base.items():
        by.setdefault(b, []).append(when.get(p, "9999"))
    return {p for p, b in base.items() if any(t < when.get(p, "9999") for t in by[b])}


def main(metric, least=None, only=False):
    tag = f"{f'-siblings{least}' if least else ''}{'-only' if only else ''}"
    name = f"descriptors-base-first{tag}-{metric}"
    rule, plan = matching.let_go, ev.plan
    matching.let_go = let_go_last(rule, least)
    if only:                                             # 121's set alone forecast, every project in the past
        sib = earlier_sibling(business.load_model(DATASET))
        ev.SAMPLE = ""
        ev.plan = lambda folds, keep, per_fold, cap, offset: plan(folds, lambda i: keep(i) and i in sib, per_fold,
                                                                  None, offset)
    try:
        with model(uses=lambda M: {**M["uses"], metric: set(M["uses"][metric]) | {LAST}}), \
                implementation({"fitting": {"fit": "shrunk"}}):
            evaluate(DATASET, name, metric, None, contexts=False)
    finally:
        matching.let_go, ev.plan, ev.SAMPLE = rule, plan, None
    M = business.load_model(DATASET)
    saved = json.loads((results(DATASET) / f"{name}.json").read_text(encoding="utf-8"))["projects"]
    rows = []
    for p in saved:
        if not isinstance(p.get("actual"), (int, float)) or (p.get("model") or {}).get("0.5") is None:
            continue
        bases = [x.values.get(metric) for x in M["selections"][p["project"]].instances.values() if x.node == "base"]
        if bases and all(isinstance(v, (int, float)) for v in bases):
            copy = sum(bases) / len(bases)
            rows.append((abs(p["actual"] - p["model"]["0.5"]), abs(p["actual"] - copy), p["project"]))
    lines = [f"{DATASET} {metric}, the base's id read and let go last"
             + (f", kept where {least} or more past projects share it" if least else "")
             + ", the change fitted each weight shrunk"]
    below, line = score(rows, "the models whose bases all carry the score")
    lines.append(line)
    if least:
        sib = earlier_sibling(M)
        below, line = score([r for r in rows if r[2] in sib], "121's set, fine-tunes with an earlier sibling")
        lines.append(line)
        lines.append(f"  the back-off called {SEEN.get('calls', 0)} times, the base among those it could let go in "
                     f"{SEEN.get('base bound', 0)}; the base the last left in {SEEN['kept'] + SEEN['let go']}: kept in "
                     f"{SEEN['kept']}, let go in {SEEN['let go']}")
    lines.append(f"  pass mark below the copy, its interval below zero{' on 121’s set' if least else ''}: "
                 f"{'yes' if below else 'no'}")
    text = "\n".join(lines) + "\n"
    print(text, flush=True)
    (results(DATASET) / f"base-first{tag}-{metric.replace(' ', '_')}.txt").write_text(text, encoding="utf-8")


if __name__ == "__main__":
    least = next((int(a.split("=", 1)[1]) for a in sys.argv[2:] if a.startswith("siblings=")), None)
    main(named(DATASET, sys.argv[1]), least, "only=siblings" in sys.argv[2:])
