"""Forecasts of a metric at a step or on a product, from the descriptors and the trace.

   A distribution is a list of samples, so forecasts and their accumulation run as a Monte Carlo
   simulation, each sample one run of the project."""

from bisect import insort
from typing import NamedTuple

from business import implementation
from business.implementation import combining, contexts, fitting, risk, sampling
from business.implementation.fitting import matching as alike
from business.implementation.sampling import SAMPLES
from business.structure.derivation import served
from business.structure.process import OUTSIDE, evaluate

DEPENDS = ""                                     # the node id under which a metric depended on joins D, and the
                                                 # metrics of the products drawn on, P(s)


class DrawnOn(NamedTuple):
    """One of P(s), a metric of a product a step draws on, as an input to its fit, its weight joining the step
       to the one delivering the product. The product's value is recorded at the step that delivers it: its
       own records there, those naming the product, else, where the product carries the metric, the step's
       records of it naming none; forecast in planning and recorded once that step is complete. A step's own
       value never stands in for a product's (2026-12-29; before, it did, so a step's time could stand in for
       its product's). Named in place of a metric depended on (see
       distribution's depends). (2026-12-29: a product from outside delivered by another project, named by a
       descriptor, via, removed: nothing used it, and a base model, its example, is a material.)"""
    step: str                                    # src(e), the step delivering the product
    metric: str                                  # the product's metric
    product: str | None = None                   # the product, whose own records at the step are read first
    carried: bool = False                        # whether the product carries the metric (Arc.carries), so a
                                                 # record of it at the step naming no product is its value


def descriptor_values(s, i, selections, mu, also=frozenset()):
    """D(s, i): the values of the descriptors chosen as bearing on step s in project i, {(node id,
       descriptor name): list of values}, a value for each instance of the node. Those of the instances the
       step serves and their ancestors, and of every instance of the nodes in also, from anywhere in the
       selection, such as a node whose descriptor names the step or that a metric's uses
       names (see distribution). Each descriptor is its node's own, so nodes' descriptors sharing a name
       stay apart."""
    found = {x.id: x for x in served(s, selections[i], mu)}
    if also:
        found.update({x.id: x for x in selections[i].instances.values() if x.node in also})
    D = {}
    for x in sorted(found.values(), key=lambda x: x.id):
        for name, value in x.values.items():
            D.setdefault((x.node, name), []).append(value)
    return D


def bearing(s, T, uses=None):
    """The nodes beyond those step s serves whose descriptors are chosen as bearing on it: any whose
       descriptor names s among the steps it informs, and any a metric's uses names by one of its
       descriptors, (node id, name). Their instances join D(s, i) wherever they sit in the selection."""
    nodes = {x.id for x in T.nodes.values() for d in x.descriptors if d.steps is not None and s in d.steps}
    nodes |= {k[0] for k in (uses or ()) if isinstance(k, tuple) and k[0] != DEPENDS and k[0] in T.nodes}
    return frozenset(nodes)


def numbers(s, i, selections, mu):
    """The number of instances of each node step s serves in project i, {node id: number}, ancestors
       included."""
    n = {}
    for x in served(s, selections[i], mu):
        n[x.node] = n.get(x.node, 0) + 1
    return n


def recorded_value(trace, s, i, m, context=None, product=None):
    """y_m(s, i): step s's records for metric m in project i combined, keeping only those that match the
       context; None where there are none. context(record) says whether a record matches c, and None is
       the empty context. With product, y_m(e, i): the records at s of that product's metric, the step's
       own otherwise. A numerical metric's records are summed, as a step repeated, such as rounds of tasting,
       adds to its value; a categorical one's give their most common value, the first recorded among equals.
       Replicates of one execution (2026-12-23: a speedrun record's seeds, each a replicate of its Train) are
       measurements of the same work, not more of it: a numerical metric is the mean over the replicates of
       each one's sum."""
    rs = [r for r in trace if r.project == i and r.step == s and r.metric == m and r.product == product
          and (context is None or context(r))]
    if not rs:
        return None
    ys = [r.value for r in rs]
    if all(isinstance(y, (int, float)) for y in ys):
        replicates = {}
        for r in rs:
            replicates[r.replicate] = replicates.get(r.replicate, 0) + r.value
        return sum(replicates.values()) / len(replicates) if len(replicates) > 1 else sum(ys)
    return max(dict.fromkeys(ys), key=ys.count)


