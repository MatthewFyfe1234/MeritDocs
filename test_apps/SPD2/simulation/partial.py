"""A partial trace is useful in proportion to what it records: each project step's records dropped at random (a
step's records together, by a hash of the project and step), at increasing rates, from the past each fold forecasts
from, and the evaluation rerun (contexts off). The projects tested keep their own records, so the same projects are
scored at every rate; a past project with any step dropped is no longer whole, for the baseline.

   per rate   projects tested whole, the whole project's typical error and share over at r 0.8; the steps' typical
              error (each step's median, averaged over the steps weighted by their forecasts) and share over at r 0.8

   py -m simulation.partial <dataset>|all     writes the dataset's section of data/prospectingclaude/partial.txt"""

import contextlib
import dataclasses
import sys
import zlib

import preparation
from simulation import across
from simulation.prospecting import evaluate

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


def run(dataset, metric, per_fold, say):
    lines = []
    for rate in RATES:
        with dropped(rate):
            e = evaluate(dataset, f"partial-{int(rate * 100)}-{metric}", metric, per_fold, contexts=False)
        steps = [v for v in e["steps"].values() if v["typical"].get("model") is not None]
        n = sum(v["n"] for v in steps)
        err = sum(v["typical"]["model"] * v["n"] for v in steps) / n if n else None
        over = sum(v["summary"][0.8]["model"] * v["n"] for v in steps if v["summary"][0.8]["model"] is not None) / n \
            if n else None
        whole, o8 = e["typical"].get("model"), e["summary"].get(0.8, {}).get("model")
        lines.append(f"  {int(rate * 100):>2}% dropped: {len(e['projects'])} projects tested whole, error "
                     f"{'-' if whole is None else f'{whole:.0%}'}, over r 0.8 {'-' if o8 is None else f'{o8:.2f}'}; "
                     f"steps ({n} forecasts) error {'-' if err is None else f'{err:.0%}'}, over r 0.8 "
                     f"{'-' if over is None else f'{over:.2f}'}")
    say(f"{dataset} {metric}: each step's records dropped at random")
    for l in lines:
        say(l)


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
