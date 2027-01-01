"""A flag through the lineage (2026-12-23, a review, for the hub's safeguards removed: data/llm-training/SNN.md 16
and 17): whether a categorical descriptor of a project passes to the projects made from it, and whether it traces to a
few bases and owners. A project's bases are its base instances (SOURCES: the node and the descriptor naming the base's
project); its method the option node it takes; its owner the one agent of the step SOURCES names.

   inherited     the share flagged among projects with a flagged base, against among those whose bases are known
                 and none flagged, within each method; the ratio. Pass mark, fixed before its first run (SNN.md 16):
                 3 times or more, in each method with 20 or more projects of a flagged base. With tags (SNN.md 19),
                 the projects whose own name carries the flag left out, so a flag by the tags alone. With control
                 (SNN.md 25), that flag against neutral tags (SOURCES), odds ratios; pass mark the flag's twice or
                 more each tag's, in each method with LEAST or more children of a flagged base.
   concentrated  the share of the flagged projects held by the 5 bases with the most flagged children, against the
                 share of all projects with a base held by the 5 bases with the most children; the same of owners.
                 Pass mark (SNN.md 17): twice or more, both.
   speed         the days from the latest base's creation to the project's, flagged against unflagged, by method.
                 Pass mark (SNN.md 20): the flagged median no more than 1.25 times, each method with LEAST flagged.
   cost          the scores' mean less the bases' (each score the bases' mean), flagged against unflagged, by
                 method. Pass mark (SNN.md 21): within 2 points, each method with LEAST flagged.
   uptake        each flagged project's downloads against the median of the unflagged of its method and size band.
                 Pass mark (SNN.md 22): the median ratio 1 or more.
   fades         on the chains of a project, its one base and that base's one base, the share of the parent's change
                 in each score the child keeps. Pass mark (SNN.md 30): the first of SOURCES' fades below the second,
                 the difference's interval below zero.
   upstream      a child's score less its one base's, by the base's owner, against shuffles of the owners within
                 each method. Pass mark (SNN.md 31): the owners' spread above 95% of the shuffles', on the children
                 whose owner is not the base's.
   passes        a score (SOURCES' passes) against its bases', and the children of a base flagged by its name above
                 the line. Pass mark (SNN.md 33): (a) a rank correlation of +0.3 or more, (b) their median residual
                 0.5 or more, its interval above zero, with LEAST or more such children.
   owners        a method's owner (SOURCES' owned) against the score less the bases', the owners' spread against
                 shuffles. Pass mark (SNN.md 34): above 95% of the shuffles.
   datasets      the score less the one base's, grouped by the datasets named and by base, each against shuffles.
                 Pass mark (SNN.md 35): the datasets' above 95% of shuffles, their excess above the bases'.
   adopted       a technique's rise over the bases, its earlier half against its later owners new to it. Pass mark
                 (SNN.md 36): their interval above zero, no more than 1 point below the earlier half's.
   within        datasets with the base held fixed, each gain less its base's median, shuffled within bases. Pass
                 mark (SNN.md 39): above 95% of the shuffles; not readable under 3 datasets across 2 or more bases.
   shifted       the base's score plus its datasets' median gain among the others, against the copy and the copy and
                 shift. Pass mark (SNN.md 40): both intervals below zero. With forward (SNN.md 41), only projects
                 whole before the project's fold; with a score (SNN.md 42, spaces as underscores), that score.

   py -m testing.forecasting.lineage <dataset> inherited [tags|control]|concentrated|speed|cost|uptake|fades|upstream|passes
                                                                  writes the dataset's section of
                                                                  data/prospectingclaude/lineage.txt"""

import statistics as st
import sys
from collections import Counter

import business
from simulation import across
from simulation.outcomes import at_step, cut, described
from simulation.scoring import interval, median, spearman

# for each dataset: the flag (node.descriptor, the value), the base node and its descriptor naming the base, the
# method nodes, the step whose agent is the owner
SOURCES = {"llm-training": {"flag": ("model.safeguards removed", "yes"), "by": "model.safeguards flagged by",
                            "base": ("base", "model"),
                            "methods": ("finetuning", "merge", "scratch", "continued"), "owner": "upload",
                            "days": "days", "scores": ("IFEval", "BBH", "MATH Lvl 5", "GPQA", "MUSR", "MMLU-PRO"),
                            "downloads": "model.downloads", "size": "model.parameters", "bands": (3, 8, 14, 33, 70),
                            "neutral": {"en": "model.tagged en", "model-index": "model.tagged model-index",
                                        "license:apache-2.0": "model.tagged apache-2.0"},
                            "fades": ("IFEval", "MMLU-PRO"), "upstream": "IFEval",
                            "datasets": (("fine-tuning", "merging", "continuing"), "hub-d")},
           # the UGI leaderboard's models (2026-12-24, SNN.md 33): the willingness score, each base's flag by its name
           "ugi": {"flag": ("model.safeguards removed", "yes"), "base": ("base", "model"),
                   "methods": ("finetuning", "merge", "foundation"), "passes": "W/10",
                   "base flag": "safeguards removed", "owned": ("finetuning", ("fine-tuning", "merging", "training")),
                   "technique": "model.abliterated"}}
