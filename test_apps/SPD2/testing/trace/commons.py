"""The commons (2026-12-18): whether a party forecasts its own work better from everyone's records than from its own.
Each party (PARTY: Washington's agencies, the trees' boroughs, the hospital's units, the courts' judges, Taipei's and
the permits' contractors at build and frame) has a past of
its own; its later steps are forecast through the model (business distribution) three ways:

   own        from its own past projects' records alone (a context of them)
   everyone   from every party's records, the shared trace
   mixed      the two at the own share h / (h + k), h its past projects at the step (business.project mix), the
              model's weighting of a narrow context against a wider

The dates cut in half (simulation.agent_view View; random halves where the dates are shifted), the past the first
half's records ended by the cut, the second half's project steps forecast, CAP evenly spaced, those every way
forecasts; typical error and the share over at r 0.8 (0.20 right), by the party's past projects (SIZES), with the
difference from own and its 95% interval over the parties resampled. The commons pays where everyone's or the mixed
beats own, most where a party's past is small. Since 2026-12-18 the mixed against everyone's too, and the mix at other
weights (KS), so how far the pool should be trusted; intervals over fewer than 20 parties marked.

"curve" (2026-12-18, for TBP's scale): the gain as a curve in the pool's size, on the same steps in one run. At each
share of the other parties (SHARES), everyone's is the party's own records and those of that share of the others,
and of that share of the projects naming no party; DRAWS draws, each one random order of the parties whose first
share are taken, so a draw's pools are nested. Everyone's less own at each share, the mean over the draws, with its
95% interval over the parties resampled and the draws' range. "cap=<n>": n steps in place of CAP, to see how far a
result rests on the steps sampled.

"shuffled" (2026-12-21), a negative control: the pool's values dealt afresh among its records at each step, so the pool
keeps the step's level and spread but loses what ties a value to its case and its party; the party's own records stay
as they are. everyone's and the mixed from the shuffled pool beside the real ones. Where the commons gain is the
records' content, the shuffled pool's gain over own should mostly vanish; what is left is the step's level and the
mixing itself. Pass mark, fixed before the first run: the real mixed beats the shuffled mixed (its typical error lower,
the 95% interval over the parties below zero), and the shuffled mixed's gain over own is under half the real mixed's.

   py -m testing.trace.commons <dataset>|all [curve|shuffled] [cap=<n>] [metric=<m>] [by=<node.descriptor>] [backoff=<k>]
                                                                writes the dataset's section (with the variant named)
                                                                of data/prospectingclaude/commons.txt; metric another
                                                                than the outcome's (simulation.descriptors named); by,
                                                                the results split by the projects' value of it too"""

import random
import sys
import zlib

import business
from business.analysis.forecasting import distribution as forecast, percentile
from business.implementation.contexts import CONTEXT_K, mix
from simulation import across, evenly
from simulation.agent_view import View
from simulation.descriptors import named
from simulation.hooks import backed_off
from testing.diffusion.diffusion_units import UNIT
from simulation.outcomes import MEASURED, at_step, categorical, described
from simulation.progress import Progress
from simulation.scoring import interval, over, typical

CAP, SAMPLES, DRAWS = 1500, 1001, 5
SHARES = (0.1, 0.25, 0.5, 0.75)                          # the shares of the other parties in the curve's pools
SIZES = (1, 10, 50, 200)                                 # a party's past projects: 1 to 9, 10 to 49, 50 to 199, 200+
KS = (5, 20, 80, 320, 1280)                              # the mix's weights tried (2026-12-18), the model's 20 among them
PARTY = {"washington": ("agency", lambda M: at_step(M, "bid")),
         "nyc-trees": ("borough", lambda M: {p: v for p in M["selections"] if (v := described(M, p, "space.borough"))}),
         "mimic-iv-hospital": ("unit", lambda M: categorical(M, UNIT["mimic-iv-hospital"])),
         "scales": ("judge", lambda M: at_step(M, "close")),
         # the contractors, each project's at its main step (2026-12-18)
         "taipei": ("contractor", lambda M: at_step(M, "build")),
         "sf-buildings": ("contractor", lambda M: at_step(M, "frame")),
         "nyc-parks": ("borough", lambda M: {p: v for p in M["selections"] if (v := described(M, p, "borough"))}),
         # the department whose vehicle it is, as predicted (data/cincinnati-fleet/SNN.md, 2026-12-21)
         "cincinnati-fleet": ("department",
                              lambda M: {p: v for p in M["selections"] if (v := described(M, p, "department"))}),
         # the mine's operator, the agent abating its citations (2026-12-22); not HOT's mapping project, a descriptor
         # the forecast and the like cases already match on, so a pool could add nothing (as Cincinnati's department)
         "msha": ("operator", lambda M: at_step(M, "abate")),
         # the submitting organisation, as predicted (data/llm-training/SNN.md, 2026-12-22); with the hub's models
         # (2026-12-23) their uploader too
         "llm-training": ("organisation", lambda M: {**at_step(M, "upload"), **at_step(M, "train")})}


