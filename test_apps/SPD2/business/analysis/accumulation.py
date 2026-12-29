"""Accumulation X_m: how a numerical metric's forecast distributions combine across a project's process,
   as a total over a set of steps, X_m(S, E), or at a step along the paths that reach it, X_m^S(v), with
   the operators extend (oh-times) and merge (oh-plus).

   Each distribution is a list of samples (see forecasting), and the samples are combined one run at a
   time. A step whose fit reads the metrics of the products it draws on, P(s), is sampled run by run given
   their samples (see implementation.drawn_on.conditioned), so values that converge from a shared upstream step stay
   correlated; the other steps' values are independent."""

from dataclasses import dataclass

from business.implementation.ordering import in_turn, ordering
from business.structure.derivation import ProjectProcess, reaches
from business.structure.process import OUTSIDE


@dataclass
class Operators:
    """The pair of operators by which a metric accumulates along paths, chosen for the purpose, each
       with an identity for where there is nothing to extend by or merge."""
    extend: object                               # the extending operator: a function (x, y)
    merge: object                                # the merging operator: a function (x, y)
    extend_identity: float
    merge_identity: float
    in_turn: bool = False                        # whether the merge also takes in the steps of v's job placed
                                                 # just before it, ord(v), whose agent must finish them first


# Finding the earliest each step can finish: time adds along a path and takes the maximum where paths
# converge, giving the length of the critical path at the last step; a job's agent finishes one step
# before starting the next, so ord(v) joins the merge
TIME = Operators(extend=lambda x, y: x + y, merge=max, extend_identity=0, merge_identity=0, in_turn=True)


def along(project, G, ops, order=None, holders=None):
    """The process a metric accumulates along: G_T-hat^J where its merge takes in ord(v) (time), G_T-hat
       otherwise, the order assumed between a job's steps carrying no value of its own."""
    return add_job_orders(project, G, order, holders) if ops.in_turn else project


def total(own, S, E=()):
    """X_m(S, E): the sum of the steps' own values over the set of steps S, own giving each step's samples,
       and the values of the products E, each counted once, one value or samples (a tuple, run by run, see
       project.product_samples); a step the metric is not measured at, absent from own, adds nothing."""
    runs = len(next(iter(own.values())))
    columns = [own[s] for s in S if s in own]
    extra = sum(y for y in E if not isinstance(y, tuple))
    drawn = [y for y in E if isinstance(y, tuple)]
    found = [sum(run) + extra for run in zip(*columns)] if columns else [extra] * runs
    for y in drawn:
        found = [a + b for a, b in zip(found, y)]
    return found


def add_job_orders(project, G, order=None, holders=None):
    """G_T-hat^J: the project's process with an order assumed between each job's steps, one agent
       performing them one at a time, drawn from one ordering of all the project's steps consistent
       with the process, so that no cycle forms; the steps of v's job placed just before it are ord(v).
       Once contracts are taken, holders gives each job's agent a_j, {job: agent} (see
       implementation.ordering.in_turn)."""
    pairs = in_turn(ordering(project, order), G, holders)
    return ProjectProcess(set(project.steps), project.precedence | pairs)


def passed_on(u, v, project, G):
    """The products u passes on along the paths to v, either possibly OUTSIDE: each product e of u with
       e ~> v."""
    return [e for e in G.arcs if e.src == u and reaches(e, v, project.steps, G)]


def arriving(v, ordered, here, products, ops):
    """The values arriving at step v, merged: X_m(e) for each product e ~> v, its source's accumulated value
       extended by its own, from the steps before v in ordered (and, for time, those of ord(v)) and from
       outside the process, here giving each value accumulated so far, OUTSIDE's included. For time, when v
       can start."""
    supply = [u for u, w in ordered.precedence if w == v]    # the steps before v, ord(v) among them for time
    if (OUTSIDE, v) in products:
        supply.append(OUTSIDE)
    merged = ops.merge_identity
    for u in supply:
        for y in values_of(products.get((u, v), ops.extend_identity)):
            merged = ops.merge(merged, ops.extend(here[u], y))
    return merged


