"""A heuristic refined by the records: a step's given forecast, or a product's formula, and the fit from its records,
   weighed by how many records there are. dataset.json's "fitting" "refining" sets "heuristic weight", k; where it
   sets none, the records replace the heuristic wherever they give a fit."""

import random


def refined(found, given, h, k, seed=""):
    """A fit refining a heuristic: the fit's samples drawn on at h / (h + k), h its past projects with records, the
       given value otherwise, sample by sample; found as it is where there are none, as the fit then gives the given
       forecast itself."""
    if not h:
        return found
    w = h / (h + k)
    rng = random.Random(seed)
    return [y if rng.random() < w else given for y in found]
