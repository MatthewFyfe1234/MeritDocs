"""How performance changes with exposure, counted from each volunteer's first Tasking Manager task: HOT's mappers and
validators, their histories fetched apart (importers.import_hot histories), each dated task they mapped or validated
in any project before 2024. For each task of the six projects, the exposure of the volunteer who first locked a step
is the count of tasks of that kind (mapped, for mapping; validated, for validating) in their history dated before the
step was ready. Performance at the step:

   invalidated    whether the task's mapping was invalidated at its validation (the mapper's quality), each
                  validator's own rate taken out first, as validators differ in strictness
   map hours      the hours the mapping was locked (log)
   validate hours the hours the validation was locked (log)

Within each volunteer and project, how performance changes per doubling of exposure (least squares on log2 of one plus
the exposure, each volunteer-project's own means taken out), with an interval from 200 resamples of volunteers; and,
between volunteers, performance by band of exposure at the step.

   py -m testing.agents.hot_exposure      writes data/hot/prospectingclaude/exposure-history.txt"""

import glob
import json
import math
import random
import statistics as st
from collections import defaultdict

import business
from importers.common import numbered
from importers.import_hot import HISTORIES, read_tasks
from simulation import results

BANDS = [(0, 10), (10, 50), (50, 200), (200, 1000), (1000, 10 ** 9)]
DRAWS = 200


def histories():
    """{username: {"mapped": [dates], "validated": [dates]}}, sorted."""
    out = {}
    for path in glob.glob(str(HISTORIES / "*.json")):
        h = json.load(open(path, encoding="utf-8"))
        if not h.get("missing"):
            out[h["user"]] = {k: sorted(d for _, _, d in h.get(k, []) if d) for k in ("mapped", "validated")}
    return out


def before(dates, t):
    """How many of the sorted dates come before t."""
    lo, hi = 0, len(dates)
    while lo < hi:
        mid = (lo + hi) // 2
        if dates[mid] < t:
            lo = mid + 1
        else:
            hi = mid
    return lo


def slope(rows):
    """Per doubling of exposure, within each group: rows [(group, person, x, y)], x log2(1 + exposure)."""
    by = defaultdict(list)
    for g, _, x, y in rows:
        by[g].append((x, y))
    sxy = sxx = 0.0
    for v in by.values():
        if len(v) < 2:
            continue
        mx, my = st.mean(x for x, _ in v), st.mean(y for _, y in v)
        sxy += sum((x - mx) * (y - my) for x, y in v)
        sxx += sum((x - mx) ** 2 for x, _ in v)
    return sxy / sxx if sxx > 0 else None


def interval(rows):
    people = sorted({p for _, p, _, _ in rows})
    by = defaultdict(list)
    for r in rows:
        by[r[1]].append(r)
    rng, draws = random.Random(0), []
    for _ in range(DRAWS):
        pick = [rng.choice(people) for _ in people]
        sample = [(g + (k,), p, x, y) for k, p0 in enumerate(pick) for g, p, x, y in by[p0]]
        b = slope(sample)
        if b is not None:
            draws.append(b)
    draws.sort()
    return draws[int(0.025 * len(draws))], draws[int(0.975 * len(draws))]


def main():
    rows, hist = exposure_rows()
    report(rows, hist)


