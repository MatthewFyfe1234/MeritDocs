"""After an importer change: whether each project's recorded steps are exactly the steps its selection derives
(2026-11-28; testing.checks.derivations checks it for every dataset at once, with variety and extension). A project
whose records stop short (an order before packing, a task never delivered) shows as derived but unrecorded.

   py -m testing.checks.coherence <dataset> [...]      prints, for each, the projects matching and the commonest gaps"""

import sys
from collections import Counter, defaultdict

import business
from business.structure.derivation import derive


def coherence(dataset):
    M = business.load_model(dataset)
    recorded = defaultdict(set)
    for r in M["trace"]:
        recorded[r.project].add(r.step)
    gaps = Counter()
    for i, S in M["selections"].items():
        derived = set(derive(S, M["mu"], M["G"]).steps)
        if derived != recorded[i]:
            gaps[(tuple(sorted(derived - recorded[i])), tuple(sorted(recorded[i] - derived)))] += 1
    n = len(M["selections"])
    print(f"{dataset}: records match the derived steps in {n - sum(gaps.values())} of {n}", flush=True)
    for (extra, missing), k in gaps.most_common(5):
        print(f"  derived but unrecorded {extra}, recorded but not derived {missing}: {k}")


if __name__ == "__main__":
    for d in sys.argv[1:]:
        coherence(d)
