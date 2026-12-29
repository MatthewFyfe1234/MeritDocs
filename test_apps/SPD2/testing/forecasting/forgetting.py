"""What keeps the network from forgetting when the work changes (2026-12-20), for SNN's "new learning leaves the old
untouched", which rests on two things: each step learning apart, and the trace keeping every record. The projects of a
dataset's commonest kind (KIND) are learnt first, then those of every other kind alone, CAP projects of each, as where
the mix of work shifts. A fifth of the first kind's projects is held out and forecast before and after, by networks
(testing.forecasting.neural, the same in every way) that

   one network, new records     every step in one, trained on from here on the new kinds' records alone
   a network a step, new records    each step its own, trained on its own new records alone
   one network, every record    trained again on both
   a network a step, every record    the same, each step its own

The ratio error on the first kind, before and after, with the 95% interval of the change over the projects; split into the
steps the new kinds also use and those they do not, which a network a step leaves alone by its make; and the error after on
the new kinds, a fifth held out too.

With "steps" (2026-12-20) the first are instead the projects using any of the rarest steps, taken while those are no more
than HALF of the projects, and the new work the rest, so that the first have steps of their own, which a network a step
leaves alone while one network does not.

   py -m testing.forecasting.forgetting <dataset>|all     writes the dataset's section of data/prospectingclaude/forgetting.txt
   py -m testing.forecasting.forgetting <dataset>|all steps     writes it in data/prospectingclaude/forgetting-steps.txt"""

import random
import sys

from simulation import across, evenly
from testing.forecasting.neural import ALONE, RARE, Inputs, Trained, values
from simulation.outcomes import described, load
from simulation.progress import Progress
from simulation.scoring import interval, ratio

CAP, HALF = 4000, 0.5
KIND = {"washington": ("days", "agency category"), "sf-buildings": ("days", "use"), "scales": ("duration", "case type"),
        "taipei": ("days", "main use"), "msha": ("hours", "commodity"), "moodle": ("work", "type"),
        "cincinnati-fleet": ("downtime hours", "department"), "llm-training": ("minutes", "model.architecture")}   # 2026-12-23; the corpus, MLPerf's alone, before the hub's


def own_steps(total):
    """({project: True where it uses one of the steps chosen}, the steps): the rarest steps, taken while the projects
       using any of them are no more than HALF."""
    uses = {}
    for p, s in total:
        uses.setdefault(s, set()).add(p)
    projects, chosen, users = {p for p, _ in total}, [], set()
    for s in sorted(uses, key=lambda s: (len(uses[s]), s)):
        if len(users | uses[s]) > HALF * len(projects):
            break
        chosen.append(s)
        users |= uses[s]
    return {p: p in users for p in sorted(projects)}, chosen


def run(dataset, say, split=None):
    (metric, name), M = KIND[dataset], load(dataset)
    total, _ = values(M["trace"], metric, M["selections"])
    if split:
        kind, chosen = own_steps(total)
        first = True
        label = (f"the projects using any of {len(chosen)} steps the rest do not ({', '.join(chosen[:6])}"
                 f"{', ...' if len(chosen) > 6 else ''})")
    else:
        kind, count = {}, {}
        for p in sorted({p for p, _ in total}):
            kind[p] = described(M, p, name)
            count[kind[p]] = count.get(kind[p], 0) + 1
        first = max((k for k in count if k is not None), key=lambda k: (count[k], str(k)))
        label = f"{name} {first}"
    sides = [evenly([p for p in kind if (kind[p] == first) is want and kind[p] is not None], CAP) for want in (True, False)]
    aside = {p for k, ps in enumerate(sides) for p in random.Random(k).sample(ps, len(ps) // 5)}
    of = [set(ps) for ps in sides]
    learn = [{k: v for k, v in total.items() if k[0] in side and k[0] not in aside} for side in of]
    at = [{}, {}]
    for j in (0, 1):
        for p, s in learn[j]:
            at[j][s] = at[j].get(s, 0) + 1
    steps = {s for s, n in at[0].items() if n >= ALONE}
    test = [sorted(k for k in total if k[0] in side and k[0] in aside and k[1] in steps) for side in of]
    say(f"{dataset} {metric}: {label} learnt first, {len(learn[0])} steps done, then the others' {len(learn[1])}; "
        f"{len(test[0])} and {len(test[1])} held out")
    if len(test[0]) < 100:
        say("  too few")
        return
    inputs = Inputs(M, metric, [*learn[0], *learn[1]], bears=True)    # one set of columns, read by every network
    mine = lambda records, s: {k: v for k, v in records.items() if k[1] == s}
    mid = lambda net, keys: {k: v[0] for k, v in net.forecast(keys).items()}
    both = test[0] + test[1]
    bar = Progress(f"{dataset} networks", 2 + 2 * len(steps))
    one = Trained(inputs, learn[0])
    told = {"one before": mid(one, both)}
    told["one network, new records"] = mid(one.more(learn[1]), both)
    bar.step()
    told["one network, every record"] = mid(Trained(inputs, {**learn[0], **learn[1]}), both)
    bar.step()
    for s in sorted(steps):
        keys = [k for k in both if k[1] == s]
        net, new = Trained(inputs, mine(learn[0], s)), mine(learn[1], s)
        told.setdefault("a step before", {}).update(mid(net, keys) if keys else {})
        # a step with few new records is trained on them all the same, as it would be in use
        told.setdefault("a network a step, new records", {}).update(
            mid(net.more(new) if len(new) >= RARE else net, keys) if keys else {})
        bar.step()
        again = Trained(inputs, {**mine(learn[0], s), **new})
        told.setdefault("a network a step, every record", {}).update(mid(again, keys) if keys else {})
        bar.step()
    by = {}
    for k in test[0]:
        by.setdefault(k[0], []).append(k)
    cases = [by[p] for p in sorted(by)]
    err = lambda way, ks: ratio([(total[k], told[way][k]) for k in ks])
    shared = {s for s in steps if at[1].get(s, 0) >= RARE}
    for way in ("one network, new records", "a network a step, new records", "one network, every record",
                "a network a step, every record"):
        was = "one before" if way.startswith("one") else "a step before"
        change = lambda cs: (lambda ks: err(way, ks) - err(was, ks) if ks else None)([k for c in cs for k in c])
        low, high = interval(cases, change, draws=500)
        line = (f"  {way}: the first kind {err(was, test[0]):.0%} off to {err(way, test[0]):.0%} ({100 * change(cases):+.1f} "
                f"points, {100 * low:+.1f} to {100 * high:+.1f})")
        for label, where in (("steps shared", shared), ("its own steps", steps - shared)):
            ks = [k for k in test[0] if k[1] in where]
            if len(ks) >= 50:
                line += f"; {label} {err(was, ks):.0%} to {err(way, ks):.0%}"
        if test[1]:
            line += f"; the new kinds {err(way, test[1]):.0%}"
        say(line)


def main(which, split=None):
    if which not in ("all", *KIND) or split not in (None, "steps"):
        sys.exit(f"forgetting: {which} is not one of {', '.join(KIND)}, or {split} is not steps")
    for dataset in KIND:
        if which in ("all", dataset):
            with across("forgetting-steps.txt" if split else "forgetting.txt", dataset, list(KIND)):
                run(dataset, lambda s="": print(s, flush=True), split)


if __name__ == "__main__":
    main(*sys.argv[1:3])
