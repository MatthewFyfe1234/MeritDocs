"""Descriptors on and off: each dataset's evaluation run twice, contexts off in both, once as it is and once with no
descriptor nor node count influencing any metric (uses empty for every metric, in the steps' forecasts and the
baseline's alike), scored on the projects both runs forecast: the whole project's typical error and share over at
r 0.8, and each step's against its plain median.

   py -m simulation.descriptors <dataset>|all [kinds] [metric=<m>]     writes the dataset's section of
                                    data/prospectingclaude/descriptors.txt (descriptors-kinds.txt); with another metric
                                    than the dataset's usual one, a section "<dataset> <m>" of its own (2026-11-30)
   A name's spaces may be written as underscores, as the suite splits a test's line on spaces (see named).
   py -m simulation.descriptors <dataset> without=<descriptor>[,...]     the categorical descriptors without those
                                    (see without), its section of data/prospectingclaude/descriptors-without.txt; a
                                    descriptor as its name, or as <node>.<name> where nodes share the name
   py -m simulation.descriptors <dataset> [metric=<m>] less=<descriptor>[,...]     every descriptor less those (see
                                    less), its section of data/prospectingclaude/descriptors-less.txt
   py -m simulation.descriptors <dataset> only=<descriptor>[,...][,nodes]     only those (and every node, with nodes;
                                    see only), its section of data/prospectingclaude/descriptors-only.txt
   py -m simulation.descriptors <dataset> [metric=<m>] backoff=<k> [less=<descriptor>[,...]]     every descriptor
                                    (less those), backing off to k like cases (see backoff), its section of
                                    data/prospectingclaude/descriptors-backoff.txt
   py -m simulation.descriptors <dataset> [metric=<m>] plus=<node.descriptor>[,...] [less=<descriptor>[,...]]
                                    every descriptor and those (less those; see plus), its section of
                                    data/prospectingclaude/descriptors-plus.txt
   py -m simulation.descriptors <dataset> [metric=<m>] fit=<fit>[:<option>=<value>]     every descriptor, the
                                    forecast's fit another of
                                    business.implementation.fitting's (2026-12-29, SNN.md 60: pooled), saved as
                                    descriptors-fit-<fit>-<metric>.json, its section of
                                    data/prospectingclaude/descriptors-fit.txt
   py -m simulation.descriptors <dataset> [metric=<m>] combine=<sum|mean|max|min|recipe>     every descriptor, several
                                    instances combined so wherever the dataset combines them (2026-12-29, SNN.md 66),
                                    saved as descriptors-combine-<how>-<metric>.json, its section of
                                    data/prospectingclaude/descriptors-combine.txt"""

import json
import sys
from pathlib import Path

from simulation import across
from simulation.hooks import backing_off, leaving_out, reads
from simulation.prospecting import common, evaluate, model

# (dataset, metric, projects a fold) as in the earlier runs
RUNS = [("dslib-it", "duration", None), ("dslib-construction", "duration", None), ("levy", "hours", None),
        ("pharma", "hours", None), ("hot", "work", None), ("moodle", "turnaround", 200),
        ("bpic2012", "turnaround", 300), ("scales", "duration", 300), ("sf-buildings", "days", 300),
        ("msha", "days", 300), ("wahis", "days", 300), ("lade", "minutes", 500),
        ("mimic-iv-hospital", "duration", None), ("taipei", "days", 300), ("nyc-trees", "days", 300),
        ("washington", "days", 300), ("nyc-parks", "days", None), ("cincinnati-fleet", "days", 300),
        ("llm-training", "minutes", None), ("modded-nanogpt", "minutes", None), ("ugi", "W/10", None),
        ("lb-evaluation", "minutes", 300), ("etp", "turnaround", None)]                # etp 2026-12-30


class Nothing(dict):
    """uses for every metric: nothing influences it."""
    def get(self, key, default=None):
        return frozenset()

    def __getitem__(self, key):
        return frozenset()

    def __contains__(self, key):
        return True

    def __bool__(self):                          # not read as no setting at all (uses or {})
        return True


def run(dataset, metric, per_fold):
    evaluate(dataset, f"descriptors-on-{metric}", metric, per_fold, contexts=False)
    with model(uses=Nothing()):
        evaluate(dataset, f"descriptors-off-{metric}", metric, per_fold, contexts=False)
    common(dataset, {"descriptors on": f"descriptors-on-{metric}.json",
                     "descriptors off": f"descriptors-off-{metric}.json"})


