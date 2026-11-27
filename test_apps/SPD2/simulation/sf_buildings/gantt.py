"""The same permit staffed by two contractors of a like typical pace, one steady and one erratic, by Monte Carlo over
their own records (building permits): the contract (start, foundation, frame, close in and final) is one job, taken
whole by one contractor, so the choice of contractor is the choice of its risk.

The permit takes review, frame, close in and final, the commonest course with the construction stages. Contractors
with at least MIN records at each of frame, close in and final; each one's level is the median of their records' log
ratios to the stage's median, and their spread the interquartile range of those ratios. The pair: of the
contractors whose permits, run alone, finish within 5% of each other at the median, the two widest apart at r 0.8. Each run draws review from every permit's records and
each construction stage from the contractor's own, and accumulates them along the derived process (a stage starts
when the last stage feeding it ends); RUNS runs each, and a third staffing drawing each stage from every contractor's
records.

   py -m simulation.sf_buildings.gantt     writes data/sf-buildings/prospectingclaude/gantt.txt and gantt.svg"""

import math
import random
import statistics as st

import business
from simulation import results

STAGES = ["review", "frame", "close", "final"]
NAMES = {"review": "Review", "frame": "Frame", "close": "Close in", "final": "Final inspection"}
FEEDS = {"frame": ["review"], "close": ["frame"], "final": ["close"]}
MIN, LIKE, RUNS = 15, 0.10, 20000
COLOURS = {"steady": "#2a78d6", "erratic": "#eb6834", "pooled": "#8a8984"}


def q(xs, p):
    xs = sorted(xs)
    return xs[min(len(xs) - 1, int(p * len(xs)))]


def simulate(draw, rng):
    runs = []
    for _ in range(RUNS):
        start, end = {}, {}
        for s in STAGES:
            start[s] = max((end[u] for u in FEEDS.get(s, [])), default=0.0)
            end[s] = start[s] + draw(s, rng)
        runs.append((start, end))
    return runs


def summary(runs):
    return {s: (q([a[s] for a, _ in runs], 0.5), q([b[s] for _, b in runs], 0.5), q([b[s] for _, b in runs], 0.8))
            for s in STAGES}


def svg(rows, finish, path):
    """rows: [(staffing, {stage: (median start, median end, r 0.8 end)})]"""
    W, left, top, bar, gap, group, head = 860, 150, 64, 14, 6, 18, 26
    span = max(v[2] for _, d in rows for v in d.values()) * 1.05
    x = lambda d: left + (W - left - 30) * d / span
    height = top + len(rows) * (head + len(STAGES) * (bar + gap) + group) + 40
    out = [f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {W} {height}" font-family="system-ui, sans-serif" font-size="12">',
           "<style>.bg{fill:#fcfcfb}.ink{fill:#0b0b0b}.sub{fill:#52514e}.grid{stroke:#e4e3df}"
           "@media (prefers-color-scheme: dark){.bg{fill:#1a1a19}.ink{fill:#f0efec}.sub{fill:#c3c2b7}.grid{stroke:#383835}}</style>",
           f'<rect class="bg" width="{W}" height="{height}"/>',
           f'<text class="ink" x="10" y="22" font-size="14" font-weight="600">One permit, three ways to staff its contract</text>',
           f'<text class="sub" x="10" y="40">Each stage: median start to median finish (bar), on to its r 0.8 finish (line). Dashed: the permit\'s r 0.8 finish. Days.</text>']
    step = 100 if span > 400 else 50
    for d in range(0, int(span) + 1, step):
        out.append(f'<line class="grid" x1="{x(d):.1f}" y1="{top - 8}" x2="{x(d):.1f}" y2="{height - 34}"/>')
        out.append(f'<text class="sub" x="{x(d):.1f}" y="{height - 18}" text-anchor="middle">{d}</text>')
    y = top
    for name, d in rows:
        c = COLOURS[name]
        label = {"steady": "Steady contractor", "erratic": "Erratic contractor", "pooled": "Any contractor"}[name]
        p50, p80 = finish[name]
        out.append(f'<rect x="10" y="{y + 2}" width="10" height="10" rx="2" fill="{c}"/>')
        out.append(f'<text class="ink" x="26" y="{y + 11}" font-weight="600">{label}</text>'
                   f'<text class="sub" x="{left}" y="{y + 11}">finish: median {p50:.0f} days, r 0.8 {p80:.0f}</text>')
        y += head
        for s in STAGES:
            a, b, e = d[s]
            fill = COLOURS["pooled"] if s == "review" else c
            out.append(f'<text class="sub" x="{left - 8}" y="{y + bar - 3}" text-anchor="end">{NAMES[s]}</text>')
            out.append(f'<line x1="{x(b):.1f}" y1="{y + bar / 2:.1f}" x2="{x(e):.1f}" y2="{y + bar / 2:.1f}" stroke="{fill}" stroke-width="2"/>')
            out.append(f'<rect x="{x(a):.1f}" y="{y}" width="{max(2, x(b) - x(a)):.1f}" height="{bar}" rx="4" fill="{fill}">'
                       f'<title>{label}, {NAMES[s]}: median {a:.0f} to {b:.0f} days, r 0.8 finish {e:.0f}</title></rect>')
            y += bar + gap
        out.append(f'<line x1="{x(p80):.1f}" y1="{y - len(STAGES) * (bar + gap) - 4}" x2="{x(p80):.1f}" y2="{y - gap + 4}" '
                   f'stroke="{c}" stroke-width="2" stroke-dasharray="4 3"/>')
        y += group
    out.append("</svg>")
    path.write_text("\n".join(out), encoding="utf-8")