def recorded_values(trace, m, steps=None):
    """y_m(s, i) at every step and project with records of metric m, {step: {project: value}}, each as
       recorded_value combines a step's records (replicates averaged); steps, where given, the steps read."""
    at = {}
    for r in trace:
        if r.metric == m and (steps is None or r.step in steps):
            at.setdefault((r.step, r.project), []).append(r)
    found = {}
    for (s, p), rs in at.items():
        found.setdefault(s, {})[p] = recorded_value(rs, s, p, m)
    return found


def delivered_value(trace, d, i, selections):
    """A DrawnOn's value in project i, None where it has none: the product's records at the step delivering it,
       else, where it carries the metric, the step's records of it naming no product (see DrawnOn)."""
    y = recorded_value(trace, d.step, i, d.metric, product=d.product) if d.product is not None else None
    return recorded_value(trace, d.step, i, d.metric) if y is None and d.carried else y


def points(trace, s, m, i, selections, mu, context=None, depends=None, memo=None, also=frozenset()):
    """R: a point for each past project i' in I_c(s, m), those other than i with records of metric m at
       step s matching the context, each as (D(s, i'), the number of each node's instances, y_m(s, i')), D
       taking in the nodes in also (see descriptor_values). Where m depends on other metrics, a name or
       several, each one's value at the step joins D, under (DEPENDS, its name), and a project lacking any is
       left out. memo, if given, keeps each past project's D and numbers at the step, {(s, i', also): (D,
       numbers)}, and the step's records by project, i's included but not read, for the other metrics
       forecast for project i, and any other project, on the same trace and selections."""
    return [(D, n, y) for _, D, n, y in _points(trace, s, m, i, selections, mu, context, depends, memo, also)]


