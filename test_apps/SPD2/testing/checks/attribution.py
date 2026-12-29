"""How far a figure depends on the sample (2026-11-29): the evaluation tests an evenly spaced 500 of the projects that
qualify, so a figure may be the sample's rather than the forecast's. Nothing in data/ changes but each enquiry's
report.

   loans-every     the loans' turnaround on every application, no sample
   sample-swing    the main evaluation of the loans, the outbreaks and Moodle on the sample as drawn and on the
                   sample shifted half a step, every project tested a different one: how far a figure moves with
                   the sample alone
   dslib-hours     DSLIB IT on the total hours worked, the steps summed with no arc read (dataset.json's
                   operators left out), a target the master's paths do not touch; the model on its subsystem counts
                   and the planned work

   py -m testing.checks.attribution <enquiry>|all     writes data/prospectingclaude/attribution-<enquiry>.txt"""

import contextlib
import sys

from simulation import evaluation, hooks, progress, results
from simulation.prospecting import pct, two

ENQUIRIES = ("loans-every", "sample-swing", "dslib-hours")
SWING = {"bpic2012": ("turnaround", 300), "wahis": ("days", 300), "moodle": ("turnaround", 200)}   # as window.RUNS


@contextlib.contextmanager
def shifted():
    """The evaluation's sample (simulation.progress.plan) taken half a step on from where it is drawn: the same
       number from each fold, evenly spaced, none of them the projects first drawn."""
    original = evaluation.plan

    def plan(folds, eligible, per_fold=None, cap=progress.CAP, offset=0):     # offset unused: this is the shift
        def spaced(c, n):
            return [c[(k * len(c) + len(c) // 2) // n] for k in range(n)]
        chosen = []
        for fold in folds:
            c = [i for i in fold.tested if eligible(i)]
            chosen.append((fold, spaced(c, per_fold) if per_fold and len(c) > per_fold else c))
        pairs = [(k, i) for k, (_, c) in enumerate(chosen) for i in c]
        if cap and len(pairs) > cap:
            kept = set(spaced(pairs, cap))
            chosen = [(fold, [i for i in c if (k, i) in kept]) for k, (fold, c) in enumerate(chosen)]
        return chosen
    evaluation.plan = plan
    try:
        yield
    finally:
        evaluation.plan = original


def line(label, e):
    s = e["summary"]
    return (f"  {label}: model {pct(e['typical']['model'])}, baseline {pct(e['typical']['baseline'])}; over at r 0.8 "
            f"{two(s[0.8]['model'])} / {two(s[0.8]['baseline'])}")


def loans_every():
    e = evaluation.evaluation("bpic2012", per_fold=None, metric="turnaround", cap=None)
    return [f"The loans' turnaround on every application tested, no sample ({len(e['projects'])} applications):",
            line("every application", e)]


def sample_swing():
    lines = ["The main evaluation on two samples of the same build, every project a different one:"]
    for dataset, (metric, per_fold) in SWING.items():
        drawn = evaluation.evaluation(dataset, per_fold=per_fold, metric=metric, contexts=True)
        with shifted():
            other = evaluation.evaluation(dataset, per_fold=per_fold, metric=metric, contexts=True)
        overlap = {p["project"] for p in drawn["projects"]} & {p["project"] for p in other["projects"]}
        lines += [f"{dataset} {metric} ({len(overlap)} projects in both):", line("as drawn", drawn),
                  line("shifted", other)]
    return lines


def dslib_hours():
    with hooks.model(operators={}):
        e = evaluation.evaluation("dslib-it", metric="duration", contexts=False, cap=None)
    return [f"DSLIB IT, the total hours worked (the steps summed, no arc read), leave-one-out, "
            f"{sum(p['model'][0.5] is not None for p in e['projects'])} of {len(e['projects'])} projects forecast:",
            line("total hours", e)]


def main(which):
    for name in ENQUIRIES if which == "all" else [which]:
        text = "\n".join(globals()[name.replace("-", "_")]())
        print(text, flush=True)
        (results(None) / f"attribution-{name}.txt").write_text(text + "\n", encoding="utf-8")


if __name__ == "__main__":
    main(sys.argv[1])
