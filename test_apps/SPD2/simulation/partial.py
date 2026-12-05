"""A partial trace is useful in proportion to what it records: each project step's records dropped at random (a
step's records together, by a hash of the project and step), at increasing rates, from the past each fold forecasts
from, and the evaluation rerun (contexts off). The projects tested keep their own records, so the same projects are
scored at every rate; a past project with any step dropped is no longer whole, for the baseline.

   per rate   the whole project's typical error and share over at r 0.8, the model's on the projects it forecasts at
              every rate, so each rate is read on the same ones, the baseline's on its own, on whatever it can still
              forecast, with how many (2026-11-30; before, both on the projects both forecast, so with the past
              thinned the model was read on the baseline's few); the steps' typical error (each step's median,
              averaged over the steps weighted by their forecasts) and share over at r 0.8

   py -m simulation.partial <dataset>|all     writes the dataset's section of data/prospectingclaude/partial.txt"""

import contextlib
import dataclasses
import statistics as st
import sys
import zlib

import preparation
from simulation import across
from simulation.prospecting import evaluate
from simulation.scoring import beyond, error

RATES = (0.0, 0.5, 0.75, 0.9)
RUNS = [("levy", "hours", None), ("pharma", "hours", None), ("sf-buildings", "days", 300)]


@contextlib.contextmanager
def dropped(rate):
    """preparation.folds with each fold's past thinned, the tested projects' own records kept."""
    cut = int((1 - rate) * 1000)
    kept = lambda r: zlib.crc32(f"{r.project}|{r.step}".encode()) % 1000 < cut
    original = preparation.folds

    def thinned(M, given):
        out = []
        for f in original(M, given):
            tested = set(f.tested)
            past = [r for r in f.past if r.project in tested or kept(r)]
            lost = {r.project for r in f.past if r.project not in tested and not kept(r)}
            out.append(dataclasses.replace(f, past=past, closed=set(f.closed) - lost))
        return out

    preparation.folds = thinned
    try:
        yield
    finally:
        preparation.folds = original


def scored(projects, kind, among):
    """(typical error, share over at r 0.8, how many) of kind's forecasts on the projects among."""
    rows = [p for p in projects if p["project"] in among and p[kind].get(0.5) is not None]
    if not rows:
        return None, None, 0
    errs = sorted(error(p["actual"], p[kind][0.5]) for p in rows)
    return st.median(errs), sum(beyond(p["actual"], p[kind][0.8]) for p in rows) / len(rows), len(rows)


def run(dataset, metric, per_fold, say):
    runs = {}
    for rate in RATES:
        with dropped(rate):
            runs[rate] = evaluate(dataset, f"partial-{int(rate * 100)}-{metric}", metric, per_fold, contexts=False)
    every = set.intersection(*({p["project"] for p in e["projects"] if p["model"].get(0.5) is not None}
                               for e in runs.values()))
    pct = lambda x: "-" if x is None else f"{x:.0%}"
    two = lambda x: "-" if x is None else f"{x:.2f}"
    say(f"{dataset} {metric}: each step's records dropped at random; the model on the {len(every)} projects it "
        "forecasts at every rate, the baseline on what it can still forecast")
    for rate, e in runs.items():
        m_err, m_over, _ = scored(e["projects"], "model", every)
        b_err, b_over, b_n = scored(e["projects"], "baseline", {p["project"] for p in e["projects"]})
        steps = [v for v in e["steps"].values() if v["typical"].get("model") is not None]
        n = sum(v["n"] for v in steps)
        err = sum(v["typical"]["model"] * v["n"] for v in steps) / n if n else None
        over = sum(v["summary"][0.8]["model"] * v["n"] for v in steps if v["summary"][0.8]["model"] is not None) / n \
            if n else None
        say(f"  {int(rate * 100):>2}% dropped: model {pct(m_err)}, over r 0.8 {two(m_over)}; baseline {pct(b_err)}, "
            f"over r 0.8 {two(b_over)}, on {b_n} of {len(e['projects'])}; steps ({n} forecasts) error {pct(err)}, "
            f"over r 0.8 {two(over)}")


def main(which):
    names = [d for d, *_ in RUNS]
    for dataset, metric, per_fold in RUNS:
        if which not in ("all", dataset):
            continue
        with across("partial.txt", dataset, names):
            try:
                run(dataset, metric, per_fold, lambda s="": print(s, flush=True))
            except Exception as e:
                print(f"{dataset}: failed, {type(e).__name__}: {e}")


if __name__ == "__main__":
    main(sys.argv[1])
