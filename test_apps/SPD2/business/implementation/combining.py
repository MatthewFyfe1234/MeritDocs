"""How a numerical descriptor's values over several instances of its node combine, where a sum, mean, maximum or minimum
will not do (2026-12-29, data/llm/llm-training/SNN.md 105): weighted by another descriptor of the same instances, as a
merge's parents' scores by the share the merge's recipe gives each (base.recipe weight). Named in dataset.json's
combine as "recipe", or given to simulation.descriptors as combine=recipe.

   Weighted(name)    each instance's value times its own value of name, summed over the weights' sum; the plain mean
                     where an instance lacks either, or the weights sum to nothing"""

import statistics
from typing import NamedTuple


class Weighted(NamedTuple):
    weight: str


def combined(how, key, D):
    """The values of descriptor key, (node id, name), over D's instances, combined by how: a function of the list, or
       Weighted, which reads the weights from D at (node id, its weight); D lists each node's values in one instance
       order, so values and weights pair where every instance has both."""
    values = D[key]
    if not isinstance(how, Weighted):
        return how(values)
    weights = D.get((key[0], how.weight))
    if weights and len(weights) == len(values) and all(isinstance(w, (int, float)) for w in weights) \
            and abs(sum(weights)) > 1e-9:
        return sum(w * v for w, v in zip(weights, values)) / sum(weights)
    return statistics.fmean(values)
