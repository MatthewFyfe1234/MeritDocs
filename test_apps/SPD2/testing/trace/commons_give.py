"""Who gives to the commons and who takes from it (2026-12-18). The parties of testing.trace.commons (PARTY), the dates cut
as there (simulation.agent_view View). For each of up to PARTIES parties, spread over their past sizes:

   gives   how much worse the other parties' later steps are forecast with this party's records taken out of the
           shared past: the typical error without less with, in points, on the steps of OTHERS evenly spaced whose
           forecast the records feed into, its median moving when they are taken out (2026-12-18; before, on all
           OTHERS, most of which the party's records never reach, so near zero by construction)
   takes   how much worse its own later steps are forecast from its own records alone than from everyone's, in
           points (as testing.trace.commons); exactly zero where the descriptors already confine the match to the
           party (Washington's agency category with its county often names one agency)

Then each against the party's past projects, by rank correlation over the parties, and the two against each other. The
commons problem the paper argues shows as the parties that give most taking least: gives rising with past size, takes
falling. Groups (2026-12-18): the largest quarter of the parties by past projects, and the smallest, each taken out
whole, gives and takes as above with the group in place of the party, so what many small parties give together can
be set against what a few large ones do; a group's takes set its members' records pooled against everyone's, not
each member alone. 95% intervals over the steps resampled.

   py -m testing.trace.commons_give <dataset>|all     writes the dataset's section of data/prospectingclaude/commons-give.txt"""

import sys

from business.analysis.forecasting import distribution, percentile
from simulation import across, evenly
from simulation.agent_view import View
from testing.trace.commons import PARTY
from simulation.outcomes import MEASURED
from simulation.progress import Progress
from simulation.scoring import interval, shown, spearman, typical

PARTIES, OTHERS, OWN, SAMPLES = 30, 400, 200, 1001


def run(dataset, say):
    metric = MEASURED[dataset]["metric"]
    name, of = PARTY[dataset]
    view = View(dataset, metric)
    M = view.M
    party = of(M)
    size = {}                                            # party: its past projects
    for r in view.past:
        if r.metric == metric and r.project in party:
            size.setdefault(party[r.project], set()).add(r.project)
    size = {g: len(v) for g, v in size.items()}
    later = {}                                           # second-half (project, step): actual
    for r in M["trace"]:
        if r.metric == metric and r.project in party and not view.first(r.project) \
                and isinstance(r.value, (int, float)) and party[r.project] in size:
            later[(r.project, r.step)] = later.get((r.project, r.step), 0) + r.value
    later = {k: v for k, v in later.items() if v > 0}
    ranked = sorted((g for g in size if sum(party[p] == g for p, _ in later) >= 10), key=lambda g: (size[g], str(g)))
    chosen = evenly(ranked, PARTIES)
    S, mu, T, uses = M["selections"], M["mu"], M["T"], M["uses"].get(metric)
    forecast = lambda keys, past, memo, context=None: {
        k: f for k in keys if (f := distribution(k[1], metric, k[0], past, S, mu, T, context, uses=uses, memo=memo,
                                                 samples=SAMPLES)) is not None}
    err = lambda got, keys: typical([(later[k], percentile(got[k], 0.5)) for k in keys])
    others = evenly(sorted(later), OTHERS + OWN * 2)
    full = forecast(others, view.past, {})

    def given_taken(group):
        """(gives, the steps fed, takes, the own steps read) for a set of parties taken out together."""
        theirs = [k for k in others if party[k[0]] not in group and k in full][:OTHERS]
        without = forecast(theirs, [r for r in view.past if party.get(r.project) not in group], {})
        fed = [k for k in theirs if k in without and percentile(without[k], 0.5) != percentile(full[k], 0.5)]
        mine = evenly(sorted(k for k in later if party[k[0]] in group), OWN)
        context = lambda rec: party.get(rec.project) in group
        context.kept = True
        alone, pooled = forecast(mine, view.past, {}, context), forecast(mine, view.past, {})
        both = [k for k in mine if k in alone and k in pooled]
        gives = err(without, fed) - err(full, fed) if fed else None
        takes = err(alone, both) - err(pooled, both) if both else None
        # 95% intervals over the steps resampled (2026-12-18), as a few steps fed can carry the point
        spans = (interval(fed, lambda ks: err(without, ks) - err(full, ks), draws=500) if len(fed) >= 10 else None,
                 interval(both, lambda ks: err(alone, ks) - err(pooled, ks), draws=500) if len(both) >= 10 else None)
        return gives, len(fed), takes, len(both), spans

    bar = Progress(f"{dataset} {name}s given and taken", len(chosen) + 2)
    rows = []
    for g in chosen:
        bar.step()
        gives, n, takes, m, _ = given_taken({g})
        if m < 10:
            continue
        rows.append((g, size[g], gives, takes, n, m))
    say(f"{dataset} {metric}: {len(rows)} {name}s, spread over their past projects; gives: the others' typical error "
        f"with its records taken out of the pool, less with them, on the steps its records feed into (points); takes: "
        f"its own, from its own past less from everyone's")
    if len(rows) < 8:
        say(f"  too few {name}s read")
    else:
        for g, h, gives, takes, n, m in rows:
            say(f"  {h} past projects: gives " + (f"{100 * gives:+.1f}" if gives is not None else "-")
                + f" ({n} steps fed), takes {100 * takes:+.1f} ({m} steps)")
        read = [r for r in rows if r[2] is not None]
        hs, gs, ts = ([r[k] for r in read] for k in (1, 2, 3))
        zero = f"takes exactly zero, own and pooled alike, for {sum(r[3] == 0 for r in rows)} {name}s"
        if len(read) < 3:                                # (2026-12-23) the descriptors confine every match to the party
            say(f"  {len(read)} {name}s feed another's step, too few to correlate; {zero}")
        else:
            say(f"  over the {len(read)} {name}s feeding a step, rank correlation: gives with past size "
                f"{shown(spearman(hs, gs))}, takes with past size {shown(spearman(hs, ts))}, gives with takes "
                f"{shown(spearman(gs, ts))}; {zero}")
    ordered = sorted(size, key=lambda g: (size[g], str(g)))
    quarter = max(1, len(ordered) // 4)
    for label, group in (("the largest quarter", set(ordered[-quarter:])),
                         ("the smallest quarter", set(ordered[:quarter]))):
        bar.step()
        gives, n, takes, m, spans = given_taken(group)
        shown_ = lambda v, span: ("-" if v is None else f"{100 * v:+.1f}"
                                  + (f" ({100 * span[0]:+.1f} to {100 * span[1]:+.1f})" if span else ""))
        say(f"  {label} ({len(group)} {name}s, {sum(size[g] for g in group)} past projects): gives "
            f"{shown_(gives, spans[0])} ({n} steps fed), takes, the group's records pooled against everyone's, "
            f"{shown_(takes, spans[1])} ({m} steps)")


def main(which):
    if which not in ("all", *PARTY):
        sys.exit(f"commons_give: {which} is not one of {', '.join(PARTY)}")
    for dataset in PARTY:
        if which in ("all", dataset):
            with across("commons-give.txt", dataset, list(PARTY)):
                run(dataset, lambda s="": print(s, flush=True))


if __name__ == "__main__":
    main(sys.argv[1])
