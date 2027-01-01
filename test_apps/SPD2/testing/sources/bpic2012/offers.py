"""Offers re-issued (2026-12-30, data/bpic2012/testing-ideas.md, Offers re-issued). The offer is one node however many
are made (importers.import_bpic2012): offers after the first are made during the follow-up, so counted they would hand
the forecast its outcome. Read here as the selection extended by a new offer: whether a second or third offer marks an
application whose follow-up runs over its forecast.

Each application whose follow-up was done, its offers counted (O_CREATED in the source's events), the follow-up's
value against the model's forecast of it (simulation.agent_view readings, leave-one-out, at r 0.5 and 0.8, the
forecast that knows no offer count): the median ratio of actual to forecast and the share over r 0.8 (nominal 0.20),
by offers made, 1, 2, 3 or more; and the difference, two or more less one, within quarters of the amount requested,
weighted by the applications with two or more.

A caveat for the results: a later offer is made during the follow-up, so more offers lengthen it mechanically; the
reading is how far, not whether.

   py -m testing.sources.bpic2012.offers bpic2012 [metric]     writes data/bpic2012/prospectingclaude/offers-<metric>.txt
                                                      (metric turnaround by default)
   py -m testing.sources.bpic2012.offers bpic2012 chance       a further offer as a forecast (see chance),
                                                      writes offers-chance.txt"""

import math
import statistics as st
import sys
from collections import defaultdict

import business
from importers import import_bpic2012 as B
from simulation import results
from simulation.agent_view import readings
from simulation.scoring import beyond

DATASET = "bpic2012"
STEP = "offers"


def made():
    """{application: offers created}, from the source's events."""
    print("reading the event log", file=sys.stderr, flush=True)
    return {i: sum(e["concept:name"] == "O_CREATED" for e in events) for i, (_, events) in B.read_log().items()}


CHECKS = (0.0, 0.5, 1.0)                                 # elapsed, as a share of the forecast median


def chance():
    """A further offer as a forecast (2026-12-30, data/bpic2012/testing-ideas.md, From EVIDENCE.md: A further offer as
       a forecast). At each check, CHECKS of the follow-up's forecast median elapsed, the applications still in their
       follow-up with no second offer yet: the chance one comes, from the others in that state then (leave-one-out),
       its Brier score against the chance at the start. Then that chance weighting the mix: the follow-up's
       forecast read from the log ratios of actual to forecast median of the applications with one offer and with
       two or more, each kept to the values beyond the time elapsed, mixed by the chance, against the same from all
       applications unmixed; each read at r 0.8, the share over (nominal 0.20)."""
    import random
    from testing.forecasting.reforecast import bpic2012
    M = business.load_model(DATASET)
    _, second = bpic2012(M)
    second = {i: h for (i, _), h in second.items()}
    value = {}
    for r in M["trace"]:
        if r.step == STEP and r.metric == "turnaround" and isinstance(r.value, (int, float)):
            value[r.project] = value.get(r.project, 0) + r.value
    f = readings(M, "turnaround", [(i, STEP) for i in sorted(value)], (0.5, 0.8), f"{DATASET} {STEP} turnaround")
    apps = {i: (value[i], f[(i, STEP)][0], second.get(i)) for i in value if (i, STEP) in f and value[i] > 0}
    resid = {i: math.log(y / m) for i, (y, m, _) in apps.items()}
    rng = random.Random(0)
    lines = []
    say = lambda s="": (print(s, flush=True), lines.append(s))
    say(f"bpic2012 offers' follow-up: {len(apps)} applications, {sum(s is not None for *_, s in apps.values())} with a "
        f"second offer; at each check, those still running with no second offer yet")
    base = sum(s is not None for *_, s in apps.values()) / len(apps)
    for c in CHECKS:
        live = {i: (y, m, s) for i, (y, m, s) in apps.items() if y > c * m and (s is None or s > c * m)}
        hit = {i: s is not None for i, (_, _, s) in live.items()}
        n, k = len(live), sum(hit.values())
        if n - 1 < 30:
            say(f"  {c:.1f} of the median: {n}, too few")
            continue
        # the others in the same state at the same share of their own forecast, leave-one-out
        p = {i: (k - hit[i]) / (n - 1) for i in live}
        brier = st.mean((p[i] - hit[i]) ** 2 for i in live)
        brier0 = st.mean((base - hit[i]) ** 2 for i in live)
        one = [resid[i] for i in live if not hit[i]]
        more = [resid[i] for i in live if hit[i]]
        over_mix, over_all = [], []
        for i, (y, m, _) in live.items():
            e = math.log(max(c, 1e-9))                   # the log share elapsed: beyond it, the step still runs
            pools = [[r for r in g if r > e and r != resid[i]] for g in (one, more)]
            every = [r for r in one + more if r > e and r != resid[i]]
            if not all(pools) or not every:
                continue
            draws = [rng.choice(pools[rng.random() < p[i]]) for _ in range(200)]
            q_mix = sorted(draws)[int(0.8 * len(draws))]
            q_all = sorted(every)[int(0.8 * len(every))]
            over_mix.append(resid[i] > q_mix)
            over_all.append(resid[i] > q_all)
        say(f"  {c:.1f} of the median ({n}, {k} with a further offer to come): chance's Brier {brier:.3f} against "
            f"{brier0:.3f} at the start's rate; over at r 0.8, mixed by the chance {st.mean(over_mix):.3f} | "
            f"unmixed {st.mean(over_all):.3f} (n {len(over_mix)})" if over_mix else
            f"  {c:.1f} of the median ({n}): chance's Brier {brier:.3f} against {brier0:.3f}")
    (results(DATASET) / "offers-chance.txt").write_text("\n".join(lines) + "\n", encoding="utf-8")


