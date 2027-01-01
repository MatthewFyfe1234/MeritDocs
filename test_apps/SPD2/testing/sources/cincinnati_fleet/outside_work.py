"""Outside work as a contract held by another (2026-12-30, data/cincinnati-fleet/testing-ideas.md, Contract: Outside
work as a contract held by another). The shop holds the order's job; on some orders a vendor does part of the work,
recorded only by its cost (comml_cost). The shop is the agent the trace names, so the vendor's part runs under the
shop's name: whether orders with outside work run differently from the model's forecast than the shop's own, the
contract's holder and who did the work apart.

Each order alone of its kind in its visit (so the step's records are its own), at its kind's work step: its value
against the model's forecast, leave-one-out (simulation.agent_view readings, at r 0.5 and 0.8, a forecast that knows
nothing of outside work). Within each shop and step with MIN or more orders of each, with outside work and without:
the share over r 0.8 (nominal 0.20) and the median ratio of actual to forecast, where both are above zero; the
difference, with less without, weighted by the orders with outside work, and a sign test over the cells.

   py -m testing.sources.cincinnati_fleet.outside_work cincinnati-fleet [metric]
                         writes data/cincinnati-fleet/prospectingclaude/outside-work-<metric>.txt (metric days by
                         default; labour hours, the shop's own hours, the other reading)"""

import json
import math
import statistics as st
import sys
from collections import defaultdict

import business
from importers import import_cincinnati_fleet as C
from importers.common import number
from simulation import results
from simulation.agent_view import readings
from simulation.scoring import beyond, sign_test

DATASET = "cincinnati-fleet"
MIN = 10


def orders(M):
    """{(visit, work step): (shop, outside work)} for the orders alone of their kind in a visit, with work dated."""
    print("reading the work orders", file=sys.stderr, flush=True)
    _, visits, _ = C.read()
    out = {}
    for v, rows in visits.items():
        if v not in M["selections"]:
            continue
        kinds = defaultdict(list)
        for r, steps in rows:
            kinds[C.kind(r)].append((r, steps))
        for k, mine in kinds.items():
            if len(mine) == 1 and "work" in mine[0][1]:
                r = mine[0][0]
                out[(v, C.step(k, "work"))] = (f"shop-{r['loc_work_order_loc']}", (number(r["comml_cost"]) or 0) > 0)
    return out


def main(metric="days"):
    M = business.load_model(DATASET)
    found = orders(M)
    value = defaultdict(float)
    for r in M["trace"]:
        if r.metric == metric and (r.project, r.step) in found and isinstance(r.value, (int, float)):
            value[(r.project, r.step)] += r.value
    keys = sorted(k for k in found if k in value)
    f = readings(M, metric, keys, (0.5, 0.8), f"{DATASET} {metric} outside work")
    cells = defaultdict(lambda: ([], []))                # (shop, step) -> (without, with): (over r 0.8, log ratio)
    for k in keys:
        if k in f:
            y, (m, h) = value[k], f[k]
            cells[(found[k][0], k[1])][found[k][1]].append((beyond(y, h), math.log(y / m) if y > 0 and m > 0 else None))
    lines = [f"cincinnati-fleet {metric}: orders with outside work against the shop's own, each against the model's "
             f"forecast; {sum(found[k][1] for k in keys)} with outside work of {len(keys)} orders"]
    used = [(c, a, b) for c, (a, b) in cells.items() if len(a) >= MIN and len(b) >= MIN]
    w = sum(len(b) for _, _, b in used)
    if not used:
        lines.append(f"  no shop and step with {MIN}+ of each")
    else:
        over = sum(len(b) * (st.mean(x for x, _ in b) - st.mean(x for x, _ in a)) for _, a, b in used) / w
        logs = [(st.median(x for _, x in b if x is not None) - st.median(x for _, x in a if x is not None))
                for _, a, b in used if any(x is not None for _, x in a) and any(x is not None for _, x in b)]
        up, down = sum(d > 0 for d in logs), sum(d < 0 for d in logs)
        lines.append(f"  within {len(used)} shops and steps with {MIN}+ of each ({w} with outside work): over at r 0.8, "
                     f"with less without, {over:+.3f}" + (f"; median ratio to the forecast, with against without, "
                                                          f"{math.exp(st.median(logs)):.2f} times, slower in {up} "
                                                          f"cells and quicker in {down}, p {sign_test(up, down):.3g}"
                                                          if logs else ""))
        res = json.loads((business.dataset_dir(DATASET) / "resources.json").read_text(encoding="utf-8"))
        name = {a["id"]: a.get("name", a["id"]) for a in res.get("agents", [])}
        for (shop, s), a, b in sorted(used, key=lambda u: -len(u[2])):
            lines.append(f"    {name.get(shop, shop)}, {s}: "
                         f"over at r 0.8 {st.mean(x for x, _ in b):.2f} with ({len(b)}) | "
                         f"{st.mean(x for x, _ in a):.2f} without ({len(a)})")
    text = "\n".join(lines)
    print(text, flush=True)
    (results(DATASET) / f"outside-work-{metric}.txt").write_text(text + "\n", encoding="utf-8")


if __name__ == "__main__":
    main(*[a for a in sys.argv[1:] if a != DATASET])     # the dataset named first, for the suite's folders