def pools(party):
    """{(share, draw): (the parties in its pool, the share of projects naming no party)}, each draw one random order of
       the parties, its pools nested."""
    names = sorted(set(party.values()), key=str)
    out = {}
    for d in range(DRAWS):
        order = names[:]
        random.Random(d).shuffle(order)
        for share in SHARES:
            out[(share, d)] = (set(order[:round(share * len(order))]), share)
    return out


def shuffled_past(past, metric, party, seed=0):
    """The past with the values of the metric's records at party-named projects dealt afresh among them, step by step
       (the negative control): each step's values kept, which record holds which drawn at random."""
    import dataclasses
    rng, by = random.Random(seed), {}
    for k, r in enumerate(past):
        if r.metric == metric and r.project in party and isinstance(r.value, (int, float)):
            by.setdefault(r.step, []).append(k)
    out = list(past)
    for s in sorted(by):
        ks = by[s]
        values = [past[k].value for k in ks]
        rng.shuffle(values)
        for k, v in zip(ks, values):
            out[k] = dataclasses.replace(past[k], value=v)
    return out


def run(dataset, say, curve=False, cap=CAP, control=False, metric=None, by=None, backoff=None):
    metric = metric or MEASURED[dataset]["metric"]       # another of the dataset's metrics (2026-12-23: the scores)
    name, of = PARTY[dataset]
    view = View(dataset, metric)
    M = view.M
    combine = M.get("combine", {}).get(metric)           # as the offer combines (2026-12-23: left out before)
    fc = backed_off(backoff)(forecast) if backoff else forecast     # backing off to k like cases (hooks.backed_off)
    like = M.get("like", {}).get(metric)                 # the like cases its forecast needs (2026-12-23)
    distribution = lambda *a, **kw: fc(*a, combine=combine, like=like, **kw)
    party = of(M)
    if control:
        fake, fake_memo = shuffled_past(view.past, metric, party), {}
    if curve:
        drawn, pooled = pools(party), {}
    past = {}                                            # (party, step): its past projects
    for r in view.past:
        if r.metric == metric and r.project in party:
            past.setdefault((party[r.project], r.step), set()).add(r.project)
    steps = {}                                           # second-half (project, step), the party known at the step
    for r in M["trace"]:
        if r.metric == metric and r.project in party and not view.first(r.project) \
                and isinstance(r.value, (int, float)) and (party[r.project], r.step) in past:
            steps[(r.project, r.step)] = steps.get((r.project, r.step), 0) + r.value
    keys = evenly(sorted(k for k, v in steps.items() if v > 0), cap)
    contexts, memo, got = {}, {}, {}
    bar = Progress(f"{dataset} {metric} by {name}", len(keys))
    S, mu, T, uses = M["selections"], M["mu"], M["T"], M["uses"].get(metric)
    for i, s in keys:
        bar.step()
        g = party[i]
        if g not in contexts:                            # one function a party, its fits kept (sampling.kept)
            contexts[g] = lambda rec, g=g: party.get(rec.project) == g
            contexts[g].kept = True
        own_c = contexts[g]
        every = distribution(s, metric, i, view.past, S, mu, T, uses=uses, memo=memo, samples=SAMPLES)
        own = distribution(s, metric, i, view.past, S, mu, T, own_c, uses=uses, memo=memo, samples=SAMPLES)
        if every is None or own is None:
            continue
        partial = {}
        for k, (others, share) in (drawn.items() if curve else ()):
            if (g, k) not in pooled:                     # its own, the drawn parties', and a share of the partyless
                pooled[(g, k)] = lambda rec, g=g, others=others, share=share: (
                    lambda q: q == g or q in others if q is not None
                    else zlib.crc32(rec.project.encode()) % 1000 < share * 1000)(party.get(rec.project))
                pooled[(g, k)].kept = True
            partial[k] = distribution(s, metric, i, view.past, S, mu, T, pooled[(g, k)], uses=uses, memo=memo,
                                      samples=SAMPLES)
        if control:                                      # the pool shuffled; the own records, as they are, mixed in
            fake_every = distribution(s, metric, i, fake, S, mu, T, uses=uses, memo=fake_memo, samples=SAMPLES)
            if fake_every is None:
                continue
            h = len(past[(g, s)])
            partial = {"shuffled": fake_every, "shuffled mixed": mix(own, fake_every, h, CONTEXT_K, f"{i}|{s}")}
        if any(f is None for f in partial.values()):
            continue
        h = len(past[(g, s)])
        both = mix(own, every, h, CONTEXT_K, f"{i}|{s}")
        got[(i, s)] = (g, h, {k: (percentile(f, 0.5), percentile(f, 0.8))
                              for k, f in (("own", own), ("everyone", every), ("mixed", both),
                                           *((f"k {k}", mix(own, every, h, k, f"{i}|{s}")) for k in KS),
                                           *partial.items())})
    if curve:
        return curved(dataset, say, metric, name, steps, got, len(keys))
    if control:
        return controlled(dataset, say, metric, name, steps, got, len(keys))
    say(f"{dataset} {metric}: each {name}'s later steps forecast from its own past, everyone's, and the two mixed; "
        f"{len(got)} of {len(keys)} steps every way forecasts, {len({v[0] for v in got.values()})} {name}s; 95% "
        f"intervals over the {name}s")
    bands = [(lo, hi) for lo, hi in zip(SIZES, SIZES[1:] + (None,))]
    groups = [("all" if lo is None else f"{lo} to {hi - 1} past projects" if hi else f"{lo}+ past projects",
               [k for k, (_, h, _) in got.items() if lo is None or (h >= lo and (hi is None or h < hi))])
              for lo, hi in [(None, None)] + bands]
    if by:                                               # the parties split by a descriptor of their projects
        values = {}                                      # (2026-12-23: the leaderboard's official providers)
        for k in got:
            values.setdefault(str(described(M, k[0], by)), []).append(k)
        groups += [(f"{by} {v}", ks) for v, ks in sorted(values.items())]
    for label, ks in groups:
        if len(ks) < 30:
            continue
        lo = None if label == "all" else 0
        err = lambda way, ks: typical([(steps[k], got[k][2][way][0]) for k in ks])
        by = {}
        for k in ks:
            by.setdefault(got[k][0], []).append(k)
        cases = list(by.values())
        cells = []
        for way, against in (("own", None), ("everyone", "own"), ("mixed", "own"), ("mixed", "everyone")):
            cell = (f"{way} {err(way, ks):.0%} (over at r 0.8 "
                    f"{over([(steps[k], got[k][2][way][1]) for k in ks]):.2f})") if against != "everyone" else "mixed"
            if against and len(cases) >= 5:
                gap = lambda cs: err(way, [k for c in cs for k in c]) - err(against, [k for c in cs for k in c])
                span = interval(cases, gap, draws=500)
                cell += (f", less {against} {100 * gap(cases):+.1f} points ({100 * span[0]:+.1f} to "
                         f"{100 * span[1]:+.1f})")
            cells.append(cell)
        say(f"  {label} ({len(ks)} steps, {len(by)} {name}s{', too few to trust the intervals' if len(by) < 20 else ''}): "
            + "; ".join(cells))
        if lo is None:                                   # the mix at other weights: k past projects to trust own half
            say("    the mix at k " + ", ".join(f"{k} {err(f'k {k}', ks):.0%}" for k in KS)
                + f" (the model's k {CONTEXT_K}; own alone is k 0, everyone's k infinite)")


