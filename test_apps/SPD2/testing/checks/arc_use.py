"""How far the projects follow each arc of the master: of the projects whose derived process holds the arc's source
   step (every project, for an arc from outside), those that follow it, holding its target too. A project that skips
   the target does not follow the arc, though its product may pass on through the skipped step to a later one
   (business.structure.derivation.reaches): those are counted apart, as passed on (2026-12-15: before, counted in the
   share). An arc no project follows, or few, rests on little. Each arc shown with its basis and the source it cites,
   from master_process.json.

   py -m testing.checks.arc_use <dataset>      writes data/<dataset>/prospectingclaude/arc-use.txt"""

import json
import sys

import business
from business.structure.derivation import derive, reaches
from business.structure.process import OUTSIDE
from simulation import results
from simulation.progress import Progress

FEW = 10                                         # projects following an arc, below which it rests on little


def run(dataset):
    M = business.load_model(dataset)
    G, mu = M["G"], M["mu"]
    raw = json.loads((business.dataset_dir(dataset) / "master_process.json").read_text(encoding="utf-8"))["arcs"]
    meta = {(a["src"], a["tgt"]): a for a in raw}            # OUTSIDE is None, as in the file
    n = len(G.arcs)
    held, direct, passed, around = [0] * n, [0] * n, [0] * n, [0] * n    # by the arc's place in G.arcs
    after = {}                                           # each step's steps downstream in the master, itself aside
    for s in G.steps:
        seen, todo = set(), [s]
        while todo:
            here = todo.pop()
            for a in G.arcs:
                if a.src == here and a.tgt is not OUTSIDE and a.tgt not in seen:
                    seen.add(a.tgt)
                    todo.append(a.tgt)
        after[s] = seen - {s}
    bar = Progress("projects", len(M["selections"]))
    for S in M["selections"].values():
        bar.step()
        steps = derive(S, mu, G).steps
        for i, e in enumerate(G.arcs):
            if e.src is not OUTSIDE and e.src not in steps:
                continue
            held[i] += 1
            if e.tgt is OUTSIDE or e.tgt in steps:
                direct[i] += 1
                # a step the project derived between the two ends (2026-12-16): for an arc standing for a skip (the
                # dockets' moves) the case went through it, not along the arc; an arc carrying a product of its own
                # past those steps (an outbreak's measures into its report) is followed either way
                around[i] += e.src is not OUTSIDE and e.tgt is not OUTSIDE and any(
                    w in after[e.src] and e.tgt in after[w] for w in steps - {e.src, e.tgt})
            elif any(reaches(e, v, steps, G) for v in (steps - {e.src}) | {OUTSIDE}):
                passed[i] += 1
    lines = [f"{dataset}: each arc, of the projects holding its source, those holding its target too (with no step "
             f"they derived between the two ends, apart), and those passing its product on past the target; fewer than "
             f"{FEW} following it marked *"]
    for i in sorted(range(n), key=lambda i: -direct[i] / max(held[i], 1)):
        e = G.arcs[i]
        a = meta.get((e.src, e.tgt), {})
        lines.append(f"  {'*' if direct[i] < FEW else ' '} {e.src or 'outside'} -> {e.tgt or 'outside'}: "
                     f"{direct[i]} of {held[i]} ({direct[i] / max(held[i], 1):.0%}; nothing between "
                     f"{direct[i] - around[i]}, {(direct[i] - around[i]) / max(held[i], 1):.0%}), "
                     f"passed on {passed[i]}, "
                     f"{a.get('basis', '?')}" + (f", {a['source']}" if a.get("source") else ""))
    lines.append(f"  {sum(t < FEW for t in direct)} of {n} arcs followed by fewer than {FEW} projects")
    print("\n".join(lines), flush=True)
    (results(dataset) / "arc-use.txt").write_text("\n".join(lines) + "\n", encoding="utf-8")


if __name__ == "__main__":
    run(sys.argv[1])