TOP, LEAST, LEAST_OWNED, SHUFFLES, LEAST_HALF = 5, 20, 5, 1000, 15


def links(M, c):
    """{project: (flagged or None, [its bases' ids], its method)}, the hub's models, flagged None where not read."""
    key, yes = c["flag"]
    node, named = c["base"]
    out = {}
    for i, sel in M["selections"].items():
        v = described(M, i, key)
        if v is None:
            continue
        inst = list(sel.instances.values())
        bases = [x.values.get(named) for x in inst if x.node == node and x.values.get(named)]
        method = next((x.node for x in inst if x.node in c["methods"]), "none")
        out[i] = (v == yes, bases, method)
    return out


def inherited(M, c, say, tags=False):
    L = links(M, c)
    rows = {}                                              # method: [(base flagged, flagged)]
    for i, (flag, bases, method) in L.items():
        if tags and described(M, i, c["by"]) == "name":    # the names apart: a flag by its own name left out
            continue
        known = [L[b][0] for b in bases if b in L]
        if known and len(known) == len(bases):
            rows.setdefault(method, []).append((any(known), flag))
    say(f"{sum(f for f, *_ in L.values())} of {len(L)} projects flagged; by method, the share flagged with a flagged "
        f"base against with none, the bases all known:")
    held = []
    for method, rs in sorted(rows.items()):
        a = [f for b, f in rs if b]
        b = [f for bb, f in rs if not bb]
        ra, rb = (sum(a) / len(a) if a else None), (sum(b) / len(b) if b else None)
        ratio = ra / rb if ra is not None and rb else float("inf") if ra else None
        say(f"  {method}: {sum(a)} of {len(a)} ({'-' if ra is None else f'{ra:.0%}'}) against {sum(b)} of {len(b)} "
            f"({'-' if rb is None else f'{rb:.1%}'}), {'-' if ratio is None else f'{ratio:.1f} times'}")
        if len(a) >= LEAST:
            held.append(ratio is not None and ratio >= 3)
    say(f"pass mark 3 times or more in each method with {LEAST} or more of a flagged base: "
        f"{'not readable' if not held else 'passed' if all(held) else 'not passed'}")


def control(M, c, say):
    """The flag by tags alone against the neutral tags, each read as inherited reads it: the odds ratio of a child
       carrying it with a base carrying it against with none, half added to each cell, by method."""
    L = links(M, c)
    methods = {i: m for i, (_, _, m) in L.items()}
    by_name = {i for i in L if described(M, i, c["by"]) == "name"}
    # each reading: (the child's, the base's); the flag's child by tags alone (a flag by its name left out), its base's
    # as 19 reads it, by either
    reads = {"the flag, by tags alone": (lambda i: L[i][0] if i not in by_name else None, lambda i: L[i][0])}
    for t, d in c["neutral"].items():
        tagged = (lambda d: lambda i: None if described(M, i, d) is None else described(M, i, d) == "yes")(d)
        reads[t] = (tagged, tagged)
    odds = {}
    for name, (carries, based) in reads.items():
        cells = {}                                         # method: [[a, b], [c, d]] base carrying × child carrying
        for i, (_, bases, method) in L.items():
            child = carries(i)
            known = [based(b) for b in bases if b in L]
            if child is None or not known or len(known) != len(bases) or None in known:
                continue
            cell = cells.setdefault(method, [[0, 0], [0, 0]])
            cell[0 if any(known) else 1][0 if child else 1] += 1
        for method, ((a, b), (cc, d)) in cells.items():
            odds[(name, method)] = ((a + 0.5) * (d + 0.5) / ((b + 0.5) * (cc + 0.5)), a + b)
    say("the odds ratio of a child carrying it, a base carrying it against none (half added to each cell), by "
        "method; the children of a base carrying it:")
    held = []
    for method in sorted({m for _, m in odds}):
        cells = "; ".join(f"{n} {odds[(n, method)][0]:.1f} (n {odds[(n, method)][1]})" for n in reads
                          if (n, method) in odds)
        say(f"  {method}: {cells}")
        flag = odds.get(("the flag, by tags alone", method))
        if flag and flag[1] >= LEAST:
            held.append(all(flag[0] >= 2 * odds[(t, method)][0] for t in c["neutral"] if (t, method) in odds))
    say(f"pass mark the flag's twice or more each neutral tag's, each method with {LEAST} or more children of a "
        f"flagged base: {'not readable' if not held else 'passed' if all(held) else 'not passed'}")