def controlled(dataset, say, metric, name, steps, got, tried):
    """The negative control: each way's typical error and over at r 0.8, each less own with its 95% interval over the
       parties, the real mixed less the shuffled mixed, and the pass mark (see the module)."""
    ks = list(got)
    by = {}
    for k in ks:
        by.setdefault(got[k][0], []).append(k)
    cases = list(by.values())
    err = lambda way, ks: typical([(steps[k], got[k][2][way][0]) for k in ks])
    flat = lambda cs: [k for c in cs for k in c]
    say(f"{dataset} {metric}, the pool shuffled (a negative control): {len(ks)} of {tried} steps every way forecasts, "
        f"{len(by)} {name}s{', too few to trust the intervals' if len(by) < 20 else ''}; typical error, over at r 0.8, "
        f"less own (95% over the {name}s)")
    gaps = {}
    for way in ("own", "everyone", "mixed", "shuffled", "shuffled mixed"):
        cell = f"  {way}: {err(way, ks):.0%}, {over([(steps[k], got[k][2][way][1]) for k in ks]):.2f}"
        if way != "own":
            gap = lambda cs, way=way: err(way, flat(cs)) - err("own", flat(cs))
            gaps[way] = gap(cases)
            span = interval(cases, gap, draws=500) if len(cases) >= 5 else None
            cell += f", {100 * gaps[way]:+.1f} points" + (f" ({100 * span[0]:+.1f} to {100 * span[1]:+.1f})" if span else "")
        say(cell)
    real = lambda cs: err("mixed", flat(cs)) - err("shuffled mixed", flat(cs))
    span = interval(cases, real, draws=500) if len(cases) >= 5 else None
    say(f"  the mixed less the shuffled mixed: {100 * real(cases):+.1f} points"
        + (f" ({100 * span[0]:+.1f} to {100 * span[1]:+.1f})" if span else ""))
    passed = (span is not None and span[1] < 0 and gaps["mixed"] < 0
              and gaps["shuffled mixed"] > 0.5 * gaps["mixed"])
    say(f"  pass mark (the real mixed ahead of the shuffled, its interval below zero; the shuffled's gain under half "
        f"the real's): {'passed' if passed else 'not passed'}")