def main(metric="turnaround"):
    if metric == "chance":
        return chance()
    M = business.load_model(DATASET)
    n = made()
    value = {}
    for r in M["trace"]:
        if r.step == STEP and r.metric == metric and isinstance(r.value, (int, float)):
            value[r.project] = value.get(r.project, 0) + r.value
    keys = [(i, STEP) for i in sorted(value) if n.get(i)]
    f = readings(M, metric, keys, (0.5, 0.8), f"{DATASET} {STEP} {metric}")
    amount = {i: v["amount"] for i, S in M["selections"].items() for v in
              [next(x.values for x in S.instances.values() if x.node == "application")]}
    rows = [(i, min(n[i], 3), value[i], *f[(i, STEP)]) for i, _ in keys
            if (i, STEP) in f and value[i] > 0 and f[(i, STEP)][0] > 0]
    lines = []
    say = lambda s="": (print(s, flush=True), lines.append(s))
    say(f"bpic2012 {metric} at the offers' follow-up, by offers made: {len(rows)} applications with a forecast")
    for k, label in ((1, "1 offer"), (2, "2 offers"), (3, "3 or more")):
        v = [x for x in rows if x[1] == k]
        if len(v) < 20:
            say(f"  {label}: {len(v)}, too few")
            continue
        ratio = math.exp(st.median(math.log(y / m) for _, _, y, m, _ in v))
        over = sum(beyond(y, h) for _, _, y, _, h in v) / len(v)
        say(f"  {label} ({len(v)}): median actual / forecast {ratio:.2f}, over at r 0.8 {over:.2f}")
    cuts = sorted(amount[i] for i, *_ in rows)
    quarter = lambda a: sum(a > cuts[len(cuts) * q // 4] for q in (1, 2, 3))
    cells = defaultdict(lambda: ([], []))
    for i, k, y, _, h in rows:
        cells[quarter(amount[i])][k >= 2].append(beyond(y, h))
    used = [(q, a, b) for q, (a, b) in cells.items() if len(a) >= 10 and len(b) >= 10]
    w = sum(len(b) for _, _, b in used)
    diff = sum(len(b) * (st.mean(b) - st.mean(a)) for _, a, b in used) / w if w else None
    say(f"  within quarters of the amount ({len(used)} with 10+ of each, {w} with two or more offers): over at r 0.8, "
        f"two or more less one, {'-' if diff is None else f'{diff:+.3f}'}")
    (results(DATASET) / f"offers-{metric}.txt").write_text("\n".join(lines) + "\n", encoding="utf-8")


if __name__ == "__main__":
    main(*[a for a in sys.argv[1:] if a != DATASET])     # the dataset named first, for the suite's folders
