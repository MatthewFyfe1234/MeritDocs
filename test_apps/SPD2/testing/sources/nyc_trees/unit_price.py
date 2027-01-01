"""The bid as the contract's term (2026-12-30, data/nyc-trees/testing-ideas.md, The bid as the term, and above, Unit
prices): the same line item is priced differently by contract, a street tree of 2.5 to 3 inches planted at several
times the price on one contract as on another. Whether a dearer contract delivers better (its planted trees lost less
often within three years) or sooner (its planting quicker against the model's forecast), or neither.

Each planting contract's price: the median unit price of its line items planting a procured 2.5 to 3 inch tree, over
the whole of contract-work.csv (ITEM). Its delivery, from the sample's records at Plant, the contract its agent: the
share of its trees lost ("tree lost", importers.import_nyc_trees), and its planting's days against the model's
forecast, leave-one-out (simulation.agent_view readings), the median log ratio. Prices rise over the years, so each
contract's price is read against the median of the contracts whose first planting in the records was the same year.
For contracts with MIN or more trees: the rank correlation of that price with the loss share and with the days' ratio.

   py -m testing.sources.nyc_trees.unit_price nyc-trees     writes data/nyc-trees/prospectingclaude/unit-price.txt"""

import csv
import math
import re
import statistics as st
import sys
from collections import defaultdict

import business
from importers import import_nyc_trees as T
from simulation import results
from simulation.agent_view import readings
from simulation.scoring import spearman

DATASET = "nyc-trees"
ITEM = re.compile(r"^PLANT.*PROCURED.*2\.5\D+3(\.0)? INCH")
MIN = 20                                                 # trees a contract needs in the sample


def prices():
    """{contract: median unit price of its 2.5 to 3 inch tree planting}, from the source."""
    print("reading contract-work.csv", file=sys.stderr, flush=True)
    found = defaultdict(list)
    with open(T.SOURCE / "contract-work.csv", encoding="utf-8", newline="") as fh:
        for r in csv.DictReader(fh):
            if ITEM.match(r["line_item_description"] or ""):
                try:
                    found[r["contract_number"]].append(float(r["unit_price"]))
                except (TypeError, ValueError):
                    continue
    return {c: st.median(v) for c, v in found.items() if v}


def main():
    M = business.load_model(DATASET)
    price = prices()
    lost, days, first = defaultdict(list), defaultdict(list), {}
    for r in M["trace"]:
        if r.step != "plant" or not r.agents or len(r.agents) != 1:
            continue
        c = next(iter(r.agents))
        if c not in price:
            continue
        if r.metric == "tree lost":
            lost[c].append(r.value)
        elif r.metric == "days" and isinstance(r.value, (int, float)) and r.value > 0:
            days[c].append((r.project, r.value))
            year = str(r.time)[:4]
            first[c] = min(first.get(c, year), year)
    f = readings(M, "days", sorted({(p, "plant") for v in days.values() for p, _ in v}), (0.5,),
                 f"{DATASET} expected days")
    kept = [c for c in lost if len(lost[c]) >= MIN and c in first]
    by_year = defaultdict(list)
    for c in kept:
        by_year[first[c]].append(math.log(price[c]))
    rel = {c: math.log(price[c]) - st.median(by_year[first[c]]) for c in kept}
    loss = {c: sum(lost[c]) / len(lost[c]) for c in kept}
    ok = lambda p: (p, "plant") in f and f[(p, "plant")][0] > 0
    ratio = {c: st.median(math.log(y / f[(p, "plant")][0]) for p, y in days[c] if ok(p))
             for c in kept if any(ok(p) for p, _ in days[c])}
    lines = []
    say = lambda x="": (print(x, flush=True), lines.append(x))
    say(f"nyc-trees: {len(price)} contracts priced for a 2.5 to 3 inch street tree (median unit price "
        f"{st.median(price.values()):.0f}, from {min(price.values()):.0f} to {max(price.values()):.0f}); {len(kept)} "
        f"with {MIN}+ trees planted in the sample")
    if len(kept) < 8:
        say("  too few contracts to read")
    else:
        rho = spearman([rel[c] for c in kept], [loss[c] for c in kept])
        say(f"  price (against its first year's median) and the share of trees lost within three years: rank "
            f"correlation {'-' if rho is None else f'{rho:+.2f}'} over {len(kept)} contracts (below 0, dearer "
            "contracts lose fewer)")
        both = [c for c in kept if c in ratio]
        rho = spearman([rel[c] for c in both], [ratio[c] for c in both]) if len(both) >= 8 else None
        say(f"  price and the planting's days against the forecast (median ratio): rank correlation "
            f"{'-' if rho is None else f'{rho:+.2f}'} over {len(both)} contracts (below 0, dearer contracts quicker)")
        # within the borough (2026-12-30, after dearer contracts ran slower, +0.49, the dear ones mostly the MG
        # contracts): the price against the median of the contracts of its first year and its contract number's
        # first letter, the borough as the codes read it, on the groups of two or more
        group = defaultdict(list)
        for c in kept:
            group[(first[c], c[:1])].append(math.log(price[c]))
        local = {c: math.log(price[c]) - st.median(group[(first[c], c[:1])]) for c in kept
                 if len(group[(first[c], c[:1])]) >= 2}
        have = [c for c in local]
        rho = spearman([local[c] for c in have], [loss[c] for c in have]) if len(have) >= 8 else None
        say(f"  within the borough and year ({len(have)} contracts in groups of two or more): price and the share "
            f"lost {'-' if rho is None else f'{rho:+.2f}'}")
        have = [c for c in local if c in ratio]
        rho = spearman([local[c] for c in have], [ratio[c] for c in have]) if len(have) >= 8 else None
        say(f"  within the borough and year: price and the days against the forecast "
            f"{'-' if rho is None else f'{rho:+.2f}'} over {len(have)} contracts")
        for c in sorted(kept, key=lambda c: rel[c]):
            say(f"    {c} ({first[c]}): price {price[c]:.0f}, {math.exp(rel[c]):.2f} times its year's; lost "
                f"{loss[c]:.0%} of {len(lost[c])}" + (f"; days {math.exp(ratio[c]):.2f} times the forecast"
                                                      if c in ratio else ""))
    (results(DATASET) / "unit-price.txt").write_text("\n".join(lines) + "\n", encoding="utf-8")


if __name__ == "__main__":
    main()
