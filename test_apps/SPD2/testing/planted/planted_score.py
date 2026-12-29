"""A planted effect read back through the forecast (2026-12-23, a review): a known number of points added to a score's
   records for the models with a chosen descriptor value, the evaluation run again on the planted trace, and each
   forecast read against the same one unplanted. Where the model reads the descriptor, the planted models' forecasts
   rise by the points planted and the others' do not; the whole-project baseline beside it. Where the model misses an
   effect it should find, the fault is in how the scores are read, not in the data.

   PLANTS, each (label, test of a project, its descriptor): a categorical one (the chat template) and a numerical one
   (the model's size, 14 billion parameters or more), each read by the metric's forecast; TIMES, for a duration, its
   own, planted as a share (points=<share> below 1, else SHARE).

   py -m testing.planted.planted_score <dataset> <metric> [points=<n>] [only=<part of a plant's label>]
                                                                      writes its section of
                                                                      data/prospectingclaude/planted-score.txt"""

import dataclasses
import sys

from simulation import across, evaluation
from simulation.descriptors import named
from simulation.hooks import model
from simulation.outcomes import described, load
from simulation.scoring import median

PLANTS = [("chat template yes", lambda M, p: described(M, p, "publication.chat template") == "yes"),
          ("14B parameters or more", lambda M, p: (described(M, p, "model.parameters") or 0) >= 14)]
POINTS = 5.0
# MLPerf's minutes (2026-12-23, a review: is it the hub's alone?): a categorical (the framework) and a numerical (512
# accelerators or more) value, the minutes raised by a share, as a duration scales, and the shift read as a share
TIMES = {"minutes": [("framework PyTorch", lambda M, p: described(M, p, "model.framework") == "PyTorch"),
                     ("512 accelerators or more", lambda M, p: (described(M, p, "model.accelerators") or 0) >= 512)]}
SHARE = 0.05


def run(dataset, metric, points, only=None):
    M = load(dataset)
    go = lambda: evaluation.evaluation(dataset, metric=metric, contexts=False, cap=None)
    plain = {p["project"]: p for p in go()["projects"]}
    times = metric in TIMES
    plants, share = TIMES.get(metric, PLANTS), points if points < 1 else SHARE
    plants = [(label, chosen) for label, chosen in plants if only is None or only in label]
    plant = (lambda v: v * (1 + share)) if times else (lambda v: v + points)
    shifted = (lambda a, b: a / b - 1) if times else (lambda a, b: a - b)
    print(f"{dataset} {metric}: " + (f"{share:+.0%} planted" if times else f"{points:+.1f} points planted") +
          " on each value in turn; the median shift of the forecast at r 0.5, planted against as recorded, " +
          ("as a share" if times else "in points"))
    for label, chosen in plants:
        hit = {p for p in M["selections"] if chosen(M, p)}
        trace = [dataclasses.replace(r, value=plant(r.value)) if r.metric == metric and r.project in hit
                 and isinstance(r.value, (int, float)) else r for r in M["trace"]]
        with model(trace=trace):
            planted = {p["project"]: p for p in go()["projects"]}
        for side in ("model", "baseline"):
            shift = {True: [], False: []}
            for k, p in planted.items():
                q = plain.get(k)
                if q and p[side].get(0.5) is not None and q[side].get(0.5):    # in memory, r a number
                    shift[k in hit].append(shifted(p[side][0.5], q[side][0.5]))
            got = lambda v: (f"{median(v):+.1%}" if times else f"{median(v):+.2f}") + f" (n {len(v)})" if v else "-"
            print(f"  {label}, {side}: the planted {got(shift[True])}, the rest {got(shift[False])}")


def main(dataset, metric, *how):
    metric = named(dataset, metric)
    points = next((float(h.split("=", 1)[1]) for h in how if h.startswith("points=")), POINTS)
    only = next((h.split("=", 1)[1].replace("_", " ") for h in how if h.startswith("only=")), None)
    with across("planted-score.txt", f"{dataset} {metric}" + (f" only {only}" if only else ""), [dataset]):
        run(dataset, metric, points, only)


if __name__ == "__main__":
    main(*sys.argv[1:])