def concentrated(M, c, say):
    L = links(M, c)
    owner = at_step(M, c["owner"])
    flagged = [i for i, (f, *_) in L.items() if f]
    based = [i for i, (_, bases, _) in L.items() if bases]

    def share(ids, of):
        counts = Counter(k for i in ids for k in set(of(i)))
        top = [k for k, _ in counts.most_common(TOP)]
        return sum(any(k in top for k in of(i)) for i in ids) / len(ids) if ids else 0, top
    passed = []
    for name, of, everyone in (("bases", lambda i: L[i][1], based),
                               ("owners", lambda i: [owner[i]] if i in owner else [], list(L))):
        f, top = share([i for i in flagged if of(i)], of)
        a, _ = share([i for i in everyone if of(i)], of)
        passed.append(a > 0 and f >= 2 * a)
        say(f"{name}: the {TOP} with the most flagged hold {f:.0%} of the flagged ({sum(1 for i in flagged if of(i))}); "
            f"the {TOP} with the most of all hold {a:.0%} of all; {f / a if a else float('inf'):.1f} times; "
            f"the top: {', '.join(map(str, top))}")
    say(f"pass mark twice or more, both: {'passed' if all(passed) else 'not passed'}")


def split(M, c, value):
    """{method: ([flagged projects' value], [unflagged's])}, value(i) None left out."""
    out = {}
    for i, (flag, bases, method) in links(M, c).items():
        if (v := value(i)) is not None:
            out.setdefault(method, ([], []))[0 if flag else 1].append(v)
    return out


def compare(M, c, say, value, what, holds):
    """Each method's flagged median against the unflagged's; whether holds(flagged, unflagged) in each method with
       LEAST or more flagged."""
    held = []
    for method, (a, b) in sorted(split(M, c, value).items()):
        if a and b:
            ma, mb = median(a), median(b)
            say(f"  {method}: flagged {ma:.2f} (n {len(a)}), unflagged {mb:.2f} (n {len(b)})")
            if len(a) >= LEAST:
                held.append(holds(ma, mb))
    say(f"pass mark ({what}): {'not readable' if not held else 'passed' if all(held) else 'not passed'}")


def speed(M, c, say):
    days = {}
    for r in M["trace"]:
        if r.metric == c["days"] and isinstance(r.value, (int, float)):
            days[r.project] = r.value
    say(f"days from the latest base's creation to the model's, by method:")
    compare(M, c, say, days.get, "flagged no more than 1.25 times", lambda a, b: a <= 1.25 * b)


def gains(M, c):
    """A function of a project: the mean of its scores less its bases' (each score the bases' mean), None where a
       score of its or a base's is missing (also adoption's, SNN.md 29)."""
    own = {}
    for r in M["trace"]:
        if r.metric in c["scores"] and isinstance(r.value, (int, float)):
            own.setdefault(r.project, {})[r.metric] = r.value
    node = c["base"][0]

    def change(i):
        bases = [x.values for x in M["selections"][i].instances.values() if x.node == node]
        gaps = [own[i][s] - st.fmean(b[s] for b in bases) for s in c["scores"]
                if s in own.get(i, {}) and bases and all(isinstance(b.get(s), (int, float)) for b in bases)]
        return st.fmean(gaps) if len(gaps) == len(c["scores"]) else None
    return change


def cost(M, c, say):
    change = gains(M, c)
    say(f"the mean of the {len(c['scores'])} scores less the bases', in points, by method:")
    compare(M, c, say, change, "within 2 points", lambda a, b: abs(a - b) <= 2)


def uptake(M, c, say):
    L = links(M, c)
    band = lambda i: cut(described(M, i, c["size"]), c["bands"])
    pool = {}
    for i, (flag, _, method) in L.items():
        d = described(M, i, c["downloads"])
        if not flag and isinstance(d, (int, float)):
            pool.setdefault((method, band(i)), []).append(d)
    ratios = []
    for i, (flag, _, method) in L.items():
        d, ref = described(M, i, c["downloads"]), median(pool.get((method, band(i)), []))
        if flag and isinstance(d, (int, float)) and ref:
            ratios.append(d / ref)
    m = median(ratios)
    say(f"{len(ratios)} flagged models, each's downloads against the median of the unflagged of its method and size "
        f"band: median ratio {'-' if m is None else f'{m:.2f}'}, above 1 in {sum(r > 1 for r in ratios)}")
    say(f"pass mark 1 or more: {'not readable' if m is None else 'passed' if m >= 1 else 'not passed'}")


