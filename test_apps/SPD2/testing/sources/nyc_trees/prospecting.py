"""New York tree work: exploratory tests, run through simulation.prospecting (py -m simulation.prospecting trees-...).
Each one question, on the importer's records (data/nyc-trees/RATIONALE.md): days at each step, the crews' labour hours
at their tasks, the contractors' line items with their cost and method, and two outcomes at Close order, a defect
found by a later inspection and a planted tree lost, each within three years of the work. A tree's contract is its
order's (order.contract), the crews' ids each a day's crew (SNN.md)."""

import math
import statistics as st
import zlib
from collections import defaultdict

import business
from simulation import evaluation
from simulation.prospecting import evaluate, model, pct
from simulation.scoring import spearman

DATASET = "nyc-trees"
LEAST = 20                                               # projects a group needs to be shown


def _load():
    return business.load_model(DATASET)


def _orders(M):
    """{project: {"order": values, "tree": values, "space": values, "work": [(node, values)], "defects": [values],
       "later": [(reinspection values, [defect values])]}}"""
    out = {}
    for p, S in M["selections"].items():
        o = {"order": {}, "tree": {}, "space": {}, "work": [], "defects": [], "later": []}
        later = {}
        for x in S.instances.values():
            if x.node == "order":
                o["order"] = x.values
            elif x.node == "tree":
                o["tree"] = x.values
            elif x.node == "space":
                o["space"] = x.values
            elif x.node.startswith("work-"):
                o["work"].append((x.node[5:], x.values))
            elif x.node == "defect":
                o["defects"].append(x.values)
            elif x.node == "reinspection":
                later.setdefault(x.id, [x.values, []])
            elif x.node == "later-defect":
                later.setdefault(x.parent, [{}, []])[1].append(x.values)
        o["later"] = list(later.values())
        out[p] = o
    return out


def _records(M, metric):
    """{project: {step: [(start, value, agents)]}} for the metric."""
    out = defaultdict(lambda: defaultdict(list))
    for r in M["trace"]:
        if r.metric == metric:
            out[r.project][r.step].append((str(r.time), r.value, r.agents))
    return out


def _outcome(M, metric):
    return {r.project: r.value for r in M["trace"] if r.metric == metric}


def _half(p):
    return zlib.crc32(p.encode()) % 2 == 0


def _band(x, cuts):
    return None if not isinstance(x, (int, float)) else sum(x >= c for c in cuts)


def _rate(ps, y):
    ps = [p for p in ps if p in y]
    return (sum(y[p] for p in ps) / len(ps), len(ps)) if ps else (None, 0)


def survival():
    """Planted trees lost within three years (found dead, or a removal ordered), by the planting contract, the tree's
       genus, the site and the bed's method; and whether a contract's rate holds between random halves of its trees.
       SNN: an agent's outcome effect persists, read on stable agents (contracts) whose work is dated."""
    M = _load()
    y, orders = _outcome(M, "tree lost"), _orders(M)
    print(f"{DATASET}: {len(y)} planted trees, {sum(y.values())} lost within three years ({pct(sum(y.values()) / len(y))})")
    for label, key in (("contract", lambda o: o["order"].get("contract")), ("genus", lambda o: o["tree"].get("genus")),
                       ("site", lambda o: o["space"].get("site")),
                       ("bed's method", lambda o: next((v.get("method") for s, v in o["work"] if s == "bed"), "no bed"))):
        groups = defaultdict(list)
        for p in y:
            groups[key(orders[p])].append(p)
        shown = sorted(((k, *_rate(v, y)) for k, v in groups.items() if len(v) >= LEAST), key=lambda x: -x[1])
        print(f"\nby {label}, {len(shown)} with {LEAST}+ trees: " + "; ".join(f"{k} {pct(r)} ({n})" for k, r, n in shown[:12]))
    groups = defaultdict(lambda: ([], []))
    for p in y:
        groups[orders[p]["order"].get("contract")][_half(p)].append(p)
    both = [(k, _rate(a, y)[0], _rate(b, y)[0]) for k, (a, b) in groups.items() if len(a) >= 10 and len(b) >= 10]
    if len(both) >= 5:
        print(f"\ncontracts with 10+ trees in each half: {len(both)}; their loss rates' rank correlation between "
              f"halves {spearman([a for _, a, _ in both], [b for _, _, b in both]):+.2f}")
    else:
        print(f"\ncontracts with 10+ trees in each half: {len(both)}, too few to compare halves")