def risk():
    """Whether a volunteer's spread narrows as their exposure grows: within each volunteer and project, each log
       hours' deviation from the volunteer's own trend in exposure (their mean and the pooled slope), its size (the
       absolute deviation) then fitted on exposure the same way, per doubling, with an interval over volunteers; and
       between volunteers, the median deviation by band of exposure, as a ratio (exp of it, 1.5 being 50% off one's
       own level). Writes exposure-risk.txt."""
    rows, _ = exposure_rows()
    lines = ["HOT, a volunteer's spread around their own level by exposure (tasks of the kind done before, from their "
             "first Tasking Manager task)"]
    for k in ("map hours", "validate hours"):
        rs = rows[k]
        b = slope(rs) or 0.0
        by = defaultdict(list)
        for g, p, x, y in rs:
            by[g].append((p, x, y))
        spread = []
        for g, v in by.items():
            if len(v) < 4:
                continue
            mx, my = st.mean(x for _, x, _ in v), st.mean(y for *_, y in v)
            spread += [(g, p, x, abs(y - my - b * (x - mx))) for p, x, y in v]
        s = slope(spread)
        lo, hi = interval(spread)
        cells = []
        for blo, bhi in BANDS:
            d = [z for _, _, x, z in spread if blo <= 2 ** x - 1 < bhi]
            if len(d) >= 20:
                cells.append(f"{blo}-{'' if bhi > 10 ** 8 else bhi - 1}: {math.exp(st.median(d)):.2f} (n {len(d)})")
        lines.append(f"  {k} ({len(spread)} steps in {len(by)} volunteer-projects with 4+): the deviation's size "
                     f"{s:+.3f} log units per doubling ({lo:+.3f} to {hi:+.3f}); by band, the median deviation as a "
                     f"ratio: " + " | ".join(cells))
    text = "\n".join(lines)
    print(text)
    (results("hot") / "exposure-risk.txt").write_text(text + "\n", encoding="utf-8")


def exposure_rows():
    """The steps' rows by kind, [(group, person, log2(1 + exposure), y)], and the histories."""
    M = business.load_model("hot")
    tasks = read_tasks()
    who = numbered((u for t in tasks.values() for s in t["steps"].values() for u in s["work"]), "v")
    name = {v: k for k, v in who.items()}
    hist = histories()
    rec = defaultdict(dict)                              # (task, step): {metric: record}
    for r in M["trace"]:
        if r.metric in ("work", "outcome") and r.agents and len(r.agents) == 1 and r.time:
            rec[(r.project, r.step)].setdefault(r.metric, r)
    outcome = {i: rec[(i, "validate")]["outcome"].value for i, _ in rec if (i, "validate") in rec
               and "outcome" in rec[(i, "validate")]}
    validator = {i: next(iter(rec[(i, "validate")]["outcome"].agents)) for i in outcome}
    rows = {"invalidated": [], "map hours": [], "validate hours": []}
    raw_invalid = []
    for (i, s), d in rec.items():
        r = d.get("outcome") or d.get("work")
        a = next(iter(r.agents))
        h = hist.get(name.get(a))
        if h is None:
            continue
        kind = "mapped" if s == "map" else "validated"
        x = math.log2(1 + before(h[kind], r.time))
        project = i.split("-")[0]
        if s == "map":
            if i in outcome and outcome[i] in ("validated", "invalidated"):
                raw_invalid.append((a, project, x, float(outcome[i] == "invalidated"), validator[i]))
            if "work" in d and d["work"].value > 0:
                rows["map hours"].append(((a, project), a, x, math.log(d["work"].value)))
        elif "work" in d and d["work"].value > 0:
            rows["validate hours"].append(((a, project), a, x, math.log(d["work"].value)))
    rate = defaultdict(list)                             # each validator's strictness, taken out
    for *_, y, v in raw_invalid:
        rate[v].append(y)
    mean_all = st.mean(y for *_, y, _ in raw_invalid)
    rows["invalidated"] = [((a, p), a, x, y - st.mean(rate[v]) + mean_all) for a, p, x, y, v in raw_invalid]
    return rows, hist


def report(rows, hist):
    lines = [f"HOT, exposure counted from each volunteer's first Tasking Manager task ({len(hist)} histories): within "
             f"each volunteer and project, the change per doubling of exposure (95% interval over volunteers)"]
    for k, rs in rows.items():
        b = slope(rs)
        lo, hi = interval(rs)
        people = len({p for _, p, _, _ in rs})
        unit = (lambda z: f"{100 * z:+.1f} points") if k == "invalidated" else (lambda z: f"{100 * (math.exp(z) - 1):+.1f}%")
        lines.append(f"  {k} ({len(rs)} steps, {people} volunteers): {unit(b)} per doubling ({unit(lo)} to {unit(hi)})")
    lines.append("Between volunteers, by exposure at the step (tasks of the kind done before):")
    for k, rs in rows.items():
        cells = []
        for lo, hi in BANDS:
            ys = [y for _, _, x, y in rs if lo <= 2 ** x - 1 < hi]
            if len(ys) >= 20:
                v = st.mean(ys) if k == "invalidated" else math.exp(st.median(ys))
                cells.append(f"{lo}-{'' if hi > 10 ** 8 else hi - 1}: {v:.2f}" + (" invalidated" if k == "invalidated"
                                                                               else " h") + f" (n {len(ys)})")
        lines.append(f"  {k}: " + " | ".join(cells))
    text = "\n".join(lines)
    print(text)
    (results("hot") / "exposure-history.txt").write_text(text + "\n", encoding="utf-8")


