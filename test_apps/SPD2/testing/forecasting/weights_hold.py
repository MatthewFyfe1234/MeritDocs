"""Whether a step's weights mean something (2026-12-20), for SNN's white box, "every weight is the effect of a descriptor".
The model's own weights (2026-12-29, a review; before, the test's own ridge fit on log time): business effects, the fit
behind a step's forecast, read for each group of like cases its projects fall in (GROUPS of them sampled at each step
with LEAST records or more), on the whole trace and on each half of the projects. The model gives no standard error, so
a weight is clear where the two halves agree in sign.

   halves     for each way of halving (at random by project; by the date of the project's first record, the earlier
              half against the later; by client, testing.trace.identification CLIENT, half of them each), the weights
              read in both halves: the share agreeing in sign (half by chance), with its 95% interval over the
              weights, and the median ratio of the second half's weight to the first's
   clear      the weights the random halves agree on: of them, the share whose two halves by date, and by client,
              both keep the whole fit's sign

   py -m testing.forecasting.weights_hold <dataset>|all     writes the dataset's section of
                                                   data/prospectingclaude/weights-hold.txt"""

import random
import statistics as st
import sys

from business.analysis.forecasting import effects, recorded_value
from simulation import across
from simulation.agent_view import units
from testing.trace.identification import CLIENT
from simulation.outcomes import PAPERWORK, first, half, load
from simulation.progress import Progress

LEAST, GROUPS = 200, 40
RUNS = {"washington": "days", "sf-buildings": "days", "taipei": "days", "scales": "duration", "moodle": "work",
        "msha": "hours", "bpic2012": "work",
        "mimic-iv-hospital": "duration", "nyc-trees": "days", "hot": "work",     # 2026-12-22
        "cincinnati-fleet": "downtime hours", "llm-training": "minutes"}           # 2026-12-23


def reader(M, metric):
    """weights(s, i, trace, memo): {input: weight} of the fit behind the metric at step s for project i's like cases,
       read from trace as the forecast reads it (the dataset's uses and combine, the metric depended on at i's own
       value); None where there is no fit."""
    from business.project import _dependence
    depends = M["G"].metrics[metric].depends
    options = dict(uses=M["uses"].get(metric), combine=M.get("combine", {}).get(metric), depends=depends)

    def weights(s, i, trace, memo):
        at = None
        if depends is not None:
            own = [r for r in M["trace"] if r.project == i and r.step == s]
            at = tuple(recorded_value(own, s, i, d) for d in _dependence(depends))
            if None in at:
                return None
            at = at[0] if len(at) == 1 else at
        got = effects(s, metric, i, trace, M["selections"], M["mu"], M["T"], at=at, memo=memo, **options)
        return None if got is None else (tuple(sorted(got["group"].items(), key=str)), got["weights"])
    return weights


def agree(pairs, rng):
    """The share of (a, b) agreeing in sign, with its 95% interval resampling the pairs."""
    share = lambda v: st.fmean(a * b > 0 for a, b in v)
    wide = sorted(share(rng.choices(pairs, k=len(pairs))) for _ in range(500))
    return share(pairs), wide[12], wide[487]


def run(dataset, say):
    metric, M = RUNS[dataset], load(dataset)
    by = {}
    for p, s, *_ in units(M, metric, field=None):
        if s not in PAPERWORK.get(dataset, ()):
            by.setdefault(s, []).append(p)
    by = {s: v for s, v in sorted(by.items()) if len(v) >= LEAST}
    started = first(M)
    cut = sorted(started.values())[len(started) // 2] if started else ""
    halves = {"random": lambda p: half(p), "date": lambda p: started.get(p, "") < cut}
    if dataset in CLIENT:
        client = CLIENT[dataset][1](M)
        names = sorted({str(client(p)) for v in by.values() for p in v})
        one = set(random.Random(0).sample(names, len(names) // 2))
        halves["client"] = lambda p: str(client(p)) in one
    traces = {(k, side): [r for r in M["trace"] if f(r.project) == side] for k, f in halves.items() for side in (1, 0)}
    memos = {k: {} for k in [None, *traces]}
    weights = reader(M, metric)
    read = []                                            # (step, group, input, whole, {split: (first, second)})
    rng = random.Random(0)
    bar = Progress(f"{dataset} steps", len(by))
    for s, ps in by.items():
        bar.step()
        seen = set()
        for i in rng.sample(ps, min(GROUPS, len(ps))):
            whole = weights(s, i, M["trace"], memos[None])
            if whole is None or whole[0] in seen or not whole[1]:
                continue
            seen.add(whole[0])
            parts = {}
            for k in halves:
                a, b = (weights(s, i, traces[k, side], memos[k, side]) for side in (1, 0))
                parts[k] = (a and a[1], b and b[1])
            for x, w in whole[1].items():
                read.append((s, whole[0], x, w, {k: (a.get(x), b.get(x)) for k, (a, b) in parts.items() if a and b}))
    say(f"{dataset} {metric}: {len(by)} steps with {LEAST}+ records, {len({(s, g) for s, g, *_ in read})} groups "
        f"fitted, {len(read)} weights")
    pairs = {k: [v[k] for *_, v in read if k in v and None not in v[k] and 0 not in v[k]] for k in halves}
    for k, v in pairs.items():
        if len(v) < 10:
            say(f"  halves by {k}: {len(v)} weights read in both, too few")
            continue
        share, lo, hi = agree(v, rng)
        say(f"  halves by {k}: {len(v)} weights read in both, {share:.0%} agree in sign ({lo:.0%} to {hi:.0%}), "
            f"the second half's {st.median(b / a for a, b in v):.0%} of the first's at the median")
    clear = [(w, v) for *_, w, v in read if "random" in v and None not in v["random"] and v["random"][0] * v["random"][1] > 0]
    kept = []
    for k in halves:
        if k == "random":
            continue
        both = [(w, v[k]) for w, v in clear if k in v and None not in v[k]]
        if both:
            kept.append(f"by {k} {st.fmean(a * w > 0 and b * w > 0 for w, (a, b) in both):.0%} of {len(both)}")
    say(f"  clear (the random halves agree): {len(clear)} of {len(pairs['random'])}"
        + (f"; both halves keep the whole fit's sign {', '.join(kept)}" if kept else ""))


def main(which):
    if which not in ("all", *RUNS):
        sys.exit(f"weights_hold: {which} is not one of {', '.join(RUNS)}")
    for dataset in RUNS:
        if which in ("all", dataset):
            with across("weights-hold.txt", dataset, list(RUNS)):
                run(dataset, lambda s="": print(s, flush=True))


if __name__ == "__main__":
    main(sys.argv[1])
