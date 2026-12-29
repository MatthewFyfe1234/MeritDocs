"""Tests that harden two evidence lines by committing to a rule before looking at the case it is judged on.

   executors-k     the weight of an agent's own records, own's share h / (h + k), chosen on the other datasets and
                   judged on each one left out, against k = 20 chosen on all of them (read from each dataset's
                   prospectingclaude/executors-weighted.txt; cells of 30 or more cases)
   transfer-alike  whether how alike a type is to the others, measured from the records before any transfer result,
                   predicts where forecasting from the other types beats its own few projects: alikeness the mean
                   over steps of |ln(the type's step median / the other types')|, weighted by the type's projects at
                   the step; the gain, at k = 10 of its own, its own steps' error less the pooled steps' (read from
                   the saved transfer runs); the rank correlation across types, expected negative

   py -m simulation.prospecting hardening-<test>      (data/prospectingclaude/hardening-<test>.txt)"""

import math
import re
import statistics as st
from collections import defaultdict

import business
from business import DATA
from simulation.scoring import shown
from testing.checks.trust import spearman

CELL = re.compile(r"past records (\S+): pooled ([\d.]+|-) .*?\| own ([\d.]+|-) .*?\| both .*?\| w5 ([\d.]+|-) "
                  r"\([\d.]+, n \d+\) \| w20 ([\d.]+|-) \([\d.]+, n (\d+)\) \| w50 ([\d.]+|-)")
KS = (5, 20, 50)


def cells():
    """{dataset: [(step, band, pooled, own, {k: mixed})]}"""
    out = {}
    paths = sorted(DATA.glob("*/prospectingclaude/executors-weighted.txt"))
    if not paths:
        print("  no executors-weighted.txt found")
    for path in paths:
        rows, step = [], None
        for line in path.read_text(encoding="utf-8").splitlines():
            if line and not line.startswith(" ") and len(line.split()) >= 3:
                step = line.split()[1]
            m = CELL.search(line)
            if "past records" in line and not m:
                print(f"  not read, {path.parent.parent.name}: {line.strip()[:90]}")   # a format the pattern misses
            if m and step and "-" not in m.groups() and int(m.group(6)) >= 30:
                p, o, w5, w20, n, w50 = (float(m.group(2)), float(m.group(3)), float(m.group(4)), float(m.group(5)),
                                          int(m.group(6)), float(m.group(7)))
                rows.append((step, m.group(1), p, o, {5: w5, 20: w20, 50: w50}))
        if rows:
            out[path.parent.parent.name] = rows
    return out


def executors_k():
    C = cells()
    loss = lambda rows, k: sum(w[k] - min(p, o) for _, _, p, o, w in rows)
    judge = lambda rows, k: (sum(w[k] <= min(p, o) + 0.02 for _, _, p, o, w in rows),
                             sum(w[k] < min(p, o) for _, _, p, o, w in rows), len(rows))
    print("k chosen on the other datasets (least total excess over the better of pooled and own), judged on the one "
          "left out: as good as the better (within two points), better than both, cells | the same at k = 20")
    tot = defaultdict(int)
    for d, rows in C.items():
        rest = [r for e, rs in C.items() if e != d for r in rs]
        k = min(KS, key=lambda k: loss(rest, k))
        g, b, n = judge(rows, k)
        g20, b20, _ = judge(rows, 20)
        tot["g"], tot["b"], tot["n"], tot["g20"], tot["b20"] = (tot["g"] + g, tot["b"] + b, tot["n"] + n,
                                                                tot["g20"] + g20, tot["b20"] + b20)
        print(f"  {d:14} k {k:2}: {g} as good, {b} better than both, of {n} | k 20: {g20}, {b20}")
    print(f"  all: {tot['g']} as good and {tot['b']} better than both of {tot['n']} | k 20: {tot['g20']} and {tot['b20']}")


TRANSFERS = [("msha", "inspection", "commodity", "hours", "transfer.txt"),
             ("sf-buildings", "permit", "permit type", "days", "transfer.txt"),
             ("hot", "task", "project", "work", "transfer.txt"),
             ("levy", "part", "type", "hours", "levy-transfer.txt"),
             ("pharma", "batch", "code", "hours", "pharma-transfer.txt")]
HEAD = re.compile(r"^(.+): \d+ projects, testing")
K10 = re.compile(r"k\s+10\b[^:]*: steps pooled ([\d.]+|-) .*?\| steps by type ([\d.]+|-)")


def transfer_alike():
    rows = []
    print("Type: alikeness (lower is more alike) | gain at k 10 (own steps' error less pooled; above 0, transfer helps)")
    for d, node, name, metric, file in TRANSFERS:
        gain, target = {}, None
        for line in (business.dataset_dir(d) / "prospectingclaude" / file).read_text(encoding="utf-8").splitlines():
            h = HEAD.match(line.strip())
            if h:
                target = h.group(1)
            m = K10.search(line)
            if m and target and "-" not in m.groups():
                gain[target] = float(m.group(2)) - float(m.group(1))
            elif re.match(r"\s*k\s+10\b", line) and not m:
                print(f"  not read, {d}: {line.strip()[:90]}")            # a format the pattern misses
        M = business.load_model(d)
        kind = {i: str(next((x.values.get(name) for x in sel.instances.values() if x.node == node), None))
                for i, sel in M["selections"].items()}
        at = defaultdict(float)
        for r in M["trace"]:
            if r.metric == metric and isinstance(r.value, (int, float)):
                at[(r.project, r.step)] += r.value
        by = defaultdict(lambda: defaultdict(list))
        for (i, s), v in at.items():
            if v > 0:
                by[s][kind.get(i)].append(v)
        for t, g in gain.items():
            parts, weights = [], []
            for s, groups in by.items():
                own = groups.get(t, [])
                rest = [v for k, vs in groups.items() if k != t for v in vs]
                if len(own) >= 5 and len(rest) >= 5:
                    parts.append(abs(math.log(st.median(own) / st.median(rest))))
                    weights.append(len(own))
            if parts:
                a = sum(p * w for p, w in zip(parts, weights)) / sum(weights)
                rows.append((a, g))
                print(f"  {d} {t}: {a:.2f} | {g:+.2f}")
    if len(rows) >= 5:
        print(f"Rank correlation, alikeness against gain, {len(rows)} types: {shown(spearman(*zip(*rows)), '.2f')}")