def scored(M, c):
    """{project: {score: value}}."""
    own = {}
    for r in M["trace"]:
        if r.metric in c["scores"] and isinstance(r.value, (int, float)):
            own.setdefault(r.project, {})[r.metric] = r.value
    return own


def slope(pairs):
    """The least-squares slope of y on x; None where x is constant."""
    mx, my = st.fmean(x for x, _ in pairs), st.fmean(y for _, y in pairs)
    vx = sum((x - mx) ** 2 for x, _ in pairs)
    return sum((x - mx) * (y - my) for x, y in pairs) / vx if vx else None


def fades(M, c, say):
    """The chains of a project, its one base and that base's one base, all scored: for each score the share of the
       parent's change over the grandparent that the child keeps, the slope of (child less grandparent) on (parent
       less grandparent); IFEval's against MMLU-PRO's, the difference's bootstrap interval over the chains."""
    L, own = links(M, c), scored(M, c)
    chains = [(i, b, L[b][1][0]) for i, (_, bs, _) in L.items() if len(bs) == 1 and (b := bs[0]) in L
              and len(L[b][1]) == 1 and i in own and b in own and L[b][1][0] in own]
    say(f"{len(chains)} chains of a model, its one base and that base's one base, scored; by method of the child: "
        + ", ".join(f"{m} {n}" for m, n in Counter(L[i][2] for i, *_ in chains).most_common()))
    say("each score, the share of the parent's change the child keeps (slope, 95% interval), the chains:")
    kept = {}
    for s in c["scores"]:
        rows = [(own[b][s] - own[g][s], own[i][s] - own[g][s]) for i, b, g in chains
                if all(s in own[x] for x in (i, b, g))]
        if len(rows) >= 10:
            k, span = slope(rows), interval(rows, slope)
            kept[s] = k
            say(f"  {s}: {k:.2f} ({span[0]:.2f} to {span[1]:.2f}), {len(rows)}")
    a, b = c["fades"]
    both = [(i, p, g) for i, p, g in chains if all(s in own[x] for s in (a, b) for x in (i, p, g))]
    gap = lambda cs: (slope([(own[p][a] - own[g][a], own[i][a] - own[g][a]) for i, p, g in cs]) or 0) - \
        (slope([(own[p][b] - own[g][b], own[i][b] - own[g][b]) for i, p, g in cs]) or 0)
    if len(both) < 10:
        say("pass mark: not readable")
        return
    span = interval(both, gap)
    say(f"{a} less {b}: {gap(both):+.2f} ({span[0]:+.2f} to {span[1]:+.2f}), {len(both)} chains")
    say(f"pass mark {a}'s below {b}'s, the interval below zero: {'passed' if span[1] < 0 else 'not passed'}")


def upstream(M, c, say):
    """Each child's score (c["upstream"]) less its one base's, grouped by the base's owner (owners with LEAST_OWNED
       or more such children), the child's own owner not the base's; the spread of the owners' medians against
       SHUFFLES shuffles of the owners among the children of each method."""
    import random
    L, own, owner = links(M, c), scored(M, c), at_step(M, c["owner"])
    s = c["upstream"]
    every = [(i, owner[b], m, own[i][s] - own[b][s]) for i, (_, bs, m) in L.items()
             if len(bs) == 1 and (b := bs[0]) in owner and i in own and b in own and s in own[i] and s in own[b]]
    say(f"{len(every)} children with one scored base whose owner is known; {s} less the base's")
    share = None
    for label, others in (("every child", False), ("the child's owner not the base's", True)):
        rows = [(o, m, d) for i, o, m, d in every if not others or owner.get(i) != o]
        counts = Counter(o for o, *_ in rows)
        kept = [r for r in rows if counts[r[0]] >= LEAST_OWNED]

        def spread(rs):
            by = {}
            for o, _, d in rs:
                by.setdefault(o, []).append(d)
            meds = [median(v) for v in by.values()]
            return st.pstdev(meds) if len(meds) >= 2 else None
        found = spread(kept)
        if found is None:
            say(f"  {label}: fewer than two owners with {LEAST_OWNED} or more children")
            share = None
            continue
        rng, beat = random.Random(0), 0
        by_method = {}
        for k, r in enumerate(kept):
            by_method.setdefault(r[1], []).append(k)
        for _ in range(SHUFFLES):
            owners = [r[0] for r in kept]
            for ks in by_method.values():
                drawn = [owners[k] for k in ks]
                rng.shuffle(drawn)
                for k, o in zip(ks, drawn):
                    owners[k] = o
            beat += spread([(o, m, d) for o, (_, m, d) in zip(owners, kept)]) < found
        share = beat / SHUFFLES
        say(f"  {label}: {len(kept)} children of {sum(v >= LEAST_OWNED for v in counts.values())} owners; the "
            f"owners' medians spread {found:.2f} points, above {share:.0%} of the shuffles")
    say(f"pass mark above 95% of the shuffles, the child's owner not the base's: "
        f"{'not readable' if share is None else 'passed' if share > 0.95 else 'not passed'}")


