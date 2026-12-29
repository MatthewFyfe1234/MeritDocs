"""Stability across years: whether what is learnt in one year band (simulation.outcomes band) forecasts the next as
well as the next forecasts itself. Each project step of a band, the model's forecast (simulation.agent_view expected)
from the previous band's records alone, and from its own band's other projects alone; scored by the median absolute
log ratio of actual to forecast, on the steps both forecast, and the share closer by the earlier band's forecast.

How much past to keep (2026-12-22, after the band before forecast worse than the band's own in Washington, the trees and
the mines): each band also forecast from the two bands before and from every band before, the three a forecaster could
make at the time, on the steps all four forecast; which is closest says whether old records help or hinder as work
changes.

   py -m testing.diffusion.band_stability <dataset>|all     writes the dataset's section of
                                                     data/prospectingclaude/band-stability.txt"""

import math
import statistics as st
import sys

from simulation import across
from simulation.agent_view import expected, units
from simulation.outcomes import MEASURED, band, first, load

# every source measured, Washington too; the year of the first record where no band is set, as for the permits
# (2026-12-22)
BANDED = list(MEASURED)


def run(dataset, say):
    M = load(dataset)
    metric = MEASURED[dataset]["metric"]
    year = first(M)
    banded = (lambda p: band(M, dataset, p)) if MEASURED[dataset].get("band") else \
        (lambda p: (year.get(p) or "")[:4] or None)
    of = {p: b for p in M["selections"] if (b := banded(p))}
    bands = sorted(set(of.values()))
    value = {(p, s): v for p, s, _, _, v in units(M, metric, field=None)}
    say(f"{dataset} {metric}: each band forecast from the band before and from its own; median |log(actual / "
        f"forecast)| on the steps both forecast")
    for i, (before, now) in enumerate(zip(bands, bands[1:])):
        keys = sorted(k for k in value if of.get(k[0]) == now)
        past = lambda bs: {**M, "trace": [r for r in M["trace"] if of.get(r.project) in bs]}
        earlier = expected(past({before}), metric, keys, f"{now} from {before}")
        own = expected(past({now}), metric, keys, f"{now} from its own")
        both = [k for k in keys if k in earlier and k in own]
        if not both:
            say(f"  {now}: no step forecast both ways")
            continue
        err = lambda f, ks=both: st.median(abs(math.log(value[k] / f[k])) for k in ks)
        closer = sum(abs(math.log(value[k] / earlier[k])) < abs(math.log(value[k] / own[k])) for k in both)
        say(f"  {now}: from {before} {err(earlier):.3f}, from its own {err(own):.3f} ({len(both)} steps); the earlier "
            f"band closer on {closer / len(both):.0%}")
        if i == 0:
            continue
        two = expected(past(set(bands[i - 1:i + 1])), metric, keys, f"{now} from the two before")
        every = expected(past(set(bands[:i + 1])), metric, keys, f"{now} from every band before")
        all4 = [k for k in both if k in two and k in every]
        if all4:
            say(f"    on the {len(all4)} steps all four forecast: the band before {err(earlier, all4):.3f}, the two "
                f"before {err(two, all4):.3f}, every band before {err(every, all4):.3f}, its own {err(own, all4):.3f}")


def main(which):
    if which not in ("all", *BANDED):
        sys.exit(f"band_stability: {which} is not one of {', '.join(BANDED)}")
    for dataset in BANDED:
        if which in ("all", dataset):
            with across("band-stability.txt", dataset, BANDED):
                run(dataset, lambda s="": print(s, flush=True))


if __name__ == "__main__":
    main(sys.argv[1])