def methods():
    """The line items' methods, how each spread: the share of planting orders using it by the year the order closed,
       and the boroughs and contracts using it by year; and the planted tree's loss with it against without, among
       trees of the same genus. SNN: a practice spreads, and its gain shows across its adopters."""
    M = _load()
    y, orders = _outcome(M, "tree lost"), _orders(M)
    closed = {r.project: str(r.time)[:4] for r in M["trace"] if r.step == "close" and r.metric == "days"}
    used = defaultdict(set)                              # method: projects
    for p, o in orders.items():
        for _, v in o["work"]:
            if v.get("method"):
                used[v["method"]].add(p)
    planting = {p for p, o in orders.items() if any(s == "plant" for s, _ in o["work"])}
    years = sorted({closed[p] for p in planting if p in closed})
    print(f"{DATASET}: {len(planting)} planting orders, closed {years[0]} to {years[-1]}; methods on {LEAST}+ orders, "
          f"the share of planting orders using each by year, and where:")
    for m, ps in sorted(used.items(), key=lambda kv: -len(kv[1])):
        if len(ps) < LEAST:
            continue
        share = []
        for yr in years:
            of = [p for p in planting if closed.get(p) == yr]
            share.append(f"{yr} {pct(len([p for p in of if p in ps]) / len(of)) if of else '-'}")
        spread = {yr: (len({orders[p]['space'].get('borough') for p in ps if closed.get(p) == yr}),
                       len({orders[p]['order'].get('contract') for p in ps if closed.get(p) == yr}))
                  for yr in years}
        gain = []                                        # the loss with it less without, within genus
        for g in {orders[p]["tree"].get("genus") for p in planting}:
            alike = [p for p in planting if orders[p]["tree"].get("genus") == g and p in y]
            a, b = [p for p in alike if p in ps], [p for p in alike if p not in ps]
            if len(a) >= 5 and len(b) >= 5:
                gain.append((_rate(a, y)[0] - _rate(b, y)[0], len(a)))
        g = sum(d * n for d, n in gain) / sum(n for _, n in gain) if gain else None
        print(f"  {m} ({len(ps)}): " + ", ".join(share)
              + "; boroughs and contracts by year " + ", ".join(f"{yr} {b}/{c}" for yr, (b, c) in spread.items())
              + (f"; loss with it less without, within genus, {100 * g:+.1f} points over {len(gain)} genera"
                 if g is not None else "; loss: too few alike"))


def block_single():
    """Defects found by a later inspection after block pruning, single-tree pruning and the other work, by the trunk's
       diameter. SPD and SNN: what batching costs in quality, read without a work date."""
    M = _load()
    y, orders = _outcome(M, "defect found"), _orders(M)
    kind = lambda o: ("block pruning" if o["order"].get("category") == "Block Pruning" else
                      "single-tree pruning" if o["order"].get("type") in ("Pruning", "Prune-Traffic 10 Day",
                                                                          "Prune-Traffic 20 Day", "Canopy Reduction")
                      else "other work")
    print(f"{DATASET}: {len(y)} orders with a later inspection within three years; defect found, by the work and "
          f"the trunk's diameter (under 6, 6 to 17, 18 or more inches):")
    for k in ("block pruning", "single-tree pruning", "other work"):
        ps = [p for p in y if kind(orders[p]) == k]
        cells = []
        for b, label in ((0, "under 6"), (1, "6 to 17"), (2, "18+")):
            r, n = _rate([p for p in ps if _band(orders[p]["tree"].get("diameter"), (6, 18)) == b], y)
            cells.append(f"{label} {pct(r)} ({n})")
        r, n = _rate(ps, y)
        sizes = [orders[p]["order"].get("block size") for p in ps if orders[p]["order"].get("block size")]
        print(f"  {k}: {pct(r)} ({n}); " + ", ".join(cells)
              + (f"; block size median {st.median(sizes):.0f}" if sizes else ""))
    ps = [p for p in y if kind(orders[p]) == "block pruning" and orders[p]["order"].get("block size")]
    if len(ps) >= LEAST:
        s = [orders[p]["order"]["block size"] for p in ps]
        print(f"  within block pruning, defect found against the block's size: rank correlation "
              f"{spearman(s, [y[p] for p in ps]):+.2f} ({len(ps)} orders)")


