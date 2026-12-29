"""Ordering, where the papers leave it open: one ordering of all a project's steps consistent with its process, from
   which each job's order is assumed (ordering); and, once contracts are taken, an agent holding several jobs
   performing all their steps in turn, one chain across them (in_turn), the papers leaving a wait for agents shared
   with other work out, to scheduling. One method each so far, so no dataset setting."""


def ordering(project, order=None):
    """One ordering of all the project's steps consistent with its process. order, if given, is used,
       such as the steps executed in the order executed followed by the rest, and must hold each step
       once, after those it follows; otherwise a topological sort is taken, breaking ties by id."""
    if order is not None:
        return list(order)
    order, remaining = [], set(project.steps)
    while remaining:
        s = min(s for s in remaining if not any(v == s and u in remaining for u, v in project.precedence))
        order.append(s)
        remaining.remove(s)
    return order


def in_turn(order, G, holders=None):
    """The pairs of steps one agent performs one after the other, (u, v), from order: each job's steps in turn, a
       job not yet taken its own agent to come; once taken, holders, {job: agent}, an agent holding several jobs
       performing all their steps in turn, one chain across them."""
    holders = holders or {}
    performer = lambda j: holders.get(j, ("job", j))
    pairs = set()
    for a in {performer(j) for j in G.jobs}:
        steps = [s for s in order if performer(G.steps[s].job) == a]
        pairs |= set(zip(steps, steps[1:]))
    return pairs
