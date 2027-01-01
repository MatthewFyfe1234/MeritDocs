"""What the taipei tests read from the source permits beyond the importer's (2026-12-30, data/taipei/testing-ideas.md,
SPD): for each building the importer keeps, whether its permit was reviewed by the architects' association
(委託協審 in the permit's notes), whether its supervisor (監造人, on the occupancy permit) is the designer's own firm or
name, whether the occupancy permit's applicable law cites the seismic design code (建築物耐震設計), and the floor area
the permit states against the area as built (each the sum of the floors' areas, importers.import_taipei floors).
Read with the importer's own readers, and kept in data/taipei/source/permit-extras.json while the files stand. With
compare, the step against its forecast in two groups of buildings, which the tests by these share."""

import math
import re
import statistics as st
import sys
from collections import defaultdict

from importers import import_taipei as T
from importers.common import cached
from simulation.agent_view import readings
from simulation.scoring import beyond

CACHE = T.SOURCE / "permit-extras.json"


def firm(text):
    """The firm in "name(firm)", else the text."""
    m = re.search(r"[（(](.*?)[）)]", text)
    return m[1].strip() if m else text.strip()


def area(r):
    """The floors' areas summed, every part, None where none is stated."""
    parts, _ = T.floors(r)
    total = sum(v.get("floor area", 0) for v in parts.values())
    return total or None


def read():
    print("reading the permits", file=sys.stderr, flush=True)
    occupied = {}
    for r in T.records(T.OCCUPANCY):
        p = T.permit(T.field(r, "原核發執照"))
        if p is not None:
            occupied.setdefault(p, []).append(r)
    out = {}
    for r in T.records(T.BUILDING):
        p = T.permit(T.field(r, "執照號碼"))
        if p not in occupied or len(occupied[p]) != 1:
            continue                                     # as the importer: one occupancy permit, one completion
        o = occupied[p][0]
        notes = " ".join(re.findall(r"<備註說明>(.*?)</備註說明>", r, re.S))
        designer, supervisor = T.field(r, "設計人") or T.field(o, "設計人"), T.field(o, "監造人")
        out[p] = {"delegated": "委託協審" in notes,
                  "supervisor": None if not supervisor or not designer else
                  "designer" if supervisor.strip() in (firm(designer), re.sub(r"\s*[（(].*", "", designer).strip())
                  else "other",
                  "seismic": "建築物耐震設計" in T.field(o, "適用法令概要"),
                  "permitted": area(r), "built": area(o)}
    return out


def extras():
    """{project: {delegated, supervisor ("designer", "other" or None), seismic, permitted, built}}."""
    return cached(CACHE, [*T.BUILDING, *T.OCCUPANCY], read)


def compare(M, step, group, names, say, least=10, bands=None):
    """A step's days against its forecast (simulation.agent_view readings, leave-one-out, at r 0.5 and 0.8) in two
       groups of buildings, group {project: one of names}: by group, the median ratio of actual to forecast and the
       share over r 0.8 (nominal 0.20); within each year of the permit with least or more of each, the difference,
       the second name less the first, weighted by the smaller; and year by year each group's median. With bands,
       {project: band}, the within difference again in each year and band together (buildings without one left
       out), least lowered to half."""
    value, year = {}, {}
    for r in M["trace"]:
        if r.project in group and r.metric == "days" and isinstance(r.value, (int, float)):
            if r.step == step:
                value[r.project] = r.value
            elif r.step == "start" and r.time:                   # dated at the permit
                year[r.project] = int(str(r.time)[:4])
    keys = [(p, step) for p in sorted(value) if p in year and value[p] > 0]
    f = readings(M, "days", keys, (0.5, 0.8), f"taipei {step} days")
    rows = [(year[p], group[p], value[p], *f[(p, step)]) for p, _ in keys if (p, step) in f and f[(p, step)][0] > 0]
    say(f"taipei {step}, days against the forecast: {len(rows)} buildings")
    for t in names:
        v = [r for r in rows if r[1] == t]
        if v:
            say(f"  {t} ({len(v)}): median actual / forecast "
                f"{math.exp(st.median(math.log(a / m) for _, _, a, m, _ in v)):.2f}, over at r 0.8 "
                f"{sum(beyond(a, h) for *_, a, _, h in v) / len(v):.2f}")
    by = defaultdict(lambda: {t: [] for t in names})
    for y, t, a, m, h in rows:
        by[y][t].append((math.log(a / m), beyond(a, h)))
    a_, b_ = names
    size = lambda c: min(len(c[a_]), len(c[b_]))
    used = [c for _, c in sorted(by.items()) if size(c) >= least]
    w = sum(size(c) for c in used)
    if w:
        ratio = sum(size(c) * (st.median(v for v, _ in c[b_]) - st.median(v for v, _ in c[a_])) for c in used) / w
        over = sum(size(c) * (st.mean(o for _, o in c[b_]) - st.mean(o for _, o in c[a_])) for c in used) / w
        say(f"  within the same year ({len(used)} years with {least}+ of each): {b_} against {a_}, median ratio "
            f"{math.exp(ratio):.2f} times, over at r 0.8 {over:+.2f}")
    else:
        say(f"  within the same year: no year with {least}+ of each")
    if bands:
        few = max(least // 2, 3)
        cells = defaultdict(lambda: {t: [] for t in names})
        for (y, t, a, m, h), (p, _) in zip(rows, [k for k in keys if k in f and f[k][0] > 0]):
            if p in bands:
                cells[(y, bands[p])][t].append((math.log(a / m), beyond(a, h)))
        used = [c for c in cells.values() if size(c) >= few]
        w = sum(size(c) for c in used)
        if w:
            ratio = sum(size(c) * (st.median(v for v, _ in c[b_]) - st.median(v for v, _ in c[a_])) for c in used) / w
            over = sum(size(c) * (st.mean(o for _, o in c[b_]) - st.mean(o for _, o in c[a_])) for c in used) / w
            say(f"  within the same year and band ({len(used)} cells with {few}+ of each): {b_} against {a_}, median "
                f"ratio {math.exp(ratio):.2f} times, over at r 0.8 {over:+.2f}")
        else:
            say(f"  within the same year and band: no cell with {few}+ of each")
    say(f"  year by year, median actual / forecast (n): {a_} | {b_}")
    cell = lambda v: f"{math.exp(st.median(x for x, _ in v)):.2f} ({len(v)})" if v else "-"
    for y, c in sorted(by.items()):
        say(f"    {y}: {cell(c[a_])} | {cell(c[b_])}")