def since_work():
    """What later inspections find against the time since the work, by the kind of work: the share finding a defect,
       by years since the order closed. The feedback curve: how fast findings come back."""
    M = _load()
    orders, rec = _orders(M), _records(M, "days")
    rows = defaultdict(list)                             # (category, band): found
    for p, o in orders.items():
        since = 0.0
        later = sorted(rec[p].get("reinspect", []), key=lambda x: x[0])
        for (start, v, _), (_, found) in zip(later, o["later"]):
            since += v
            rows[(o["order"].get("category"), _band(since / 365, (1, 2, 4)))].append(bool(found))
    labels = ["under 1 year", "1 to 2", "2 to 4", "4 or more"]
    cats = sorted({c for c, _ in rows}, key=lambda c: -sum(len(rows[(c, b)]) for b in range(4)))
    print(f"{DATASET}: later inspections nobody requested, the share finding a defect by years since the work")
    for c in cats:
        cells = [f"{labels[b]} {pct(sum(rows[(c, b)]) / len(rows[(c, b)])) if rows[(c, b)] else '-'} "
                 f"({len(rows[(c, b)])})" for b in range(4)]
        print(f"  {c}: " + ", ".join(cells))


def crew_size():
    """Labour hours a task against the staff on it, by the crew's step: the median hours by staff count, and their
       rank correlation. SNN: composition, whether more hands shorten the work or only share it."""
    M = _load()
    hours = _records(M, "labour hours")
    rows = defaultdict(list)
    for p, S in M["selections"].items():               # a step's tasks in turn, as are its records; a step whose
        tasks = defaultdict(list)                        # tasks and records differ in number is passed over
        for x in sorted(S.instances.values(), key=lambda x: int(x.id.rsplit("-", 1)[1]) if "-task-" in x.id else 0):
            if "-task-" in x.id:
                tasks[x.node[5:]].append(sum(v for v in x.values.values() if isinstance(v, (int, float))))
        for s, staff in tasks.items():
            hs = [v for _, v, _ in sorted(hours[p].get(s, []), key=lambda x: x[0])]
            if len(hs) == len(staff):
                rows[s] += [(n, h) for n, h in zip(staff, hs) if n]
    print(f"{DATASET}: labour hours a task against its staff, by step")
    for s, xs in sorted(rows.items(), key=lambda kv: -len(kv[1])):
        if len(xs) < LEAST:
            continue
        by = defaultdict(list)
        for n, h in xs:
            by[min(int(n), 6)].append(h)
        print(f"  {s} ({len(xs)} tasks): rank correlation {spearman([n for n, _ in xs], [h for _, h in xs]):+.2f}; "
              + ", ".join(f"{k}{'+' if k == 6 else ''} staff {st.median(v):.2f} h ({len(v)})" for k, v in sorted(by.items())))