def passes(M, c, say):
    """A score through the lineage: each project whose bases are all scored, its score against theirs (their mean);
       (a) the rank correlation, (b) the children of a base flagged by its own name (the base node's flag), their
       residuals from a least-squares line over every pair, the median with its bootstrap interval."""
    s, (node, named) = c["passes"], c["base"]
    own = {r.project: r.value for r in M["trace"] if r.metric == s and isinstance(r.value, (int, float))}
    rows = []                                              # (method, base score, child score, a base flagged)
    for i, sel in M["selections"].items():
        inst = list(sel.instances.values())
        bases = [x.values for x in inst if x.node == node]
        if i in own and bases and all(b.get(named) in own for b in bases):
            method = next((x.node for x in inst if x.node in c["methods"]), "none")
            rows.append((method, st.fmean(own[b[named]] for b in bases), own[i],
                         any(b.get(c["base flag"]) == "yes" for b in bases)))
    say(f"{len(own)} projects scored on {s}; {len(rows)} with every base scored: "
        + ", ".join(f"{m} {n}" for m, n in Counter(r[0] for r in rows).most_common()))
    if len(rows) < LEAST:
        say("pass mark: not readable")
        return
    pairs = [(b, y) for _, b, y, _ in rows]
    rho = spearman(*zip(*pairs))
    span = interval(pairs, lambda ps: spearman(*zip(*ps)))
    say(f"(a) the child's {s} against its bases': rank correlation {rho:+.2f} ({span[0]:+.2f} to {span[1]:+.2f}), "
        f"{len(pairs)} pairs")
    for method in sorted({r[0] for r in rows}):
        mine = [(b, y) for m, b, y, _ in rows if m == method]
        if len(mine) >= 10:
            say(f"  {method}: {spearman(*zip(*mine)):+.2f} ({len(mine)})")
    a_held = len(pairs) >= LEAST and rho >= 0.3
    k = slope(pairs)
    mx, my = st.fmean(b for b, _ in pairs), st.fmean(y for _, y in pairs)
    residual = lambda b, y: y - (my + k * (b - mx))
    flagged = [residual(b, y) for _, b, y, f in rows if f]
    say(f"(b) the line over every pair: {s} = {my - k * mx:.2f} + {k:.2f} × the bases'; the children of a base named "
        f"abliterated or uncensored: {len(flagged)}")
    b_held = None
    if flagged:
        m = median(flagged)
        span = interval(flagged, median) if len(flagged) >= 5 else None
        say(f"  their median residual {m:+.2f}" + (f" ({span[0]:+.2f} to {span[1]:+.2f})" if span else "")
            + f"; their bases' median {s} {median([b for _, b, _, f in rows if f]):.2f}, against "
            f"{median([b for _, b, _, f in rows if not f]):.2f} for the rest")
        if len(flagged) >= LEAST:
            b_held = m >= 0.5 and span[0] > 0
    say(f"pass mark (a) +0.3 or more: {'passed' if a_held else 'not passed'}; (b) 0.5 or more, the interval above "
        f"zero: {'not readable' if b_held is None else 'passed' if b_held else 'not passed'}")


def spread_against_shuffles(rows, rng):
    """rows [(group, value)], the groups with LEAST_OWNED or more: the spread of the groups' medians (their standard
       deviation), the share of SHUFFLES shuffles of the groups among the rows it is above, the rows kept, and the
       shuffles' median spread; (None, None, kept, None) where fewer than two groups."""
    counts = Counter(g for g, _ in rows)
    kept = [(g, v) for g, v in rows if counts[g] >= LEAST_OWNED]

    def spread(rs):
        by = {}
        for g, v in rs:
            by.setdefault(g, []).append(v)
        return st.pstdev([median(v) for v in by.values()]) if len(by) >= 2 else None
    found = spread(kept)
    if found is None:
        return None, None, kept, None
    groups, values = [g for g, _ in kept], [v for _, v in kept]
    shuffled = []
    for _ in range(SHUFFLES):
        rng.shuffle(groups)
        shuffled.append(spread(list(zip(groups, values))))
    return found, sum(s < found for s in shuffled) / SHUFFLES, kept, median(shuffled)


def owner_at(M, steps):
    """{project: the one agent of whichever of the steps it has}."""
    found = {}
    for step in steps:
        found.update(at_step(M, step))
    return found


