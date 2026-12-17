"""Stability across years: whether what is learnt in one year band (simulation.outcomes band) forecasts the next as
well as the next forecasts itself. Each project step of a band, the model's forecast (simulation.agent_view expected)
from the previous band's records alone, and from its own band's other projects alone; scored by the median absolute
log ratio of actual to forecast, on the steps both forecast, and the share closer by the earlier band's forecast.

   py -m simulation.band_stability <dataset>|all     writes the dataset's section of
                                                     data/prospectingclaude/band-stability.txt"""

import math
import statistics as st
import sys

from simulation import across
from simulation.agent_view import expected, units
from simulation.outcomes import OUTCOMES, band, load


def run(dataset, say):
    M = load(dataset)
    metric = OUTCOMES[dataset]["metric"]
    of = {p: b for p in M["selections"] if (b := band(M, dataset, p))}
    bands = sorted(set(of.values()))
    value = {(p, s): v for p, s, _, _, v in units(M, metric, field=None)}
    say(f"{dataset} {metric}: each band forecast from the band before and from its own; median |log(actual / "
        f"forecast)| on the steps both forecast")
    for before, now in zip(bands, bands[1:]):
        keys = sorted(k for k in value if of.get(k[0]) == now)
        past = lambda b: {**M, "trace": [r for r in M["trace"] if of.get(r.project) == b]}
        earlier = expected(past(before), metric, keys, f"{now} from {before}")
        own = expected(past(now), metric, keys, f"{now} from its own")
        both = [k for k in keys if k in earlier and k in own]
        if not both:
            say(f"  {now}: no step forecast both ways")
            continue
        err = lambda f: st.median(abs(math.log(value[k] / f[k])) for k in both)
        closer = sum(abs(math.log(value[k] / earlier[k])) < abs(math.log(value[k] / own[k])) for k in both)
        say(f"  {now}: from {before} {err(earlier):.3f}, from its own {err(own):.3f} ({len(both)} steps); the earlier "
            f"band closer on {closer / len(both):.0%}")


def main(which):
    for dataset in OUTCOMES:
        if which in ("all", dataset):
            with across("band-stability.txt", dataset, list(OUTCOMES)):
                run(dataset, lambda s="": print(s, flush=True))


if __name__ == "__main__":
    main(sys.argv[1])
