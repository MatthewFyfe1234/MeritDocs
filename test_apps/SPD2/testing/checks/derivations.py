"""The build, derivation and extension, checked on every project of every dataset.

   variety      how many different processes the projects' selections derive (distinct sets of steps), and how many
                different selections of nodes
   coherence    the share of projects whose recorded steps are exactly the steps their selection derives
   extension    each project's selection grown a node at a time, in the order its work began (a node when the first
                of its steps was first recorded, a node with no steps with its first child, ancestors first), the
                process derived again after each addition: whether every step derived before is still derived, and
                every order between steps already derived still holds through some chain, as the definition says
                growth only adds; and how often an added step comes before a step already begun (late, the
                limitation the paper names)

   py -m testing.checks.derivations             writes data/derivations.txt"""

import json

import business
from simulation import results
from business.structure.derivation import derive, late
from business.structure.specification import read_selection


def closure(pairs):
    """Every (u, v) joined by a chain of pairs: an order bridged over a skipped step stays the same order
       once the step is added between."""
    after = {}
    for u, v in pairs:
        after.setdefault(u, set()).add(v)
    out = set()
    for u in after:
        seen, frontier = set(), list(after[u])
        while frontier:
            v = frontier.pop()
            if v not in seen:
                seen.add(v)
                frontier += after.get(v, ())
        out |= {(u, v) for v in seen}
    return out


def flatten(tree, parent=None, out=None):
    out = [] if out is None else out
    out.append((tree, parent))
    for c in tree.get("children", []):
        flatten(c, tree["id"], out)
    return out


def partial(tree, keep):
    """The tree pruned to the instances in keep (each with its ancestors kept)."""
    def walk(x):
        kids = [k for c in x.get("children", []) if (k := walk(c))]
        return {**x, "children": kids} if x["id"] in keep or kids else None
    return walk(tree)


def main():
    lines = ["Derivation and extension, every project of every dataset"]
    for d in sorted(n for n, p in business.folders().items() if (p / "selections.json").is_file()):
        if d == "generic":
            continue
        M = business.load_model(d)
        trees = json.loads((business.dataset_dir(d) / "selections.json").read_text(encoding="utf-8"))
        from testing.checks.trust import starts
        first = starts(M)                                # each step's start, however its records are dated
        variants, selections, grown, broken, lates, pairs = set(), set(), 0, 0, 0, {}
        for i, S in M["selections"].items():
            process = derive(S, M["mu"], M["G"])
            variants.add(frozenset(process.steps))
            selections.add(frozenset(x.node for x in S.instances.values()))
            # extension: instances in order of their steps' first record
            inst = flatten(trees[i])
            def start(x):
                ts = [first[(i, s)] for s in M["mu"].steps.get(x["node"], ()) if (i, s) in first]
                return min(ts) if ts else None
            order = sorted((x for x, _ in inst if start(x)), key=start)
            keep, before, ok, was_late = set(), None, True, False
            for x in order:
                keep.add(x["id"])
                p = derive(read_selection(partial(trees[i], keep)), M["mu"], M["G"])
                if before is not None:
                    if not before.steps <= p.steps or not closure(before.precedence) <= closure(p.precedence):
                        ok = False
                    executed = {s for s in before.steps if first.get((i, s), start(x)) < start(x)}
                    added = late(p, p.steps - before.steps, executed)
                    was_late |= bool(added)
                    order_now = closure(p.precedence) if added else set()
                    for s in added:
                        for fed in executed:
                            if (s, fed) in order_now:
                                pairs[(s, fed)] = pairs.get((s, fed), 0) + 1
                before = p
            grown += 1
            broken += not ok
            lates += was_late
        steps_of = {}
        for r in M["trace"]:
            steps_of.setdefault(r.project, set()).add(r.step)
        coherent = sum(steps_of.get(i, set()) == set(derive(S, M["mu"], M["G"]).steps)
                       for i, S in M["selections"].items())
        n = len(M["selections"])
        lines.append(f"  {d:<14} {n:6} projects: {len(variants):5} distinct processes from {len(selections):5} "
                     f"distinct selections; records match the derived steps in {coherent / n:.0%}; extension "
                     f"kept every step and order in {grown - broken} of {grown}; a step added after work it "
                     f"feeds had begun in {lates}")
        for (s, fed), c in sorted(pairs.items(), key=lambda kv: -kv[1])[:3]:
            lines.append(f"      {s} began after {fed}, which it precedes in the process ({c})")
        print("\n".join(lines[-1 - min(3, len(pairs)):]), flush=True)
    (results() / "derivations.txt").write_text("\n".join(lines) + "\n", encoding="utf-8")


if __name__ == "__main__":
    main()