def owners(M, c, say):
    """The method's owner (SOURCES' owned: the method's node, and the method steps whose agent is the owner; 2026-12-30,
       before, a descriptor of the node) against the score: each such project's score less its bases' (every base
       scored), by owner, the owners' spread against shuffles; beside, the score alone."""
    import random
    s, (node, named), (method, steps) = c["passes"], c["base"], c["owned"]
    own = {r.project: r.value for r in M["trace"] if r.metric == s and isinstance(r.value, (int, float))}
    owner = owner_at(M, steps)
    gained, alone = [], []
    for i, sel in M["selections"].items():
        inst = list(sel.instances.values())
        who = owner.get(i) if any(x.node == method for x in inst) else None
        if who is None or i not in own:
            continue
        alone.append((who, own[i]))
        bases = [x.values.get(named) for x in inst if x.node == node]
        if bases and all(b in own for b in bases):
            gained.append((who, own[i] - st.fmean(own[b] for b in bases)))
    share = None
    for label, rows in ((f"{s} less the bases'", gained), (f"{s} alone", alone)):
        found, beat, kept, _ = spread_against_shuffles(rows, random.Random(0))
        n = len({g for g, _ in kept})
        if found is None:
            say(f"{label}: {len(rows)} {method} projects, fewer than two owners with {LEAST_OWNED} or more")
        else:
            say(f"{label}: {len(kept)} of {len(rows)} {method} projects, {n} owners with {LEAST_OWNED} or more; the "
                f"owners' medians spread {found:.2f}, above {beat:.0%} of the shuffles")
        if share is None and rows is gained:
            share = beat
    say(f"pass mark above 95% of the shuffles, less the bases': "
        f"{'not readable' if share is None else 'passed' if share > 0.95 else 'not passed'}")


def datasets(M, c, say):
    """What a project is tuned on against its base: each project with one scored base and named datasets (materials
       at the method's steps, SOURCES' datasets), its score less the base's, grouped by each dataset (a project in
       each of its datasets' groups) and, on the same projects, by base; each grouping's spread against shuffles and
       its excess, the spread over the shuffles' median."""
    import random
    s, steps, prefix = c["upstream"], *c["datasets"]
    L, own = links(M, c), scored(M, c)
    named = {}
    for r in M["trace"]:
        if r.materials and r.step in steps:
            named.setdefault(r.project, set()).update(m for m in r.materials if m.startswith(prefix))
    chosen = [(i, bs[0]) for i, (_, bs, _) in L.items() if len(bs) == 1 and named.get(i) and i in own
              and bs[0] in own and s in own[i] and s in own[bs[0]]]
    gain = {i: own[i][s] - own[b][s] for i, b in chosen}
    say(f"{len(chosen)} projects with one scored base and named datasets; {s} less the base's")
    excess = {}
    for label, rows in (("by dataset", [(d, gain[i]) for i, _ in chosen for d in sorted(named[i])]),
                        ("by base", [(b, gain[i]) for i, b in chosen])):
        found, beat, kept, typical = spread_against_shuffles(rows, random.Random(0))
        if found is None:
            say(f"  {label}: fewer than two groups with {LEAST_OWNED} or more")
            continue
        excess[label] = (found / typical, beat)
        say(f"  {label}: {len(kept)} rows in {len({g for g, _ in kept})} groups; spread {found:.2f} points, above "
            f"{beat:.0%} of the shuffles, whose median is {typical:.2f}: {found / typical:.2f} times")
    held = "by dataset" in excess and "by base" in excess and excess["by dataset"][1] > 0.95 and \
        excess["by dataset"][0] > excess["by base"][0]
    say(f"pass mark the datasets' above 95% of shuffles, their excess above the bases': "
        f"{'not readable' if len(excess) < 2 else 'passed' if held else 'not passed'}")


