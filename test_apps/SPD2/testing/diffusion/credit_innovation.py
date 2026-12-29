"""Crediting an innovation (2026-12-18), for TBP's credited innovation: what the trace would credit restrictive
transfusion with, read from the hospital's records (testing.diffusion.transfusion: a first transfusion restrictive where the
haemoglobin before it is below THRESHOLD). Forward: each year band (simulation.outcomes band) forecast from the earlier
bands' records alone, as the paper credits gain against the forecast that held before (2026-12-18; before, the
model's leave-one-out forecast over every band, with hindsight). The first band has nothing before it, so is not read.
Over the band's first transfusions:

   time      each project step's log ratio to the forward forecast's median (business distribution, the earlier bands'
             records), the project's mean; gain, liberal less restrictive, positive where restrictive is quicker
   outcome   the outcome less its expected rate among like cases of the earlier bands (simulation.outcomes like, with
             HELD's factors where more than MIN share them, else kind and size, else all); gain, liberal less
             restrictive, positive where restrictive does better

each with its 95% interval over the projects resampled. A band is read only with SIDE or more of each, restrictive and
liberal (2026-12-18), and credited on a metric only where its interval is clear of zero, the credit the gain on each restrictive use times the uses times the taper, the share not yet adopted
in the band before; time and the outcome each credited on its own, in its own units, so a loss on one offsets a gain
on the other only once they are weighed, as the paper's score does.

   py -m testing.diffusion.credit_innovation <dataset>|all     writes the dataset's section of
                                                        data/prospectingclaude/credit-innovation.txt"""

import math
import statistics as st
import sys

from business.analysis.forecasting import distribution, percentile
from simulation import across
from simulation.agent_view import units
from simulation.outcomes import HELD, MEASURED, MIN, band, like, load, outcome
from simulation.progress import Progress
from simulation.scoring import interval
from testing.diffusion.transfusion import THRESHOLD, TRANSFUSION, restrictive

SAMPLES, SIDE = 201, 10


def gap(cases):
    a = [v for k, v in cases if k]
    b = [v for k, v in cases if not k]
    return st.mean(b) - st.mean(a) if a and b else None


def forward_time(M, dataset, ps, earlier):
    """{project: the mean log ratio of its steps to the forecast from the earlier bands' records}."""
    metric = MEASURED[dataset]["metric"]
    past = [r for r in M["trace"] if r.project in earlier]
    S, mu, T, uses = M["selections"], M["mu"], M["T"], M["uses"].get(metric)
    steps = [u for u in units(M, metric, field=None) if u[0] in ps]
    bar, memo, out = Progress(f"{dataset} forward forecasts", len(steps)), {}, {}
    for i, s, _, _, v in steps:
        bar.step()
        f = distribution(s, metric, i, past, S, mu, T, uses=uses, memo=memo, samples=SAMPLES)
        m = percentile(f, 0.5) if f else None
        if m and m > 0:
            out.setdefault(i, []).append(math.log(v / m))
    return {p: st.mean(v) for p, v in out.items()}


def forward_outcome(M, dataset, ps, earlier, out):
    """{project: its outcome less the rate among like cases of the earlier bands}."""
    groups = {}
    for p in earlier:
        if p in out:
            for held in ((True, False) if dataset in HELD else (False,)):
                groups.setdefault((held, like(M, dataset, p, held)), []).append(out[p])
    every = [out[p] for p in earlier if p in out]
    got = {}
    for p in ps:
        if p in out and every:
            g = next((g for g in (groups.get((True, like(M, dataset, p, True)), []),
                                  groups.get((False, like(M, dataset, p)), [])) if len(g) > MIN), every)
            got[p] = out[p] - sum(g) / len(g)
    return got


def run(dataset, say):
    M = load(dataset)
    used = restrictive(M, dataset)
    out = outcome(M, dataset)
    of = {p: b for p in M["selections"] if (b := band(M, dataset, p))}
    bands = sorted({of[p] for p in used if p in of})
    say(f"{dataset}: {len(used)} first transfusions, restrictive below {THRESHOLD} g/dL; each band forecast from the "
        f"earlier bands' records; gains liberal less restrictive, positive where restrictive does better; 95% "
        f"intervals; a band credited only where its interval is clear of zero")
    before, total = None, {"time": 0.0, "outcome": 0.0}
    for k, b in enumerate(bands):
        ps = {p for p in used if of.get(p) == b}
        share = sum(used[p] for p in ps) / len(ps)
        if k == 0:
            say(f"  {b}: {len(ps)} transfusions, restrictive {share:.0%}; nothing before it, not read")
            before = share
            continue
        taper, uses = 1 - before, sum(used[p] for p in ps)
        if min(uses, len(ps) - uses) < SIDE:
            say(f"  {b}: {len(ps)} transfusions, restrictive {share:.0%}, {uses} restrictive and {len(ps) - uses} "
                f"liberal; under {SIDE} on a side, not read")
            before = share
            continue
        earlier = {p for p, x in of.items() if x < b}
        cells = []
        for metric, got in (("time", forward_time(M, dataset, ps, earlier)),
                            ("outcome", forward_outcome(M, dataset, ps, earlier, out))):
            cases = [(used[p], v) for p, v in got.items()]
            g = gap(cases)
            span = interval(cases, gap) if g is not None else None
            clear = span is not None and (span[0] > 0 or span[1] < 0)
            credit = g * uses * taper if clear else 0.0
            total[metric] += credit
            cells.append(f"{metric} " + (f"{g:+.3f} ({span[0]:+.3f} to {span[1]:+.3f}), credit {credit:+.1f}"
                                         if span else "-") + f" on {len(cases)}")
        say(f"  {b}: {len(ps)} transfusions, restrictive {share:.0%}, taper {taper:.2f}, {uses} uses; "
            + "; ".join(cells))
        before = share
    say(f"  credited over the bands: time {total['time']:+.1f} (log units of the project's time, summed over the "
        f"uses), outcome {total['outcome']:+.1f} (bad outcomes avoided)")


def main(which):
    for dataset in TRANSFUSION:
        if which in ("all", dataset):
            with across("credit-innovation.txt", dataset, list(TRANSFUSION)):
                run(dataset, lambda s="": print(s, flush=True))


if __name__ == "__main__":
    main(sys.argv[1])
