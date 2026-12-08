"""Forecasting the process: the likelihood of a further selection, given the current selection and its descriptors,
from which nodes have followed which across past projects. A node's selection is dated by the first record of any step
it necessitates; every project is cut the same time after its start, half the median project's span, the nodes begun
by then its current selection and those begun after its further selections (none, for a project short of the cut). Projects ordered by their first record and halved (random
halves where the dates are shifted, MIMIC-IV); the first half learnt from, the second forecast.

For each project forecast and each node it has not yet selected (any node some learnt project selected later), the
chance it is selected later:

   base rate     the share of learnt projects not yet holding the node that went on to select it
   selection     the share among learnt projects with the same current selection (at least MIN of them, else the
                 base rate)
   descriptors   the share among those whose current instances also have the same descriptor values (numerical ones
                 in thirds of the learnt values), at least MIN of them, else the selection's

scored by the Brier score, as skill against the base rate (1 - score / base rate's score), over every pair and over the
pairs whose base rate lies between 0.05 and 0.95. All three are comparators: the model forecasts no extension, so this
reads what one could add.

   py -m simulation.next_nodes <dataset>|all     writes the dataset's section of data/prospectingclaude/next-nodes.txt"""

import sys
import zlib
from datetime import datetime

import business
from simulation import across
from simulation.evaluation import case_mix
from simulation.descriptors import RUNS

MIN = 20


def split(M):
    """Each project's (current nodes, later nodes, its current instances), and its first record's time."""
    steps = M["mu"].steps
    of = {}
    for x, ss in steps.items():
        for s in ss:
            of.setdefault(s, set()).add(x)
    times = {}
    for r in M["trace"]:
        if r.time is not None and r.step in of:
            at = times.setdefault(r.project, {})
            for x in of[r.step]:
                at[x] = min(at.get(x, r.time), r.time)
    dated = {}
    for p, at in times.items():
        if M["selections"].get(p) is None:
            continue
        try:
            dated[p] = {x: datetime.fromisoformat(str(t)[:19]) for x, t in at.items()}
        except (TypeError, ValueError):
            continue
    # one cut for every project, the same time after its start: half the median project's span. A cut at each
    # project's own midpoint would leave its last node always after it, so every project something to come, and
    # read when it ended; with one cut a short project has nothing more to come, as can be
    spans = sorted(max(w.values()) - min(w.values()) for w in dated.values())
    if not spans:
        return {}
    cut = spans[len(spans) // 2] / 2
    out = {}
    for p, when in dated.items():
        lo = min(when.values())
        now = frozenset(x for x, t in when.items() if t <= lo + cut)
        later = frozenset(x for x, t in when.items() if t > lo + cut)
        inst = [i for i in M["selections"][p].instances.values() if i.node in now]
        out[p] = (now, later, inst, lo)
    return out


def read(M):
    """The descriptors the forecasts read, over every metric (simulation.evaluation.case_mix); None, all, where a
       metric names none."""
    sets = [case_mix(M, m) for m in M["G"].metrics]
    return None if any(u is None for u in sets) else set().union(*sets)


def describe(inst, T, cuts, used=None):
    vals = []
    for i in inst:
        for d in T.nodes[i.node].descriptors:
            v = i.values.get(d.name)
            if v is None or (used is not None and (i.node, d.name) not in used):
                continue
            if d.kind == "numerical":
                c = cuts.get((i.node, d.name))
                try:
                    v = 0 if c is None else sum(float(v) > k for k in c)
                except (TypeError, ValueError):
                    continue
            vals.append((i.node, d.name, str(v)))
    return tuple(sorted(vals))


def run(dataset, say):
    M = business.load_model(dataset)
    T = M["T"]
    reads = read(M)
    cut = split(M)
    if dataset == "mimic-iv":
        learn = [p for p in cut if zlib.crc32(p.encode()) % 2 == 0]
        test = [p for p in cut if zlib.crc32(p.encode()) % 2 == 1]
    else:
        order = sorted(cut, key=lambda p: cut[p][3])
        learn, test = order[:len(order) // 2], order[len(order) // 2:]
    say(f"{dataset}: {len(cut)} projects with dated nodes, {len(learn)} learnt from, {len(test)} forecast; "
        f"{sum(bool(cut[p][1]) for p in cut)} select a node after the cut")
    if not learn or not test:
        return
    nums = {}
    for p in learn:
        for i in cut[p][2]:
            for d in T.nodes[i.node].descriptors:
                if d.kind == "numerical" and i.values.get(d.name) is not None:
                    try:
                        nums.setdefault((i.node, d.name), []).append(float(i.values[d.name]))
                    except (TypeError, ValueError):
                        pass
    cuts = {k: (sorted(v)[len(v) // 3], sorted(v)[2 * len(v) // 3]) for k, v in nums.items() if len(v) >= 3}
    held, went = {}, {}                                  # base rate: projects not holding y, and of those selecting it
    by_sel, by_desc = {}, {}                             # key -> [projects, {y: count}]
    candidates = set()
    for p in learn:
        now, later, inst, _ = cut[p]
        candidates |= later
        for k, table in ((now, by_sel), ((now, describe(inst, T, cuts, reads)), by_desc)):
            e = table.setdefault(k, [0, {}])
            e[0] += 1
            for y in later:
                e[1][y] = e[1].get(y, 0) + 1
    for p in learn:
        now, later, _, _ = cut[p]
        for y in candidates - now:
            held[y] = held.get(y, 0) + 1
            went[y] = went.get(y, 0) + (y in later)
    base = {y: went[y] / held[y] for y in held}
    scores = {"all": {"base": 0.0, "selection": 0.0, "descriptors": 0.0, "n": 0},
              "uncertain": {"base": 0.0, "selection": 0.0, "descriptors": 0.0, "n": 0}}
    used = {"selection": 0, "descriptors": 0, "projects": 0}
    for p in test:
        now, later, inst, _ = cut[p]
        s = by_sel.get(now)
        d = by_desc.get((now, describe(inst, T, cuts, reads)))
        used["projects"] += 1
        used["selection"] += bool(s and s[0] >= MIN)
        used["descriptors"] += bool(d and d[0] >= MIN)
        for y in candidates - now:
            b = base[y]
            fs = s[1].get(y, 0) / s[0] if s and s[0] >= MIN else b
            fd = d[1].get(y, 0) / d[0] if d and d[0] >= MIN else fs
            o = 1.0 if y in later else 0.0
            for name in ("all", "uncertain") if 0.05 <= b <= 0.95 else ("all",):
                c = scores[name]
                c["base"] += (b - o) ** 2
                c["selection"] += (fs - o) ** 2
                c["descriptors"] += (fd - o) ** 2
                c["n"] += 1
    say(f"  forecast from a matching current selection for {used['selection']} of {used['projects']} projects, "
        f"from matching descriptors too for {used['descriptors']}")
    for name, c in scores.items():
        if c["n"] and c["base"]:
            say(f"  Brier skill against the base rate, {name} pairs ({c['n']}): given the selection "
                f"{1 - c['selection'] / c['base']:+.3f}, given its descriptors too {1 - c['descriptors'] / c['base']:+.3f} "
                f"(base rate's Brier {c['base'] / c['n']:.4f})")


def main(which):
    names = [d for d, *_ in RUNS]
    for dataset in names:
        if which not in ("all", dataset):
            continue
        with across("next-nodes.txt", dataset, names):
            try:
                run(dataset, lambda s="": print(s, flush=True))
            except Exception as e:
                print(f"{dataset}: failed, {type(e).__name__}: {e}")


if __name__ == "__main__":
    main(sys.argv[1])