def distribution(s, m, i, trace, selections, mu, T, context=None, uses=None, combine=None,
                 given=None, depends=None, at=None, samples=SAMPLES, seed=0, memo=None, like=None, product=None):
    """y_m(s) ~ F_m(theta(D), s, c): samples of metric m at step s in project i, from a fit over R read
       at D(s, i). With product, y_m(e) ~ F_m(theta(D), e, c): the product's own metric, from its records at
       s, the step delivering it.

       uses       what influences the metric, None for all: descriptors as (node id, name), and a node
                  id for the number of its instances; paint colour, say, need not influence time
       combine    how a numerical descriptor's values over several instances of its node combine for
                  this metric, {(node id, name): function}, sum where none is given
       given      a forecast taken in place of the trace where it has no points, a number or samples
       depends    the metric m depends on during execution, if any, such as the dose a fall in blood
                  pressure follows: its value at the step joins the descriptors in the fit; a tuple of
                  names where it depends on several, such as a dose and the level before it; any of them an
                  DrawnOn, a metric of a product the step draws on, P(s), read at the step delivering it
       at         the value of the metric depended on at which the forecast is read, a chosen dose, a
                  tuple of values matching depends where several; with none there is no forecast
       memo       the past projects' D and numbers, shared across the metrics forecast (see points)
       like       the like cases the forecast needs, None for the dataset's (its fitting setting, set as the
                  model is loaded), 0 for any: where fewer past projects match, a categorical descriptor is
                  read no more (see implementation.fitting.matching.let_go), one at a time, until that many
                  match or none is left, the numerical ones scaling the cases that remain (2026-12-23:
                  llm-training's scores, where matching on every categorical value at once left most models
                  one like case or none)

       D(s, i) takes the instances the step serves and their ancestors, and those of any node bearing on
       the step from elsewhere in the selection (see bearing). A descriptor naming the steps it informs
       (Descriptor.steps) is read only at those. A descriptor an instance leaves unbound drops out of that
       project's description: project i is matched and scaled on the descriptors it binds, and a past
       project counts where it binds those with the same categorical values (see _matching). Categorical
       descriptors separate the points, keeping those that match the project's values, and numerical ones
       scale them, with the number of instances of each node, by the dataset's fit (business.implementation.
       fitting, least squares where it names none). An input that adds nothing to the others in the points is
       left out (see least_squares.independent). The spread is the fit's residuals, resampled. With too few
       points for the fit, the matching points' values are resampled as they are. With no points and no given
       forecast, there is no forecast, None. A categorical metric's samples are the matching points' values
       resampled, the categorical descriptors separating them and nothing scaling them, mixed with the values
       of every point at the step where few match (see matching.base_rate); its share of each value is the
       forecast, which cannot be read at a percentile or accumulated, so a categorical metric is not offered
       (see project.project). Where the dataset sets them, its implementation choices change this: another fit or
       the fit's options, what is drawn on where few or none match (implementation.fitting.matching), a project's
       steps drawn together (implementation.sampling) and samples kept within range (implementation.risk)."""
    drawn = asked = None
    if like is None:                                     # the dataset's, as loaded (business.load_model), where none given
        like = alike.like_cases(T, m)
    if memo is not None and given is None and depends is None and sampling.kept(context):
        sampling.guard(memo, trace, selections)
        drawn = sampling.latest(memo, i, selections)
        asked = (s, m, context, None if uses is None else frozenset(uses), frozenset((combine or {}).items()),
                 samples, seed, id(T), like, product, implementation.settings)   # the settings read, a test's own
        if asked in drawn:                                                          # for a while (see settings)
            return list(drawn[asked])
    combine = combine or {}
    read = _reading(s, i, selections, mu, T, uses, combine, depends, at)
    if read is None:
        return None
    also, own, kinds, used, describe, key, x = read
    memo = {} if memo is None else memo
    points, values, group, shares, everyone = _matching(s, m, i, trace, selections, mu, T, context, depends, memo,
                                                        also, uses, combine, own, key, describe, used, product)
    matching = lambda: [(p, px, y) for p, px, y in points if p != i]   # read only where the fit kept does not serve
    none = all(p == i for p, _, _ in points[:2])         # none but i's own
    letting = None
    if like and uses is not None and sum(p != i for p, _, _ in points) < like:   # too few like cases: the
        bound = sorted(d for d in own if d in uses and used(d) and kinds.get(d) == "categorical")   # rarest value
        letting = alike.let_go(bound, shares, own) if bound else None                               # let go
    if letting is None and none and given is None and uses is not None:     # none: one the dataset names let go
        letting = next((d for d in alike.let_go_if_none(T) if d in uses), None)
    if letting is not None:
        found = distribution(s, m, i, trace, selections, mu, T, context, frozenset(set(uses) - {letting}), combine,
                             given, depends, at, samples, seed, memo, like, product)
        if drawn is not None and found is not None:
            drawn[asked] = tuple(found)
        return found

    rng = sampling.draws(seed, s, m, product)
    every = lambda: [y for p, y in values if p != i]     # the step's past values of every kind
    if none:
        found = alike.none_matching(T, every, rng, samples)
        if found is None:
            if given is None:
                return None
            found = list(given) if isinstance(given, (list, tuple)) else [given] * samples
        return risk.bounded(T, found)

    if isinstance(points[0][2], str):                    # a categorical metric: the matching values as they are,
        ys = [y for _, _, y in matching()]               # with the step's base rate
        return alike.base_rate(ys, every(), rng, samples)
    (fit, options), found = fitting.chosen(T), None
    ask = fitting.Asked(i, seed, trace, selections, T, m, key[1], everyone, key)
    if group is not None:                                # the group's fit kept, i's point taken out of it
        found = fit.group_samples(memo, group[0], group[1], i, x, rng, samples, options, ask)
    if found is None:
        found = fit.fitted_samples(matching(), x, rng, samples, options, ask)
    found = sampling.correlated(T, found, i, seed, rng)  # a project's steps drawn together, where the dataset does
    found = alike.shrunk(T, found, every, lambda: sum(p != i for p, _, _ in points), rng)
    found = risk.bounded(T, found)
    if drawn is not None:
        drawn[asked] = tuple(found)
    return found


def effects(s, m, i, trace, selections, mu, T, context=None, uses=None, combine=None, depends=None, at=None,
            memo=None, product=None):
    """theta: the weights of the fit behind metric m at step s in project i, read as the forecast reads them,
       so a forecast can be broken down: the categorical values that separate its points (the group it is
       read in), the fit's constant, and the weight on each numerical descriptor, node's number of instances,
       metric depended on and metric drawn on (by its key, (node id, name), a node id, or (DEPENDS, a name or
       a DrawnOn)), those the points cannot separate left out; with the number of points. None where there is
       no fit (too few points, or none). The options are distribution's."""
    combine = combine or {}
    read = _reading(s, i, selections, mu, T, uses, combine, depends, at)
    if read is None:
        return None
    also, own, kinds, used, describe, key, x = read
    memo = {} if memo is None else memo
    points, _, _, _, _ = _matching(s, m, i, trace, selections, mu, T, context, depends, memo, also, uses, combine,
                                   own, key, describe, used, product)
    rows = [(px, y) for p, px, y in points if p != i]
    if not rows or isinstance(rows[0][1], str):
        return None
    fit, options = fitting.chosen(T)
    found = fit.coefficients([px for px, _ in rows], [y for _, y in rows], options)
    if found is None:
        return None
    kept, b = found
    names = list(key[1]) + list(key[2])
    return {"group": dict(key[0]), "points": len(rows), "constant": b[0],
            "weights": {names[k]: w for k, w in zip(kept, b[1:])}}