def into_star(steps, products, ops):
    """What extends into star (OUTSIDE), where the project's value X_m(star) accumulates, as (step, value)
       pairs: each product leaving the process, its source's value extended by its own, and each step that
       passes nothing on, to another of the project's steps or out of the process, such as tidying a
       workstation, its value extended by the identity. products gives the values passed between each pair
       of the project's steps, OUTSIDE included (see product_values)."""
    passing = {u for u, _ in products}
    return ([(u, y) for (u, w), ys in products.items() if w is OUTSIDE for y in values_of(ys)]
            + [(u, ops.extend_identity) for u in steps if u not in passing])


def accumulate(ordered, own, products, ops, order=None):
    """X_m(v) at every step v, and the project's value X_m(star), for each sample.

       ordered is the process it runs along (see along), own gives each step's samples of y_m(s), products
       (none at a step outside the metric's steps, which passes on what it receives, 2026-12-23)
       gives the values passed between each pair (see product_values), one value or a list, each value
       a number or a product's samples run by run (a tuple), where a pair
       without one, as between a job's steps in an assumed order, takes the identity of extend. A product
       from outside carries its value from the identity; the products leaving the process, and the steps
       that pass nothing on, extend their values into OUTSIDE, where the project's value accumulates (see
       into_star)."""
    order = ordering(ordered, order)
    runs = len(next(iter(own.values())))
    X = {v: [] for v in order}
    project_value = []
    # each step's suppliers, the steps before it and OUTSIDE where a product comes from outside, with the value of each
    # product passed, found once rather than for every sample (as arriving does)
    supply = {v: [(u, y) for u, w in ordered.precedence if w == v
                  for y in values_of(products.get((u, v), ops.extend_identity))]
                 + [(OUTSIDE, y) for y in values_of(products.get((OUTSIDE, v), []))]
              for v in order}
    # step by step across every run at once; time's extend and merge (TIME) as + and max written out
    fast = ops is TIME
    X[OUTSIDE] = [ops.extend_identity] * runs
    leaving = into_star(order, products, ops)
    for v in order + [OUTSIDE]:
        merged = [ops.merge_identity] * runs
        for u, y in (supply[v] if v is not OUTSIDE else leaving):
            if isinstance(y, tuple):                     # a product's samples, run by run
                merged = [ops.merge(a, ops.extend(b, c)) for a, b, c in zip(merged, X[u], y)]
            elif fast:
                merged = [c if (c := b + y) > a else a for a, b in zip(merged, X[u])]   # max(a, c), exactly
            else:
                merged = [ops.merge(a, ops.extend(b, y)) for a, b in zip(merged, X[u])]
        if v is OUTSIDE:
            project_value = merged
        elif v not in own:                               # a step outside the metric's steps adds nothing to it
            X[v] = merged
        elif fast:
            X[v] = [a + b for a, b in zip(merged, own[v])]
        else:
            X[v] = [ops.extend(a, b) for a, b in zip(merged, own[v])]
    del X[OUTSIDE]
    return X, project_value


# --------------------------------------------------------------------------------------------------


def product_values(project, G, m, ops, value):
    """y_m(e) for each product u passes on along the paths to v, by pair, OUTSIDE included at either end,
       {(u, v): [value of each product]}. Each is extended from u's value on its own before the products
       merge, as X_m(e) = X_m(src(e)) extended by y_m(e). value(e) gives a product's value, or None where it
       has none for m, which counts as the identity of extend."""
    ends = [OUTSIDE, *sorted(project.steps)]
    y = {}
    for u in ends:
        for v in ends:
            if u is OUTSIDE and v is OUTSIDE:
                continue
            products = passed_on(u, v, project, G)
            if products:
                y[(u, v)] = [ops.extend_identity if (ye := value(e)) is None else ye for e in products]
    return y


def values_of(y):
    """The values passed between a pair, one product's value or a list of them (see product_values)."""
    return y if isinstance(y, list) else [y]