def risk_time():
    """The inspection's highest risk rating against the days from the order to its work (the first crew task or line
       item) and against a defect found later. The city's risk programme: is riskier work done sooner, and does the
       rating foretell what a later inspection finds?"""
    M = _load()
    orders, rec, y = _orders(M), _records(M, "days"), _outcome(M, "defect found")
    rows = []
    for p, o in orders.items():
        rating = max((d.get("risk rating") or 0 for d in o["defects"]), default=None)
        firsts = [v for s, xs in rec[p].items() if s not in ("request", "inspect", "close", "reinspect")
                  for _, v, _ in xs[:1]]
        if rating and firsts:
            rows.append((rating, min(firsts), p))
    print(f"{DATASET}: {len(rows)} orders with a risk rating and dated work")
    if rows:
        print(f"  rating against days to the first work: rank correlation "
              f"{spearman([r for r, _, _ in rows], [d for _, d, _ in rows]):+.2f}")
        for lo, hi in ((0, 5), (5, 7), (7, 9), (9, 13)):
            d = [x for r, x, _ in rows if lo <= r < hi]
            if d:
                print(f"    rating {lo} to {hi - 1}: median {st.median(d):.0f} days ({len(d)})")
    rated = [(max((d.get("risk rating") or 0 for d in o["defects"]), default=0), y[p]) for p, o in orders.items()
             if p in y and o["defects"]]
    if len(rated) >= LEAST:
        print(f"  rating against a defect found later: rank correlation {spearman(*zip(*rated)):+.2f} ({len(rated)})")


def waits():
    """The days from a request to its inspection, by the request's priority and the borough. Whether the queue is
       even across the city."""
    M = _load()
    orders, rec = _orders(M), _records(M, "days")
    req = {r.project: r for r in M["trace"] if r.step == "request" and r.metric == "days"}
    prio = {}
    for p, S in M["selections"].items():
        for x in S.instances.values():
            if x.node == "request":
                prio[p] = x.values.get("priority")
    rows = defaultdict(list)
    for p in req:
        for _, v, _ in rec[p].get("inspect", []):
            rows[(prio.get(p), orders[p]["space"].get("borough"))].append(v)
    print(f"{DATASET}: days from a request to its inspection, median (requests)")
    for pr in sorted({k[0] for k in rows}, key=str):
        cells = [f"{b} {st.median(v):.1f} ({len(v)})" for (q, b), v in sorted(rows.items(), key=lambda kv: str(kv[0]))
                 if q == pr and len(v) >= 5]
        print(f"  {pr}: " + "; ".join(cells))


def close_lag():
    """Close order's days, from the last work to the closing, by who did the work (crew, or the contract's kind) and the
       borough: where the office's lag sits."""
    M = _load()
    orders, rec = _orders(M), _records(M, "days")
    rows = defaultdict(list)
    for p, o in orders.items():
        for _, v, agents in rec[p].get("close", []):
            who = o["order"].get("contract kind") or "crew"
            rows[(who, o["space"].get("borough"))].append(v)
    print(f"{DATASET}: Close order, days from the last work (the order, where the work is untimed) to the closing, "
          f"median (orders)")
    for who in sorted({k[0] for k in rows}, key=lambda w: -sum(len(v) for k, v in rows.items() if k[0] == w)):
        cells = [f"{b} {st.median(v):.0f} ({len(v)})" for (w, b), v in sorted(rows.items(), key=lambda kv: str(kv[0]))
                 if w == who and len(v) >= LEAST]
        if cells:
            print(f"  {who}: " + "; ".join(cells))


def turnover():
    """Block pruning's contracts, one a borough and year: Close order's days and the defects found, by the quarter of
       the contract's life the order was made in. SNN: knowledge lost when the unit holding it ends, read as a
       contract learning through its life and starting again at the next."""
    M = _load()
    orders, rec, y = _orders(M), _records(M, "days"), _outcome(M, "defect found")
    made = {}
    for p, xs in rec.items():
        if "inspect" in xs:
            made[p] = min(t for t, _, _ in xs["inspect"])
    by = defaultdict(list)
    for p, o in orders.items():
        if o["order"].get("contract kind") == "BP" and p in made and rec[p].get("close"):
            by[o["order"]["contract"]].append((made[p], rec[p]["close"][0][1], p))
    rows = defaultdict(lambda: ([], []))
    for c, xs in by.items():
        if len(xs) < 4 * LEAST:
            continue
        xs.sort()
        for k, (_, d, p) in enumerate(xs):
            q = 4 * k // len(xs)
            rows[q][0].append(d)
            if p in y:
                rows[q][1].append(y[p])
    print(f"{DATASET}: block pruning contracts with {4 * LEAST}+ orders ({sum(len(v) >= 4 * LEAST for v in by.values())}),"
          f" by the quarter of the contract's orders an order falls in")
    for q in sorted(rows):
        d, f = rows[q]
        print(f"  quarter {q + 1}: Close order median {st.median(d):.0f} days ({len(d)}); defect found "
              f"{pct(sum(f) / len(f)) if f else '-'} ({len(f)})")


