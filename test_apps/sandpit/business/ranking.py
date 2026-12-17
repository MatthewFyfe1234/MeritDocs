"""Ranking the agents qualified for a job by how well they suit the specifier's priorities: each agent's effect on
   each metric, read from the trace, weighted by the priorities."""

from dataclasses import dataclass

PULL = 8                                         # an agent's effect is pulled towards 1, typical, as though they had
                                                 # this many more records at the typical value
ROUNDS = 3                                       # rounds of fitting the typical values and the effects in turn


@dataclass
class Rank:
    """An agent's place: 1 the best suited; their score, the weighted sum of their effects, lower better; and their
       effects, {metric: effect}. Rank and score are None while no priority is set."""
    agent: str
    rank: int
    score: float
    effects: dict


def effects(M):
    """Each agent's effect on each metric, {agent: {metric: effect}}: their recorded values over what the step
       typically records at the project's descriptor value, averaged over their records and pulled towards 1 where
       they are few. Below 1 is better than typical. The typical values are fitted with the effects taken out, and
       the two found in turn."""
    d = M.T.descriptors[0].name if M.T.descriptors else None
    x = lambda e: M.selections.get(e.project, {}).get(d, 0) if d else 0
    effect = {a.id: {m.name: 1.0 for m in M.G.metrics} for a in M.agents}
    of = lambda e: effect.get(e.agents[0], {}).get(e.metric, 1.0) if e.agents else 1.0
    for _ in range(ROUNDS):
        typical = {}
        for e in M.trace:
            typical.setdefault((e.step, e.metric), []).append((x(e), e.value / of(e)))
        fits = {k: least_squares(points) for k, points in typical.items()}
        ratios = {}
        for e in M.trace:
            fit = fits[(e.step, e.metric)]
            expected = fit[0] + fit[1] * x(e) if fit else None
            if expected and expected > 0 and e.agents:
                ratios.setdefault((e.agents[0], e.metric), []).append(e.value / expected)
        effect = {a.id: {m.name: pulled(ratios.get((a.id, m.name), [])) for m in M.G.metrics} for a in M.agents}
    return effect


def ranking(M, weights, job):
    """The agents qualified for job, best suited first: each scored by the weighted sum of their effects, the weights
       taken as shares of their total; unranked while every weight is 0."""
    total = sum(weights.values())
    found = effects(M)
    qualified = [a.id for a in M.agents if job in a.qualifications]
    if total <= 0:
        return [Rank(a, None, None, found[a]) for a in qualified]
    score = {a: sum(w / total * found[a].get(m, 1.0) for m, w in weights.items()) for a in qualified}
    order = sorted(qualified, key=lambda a: (score[a], a))
    return [Rank(a, k + 1, score[a], found[a]) for k, a in enumerate(order)]


# --------------------------------------------------------------------------------------------------


def pulled(ratios):
    """The mean of ratios, pulled towards 1 as though PULL more of them were 1."""
    return (sum(ratios) + PULL) / (len(ratios) + PULL)


def least_squares(points):
    """The line y = a + b x through the points by least squares, (a, b); a flat line at their mean where every x is
       the same; None for no points."""
    n = len(points)
    if not n:
        return None
    mx, my = sum(x for x, _ in points) / n, sum(y for _, y in points) / n
    sxx = sum((x - mx) ** 2 for x, _ in points)
    if sxx == 0:
        return my, 0.0
    b = sum((x - mx) * (y - my) for x, y in points) / sxx
    return my - b * mx, b
