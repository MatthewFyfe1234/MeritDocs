"""How few records a newcomer needs (2026-12-19), for TBP's claim that in a mature trace a new context is established from
few observations.

Each agent with FIRST + LATER or more project steps (at most AGENTS of them, evenly spaced): its rating from its first
COUNTS pieces of work, the median log of actual over the model's forecast, against the same of its work after the first
FIRST, read in the full trace. The forecasts behind the early rating come from the full trace and from thin ones, the
records of a share of the projects (THIN), drawn once. On the pieces every trace forecasts, the rank correlation over
the agents and its 95% interval. A mature trace should rate as well from fewer.

   py -m testing.agents.newcomer <dataset>|all     writes the dataset's section of data/prospectingclaude/newcomer.txt"""

import math
import statistics as st
import sys
import zlib

from business.analysis.forecasting import distribution, percentile
from simulation import across, evenly
from simulation.agent_view import units
from simulation.dated import METRIC, dated
from simulation.progress import Progress
from simulation.scoring import interval, shown, spearman

COUNTS, FIRST, LATER, AGENTS, THIN = (1, 3, 5, 10, 20), 20, 10, 150, (0.1, 0.01)
DATASETS = ("washington", "moodle", "scales", "sf-buildings")


def run(dataset, say):
    M, rows = dated(dataset)
    metric, by = METRIC[dataset], {}
    for r in rows:
        by.setdefault(r[2], []).append(r)
    agents = evenly(sorted(a for a, v in by.items() if len(v) >= FIRST + LATER), AGENTS)
    value = {(p, s): v for p, s, _, _, v in units(M, metric)}
    traces = {share: [r for r in M["trace"] if zlib.crc32(f"thin {r.project}".encode()) % 1000 < share * 1000]
              for share in THIN}
    memo, early = {share: {} for share in THIN}, {}
    bar, lost = Progress(f"{dataset} newcomers", len(agents) * FIRST), dict.fromkeys(THIN, 0)
    for a in agents:
        for p, s, _, _, e in by[a][:FIRST]:
            bar.step()
            got = {"full": e}
            for share, trace in traces.items():
                f = distribution(s, metric, p, trace, M["selections"], M["mu"], M["T"], uses=M["uses"].get(metric),
                                 samples=201, memo=memo[share])
                mid = percentile(f, 0.5) if f else 0
                if mid > 0:
                    got[share] = math.log(value[(p, s)] / mid)
                else:
                    lost[share] += 1
            early.setdefault(a, []).append(got)
    later = {a: st.median(r[4] for r in by[a][FIRST:]) for a in agents}
    say(f"{dataset} {metric}: {len(agents)} agents, each rated from its first pieces of work against its work after the "
        f"first {FIRST}; no forecast for "
        + ", ".join(f"{lost[x] / (len(agents) * FIRST):.0%} from {x:.0%} of the projects" for x in THIN))
    for n in COUNTS:                                     # the full trace on every agent, whatever the thin ones lack
        pairs = [(later[a], st.median(g["full"] for g in early[a][:n])) for a in agents]
        if len(pairs) >= 10:
            span = interval(pairs, lambda cs: spearman(*zip(*cs)))
            say(f"  first {n}, the full trace on every agent: {shown(spearman(*zip(*pairs)))} ({span[0]:+.2f} to "
                f"{span[1]:+.2f})")
    for n in COUNTS:
        cases = []
        for a in agents:
            kept = [g for g in early[a][:n] if len(g) == 1 + len(THIN)]
            if len(kept) >= max(1, n / 2):
                cases.append((later[a], {k: st.median(g[k] for g in kept) for k in ("full", *THIN)}))
        if len(cases) < 10:
            say(f"  first {n}: {len(cases)} agents, too few")
            continue
        rank = lambda cs, k: spearman([x for x, _ in cs], [r[k] for _, r in cs])
        cells = []
        for k in ("full", *THIN):
            span = interval(cases, lambda cs: rank(cs, k))
            cells.append(f"{'the full trace' if k == 'full' else f'{k:.0%} of it'} {shown(rank(cases, k))} "
                         f"({span[0]:+.2f} to {span[1]:+.2f})")
        say(f"  first {n} ({len(cases)} agents): " + ", ".join(cells))


def main(which):
    if which not in ("all", *DATASETS):
        sys.exit(f"newcomer: {which} is not one of {', '.join(DATASETS)}")
    for dataset in DATASETS:
        if which in ("all", dataset):
            with across("newcomer.txt", dataset, list(DATASETS)):
                run(dataset, lambda s="": print(s, flush=True))


if __name__ == "__main__":
    main(sys.argv[1])