FLOORS = (10, 50, 200)


def floors():
    """Floors on experience, at FLOORS tasks mapped before the step: the mappings by volunteers at or above the floor
       at the time, against those below it, within each project (each project's mean taken out, then the means put
       back): the hours (geometric mean) and the share invalidated (each validator's strictness taken out). And the
       mapping's hours forecast through the model (testing.forecasting.responses.forward, leave-one-out by task), from the
       task's descriptors alone, then also from the mapper's exposure then (log2 of one plus the tasks mapped before):
       experience in the forecast, as credited experience would carry it."""
    from testing.forecasting.responses import forward
    M = business.load_model("hot")
    tasks = read_tasks()
    who = numbered((u for t in tasks.values() for s in t["steps"].values() for u in s["work"]), "v")
    name = {v: k for k, v in who.items()}
    hist = histories()
    rec = defaultdict(dict)
    for r in M["trace"]:
        if r.metric in ("work", "outcome") and r.agents and len(r.agents) == 1 and r.time:
            rec[(r.project, r.step)].setdefault(r.metric, r)
    rows, cases = [], []                                 # (project, exposure, log hours or None, invalidated or None, validator)
    for (i, s), d in rec.items():
        if s != "map" or "work" not in d:
            continue
        r = d["work"]
        h = hist.get(name.get(next(iter(r.agents))))
        if h is None or r.value <= 0:
            continue
        e = before(h["mapped"], r.time)
        v = rec.get((i, "validate"), {}).get("outcome")
        bad = None if v is None or v.value not in ("validated", "invalidated") else float(v.value == "invalidated")
        rows.append((i.split("-")[0], e, math.log(r.value), bad, None if v is None else next(iter(v.agents))))
        cases.append((i, "map", r.time, {"exposure": math.log2(1 + e)}, r.value))
    strict = defaultdict(list)
    for *_, bad, v in rows:
        if bad is not None:
            strict[v].append(bad)
    overall = st.mean(b for *_, b, _ in rows if b is not None)
    by_project = defaultdict(list)
    for p, e, lh, bad, v in rows:
        by_project[p].append((e, lh, None if bad is None else bad - st.mean(strict[v]) + overall))
    lines = [f"HOT floors on experience, tasks mapped before the mapping ({len(rows)} mappings), within each project:"]
    for k in FLOORS:
        cells = {"admitted": [[], []], "excluded": [[], []]}
        for p, v in by_project.items():
            mh = st.mean(lh for _, lh, _ in v)
            bs = [b for _, _, b in v if b is not None]
            mb = st.mean(bs) if bs else 0
            for e, lh, b in v:
                side = "admitted" if e >= k else "excluded"
                cells[side][0].append(lh - mh)
                if b is not None:
                    cells[side][1].append(b - mb)
        mean_h, mean_b = st.mean(lh for _, _, lh, _, _ in rows), overall
        lines.append(f"  floor {k}: " + " | ".join(
            f"{side} (n {len(c[0])}) {math.exp(mean_h + st.mean(c[0])):.3f} h, invalidated "
            f"{mean_b + st.mean(c[1]):.2f}" for side, c in cells.items() if c[0] and c[1]))
    lines.append("")
    base = {("task", "project"), ("task", "area")}
    say = lambda s="": (print(s, flush=True), lines.append(s))
    print("\n".join(lines))
    say("== the mapping's hours through the model, from the task alone and with the mapper's exposure then")
    forward(M, cases, "map hours", base, [(), ("exposure",)], 1000, say)
    (results("hot") / "floors-history.txt").write_text("\n".join(lines) + "\n", encoding="utf-8")


if __name__ == "__main__":
    import sys
    {"floors": floors, "risk": risk}.get(sys.argv[1] if sys.argv[1:] else "", main)()