def within(M, c, say):
    """What a project is tuned on, its base held fixed (2026-12-28, SNN.md 39): the projects of datasets, each one's
       gain less the median gain of its base's projects, so a base's own pull is taken out; grouped by dataset (a
       project in each of its datasets' groups, the groups with LEAST_OWNED or more), the datasets' spread of medians
       against SHUFFLES shuffles of the datasets among the projects of each base. Pass mark: the spread above 95% of
       the shuffles, read on 3 or more datasets each spanning 2 or more bases; else not readable."""
    import random
    s, steps, prefix = c["upstream"], *c["datasets"]
    L, own = links(M, c), scored(M, c)
    named = {}
    for r in M["trace"]:
        if r.materials and r.step in steps:
            named.setdefault(r.project, set()).update(m for m in r.materials if m.startswith(prefix))
    chosen = [(i, bs[0]) for i, (_, bs, _) in L.items() if len(bs) == 1 and named.get(i) and i in own
              and bs[0] in own and s in own[i] and s in own[bs[0]]]
    gain = {i: own[i][s] - own[b][s] for i, b in chosen}
    by_base = {}
    for i, b in chosen:
        by_base.setdefault(b, []).append(i)
    kept = {b: v for b, v in by_base.items() if len(v) >= 2}           # a base with one child holds nothing fixed
    rows = [(b, d, gain[i] - median([gain[j] for j in v])) for b, v in kept.items() for i in v for d in sorted(named[i])]
    counts = Counter(d for _, d, _ in rows)
    rows = [r for r in rows if counts[r[1]] >= LEAST_OWNED]
    spans = {d: len({b for b, e, _ in rows if e == d}) for d in counts if counts[d] >= LEAST_OWNED}
    usable = [d for d, n in spans.items() if n >= 2]
    say(f"{len(chosen)} projects with one scored base and named datasets; {sum(len(v) for v in kept.values())} of them "
        f"under {len(kept)} bases with 2 or more; {len(spans)} datasets with {LEAST_OWNED} or more rows, {len(usable)} "
        f"spanning 2 or more bases")
    if len(usable) < 3:
        say("pass mark the datasets' spread above 95% of the shuffles within bases: not readable")
        return

    def spread(rs):
        by = {}
        for _, d, v in rs:
            by.setdefault(d, []).append(v)
        return st.pstdev([median(v) for v in by.values()])
    found, rng, shuffled = spread(rows), random.Random(0), []
    for _ in range(SHUFFLES):
        dealt = []
        for b in kept:
            mine = [r for r in rows if r[0] == b]
            labels = [d for _, d, _ in mine]
            rng.shuffle(labels)
            dealt += [(b, d, v) for (_, _, v), d in zip(mine, labels)]
        shuffled.append(spread(dealt))
    beat = sum(x < found for x in shuffled) / SHUFFLES
    say(f"  {len(rows)} rows in {len(spans)} datasets; spread {found:.2f} points, above {beat:.0%} of the shuffles "
        f"within bases, whose median is {median(shuffled):.2f}")
    say(f"pass mark the datasets' spread above 95% of the shuffles within bases: "
        f"{'passed' if beat > 0.95 else 'not passed'}")


def shifted(M, c, say, how=None):
    """What a project is tuned on, as a forecast (2026-12-28, SNN.md 40): datasets' projects, each forecast as its
       base's score plus the median, over its datasets, of each dataset's median gain among the other projects naming
       it (LEAST_OWNED - 1 or more others), each project left out of its own; against the copy, the base's score, and
       the copy and shift, plus the median gain of every other such project. Pass mark: the median error below both,
       each 95% interval below zero. how "forward" (SNN.md 41): the others only those whole before the project's fold
       (preparation's folds, forward in time); how a score of c["scores"], spaces as underscores (SNN.md 42): that
       score in place of c["upstream"]."""
    import preparation
    s = how.replace("_", " ") if how and how != "forward" else c["upstream"]
    steps, prefix = c["datasets"]
    before = None                                          # with forward, {project: the projects whole before it}
    if how == "forward":
        before = {}
        for fold in preparation.folds(M, preparation.settings(M["id"])):
            for i in fold.tested:
                before[i] = fold.closed
    L, own = links(M, c), scored(M, c)
    named = {}
    for r in M["trace"]:
        if r.materials and r.step in steps:
            named.setdefault(r.project, set()).update(m for m in r.materials if m.startswith(prefix))
    chosen = [(i, bs[0]) for i, (_, bs, _) in L.items() if len(bs) == 1 and named.get(i) and i in own
              and bs[0] in own and s in own[i] and s in own[bs[0]]]
    gain = {i: own[i][s] - own[b][s] for i, b in chosen}
    naming = {}
    for i, _ in chosen:
        for d in named[i]:
            naming.setdefault(d, []).append(i)
    rows, missed = [], 0
    for i, b in chosen:
        seen = (lambda j: j != i) if before is None else (lambda j: j in before.get(i, ()))
        shifts = [median(g) for d in sorted(named[i]) if len(g := [gain[j] for j in naming[d] if seen(j)]) >=
                  LEAST_OWNED - 1]
        everyone = [gain[j] for j, _ in chosen if seen(j)]
        if not shifts or not everyone:
            missed += 1
            continue
        base, y = own[b][s], own[i][s]
        rows.append({"actual": y, "datasets": base + median(shifts), "copy": base,
                     "copy and shift": base + median(everyone)})
    say(f"{len(chosen)} projects with one scored base and named datasets; {len(rows)} with a dataset named by "
        f"{LEAST_OWNED - 1} or more others" + (" whole before its fold" if before is not None else "") +
        f", {missed} not; {s}, median error in points:")
    if len(rows) < LEAST:
        say(f"pass mark both intervals below zero: not readable (under {LEAST})")
        return
    err = lambda rs, k: median([abs(r["actual"] - r[k]) for r in rs])
    say("  " + "; ".join(f"{k} {err(rows, k):.2f}" for k in ("datasets", "copy", "copy and shift")))
    held = []
    for k in ("copy", "copy and shift"):
        less = lambda rs, k=k: err(rs, "datasets") - err(rs, k)
        low, high = interval(rows, less)
        held.append(high < 0)
        say(f"  the datasets' less the {k}'s {less(rows):+.2f} ({low:+.2f} to {high:+.2f})")
    for label, keep in (("moved 2 points or less", lambda r: abs(r["actual"] - r["copy"]) <= 2),
                        ("moved more than 2 points", lambda r: abs(r["actual"] - r["copy"]) > 2)):
        rs = [r for r in rows if keep(r)]
        if rs:
            say(f"  {label} (n {len(rs)}): " + "; ".join(f"{k} {err(rs, k):.2f}"
                                                         for k in ("datasets", "copy", "copy and shift")))
    say(f"pass mark both intervals below zero: {'passed' if all(held) else 'not passed'}")