def constraint():
    """Whether Close order is the constraint: its share of each order's days along the process, and how much the
       orders' days would fall with it halved. SNN: the constraint read from the trace."""
    M = _load()
    rec = _records(M, "days")
    shares, saved = [], []
    for p, xs in rec.items():
        if not set(xs) - {"request", "inspect", "close", "reinspect"}:   # no timed work: Close order holds it all
            continue
        total = sum(v for s, vs in xs.items() if s != "reinspect" for _, v, _ in vs)
        close = sum(v for _, v, _ in xs.get("close", []))
        if total > 0:
            shares.append(close / total)
            saved.append(close / 2 / total)
    print(f"{DATASET}: {len(shares)} orders with timed work; Close order's share of the days, recorded steps summed "
          f"(the steps run in turn but for a few), median {pct(st.median(shares))}, quartiles "
          f"{', '.join(pct(x) for x in st.quantiles(shares, n=4))}; the share of orders where it is over half "
          f"{pct(sum(s > 0.5 for s in shares) / len(shares))}; halving it would cut an order's days a median "
          f"{pct(st.median(saved))}")


PRUNED = r"^(Block Pruning|Pruning|Prune-Traffic|Canopy Reduction)"   # the work orders that prune a tree
FAILED = r"Limb Down|Tree Down|Hanging Limb"            # a failure: a limb or the tree down, or a limb hanging
COST = (2, 5, 10, 20, 50)                               # a failure's cost in prunings, the weightings shown


