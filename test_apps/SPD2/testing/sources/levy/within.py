"""The machine shop: whether the part's type still makes a difference within orders of similar quantity. Each step's
orders in quarters of their quantity; within each quarter:

   spread      the share of the variation in log hours between types, summed over the quarters, against 1,000
               shuffles of the types within each quarter (the quantity held, the type's link to the hours broken)
   forecast    each order's hours at the step, leave-one-out, from the orders in its quarter only (the quarter as
               context): with nothing, and with the type separating them; typical error, over at r 0.8, and the
               orders where the type's forecast is the closer (sign test)

   py -m testing.sources.levy.within                    writes data/levy/prospectingclaude/category-within.txt"""

import math
import random
import statistics as st
from collections import defaultdict

import business
from business.analysis.forecasting import descriptor_values, distribution, percentile
from simulation import results
from simulation.progress import Progress
from simulation.scoring import over, sign_test, typical

QUANTITY, TYPE, LEAST = ("order", "quantity"), ("part", "type"), 40


def between(groups):
    """The share of the variation between the groups' means, within each quarter, summed over the quarters:
       groups {quarter: {type: [log hours]}}."""
    b = w = 0.0
    for by in groups.values():
        every = [y for ys in by.values() for y in ys]
        if len(every) < 2:
            continue
        m = st.mean(every)
        b += sum(len(ys) * (st.mean(ys) - m) ** 2 for ys in by.values())
        w += sum((y - m) ** 2 for y in every)
    return b / w if w else 0.0


def main():
    M = business.load_model("levy")
    S, mu, T, trace = M["selections"], M["mu"], M["T"], M["trace"]
    hours = defaultdict(float)
    for r in trace:
        if r.metric == "hours" and isinstance(r.value, (int, float)):
            hours[(r.project, r.step)] += r.value
    rng, lines = random.Random(0), []
    say = lambda s="": (print(s, flush=True), lines.append(s))
    say("The machine shop: the part's type within orders of similar quantity (quarters of each step's quantities)")
    totals = defaultdict(list)
    for s in sorted({s for _, s in hours}):
        keys = sorted(k for k in hours if k[1] == s and hours[k] > 0)
        if len(keys) < LEAST:
            continue
        D = {k: descriptor_values(s, k[0], S, mu) for k in keys}
        qty = {k: sum(v for v in D[k].get(QUANTITY, []) if isinstance(v, (int, float))) for k in keys}
        kind = {k: str(sorted(map(str, D[k].get(TYPE, [])))) for k in keys}
        cuts = [sorted(qty.values())[len(keys) * q // 4] for q in (1, 2, 3)]
        quarter = {k: sum(qty[k] > c for c in cuts) for k in keys}
        # spread
        groups = defaultdict(lambda: defaultdict(list))
        for k in keys:
            groups[quarter[k]][kind[k]].append(math.log(hours[k]))
        seen = between(groups)
        plain = defaultdict(lambda: defaultdict(list))
        for k in keys:
            plain[0][kind[k]].append(math.log(hours[k]))
        null = []
        for _ in range(1000):
            shuffled = defaultdict(lambda: defaultdict(list))
            for q, by in groups.items():
                ys = [y for v in by.values() for y in v]
                ts = [t for t, v in by.items() for _ in v]
                rng.shuffle(ts)
                for t, y in zip(ts, ys):
                    shuffled[q][t].append(y)
            null.append(between(shuffled))
        p = (sum(x >= seen for x in null) + 1) / (len(null) + 1)
        say(f"\n{s}: {len(keys)} orders, {len(set(kind.values()))} types; between types {between(plain):.1%} of the "
            f"variation, within quarters of quantity {seen:.1%} (shuffles within quarters {st.mean(null):.1%} on "
            f"average, as high {p:.3f})")
        # forecast
        bar = Progress(f"levy {s}", len(keys))
        rows = defaultdict(list)
        memo = defaultdict(dict)
        for k in keys:
            bar.step()
            ctx = lambda r, q=quarter[k]: quarter.get((r.project, r.step)) == q
            for name, uses in (("nothing", frozenset()), ("type", frozenset({TYPE}))):
                f = distribution(s, "hours", k[0], trace, S, mu, T, context=ctx, uses=uses, samples=1001,
                                 memo=memo[name])
                rows[name].append((hours[k], percentile(f, 0.5), percentile(f, 0.8)) if f else None)
        both = [(a, b) for a, b in zip(rows["nothing"], rows["type"]) if a and b]
        for name, i in (("nothing", 0), ("type", 1)):
            say(f"  forecast in its quarter, {name}: {typical([(x[i][0], x[i][1]) for x in both]):.0%} "
                f"({over([(x[i][0], x[i][2]) for x in both]):.2f} over at r 0.8)")
            totals[name] += [(x[i][0], x[i][1]) for x in both]
        wins = sum(abs(t[0] - t[1]) < abs(n[0] - n[1]) for n, t in both)
        losses = sum(abs(t[0] - t[1]) > abs(n[0] - n[1]) for n, t in both)
        totals["wins"].append((wins, losses))
        say(f"  the type's forecast closer in {wins}, nothing's in {losses} (p {sign_test(wins, losses):.3f})")
    w, l = sum(a for a, _ in totals["wins"]), sum(b for _, b in totals["wins"])
    say(f"\nEvery step: forecast in its quarter, nothing {typical(totals['nothing']):.0%}, the type "
        f"{typical(totals['type']):.0%}; the type closer in {w}, nothing in {l} (p {sign_test(w, l):.3f})")
    (results("levy") / "category-within.txt").write_text("\n".join(lines) + "\n", encoding="utf-8")


if __name__ == "__main__":
    main()