def percentile(samples, r):
    """Q_r: the r-percentile of a distribution, so that 1 - r is the tolerated risk of overrun."""
    ordered = sorted(samples)
    return ordered[min(len(ordered) - 1, int(r * len(ordered)))]


def level(r, better="less"):
    """The percentile a forecast is read at for a tolerated risk of overrun 1 - r: r where less is better,
       1 - r where more is (a yield falling short), so the risk is the same either way."""
    return 1 - r if better == "more" else r


def overrun(y, limit, better="less"):
    """Whether a recorded value y deviates from a forecast read at the tolerated risk: above it where less
       is better, below it where more is."""
    return y < limit if better == "more" else y > limit


def forecast(s, m, r, i, trace, selections, mu, T, context=None, better="less", **options):
    """forecast(s, m, r, c): the distribution of metric m at step s in project i read at the tolerated
       risk 1 - r (see level), None where there is none. options are those of distribution."""
    samples = distribution(s, m, i, trace, selections, mu, T, context, **options)
    return None if samples is None else percentile(samples, level(r, better))


def product_value(e, m, i, selections, mu):
    """The heuristic product e's metric m starts from in project i, its formula read at
       its source step's descriptor values, or its target's for a product from outside; None where it has no
       formula for m, or a descriptor it reads is not bound in the project (see evaluate). The product's own
       fit, from its records at the step delivering it, refines it (see project.product_samples)."""
    if m not in e.heuristics:
        return None
    s = e.tgt if e.src is OUTSIDE else e.src
    return evaluate(e.heuristics[m], descriptor_values(s, i, selections, mu))


# --------------------------------------------------------------------------------------------------


DESCRIBED = 32                                   # the readings whose projects' descriptions are kept
_described = {}                                  # each reading's, {reading: (T, mu, {project: (selection, description)}, {key: key})}
POINTS_KEPT = 1_000_000                          # the past points a memo's groupings may hold between them
_names = lambda x: tuple(x) if type(x) in (tuple, list) else (x,)      # one metric depended on, or several (a
                                                                       # DrawnOn, a tuple of its own, is one)


def _reading(s, i, selections, mu, T, uses, combine, depends, at):
    """How step s's forecast in project i reads the records, shared by distribution and effects: the nodes off
       the step's path that bear on it, i's own values D(s, i) (with those depended on, at), each input's kind,
       used(k), whether an input is read, describe(D, numbers), a project's description and inputs, and i's
       own; None where a metric is depended on and no value is given for it."""
    kinds = {(x.id, d.name): d.kind for x in T.nodes.values() for d in x.descriptors}
    informs = {(x.id, d.name): d.steps for x in T.nodes.values() for d in x.descriptors}   # None: every step served
    also = bearing(s, T, uses) - {x.node for x in served(s, selections[i], mu)}   # nodes off the step's path
    own = descriptor_values(s, i, selections, mu, also)
    if depends is not None:
        if at is None:
            return None
        for d, v in zip(_names(depends), _names(at)):
            kinds[(DEPENDS, d)] = "numerical"
            own[(DEPENDS, d)] = [v]
    used = lambda k: (uses is None or k in uses) and (informs.get(k) is None or s in informs[k])

    def describe(D, n):
        """A project's description: what it matches on (its categorical values, and which numerical
           descriptors and nodes it is scaled by) and its inputs to the fit."""
        names = [d for d in sorted(D, key=lambda k: (k[0], str(k[1]))) if used(d)]   # a DrawnOn beside names
        group = tuple((d, tuple(sorted(D[d]))) for d in names if kinds[d] == "categorical")
        numerical = [d for d in names if kinds[d] == "numerical"]
        counted = [x for x in sorted(n) if used(x)]
        inputs = [combining.combined(combine.get(d, sum), d, D) for d in numerical] + [n[x] for x in counted]
        return (group, tuple(numerical), tuple(counted)), inputs

    key, x = describe(own, numbers(s, i, selections, mu))
    return also, own, kinds, used, describe, key, x