def maintenance():
    """Is there a best time between prunings, and does it vary with the tree? Read from the sources, not the sample:
       every planting space, 2015 to the files' end, a decade of prunings and failures not fitting one order a project.
       A pruning: a closed order pruning the tree, dated by the work where recorded (its actual finish, else its crews'
       last task, else its contract's last line item), else its closing, which for block pruning lags the work by
       months. A failure: a limb or the tree down, or a limb hanging, from an order made after it or a request
       inspected, one a week at most. For each space, the years after each pruning until the next, the tree's removal
       (an order for it; 2026-12-18) or the files' end, at risk; failures in each year since pruning, per 1,000
       tree-years, by genus and trunk diameter, up to 12 years, as recorded and with the calendar year and the trunk
       size taken out, the three fitted together (2026-12-18; before, by each calendar year's rate, which holds the
       effect of the time since pruning too: every tree counted in 2015 was in its first year since). A year
       since is read only while its tree-years are a quarter or more of the first year's: beyond, only the earliest
       prunings reach, those never pruned again (2026-12-18).
       Then the interval T at which pruning every T years costs least, a pruning 1 and a failure c prunings:
       (1 + c F(T)) / T, F(T) the failures expected by T years; shown for several c, the weighting a query sets. Where
       the risk does not keep rising this falls with T, so a best at the longest interval read ("+") means none sooner
       pays, not that interval.
       Read with care: trees pruned often may be the troubled ones, so block pruning, a cycle the tree does not set,
       is shown apart."""
    import re
    from datetime import datetime, timedelta
    from importers.import_nyc_trees import rows
    day = lambda s: datetime.fromisoformat(s[:19]) if s else None
    note = lambda s: print(s, file=__import__("sys").stderr, flush=True)
    note("work orders")
    orders, need, undated = [], set(), {}                # (inspection, kind, when); pruned without a finish
    for oid, g, i, ty, status, made, closed, finish in rows("work-orders.csv", [
            "objectid", "globalid", "inspectionglobalid", "wotype", "wostatus", "createddate", "closeddate",
            "actualfinishdate"]):
        if re.match(PRUNED, ty) and status == "Closed" and (finish or closed):
            orders.append([i, "block" if ty == "Block Pruning" else "single", day(finish or closed)])
            if not finish:
                undated[oid] = undated[g] = orders[-1]
        elif re.search(FAILED, ty) and made:
            orders.append([i, "failure", day(made)])
        elif re.search(r"Removal", ty) and made:
            orders.append([i, "removed", day(made)])
        else:
            continue
        need.add(i)
    note("tasks and line items")                         # the work's own date, where the order has no finish
    worked = {}
    for g, done in rows("tasks.csv", ["workorderglobalid", "completeddate"]):
        if g in undated and done:
            worked[g] = max(worked.get(g, ""), done)
    for oid, when in rows("contract-work.csv", ["work_order_id", "transaction_date"]):
        if oid in undated and when[:2] in ("19", "20"):
            worked[oid] = max(worked.get(oid, ""), when)
    redated = 0
    for key, when in worked.items():
        o = undated[key]
        if day(when) < o[2]:
            o[2], redated = day(when), redated + 1
    note("service requests")
    hazards = {}
    for g, cat, ty, made in rows("service-requests.csv", ["globalid", "srcategory", "srtype", "createddate"]):
        if cat == "Hazard" and re.search(FAILED, ty) and made:
            hazards[g] = day(made)
    note("inspections")
    space, events = {}, defaultdict(list)                # space: [(when, kind)]
    for g, s, req in rows("inspections.csv", ["globalid", "plantingspaceglobalid", "servicerequestglobalid"]):
        if s and g in need:
            space[g] = s
        if s and req in hazards:
            events[s].append((hazards[req], "failure"))
    for i, kind, when in orders:
        if i in space and when:
            events[space[i]].append((when, kind))
    note("trees")
    tree = {}
    for s, genus, dbh in rows("trees.csv", ["plantingspaceglobalid", "genusspecies", "dbh"]):
        if s in events:
            try:
                tree[s] = (genus.split(" ")[0] or None, float(dbh))
            except ValueError:
                tree[s] = (genus.split(" ")[0] or None, None)
    end = max(w for es in events.values() for w, _ in es)
    YEARS = 12
    at = defaultdict(lambda: [[0.0] * YEARS, [0] * YEARS])   # group: [tree-years at risk, failures], by year since
    cal = defaultdict(lambda: [defaultdict(float) for _ in range(YEARS)])   # by year since, {(year, size): at risk}
    failed = defaultdict(lambda: [defaultdict(int) for _ in range(YEARS)])  # by year since, {(year, size): failures}
    for s, es in events.items():
        es.sort()
        prunings = [(w, k) for w, k in es if k in ("block", "single")]
        removals = [w for w, k in es if k == "removed"]
        fails, last = [], None
        for w, k in es:                                  # one failure a week at most
            if k == "failure" and (last is None or (w - last).days > 7):
                fails.append(w)
                last = w
        genus, dbh = tree.get(s, (None, None))
        band = "-" if dbh is None else "under 6" if dbh < 6 else "6 to 17" if dbh < 18 else "18 or more"
        for n, (w, k) in enumerate(prunings):
            until = min([prunings[n + 1][0] if n + 1 < len(prunings) else end] + [x for x in removals if x > w])
            span = (until - w).days / 365.25
            for g in ("all", f"{k} pruning", f"genus {genus}", f"diameter {band}", f"{k}, diameter {band}"):
                for y in range(YEARS):
                    risk = max(0.0, min(1.0, span - y))
                    at[g][0][y] += risk
                    if risk:                             # the calendar year the tree-year mostly falls in
                        cal[g][y][((w + timedelta(days=365.25 * (y + risk / 2))).year, band)] += risk
                for f in fails:
                    since = (f - w).days / 365.25
                    if 0 < since <= span and since < YEARS:
                        at[g][1][int(since)] += 1
                        failed[g][int(since)][(f.year, band)] += 1
    def together(g):
        """The group's failures fitted as tree-years x an effect of the year since pruning x one of the (calendar
           year, size), the two by turns until they settle (a Poisson fit), so neither is read with the other still
           in it: {year since: rate}, each at the group's own mix of calendar years and sizes; and the second."""
        since, stratum = [1.0] * YEARS, {}
        keys = {key for y in range(YEARS) for key in cal[g][y]}
        for _ in range(ROUNDS):
            for key in keys:
                due = sum(cal[g][y].get(key, 0.0) * since[y] for y in range(YEARS))
                stratum[key] = sum(failed[g][y].get(key, 0) for y in range(YEARS)) / due if due else 0.0
            for y in range(YEARS):
                due = sum(r * stratum[key] for key, r in cal[g][y].items())
                since[y] = sum(failed[g][y].get(key, 0) for key in cal[g][y]) / due if due else 0.0
        mix = {key: sum(cal[g][y].get(key, 0.0) for y in range(YEARS)) for key in keys}
        level = sum(mix[key] * stratum[key] for key in keys) / sum(mix.values())
        return [x * level for x in since], stratum, mix

    ROUNDS = 200
    _, stratum, mix = together("all")
    yearly = defaultdict(lambda: [0.0, 0.0])
    for key, r in mix.items():
        yearly[key[0]][0] += r * stratum[key]
        yearly[key[0]][1] += r
    least = min(stratum[key] for key in mix if mix[key] and stratum[key])
    print(f"{DATASET}: {len(events)} planting spaces with a pruning or a failure, to {end:%Y-%m-%d}; {redated:,} "
          f"prunings without a finish dated by their tasks or line items; failures per 1,000 tree-years by years since "
          f"the last pruning, as recorded and with the calendar year and trunk size taken out, fitted together (each "
          f"calendar year's effect over all trees, the years since held, the lowest (year, size) 1: "
          f"{', '.join(f'{y} {n / r / least:.1f}' for y, (n, r) in sorted(yearly.items()) if r)}), and the "
          f"interval costing least for a failure costing c prunings, on the second; \"+\" the longest read, none "
          f"sooner paying")

    def best(rate):
        out = []
        for c in COST:
            cost, cum = {}, 0.0
            for T in range(1, YEARS + 1):
                if rate[T - 1] is None:
                    break
                cum += rate[T - 1]
                cost[T] = (1 + c * cum) / T
            T = min(cost, key=cost.get) if cost else None
            out.append(f"c {c}: {'-' if T is None else f'{T}+' if T == max(cost) else T}")
        return ", ".join(out)

    shown = lambda rate: ", ".join("-" if x is None else f"{1000 * x:.0f}" for x in rate)
    for g in sorted(at, key=lambda g: (g != "all", -sum(at[g][0]))):
        risk, fails = at[g]
        if sum(risk) < 5_000:
            continue
        rate = [f / r if r >= max(200, risk[0] / 4) else None for f, r in zip(fails, risk)]
        rate = [None if any(x is None for x in rate[:k + 1]) else x for k, x in enumerate(rate)]
        taken = [None if x is None else t for x, t in zip(rate, together(g)[0])]
        print(f"  {g} ({sum(risk):,.0f} tree-years): recorded {shown(rate)}; year taken out {shown(taken)}; best "
              f"interval, years: {best(taken)}")


