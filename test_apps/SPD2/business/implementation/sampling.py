"""The Monte Carlo: how a project's samples are drawn, and the memo keeping what has been drawn and read.
   dataset.json's "sampling" sets "correlate", a project's steps drawn together rather than each on its own
   (2026-11-29, a trial; testing.sources.dslib_it.combined):

   ["factor", rho]   a latent shared by the project's steps, one for each sample, each step's samples reordered to
                     follow it at a rank correlation of about rho
   "project"         each sample's residual drawn from one past project, the same at every step where the step's fit
                     has it, at random where not"""

import math
import random

from business import implementation
from business.implementation import contexts

SAMPLES = 10000                                  # samples drawn for each distribution


def draws(seed, s, m, product=None):
    """The random draws of metric m at step s (of the product, where one is given): each step and metric its own
       draws, as one seed for all would draw like-sized steps alike, their samples, summed sample by sample, moving
       together."""
    return random.Random(f"{seed}|{s}|{m}" if product is None else f"{seed}|{s}|{m}|{product}")


def kept(context):
    """Whether working read in a context is kept in a memo: with none, or one of implementation.contexts (in_context,
       context_of), each the same function every time; not a caller's own, often a new function each call, whose
       working would pile up unread."""
    return context is None or contexts.named(context)


def latest(memo, i, selections):
    """The samples already drawn for project i, by what was asked, kept in the memo until another project is forecast
       or i's selection is another: an offer read at two risks, or agents compared on one job, draws each once."""
    held = memo.get(("latest",))
    if held is None or held[0] != i or held[1] is not selections[i]:
        held = memo[("latest",)] = (i, selections[i], {})
    return held[2]


def guard(memo, trace, selections):
    """A memo holds for one trace and one set of selections: where the trace is another object, or a project's
       selection is (a caller thinning the trace or shuffling selections), it is emptied and starts afresh.
       The selections are checked by one project's, so containers holding the same selections share a memo."""
    key = next(iter(selections), None)
    seen = (trace, key, None if key is None else selections[key])
    held = memo.get(("guard",))
    if held is None or held[0] is not trace or held[1] != key or held[2] is not seen[2]:
        if held is not None:
            memo.clear()
        memo[("guard",)] = seen


def correlation(T):
    """The dataset's correlate, None where it sets none: each step drawn on its own."""
    return implementation.settings(T, "sampling").get("correlate")


def positions(asked, ids, samples):
    """With correlate "project", the position among the fit's points, ids (their projects), of each sample's shared
       past project, None where that project is not among them; None where the steps are drawn on their own."""
    if correlation(asked.T) != "project":
        return None
    picks = _shared(asked.seed, asked.i, samples, sorted(q for q in asked.selections if q != asked.i))
    where = {p: k for k, p in enumerate(ids)}
    return [where.get(p) for p in picks]


def correlated(T, found, i, seed, rng):
    """A step's samples, found, reordered to follow the latent shared by project i's steps where correlate is a
       factor; as they are otherwise."""
    chosen = correlation(T)
    if not (isinstance(chosen, (tuple, list)) and chosen[0] == "factor"):
        return found
    rho, samples = chosen[1], len(found)
    z = _shared(seed, i, samples, None)
    score = [rho * a + math.sqrt(1 - rho * rho) * rng.gauss(0, 1) for a in z]
    ranked = sorted(found)
    out = [0.0] * samples
    for r, k in enumerate(sorted(range(samples), key=lambda k: score[k])):
        out[k] = ranked[r]
    return out


def _shared(seed, i, samples, pool):
    """Draws shared by every step of project i: a past project from pool for each sample, or, with no pool, a standard
       normal for each."""
    r = random.Random(f"{seed}|{i}|shared")
    return [r.choice(pool) for _ in range(samples)] if pool is not None else [r.gauss(0, 1) for _ in range(samples)]