def _points(trace, s, m, i, selections, mu, context=None, depends=None, memo=None, also=frozenset(), product=None):
    """points, each with its project, (i', D, numbers, y). The step's projects with records of m, and each one's
       recorded values, are kept in memo once read, the same for every project forecast from it; each past
       project's D and numbers are read when first used, so a project's own D is never read."""
    memo = {} if memo is None else memo
    sampling.guard(memo, trace, selections)
    key_of = (lambda p: (s, p)) if not also else (lambda p: (s, p, also))
    known = lambda p: memo[key_of(p)] if key_of(p) in memo else memo.setdefault(
        key_of(p), (descriptor_values(s, p, selections, mu, also), numbers(s, p, selections, mu)))
    result = []
    for p, vs, y in _recorded(trace, s, m, context, depends, memo, selections, product):
        if p == i:
            continue
        D, n = known(p)
        if vs is not None:
            D = {**D, **{(DEPENDS, d): [v] for d, v in vs.items()}}
        result.append((p, D, n, y))
    return result


def _recorded(trace, s, m, context, depends, memo, selections=None, product=None):
    """Each project's recorded value of m at step s in the context, (i', the values depended on or None, y), in
       project order, kept in memo once read; with product, the product's own records at s."""
    at = memo.get(("records", s, context))
    if at is None:                                       # the step's records by project, read once
        at = memo[("records", s, context)] = contexts.records_in(trace, s, context, memo)
    key = ("values", s, m, context, None if depends is None else _names(depends), product)
    values = memo.get(key) if sampling.kept(context) else None
    if values is None:                                   # each project's value at the step, and those depended on
        values = []
        for p in sorted(q for q, rs in at.items() if any(r.metric == m and r.product == product for r in rs)):
            vs = None
            if depends is not None:
                vs = {d: _delivered(trace, d, p, memo, selections) if isinstance(d, DrawnOn)
                      else recorded_value(at[p], s, p, d) for d in _names(depends)}
                if None in vs.values():
                    continue
            values.append((p, vs, recorded_value(at[p], s, p, m, product=product)))
        if sampling.kept(context):
            memo[key] = values
    return values


def _delivered(trace, d, p, memo, selections):
    """delivered_value in project p, the delivering step's records, by project, read once a memo."""
    rs = contexts.step_records(trace, d.step, memo).get(p, [])
    y = recorded_value(rs, d.step, p, d.metric, product=d.product) if d.product is not None else None
    return recorded_value(rs, d.step, p, d.metric) if y is None and d.carried else y


def _descriptions(s, selections, mu, T, uses, combine, also, describe):
    """describe(D, numbers) of a past project at step s, as a function of the project, each read once a process: what
       a project chose does not change with the trace, so a past growing date by date, or thinned, finds them
       read. Read again where the project's selection, T or mu is another object. The last DESCRIBED readings
       are kept."""
    reading = (s, None if uses is None else frozenset(uses), frozenset(combine.items()), also)
    held = _described.pop(reading, None)
    if held is None or held[0] is not T or held[1] is not mu:
        held = (T, mu, {}, {})
    _described[reading] = held                           # the latest read last
    while len(_described) > DESCRIBED:
        del _described[next(iter(_described))]
    read, alike = held[2:]                               # alike: what projects match on, held once for all alike

    def described(p):
        found = read.get(p)
        if found is None or found[0] is not selections[p]:
            key, inputs = describe(descriptor_values(s, p, selections, mu, also), numbers(s, p, selections, mu))
            found = read[p] = (selections[p], (alike.setdefault(key, key), inputs))
        return found[1]
    return described


def _used(memo, reading, points=0):
    """Marks a reading's grouping as the last used, holding points more than before, and drops the ones longest unused,
       with their fits, while the memo's hold more than POINTS_KEPT between them. A dropped one is worked out again
       if asked for, the same; without a limit, a past read in many ways (descriptors dropped in turn, say) is held
       once for each."""
    sizes = memo.setdefault(("sizes",), {})              # {reading: its points}, the longest unused first
    sizes[reading] = sizes.pop(reading, 0) + points
    if not points:
        return
    while len(sizes) > 1 and sum(sizes.values()) > POINTS_KEPT:
        old = next(iter(sizes))
        del sizes[old]
        for k in [k for k in memo if _reading_of(k) == old]:
            del memo[k]


def _reading_of(k):
    """The reading a memo's key belongs to: its grouping's own key, that of the groups merged from it, ("merged",
       reading, ...), or that of a fit to either, ("fit", (reading, group)) or ("fit", ("merged", reading, ...))."""
    if k[0] == "fit":
        k = k[1]
        if k[0] != "merged":
            return k[0]
    return k[1] if k[0] == "merged" else k


