"""Which past projects are alike, beyond matching every categorical value at once, and what is drawn on where few or
   none are. dataset.json's "fitting" "matching" sets:

   like cases          {metric: the like cases its forecast needs}, or one number for every metric: where fewer past
                       projects match, a categorical value is let go (let_go)
   let go if none      ["node.descriptor", ...]: where no past project matches, so there is no forecast, the
                       forecast again without each in turn, until there is one (2026-12-18; etp's module)
   none matching       "step": where no past project matches, the step's past values of every kind resampled, not no
                       forecast (2026-11-29, a trial)
   shrink              K: a numerical metric's matching points, h, drawn on at h / (h + K), the step's past values of
                       every kind otherwise, as a categorical metric's are; the step's alone where none match

   Each is off where the dataset sets none."""

import random

from business.implementation.fitting import settings

BASE_RATE_K = 20                                 # a categorical metric's matching records, h, weighted h / (h + K)
                                                 # against the step's records of every kind


def like_cases(T, m):
    """The like cases metric m's forecast needs, None where the dataset sets none."""
    found = settings(T, "matching").get("like cases", {})
    return found if isinstance(found, int) else found.get(m)


def let_go(bound, shares, own):
    """The categorical descriptor let go where too few past projects match: of those project i binds, bound, the one
       whose value in i the fewest of the step's past projects share, shares(d, value)."""
    return min(bound, key=lambda d: shares(d, tuple(sorted(own[d]))))


def let_go_if_none(T):
    """The descriptors let go in turn where no past project matches, (node id, name), in the dataset's order."""
    return [tuple(d.split(".", 1)) if isinstance(d, str) else tuple(d)
            for d in settings(T, "matching").get("let go if none", ())]


def none_matching(T, every, rng: random.Random, samples):
    """Where no past project matches: the step's past values of every kind, every(), resampled where the dataset draws
       on them and they are numerical; None otherwise, for the given forecast or none."""
    chosen = settings(T, "matching")
    if not (chosen.get("none matching") == "step" or chosen.get("shrink")):
        return None
    ys = every()
    if not ys or any(isinstance(y, str) for y in ys):
        return None
    return [rng.choice(ys) for _ in range(samples)]


def shrunk(T, found, every, h, rng: random.Random):
    """A numerical metric's samples, found from h() matching points, drawn on at h / (h + K) where the dataset shrinks
       them, the step's past values of every kind, every(), otherwise; as they are where it does not."""
    k = settings(T, "matching").get("shrink")
    if not k:
        return found
    ys, w = every(), h() / (h() + k)
    return [y if rng.random() < w else rng.choice(ys) for y in found]


def base_rate(ys, every, rng: random.Random, samples, k=BASE_RATE_K):
    """A categorical metric's samples: the matching values, ys, drawn on at h / (h + k), h their number, the values
       of every point at the step otherwise."""
    w = len(ys) / (len(ys) + k)
    return [rng.choice(ys) if rng.random() < w else rng.choice(every) for _ in range(samples)]
