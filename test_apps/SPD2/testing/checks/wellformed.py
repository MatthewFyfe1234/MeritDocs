"""The well-formedness condition, checked on every project of every dataset: every step a selection derives has a
source, a product reaching it (e ~> v, business.structure.derivation.reaches) from another of the project's steps
or from outside the process. A step with none could never be given what it works on. Also, beside it, the
condition's mirror: every step's product reaches another of the project's steps or leaves the process, so no work is
made for nothing. Counts each dataset's projects that break either, and the steps that do most often.

   With a dataset (2026-12-05), each of its projects in turn: whether its derived process is well formed, and for a
   step with no source, the master's arcs into it and where their sources stand (not derived for the project, or
   derived but the product not reaching), to find the arc missing from the master.

   py -m testing.checks.wellformed      writes data/prospectingclaude/wellformed.txt
   py -m testing.checks.wellformed <dataset>      writes data/<dataset>/prospectingclaude/wellformed-projects.txt"""

from collections import Counter

import business
from business import DATA
from business.structure.derivation import derive, reaches
from business.structure.process import OUTSIDE
from simulation import results
from simulation.progress import Progress


def check(M):
    """(projects, those breaking the source condition, Counter of steps with no source, those breaking the mirror,
       Counter of steps whose product reaches nothing)."""
    G, mu = M["G"], M["mu"]
    no_source, no_sink = Counter(), Counter()
    bad_in = bad_out = 0
    bar = Progress("projects", len(M["selections"]))
    for S in M["selections"].values():
        bar.step()
        steps = derive(S, mu, G).steps
        sources = [e for e in G.arcs if e.src in steps or e.src is OUTSIDE]
        lacking = [v for v in steps if not any(reaches(e, v, steps, G) for e in sources)]
        dead = [u for u in steps if not any(reaches(e, v, steps, G) for e in G.arcs if e.src == u
                                            for v in (steps - {u}) | {OUTSIDE})]
        no_source.update(lacking)
        no_sink.update(dead)
        bad_in += bool(lacking)
        bad_out += bool(dead)
    return len(M["selections"]), bad_in, no_source, bad_out, no_sink


def projects(dataset):
    """Each project's derived process, well formed or not, and each source-less step's arcs in from the master."""
    M = business.load_model(dataset)
    G, mu = M["G"], M["mu"]
    lines, bad = [f"{dataset}: each project's derived process; for a step with no source, the master's arcs into it"], 0
    bar = Progress("projects", len(M["selections"]))
    for i, S in sorted(M["selections"].items()):
        bar.step()
        steps = derive(S, mu, G).steps
        sources = [e for e in G.arcs if e.src in steps or e.src is OUTSIDE]
        lacking = sorted(v for v in steps if not any(reaches(e, v, steps, G) for e in sources))
        bad += bool(lacking)
        lines.append(f"  {i}: {'well formed' if not lacking else 'no source at ' + ', '.join(lacking)} "
                     f"({len(steps)} steps)")
        for v in lacking:
            into = [e for e in G.arcs if e.tgt == v]
            lines.append(f"    {v}: arcs in " + ("; ".join(
                f"{'outside' if e.src is OUTSIDE else e.src} ({'derived' if e.src in steps else 'not derived'})"
                for e in into) or "none"))
    lines.append(f"  {bad} of {len(M['selections'])} projects with a step lacking a source")
    print("\n".join(lines), flush=True)
    (results(dataset) / "wellformed-projects.txt").write_text("\n".join(lines) + "\n", encoding="utf-8")


def main():
    lines = ["Well-formedness: every derived step has a source (a product from another of the project's steps or from "
             "outside); and, its mirror, every step's product reaches another step or leaves"]
    for d in sorted(p.name for p in DATA.iterdir() if (p / "selections.json").is_file()):
        if d == "generic":
            continue
        n, bad_in, no_source, bad_out, no_sink = check(business.load_model(d))
        top = lambda c: ", ".join(f"{s} {k}" for s, k in c.most_common(4)) or "none"
        lines.append(f"  {d}: {n} projects; without a source {bad_in} ({top(no_source)}); a product reaching nothing "
                     f"{bad_out} ({top(no_sink)})")
        print(lines[-1], flush=True)
    (results(None) / "wellformed.txt").write_text("\n".join(lines) + "\n", encoding="utf-8")


if __name__ == "__main__":
    import sys
    projects(sys.argv[1]) if len(sys.argv) > 1 else main()