def main():
    M = business.load_model("sf-buildings")
    recs = [r for r in M["trace"] if r.metric == "days" and isinstance(r.value, (int, float)) and r.value > 0]
    med = {s: st.median(r.value for r in recs if r.step == s) for s in STAGES}
    pooled = {s: [r.value for r in recs if r.step == s] for s in STAGES}
    own = {}
    for r in recs:
        if r.step in STAGES[1:] and r.agents and len(r.agents) == 1:
            own.setdefault(next(iter(r.agents)), {}).setdefault(r.step, []).append(r.value)
    able = {a: v for a, v in own.items() if all(len(v.get(s, [])) >= MIN for s in STAGES[1:])}
    ratio = {a: [math.log(x / med[s]) for s in STAGES[1:] for x in v[s]] for a, v in able.items()}
    level = {a: st.median(v) for a, v in ratio.items()}
    spread = {a: q(v, 0.75) - q(v, 0.25) for a, v in ratio.items()}
    rng = random.Random(0)
    quick = {}                                   # each contractor's permit, a shorter run: median and r 0.8 finish
    for a in able:
        r = simulate(lambda s, g, a=a: g.choice(pooled[s] if s == "review" else able[a][s]), rng)[:2000]
        quick[a] = (q([b["final"] for _, b in r], 0.5), q([b["final"] for _, b in r], 0.8))
    pairs = [(quick[b][1] / quick[a][1], a, b) for a in able for b in able
             if a != b and abs(quick[a][0] - quick[b][0]) <= LIKE / 2 * (quick[a][0] + quick[b][0]) / 2
             and quick[a][1] < quick[b][1]]
    _, steady, erratic = max(pairs)
    runs = {"steady": simulate(lambda s, g: g.choice(pooled[s] if s == "review" else able[steady][s]), rng),
            "erratic": simulate(lambda s, g: g.choice(pooled[s] if s == "review" else able[erratic][s]), rng),
            "pooled": simulate(lambda s, g: g.choice(pooled[s]), rng)}
    rows = [(k, summary(v)) for k, v in runs.items()]
    finish = {k: (q([b["final"] for _, b in v], 0.5), q([b["final"] for _, b in v], 0.8)) for k, v in runs.items()}
    lines = [f"Building permits: {len(able)} contractors with {MIN}+ records at frame, close in and final; the pair "
             f"whose permits finish within 5% of each other at the median, the widest apart at r 0.8",
             f"  steady {steady}: level {math.exp(level[steady]):.2f} times the stages' medians, spread "
             f"{math.exp(spread[steady]):.2f} times; erratic {erratic}: level {math.exp(level[erratic]):.2f}, spread "
             f"{math.exp(spread[erratic]):.2f}",
             f"  {RUNS} runs each: the permit's finish, median and r 0.8 (days)"]
    for k, (a, b) in finish.items():
        lines.append(f"    {k}: median {a:.0f}, r 0.8 {b:.0f}")
    lines.append("  by stage, median start, median finish and r 0.8 finish (days):")
    for k, d in rows:
        lines.append(f"    {k}: " + "; ".join(f"{NAMES[s]} {a:.0f}-{b:.0f} ({e:.0f})" for s, (a, b, e) in d.items()))
    text = "\n".join(lines)
    print(text)
    out = results("sf-buildings")
    (out / "gantt.txt").write_text(text + "\n", encoding="utf-8")
    svg(rows, finish, out / "gantt.svg")


if __name__ == "__main__":
    main()