def backoff(dataset, metric, per_fold, k, names=None):
    """Every descriptor, the rarest categorical ones left out of a step's forecast until k like cases match
       (hooks.backing_off, 2026-12-23), scored beside on and off; with names, every descriptor less those (see
       less), backing off the same, scored beside the run backing off with them."""
    mine = f"descriptors-backoff{k}-{metric}"
    if not names:
        with backing_off(k):
            evaluate(dataset, mine, metric, per_fold, contexts=False)
        common(dataset, {"on": f"descriptors-on-{metric}.json", f"backoff {k}": f"{mine}.json",
                         "off": f"descriptors-off-{metric}.json"})
        return

    def change(M):
        return {**M["uses"], metric: {x for x in reads(M, metric)
                                      if not (isinstance(x, tuple) and (x[1] in names or f"{x[0]}.{x[1]}" in names))}}
    label = f"descriptors-backoff{k}-less-{'-'.join(n.replace(' ', '-') for n in names)}-{metric}"
    with leaving_out(metric, change), backing_off(k):
        evaluate(dataset, label, metric, per_fold, contexts=False)
    common(dataset, {f"backoff {k}": f"{mine}.json", f"backoff {k} less {', '.join(names)}": f"{label}.json",
                     "off": f"descriptors-off-{metric}.json"})


def plus(dataset, metric, per_fold, names, drop=None):
    """Every descriptor the metric reads and those too (2026-12-23): whether one read by no metric, such as who made a
       material (llm-training's base.owner), bears on the metric beyond what it reads; scored beside on and off. With
       drop (2026-12-29, SNN.md 57), less those, so one descriptor in place of another (see less)."""
    def change(M):
        kept = {k for k in reads(M, metric) if not (drop and isinstance(k, tuple)
                                                     and (k[1] in drop or f"{k[0]}.{k[1]}" in drop))}
        return {**M["uses"], metric: kept | {tuple(n.split(".", 1)) for n in names}}
    label = f"descriptors-plus-{'-'.join(n.replace(' ', '-') for n in names)}" + \
        (f"-less-{'-'.join(n.replace(' ', '-') for n in drop)}" if drop else "") + f"-{metric}"
    with model(uses=change):
        evaluate(dataset, label, metric, per_fold, contexts=False)
    common(dataset, {"on": f"descriptors-on-{metric}.json", f"plus {', '.join(names)}"
                     + (f" less {', '.join(drop)}" if drop else ""): f"{label}.json",
                     "off": f"descriptors-off-{metric}.json"})


def fitted_by(dataset, metric, per_fold, fit):
    """Every descriptor, the forecast's fit another (2026-12-29): whether the form of the fit, not what it reads,
       is behind a result; scored beside on and off. The fit may carry one option, <fit>:<option>=<value> (SNN.md
       61: pooled:towards=fit), saved as descriptors-fit-<fit>-<option>-<value>-<metric>.json."""
    from simulation.hooks import implementation
    name, _, option = fit.partition(":")
    settings = {"fit": name}
    if option:
        o, _, v = option.partition("=")
        settings[name] = {o: v}
    label = f"descriptors-fit-{fit.replace(':', '-').replace('=', '-')}-{metric}"
    with implementation({"fitting": settings}):
        evaluate(dataset, label, metric, per_fold, contexts=False)
    common(dataset, {"on": f"descriptors-on-{metric}.json", f"fit {fit}": f"{label}.json",
                     "off": f"descriptors-off-{metric}.json"})


def combined_by(dataset, metric, per_fold, how):
    """Every descriptor, a node's several instances combined by how (sum, mean, max or min) wherever the dataset
       combines them (2026-12-29, SNN.md 66: a merge's parents by their best), scored beside on."""
    from business import COMBINE
    from simulation.hooks import model as changed
    label = f"descriptors-combine-{how}-{metric}"
    with changed(combine=lambda M: {m: {k: COMBINE[how] for k in given} for m, given in M["combine"].items()}):
        evaluate(dataset, label, metric, per_fold, contexts=False)
    common(dataset, {"on": f"descriptors-on-{metric}.json", f"combine {how}": f"{label}.json"})