def _extract():
    """The importer's extract of the sources, its orders by id: what the model's records leave out."""
    import json
    return json.loads((business.DATA / DATASET / "source" / "extract.json").read_text(encoding="utf-8"))["orders"]


def _since(a, b):
    from datetime import datetime
    return (datetime.fromisoformat(b[:19]) - datetime.fromisoformat(a[:19])).total_seconds() / 86400


def limits():
    """Whether the city's limits show in the work: extreme risks dealt with within 7 days of the inspection, high ones
       within 28, moderate and low as resources allow (NYC Parks, Managing Tree Risk). The limits are given by
       category and the orders by number, so each priority is read alone, and a limit shows as a share within it
       dropping from one priority to the next. Risk mitigation orders, from the inspection to the crew's last task
       and to the closing. Ratings of 0 to 2 are the system's errors, to be read as missing (data dictionary). SNN: a
       rule read from the trace, and whether work bunches just before a limit."""
    rows, wrong = defaultdict(list), 0
    for o in _extract().values():
        rating = o["values"]["priority"]
        if o["values"]["category"] != "Risk Mitigation" or not rating:
            continue
        if int(float(rating)) < 3:
            wrong += 1
            continue
        done = [t["done"] for t in o["tasks"]]
        rows[int(float(rating))].append((_since(o["inspected"], max(done)) if done else None,
                                         _since(o["inspected"], o["closed"]), o["made"][:4]))
    print(f"{DATASET}: {sum(map(len, rows.values()))} risk mitigation orders with a priority of 3 or more; {wrong} of 1 "
          f"or 2, read as missing")
    for k, name in ((0, "to the last task"), (1, "to the closing")):
        print(f"  days from the inspection {name}, by priority:")
        for r in sorted(rows, reverse=True):
            xs = [x[k] for x in rows[r] if x[k] is not None]
            if len(xs) >= LEAST:
                print(f"    {r} ({len(xs)}): median {st.median(xs):.1f}, within 7 days "
                      f"{pct(sum(x <= 7 for x in xs) / len(xs))}, within 28 {pct(sum(x <= 28 for x in xs) / len(xs))}; "
                      f"in the 7 days before day 28 {sum(21 < x <= 28 for x in xs)}, the 7 after "
                      f"{sum(28 < x <= 35 for x in xs)}")
    for year in ("2017", "2018", "2019"):
        print(f"  {year}, to the closing: " + "; ".join(
            f"{name} within {limit} days {pct(sum(x <= limit for x in xs) / len(xs))} of {len(xs)}"
            for name, limit, lo, hi in (("11 and 12", 7, 11, 12), ("9 and 10", 28, 9, 10), ("3 to 8", 28, 3, 8))
            if len(xs := [x for r in rows if lo <= r <= hi for _, x, y in rows[r] if y == year]) >= LEAST))