def curved(dataset, say, metric, name, steps, got, tried):
    """The curve: everyone's less own at each share, the mean over the draws."""
    ks = list(got)
    by = {}
    for k in ks:
        by.setdefault(got[k][0], []).append(k)
    cases = list(by.values())
    err = lambda way, ks: typical([(steps[k], got[k][2][way][0]) for k in ks])
    say(f"{dataset} {metric}, the pool's size: {len(ks)} of {tried} steps every pool forecasts, {len(by)} {name}s"
        f"{', too few to trust the intervals' if len(by) < 20 else ''}; own {err('own', ks):.0%}; everyone's less own "
        f"at each share of the other {name}s, the mean of {DRAWS} draws, 95% interval over the {name}s, the draws' range")
    for share in SHARES:
        gap = lambda cs, share=share: sum(err((share, d), [k for c in cs for k in c])
                                          for d in range(DRAWS)) / DRAWS - err("own", [k for c in cs for k in c])
        each = [err((share, d), ks) - err("own", ks) for d in range(DRAWS)]
        span = interval(cases, gap, draws=500) if len(cases) >= 5 else None
        say(f"  {share:.0%}: {100 * gap(cases):+.1f} points"
            + (f" ({100 * span[0]:+.1f} to {100 * span[1]:+.1f})" if span else "")
            + f", draws {100 * min(each):+.1f} to {100 * max(each):+.1f}")
    gap = lambda cs: err("everyone", [k for c in cs for k in c]) - err("own", [k for c in cs for k in c])
    span = interval(cases, gap, draws=500) if len(cases) >= 5 else None
    say(f"  all: {100 * gap(cases):+.1f} points" + (f" ({100 * span[0]:+.1f} to {100 * span[1]:+.1f})" if span else ""))


def main(which, *how):
    if which not in ("all", *PARTY):
        sys.exit(f"commons: {which} is not one of {', '.join(PARTY)}")
    curve, control = "curve" in how, "shuffled" in how
    if curve and control:
        sys.exit("commons: curve or shuffled, not both")
    cap = next((int(h.split("=", 1)[1]) for h in how if h.startswith("cap=")), CAP)
    metric = next((h.split("=", 1)[1] for h in how if h.startswith("metric=")), None)
    by = next((h.split("=", 1)[1] for h in how if h.startswith("by=")), None)
    backoff = next((int(h.split("=", 1)[1]) for h in how if h.startswith("backoff=")), None)
    variant = " ".join(x for x in ("curve" if curve else "", "shuffled" if control else "",
                                   f"cap {cap}" if cap != CAP else "", metric or "", f"by {by}" if by else "",
                                   f"backoff {backoff}" if backoff else "") if x)
    for dataset in PARTY:
        if which in ("all", dataset):
            m = metric and named(dataset, metric)
            with across("commons.txt", f"{dataset} {variant}".strip(), list(PARTY)):
                run(dataset, lambda s="": print(s, flush=True), curve, cap, control, m, by and named(dataset, by),
                    backoff)


if __name__ == "__main__":
    main(*sys.argv[1:])