def _matching(s, m, i, trace, selections, mu, T, context, depends, memo, also, uses, combine, own, key, describe,
              used, product=None):
    """distribution's matching points, (project, inputs, value) in project order, i's own among them where it is past
       the first forecast: the past projects whose description matches i's, key, and where i leaves descriptors
       unbound, those matching it on the ones it binds, the unbound ones read nowhere. Returns them, every point's
       (project, value) at the step, for a categorical metric's base rate, and, where the context is kept, (a memo
       key, the points) for their fit kept in memo: key's group, or the groups matching i together, the same for
       every project leaving the same descriptors unbound; else None; and shares(d, v), how many of the step's past
       projects hold value v of categorical descriptor d (see distribution's like).

       The step's past projects are described once for this reading and grouped by what they match on, in the
       memo: their D and numbers are fixed there, so each forecast reads only its own group, in the
       same order. Project i joins its group once another project is forecast, its D read then, as points would
       read it."""
    sampling.guard(memo, trace, selections)
    reading = ("grouped", s, m, context, None if depends is None else _names(depends),
               None if uses is None else frozenset(uses), frozenset(combine.items()), id(T), also, product)
    state = memo.get(reading) if sampling.kept(context) else None
    if depends is None:
        described = _descriptions(s, selections, mu, T, uses, combine, also, describe)
        past = lambda: ((p, *described(p), y) for p, _, y in _recorded(trace, s, m, context, None, memo, selections,
                                                                        product))
    else:
        past = lambda: ((p, *describe(D, n), y) for p, D, n, y in
                        _points(trace, s, m, i, selections, mu, context, depends, memo, also, product))
    if state is None:
        groups, values = {}, []
        for p, pkey, px, y in past():
            if p != i:
                groups.setdefault(pkey, []).append((p, px, y))
                values.append((p, y))
        state = (groups, values, {i})
        if sampling.kept(context):
            memo[reading] = state
            _used(memo, reading, len(values))
    else:
        _used(memo, reading)
    groups, values, held = state
    if held - {i}:
        for p in sorted(held - {i}):
            for q, pkey, px, y in past():
                if q == p:
                    insort(groups.setdefault(pkey, []), (p, px, y), key=lambda t: t[0])
                    insort(values, (p, y), key=lambda t: t[0])
            held.discard(p)
    def shares(d, v):                                    # the past projects at the step holding v of descriptor d
        return sum(sum(q != i for q, _, _ in members) for g, members in groups.items() if dict(g[0]).get(d) == v)
    def everyone(whole=False):                           # every past point at the step, (its numerical inputs' names,
        return [(g if whole else g[1], px, y)            # inputs, value); whole, its description in place of the
                for g, members in groups.items() for q, px, y in members if q != i]   # names (categorical values too)
    served_i = {x.node for x in served(s, selections[i], mu)}
    unbound = {(x, d.name) for x in served_i for d in T.nodes[x].descriptors
               if (x, d.name) not in own and used((x, d.name))}
    if unbound:                                          # descriptors i's own instances leave unbound
        merged = ("merged", reading, key, frozenset(unbound))
        kept = memo.get(merged) if sampling.kept(context) else None
        if kept is not None and kept[0] == len(values):  # the same points as another project leaving these unbound
            return kept[1], values, (merged, kept[1]), shares, everyone
        mine = dict(key[0])
        found = []
        for g, members in groups.items():
            theirs = dict(g[0])
            extra = (set(theirs) - set(mine)) | (set(g[1]) - set(key[1]))
            if g == key or g[2] != key[2] or any(theirs.get(d) != v for d, v in mine.items()) \
                    or not set(key[1]) <= set(g[1]) or not extra <= unbound:
                continue                                 # a value differs, one i reads is unbound there, or the
                                                         # group reads a descriptor i lacks for want of its node
            at = [g[1].index(d) for d in key[1]] + [len(g[1]) + k for k in range(len(g[2]))]
            found += [(p, [px[k] for k in at], y) for p, px, y in members]
        if found:                                        # in project order, as one group's points are
            found = sorted(found + groups.get(key, []), key=lambda t: t[0])
            if sampling.kept(context):
                memo[merged] = (len(values), found)
                _used(memo, reading, len(found))
            return found, values, (merged, found) if sampling.kept(context) else None, shares, everyone
    group = ((reading, key), groups[key]) if sampling.kept(context) and key in groups else None
    return groups.get(key, []), values, group, shares, everyone