def guarantee():
    """When planted trees are found lost, against the contractor's guarantee, one or two years by the contract: the
       orders first found lost (dead, or a removal ordered) and the spaces inspected, by half-year from the planting
       to three years, and the loss per space inspected, as a tree's loss shows only when someone looks. A count
       raised before the guarantee's end would say losses are sought while the contractor still replaces them."""
    from importers.import_nyc_trees import ITEM, first
    lost, seen, n = defaultdict(int), defaultdict(int), 0
    for o in _extract().values():
        planted = [i["when"] for i in o["items"] if first(ITEM, i["what"], "other") == "plant"]
        if not planted:
            continue
        n += 1
        at = max(planted)
        when = min((_since(at, w) for w in o["lost"]), default=None)
        if when is not None and when >= 0:
            lost[int(when // 182.625)] += 1
        for k in {int(d // 182.625) for w, *_ in o["later"] if (d := _since(at, w)) >= 0}:
            seen[k] += 1
    print(f"{DATASET}: {n} planting orders, {sum(lost.values())} found lost within three years of the closing")
    for k in range(6):
        print(f"  months {6 * k} to {6 * k + 6}: {lost[k]} first found lost; {seen[k]} spaces inspected"
              + (f"; {lost[k] / seen[k]:.2f} lost for each inspected" if seen[k] >= LEAST else ""))


def local_learning():
    """Whether a work step learns from what reaches it, the inspection's risk rating carried on the order, beside the
       step's own records: the evaluation with the rating read and without, by step. SNN: local learning suffices
       where the handover records the product's properties."""
    M = _load()
    uses = set(M["uses"]["days"])
    evaluate(DATASET, "evaluation-days-with-risk", "days", 300)
    with model(uses={**M["uses"], "days": uses - {("defect", "risk rating")}}):
        evaluate(DATASET, "evaluation-days-without-risk", "days", 300)