def of_kind(metric, kind):
    """uses with the metric influenced only by the descriptors of one kind: "numerical" (with the number of each
       node's instances, which scale as numbers do) or "categorical"; within those the dataset names, if any."""
    def change(M):
        kinds = {**{x.id: "numerical" for x in M["T"].nodes.values()},
                 **{(x.id, d.name): d.kind for x in M["T"].nodes.values() for d in x.descriptors}}
        return {**M["uses"], metric: {k for k in reads(M, metric) if kinds.get(k) == kind}}
    return change


def kinds(dataset, metric, per_fold):
    for kind in ("numerical", "categorical"):
        with leaving_out(metric, of_kind(metric, kind)):
            evaluate(dataset, f"descriptors-{kind}-{metric}", metric, per_fold, contexts=False)
    common(dataset, {k: f"descriptors-{k}-{metric}.json" for k in ("on", "numerical", "categorical", "off")})


def labelled(names, metric):
    return f"descriptors-categorical-without-{'-'.join(n.replace(' ', '-') for n in names)}-{metric}"


def without(dataset, metric, per_fold, names):
    """The categorical descriptors without some of them (2026-12-02): how much of their gain they carry, a
       descriptor known only in hindsight, say (mimic-iv-hospital's case type, coded at discharge). With several
       (2026-12-23), scored beside the run without all but the last, if saved, so that one descriptor alone differs
       where the first ones limit which projects are forecast (llm-training's base)."""
    kind = of_kind(metric, "categorical")

    def change(M):
        uses = kind(M)
        return {**uses, metric: {k for k in uses[metric]
                                 if not (isinstance(k, tuple) and (k[1] in names or f"{k[0]}.{k[1]}" in names))}}
    label = labelled(names, metric)
    with leaving_out(metric, change):
        evaluate(dataset, label, metric, per_fold, contexts=False)
    runs = {"categorical": f"descriptors-categorical-{metric}.json"}
    if len(names) > 1:
        runs[f"without {', '.join(names[:-1])}"] = f"{labelled(names[:-1], metric)}.json"
    common(dataset, {**runs, f"without {', '.join(names)}": f"{label}.json", "off": f"descriptors-off-{metric}.json"})
    if len(names) > 1:                                   # the last one alone differs, on the projects both forecast
        common(dataset, {k: v for k, v in runs.items() if k != "categorical"} |
               {f"without {', '.join(names)}": f"{label}.json"})


def less(dataset, metric, per_fold, names):
    """Every descriptor less some (2026-12-23): where one limits which projects are forecast, as llm-training's base,
       whether the rest forecast the projects it left out; scored beside the descriptors on and off."""
    def change(M):
        return {**M["uses"], metric: {k for k in reads(M, metric)
                                      if not (isinstance(k, tuple) and (k[1] in names or f"{k[0]}.{k[1]}" in names))}}
    label = lambda ns: f"descriptors-less-{'-'.join(n.replace(' ', '-') for n in ns)}-{metric}"
    with leaving_out(metric, change):
        evaluate(dataset, label(names), metric, per_fold, contexts=False)
    mine = {f"less {', '.join(names)}": f"{label(names)}.json"}
    common(dataset, {"on": f"descriptors-on-{metric}.json", **mine, "off": f"descriptors-off-{metric}.json"})
    common(dataset, {**mine, "off": f"descriptors-off-{metric}.json"})
    if len(names) > 1:                                   # the last one alone differs (2026-12-23: the base's score)
        common(dataset, {f"less {', '.join(names[:-1])}": f"{label(names[:-1])}.json", **mine})


def named(dataset, text):
    """A name as the suite passes it (2026-12-23): as written where the dataset has it (WAHIS's survey_out), else
       with its underscores as spaces where that is the dataset's (MATH_Lvl_5); a <node>.<name> part by part."""
    names = set()

    def walk(x):
        if isinstance(x, dict):
            names.update(v for k, v in x.items() if k in ("name", "id") and isinstance(v, str))
            for v in x.values():
                walk(v)
        elif isinstance(x, list):
            for v in x:
                walk(v)
    from business import dataset_dir
    for f in dataset_dir(dataset).glob("master_*.json"):
        walk(json.loads(f.read_text(encoding="utf-8")))

    def one(t):
        return t if t in names or t.replace("_", " ") not in names else t.replace("_", " ")
    if text in names or "." not in text:
        return one(text)
    return ".".join(one(t) for t in text.split(".", 1))


