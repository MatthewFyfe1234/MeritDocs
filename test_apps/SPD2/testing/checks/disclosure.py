"""What is disclosed (2026-12-23, a review, data/llm-training/SNN.md 23): the share of projects whose records say what
went into them (SOURCES: the descriptor present where disclosed), by method; beside it, the share still published
(the publication's descriptor) and the share with a licence. Pass mark, fixed before its first run (SNN.md 23): under
half disclosing, in each method with LEAST or more projects.

   py -m testing.checks.disclosure <dataset>     writes the dataset's section of data/prospectingclaude/disclosure.txt"""

import sys

import business
from simulation import across
from simulation.outcomes import described

SOURCES = {"llm-training": {"disclosed": "model.datasets", "flag": "model.safeguards removed",
                            "methods": ("finetuning", "merge", "scratch", "continued"),
                            "published": ("publication.on the hub", "yes"), "licence": "publication.licence"}}
LEAST = 20


def run(M, c, say):
    rows = []                                              # (method, disclosed, still published, licensed)
    for i, sel in M["selections"].items():
        if described(M, i, c["flag"]) is None:            # the hub's models alone
            continue
        method = next((x.node for x in sel.instances.values() if x.node in c["methods"]), "none")
        key, yes = c["published"]
        rows.append((method, described(M, i, c["disclosed"]) is not None, described(M, i, key) == yes,
                     described(M, i, c["licence"]) is not None))
    share = lambda rs, k: sum(r[k] for r in rs) / len(rs)
    say(f"{len(rows)} models: name a dataset {share(rows, 1):.0%}, still on the hub {share(rows, 2):.0%}, a licence "
        f"{share(rows, 3):.0%}; by method:")
    held = []
    for method in sorted({r[0] for r in rows}):
        rs = [r for r in rows if r[0] == method]
        say(f"  {method} ({len(rs)}): a dataset {share(rs, 1):.0%}, on the hub {share(rs, 2):.0%}, a licence "
            f"{share(rs, 3):.0%}")
        if len(rs) >= LEAST:
            held.append(share(rs, 1) < 0.5)
    say(f"pass mark under half naming a dataset, each method with {LEAST} or more: "
        f"{'passed' if held and all(held) else 'not passed'}")


def main(dataset):
    if dataset not in SOURCES:
        sys.exit(f"disclosure: one of {', '.join(SOURCES)}")
    M = business.load_model(dataset)
    with across("disclosure.txt", dataset, list(SOURCES)):
        run(M, SOURCES[dataset], lambda s="": print(s, flush=True))


if __name__ == "__main__":
    main(*sys.argv[1:])
