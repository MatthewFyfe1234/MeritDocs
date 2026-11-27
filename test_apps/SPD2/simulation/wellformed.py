"""The well-formedness condition, checked on every project of every dataset: every step a selection derives has a
source, a product reaching it (e ~> v, business.structure.derivation.reaches) from another of the project's steps
or from outside the process. A step with none could never be given what it works on. Also, beside it, the
condition's mirror: every step's product reaches another of the project's steps or leaves the process, so no work is
made for nothing. Counts each dataset's projects that break either, and the steps that do most often.

   py -m simulation.wellformed      writes data/prospectingclaude/wellformed.txt"""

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
    main()