def only(dataset, metric, per_fold, names):
    """The forecast reading only the named descriptors, and with "nodes" among them every node's instances
       (2026-12-02): whether the selection adds to a descriptor that stands for it (mimic-iv-hospital's case type
       alone, against the case type and the care nodes), the selection as the reference class."""
    nodes = "nodes" in names
    wanted = [n for n in names if n != "nodes"]

    def change(M):
        keys = {(x.id, d.name) for x in M["T"].nodes.values() for d in x.descriptors if d.name in wanted}
        if nodes:
            keys |= {x.id for x in M["T"].nodes.values()}
        return {**M["uses"], metric: keys}
    label = f"descriptors-only-{'-'.join(n.replace(' ', '-') for n in names)}-{metric}"
    with leaving_out(metric, change):
        evaluate(dataset, label, metric, per_fold, contexts=False)


def main(which, split=False, metric=None, leave=None, keep=None, drop=None, k=None, add=None, fit=None, how=None):
    for dataset, usual, per_fold in RUNS:
        if which not in ("all", dataset):
            continue
        if how:
            m = named(dataset, metric) if metric else usual
            with across("descriptors-combine.txt", f"{dataset} {m} combine {how}", [d for d, *_ in RUNS]):
                combined_by(dataset, m, per_fold, how)
            continue
        if fit:
            m = named(dataset, metric) if metric else usual
            with across("descriptors-fit.txt", f"{dataset} {m} fit {fit}", [d for d, *_ in RUNS]):
                fitted_by(dataset, m, per_fold, fit)
            continue
        if add:
            m = named(dataset, metric) if metric else usual
            add = [named(dataset, n) for n in add]
            drop = drop and [named(dataset, n) for n in drop]
            with across("descriptors-plus.txt", f"{dataset} {m} plus {'+'.join(add)}"
                        + (f" less {'+'.join(drop)}" if drop else ""), [d for d, *_ in RUNS]):
                plus(dataset, m, per_fold, add, drop)
            continue
        if k:
            m = named(dataset, metric) if metric else usual
            drop = drop and [named(dataset, n) for n in drop]
            with across("descriptors-backoff.txt", f"{dataset} {m} backoff {k}"
                        + (f" less {'+'.join(drop)}" if drop else ""), [d for d, *_ in RUNS]):
                backoff(dataset, m, per_fold, k, drop)
            continue
        name = ("descriptors-only.txt" if keep else "descriptors-without.txt" if leave
                else "descriptors-less.txt" if drop else "descriptors-kinds.txt" if split else "descriptors.txt")
        m = named(dataset, metric) if metric else usual
        leave = leave and [named(dataset, n) for n in leave]
        keep = keep and [n if n == "nodes" else named(dataset, n) for n in keep]
        drop = drop and [named(dataset, n) for n in drop]
        with across(name, f"{dataset} {'+'.join(keep)}" + ("" if m == usual else f" {m}") if keep else f"{dataset} {m} without {'+'.join(leave)}" if leave
                    else f"{dataset} {m} less {'+'.join(drop)}" if drop
                    else dataset if m == usual else f"{dataset} {m}",
                    [d for d, *_ in RUNS]):
            if keep:
                only(dataset, m, per_fold, keep)
            elif leave:
                without(dataset, m, per_fold, leave)
            elif drop:
                less(dataset, m, per_fold, drop)
            else:
                (kinds if split else run)(dataset, m, per_fold)


if __name__ == "__main__":
    args = sys.argv[2:]                                  # names resolved per dataset (named)
    main(sys.argv[1], "kinds" in args, next((a.split("=", 1)[1] for a in args if a.startswith("metric=")), None),
         next((a.split("=", 1)[1].split(",") for a in args if a.startswith("without=")), None),
         next((a.split("=", 1)[1].split(",") for a in args if a.startswith("only=")), None),
         next((a.split("=", 1)[1].split(",") for a in args if a.startswith("less=")), None),
         next((int(a.split("=", 1)[1]) for a in args if a.startswith("backoff=")), None),
         next((a.split("=", 1)[1].split(",") for a in args if a.startswith("plus=")), None),
         next((a.split("=", 1)[1] for a in args if a.startswith("fit=")), None),
         next((a.split("=", 1)[1] for a in args if a.startswith("combine=")), None))
