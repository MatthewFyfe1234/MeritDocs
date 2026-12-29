"""How long an agent's strength lasts (2026-12-18): each agent's effect (the median residual, simulation.outcomes) read
year by year, from DRAWN of its project steps drawn in the year, so every reading is as noisy as every other, and
the rank correlation across agents of one year's reading with another's, by the years between them; at 0 years, two
readings of the same year from different projects, the most there is to keep. Residuals within their step's year, so
a year slow for all is nobody's. The mean of DRAWS draws, with its 95% interval over the agents resampled. A
longer gap is read on fewer agents, those at work longer, so the first line is repeated on the agents read LONG years
apart alone: whether they fade, not who they are.

   py -m testing.agents.effects_fade <dataset>|all     writes the dataset's section of data/prospectingclaude/effects-fade.txt"""

import random
import statistics as st
import sys

from simulation import across
from simulation.agent_view import SHIFTED
from simulation.outcomes import MEASURED, first, load, residuals, within
from simulation.progress import Progress
from simulation.scoring import shown, spearman

DRAWN, DRAWS, BOOT, FEW = 5, 20, 200, 20
LONG = 4


def readings(years, rng):
    """One agent's {year: {project: [residuals]}}: [(gap, earlier effect, later effect)], each reading from DRAWN
       projects' steps."""
    def drawn(projects):
        return st.median(rng.choice(years[y][p]) for p in projects)
    out, whole = [], {}
    for y in sorted(years):
        ps = sorted(years[y])
        rng.shuffle(ps)
        if len(ps) >= DRAWN:
            whole[y] = drawn(ps[:DRAWN])
        if len(ps) >= 2 * DRAWN:
            out.append((0, whole[y], drawn(ps[DRAWN:2 * DRAWN])))
    out += [(b - a, whole[a], whole[b]) for a in whole for b in whole if b > a]
    return out


def run(dataset, say):
    M = load(dataset)
    year = {p: t[:4] for p, t in first(M).items()}
    res = within(M, dataset, residuals(M, dataset), lambda p: year.get(p))
    by = {}
    for p, _, who, e in res:
        if p in year:
            by.setdefault(who, {}).setdefault(int(year[p]), {}).setdefault(p, []).append(e)
    rng = random.Random(0)
    draws = [{who: readings(by[who], rng) for who in sorted(by)} for _ in range(DRAWS)]
    agents = sorted(a for a in by if draws[0][a])
    lasting = [a for a in agents if any(g >= LONG for g, *_ in draws[0][a])]
    say(f"{dataset}: agents' effects read year by year from {DRAWN} projects each; rank correlation of two readings by "
        f"the years between them (95% interval; agents, pairs of years)")
    for who, label in ((agents, "every agent"), (lasting, f"those read {LONG}+ years apart")):
        if len(who) < FEW:
            say(f"  {label}: {len(who)}, too few")
            continue
        gaps = sorted({g for a in who for g, *_ in draws[0][a]})

        def rho(chosen, gap):
            got = []
            for d in draws:
                pairs = [(x, y) for a in chosen for g, x, y in d[a] if g == gap]
                got.append(spearman(*zip(*pairs)) if len(pairs) >= FEW else None)
            got = [g for g in got if g is not None]
            return st.mean(got) if got else None
        cells, bar = [], Progress(f"{dataset}, {label}, resampled", BOOT * len(gaps))
        for gap in gaps:
            mine = [a for a in who if any(g == gap for g, *_ in draws[0][a])]
            if len(mine) < FEW:
                continue
            boot = []
            for _ in range(BOOT):
                bar.step()
                boot.append(rho([rng.choice(mine) for _ in mine], gap))
            boot = sorted(b for b in boot if b is not None)
            n = sum(g == gap for a in mine for g, *_ in draws[0][a])
            cells.append(f"{gap}: {shown(rho(mine, gap))} ({shown(boot[int(0.025 * len(boot))])} to "
                         f"{shown(boot[int(0.975 * len(boot)) - 1])}; {len(mine)}, {n})")
        say(f"  {label}, years apart " + " | ".join(cells))


def main(which):
    names = [d for d in MEASURED if d not in SHIFTED]    # not where the dates are shifted by project
    if which not in ("all", *names):
        sys.exit(f"effects_fade: {which} is not one of {', '.join(names)}")
    for dataset in names:
        if which in ("all", dataset):
            with across("effects-fade.txt", dataset, names):
                run(dataset, lambda s="": print(s, flush=True))


if __name__ == "__main__":
    main(sys.argv[1])