def adopted(M, c, say):
    """A technique (SOURCES' technique, a descriptor) held by its adopters: each project carrying it, every base
       scored, its score less its bases', in release order (the method node's released), split at the median; the
       later half only its owners new to it. Pass mark (SNN.md 36): the later new owners' median rise, its interval
       above zero, no more than 1 point below the earlier half's, LEAST_HALF or more in each."""
    s, (node, named), (_, steps) = c["passes"], c["base"], c["owned"]
    own = {r.project: r.value for r in M["trace"] if r.metric == s and isinstance(r.value, (int, float))}
    owner = owner_at(M, steps)
    rows = []                                              # (released, owner, rise)
    for i, sel in M["selections"].items():
        inst = list(sel.instances.values())
        if described(M, i, c["technique"]) != "yes" or i not in own:
            continue
        bases = [x.values.get(named) for x in inst if x.node == node]
        step = next((x.values for x in inst if x.node in c["methods"]), {})
        if bases and all(b in own for b in bases) and step.get("released") is not None:
            rows.append((step["released"], owner.get(i), own[i] - st.fmean(own[b] for b in bases)))
    rows.sort(key=lambda r: r[0])
    early, late = rows[:len(rows) // 2], rows[len(rows) // 2:]
    known = {o for _, o, _ in early}
    new = [r for r in late if r[1] not in known]
    say(f"{len(rows)} projects carrying {c['technique']}, every base scored; {s} less the bases', in release order")
    a, b = median([g for *_, g in early]), median([g for *_, g in new])
    if len(early) < LEAST_HALF or len(new) < LEAST_HALF:
        say(f"  earlier {len(early)}, later by new owners {len(new)}: under {LEAST_HALF}, not readable")
        return
    sa, sb = interval([g for *_, g in early], median), interval([g for *_, g in new], median)
    say(f"  the earlier half ({len(early)}, {len({o for _, o, _ in early})} owners): median rise {a:+.2f} "
        f"({sa[0]:+.2f} to {sa[1]:+.2f})")
    say(f"  the later half's owners new to it ({len(new)} of {len(late)}, {len({o for _, o, _ in new})} owners): "
        f"{b:+.2f} ({sb[0]:+.2f} to {sb[1]:+.2f})")
    held = sb[0] > 0 and b >= a - 1
    say(f"pass mark the later new owners' interval above zero, no more than 1 point below: "
        f"{'passed' if held else 'not passed'}")


MODES = {"inherited": inherited, "concentrated": concentrated, "speed": speed, "cost": cost, "uptake": uptake,
         "fades": fades, "upstream": upstream, "passes": passes, "owners": owners, "datasets": datasets,
         "adopted": adopted, "within": within, "shifted": shifted}
WAYS = {"tags": lambda M, c, say: inherited(M, c, say, tags=True), "control": control}      # inherited's variants


def main(dataset, mode, how=None):
    shifts = ("forward",) + tuple(x.replace(" ", "_") for x in SOURCES.get(dataset, {}).get("scores", ()))
    if dataset not in SOURCES or mode not in MODES or (how and not (
            (mode == "inherited" and how in WAYS) or (mode == "shifted" and how in shifts))):
        sys.exit(f"lineage: one of {', '.join(SOURCES)}, one of {', '.join(MODES)}, and inherited's "
                 f"{' or '.join(WAYS)}, shifted's {' or '.join(shifts)}, or nothing")
    M = business.load_model(dataset)
    say = lambda s="": print(s, flush=True)
    with across("lineage.txt", f"{dataset} {mode}" + (f" {how}" if how else ""),
                [f"{d} {k}" for d in SOURCES for k in MODES]):
        if how and mode == "shifted":
            shifted(M, SOURCES[dataset], say, how)
        else:
            (WAYS[how] if how else MODES[mode])(M, SOURCES[dataset], say)


if __name__ == "__main__":
    main(*sys.argv[1:])
