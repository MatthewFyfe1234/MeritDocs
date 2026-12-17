"""Rates: what each agent records at each step per unit delivered, the descriptor's value being the units a project
   delivers. For one metric, in its own units; for the specifier's priorities, each metric's rate over its rate
   across the whole process, so the metrics share a scale, weighted and summed."""

from collections import defaultdict


def rates(M, metric):
    """Each agent's rate of the metric at each step, {step: {agent: rate}}: their total recorded there over the
       units they delivered there. An agent with no records at a step is left out of it."""
    d = M.T.descriptors[0].name if M.T.descriptors else None
    value, units = defaultdict(float), defaultdict(float)
    for e in M.trace:
        if e.metric == metric and e.agents:
            delivered = M.selections.get(e.project, {}).get(d, 1) if d else 1
            value[(e.step, e.agents[0])] += e.value
            units[(e.step, e.agents[0])] += delivered
    out = {s.id: {} for s in M.G.steps}
    for (s, a), v in value.items():
        if units[(s, a)] > 0:
            out[s][a] = v / units[(s, a)]
    return out


def weighted_rates(M, weights):
    """Each agent's weighted rate at each step, {step: {agent: rate}}: for each metric, their rate over the metric's
       rate across the whole process, its total over the units delivered, weighted by the metric's share of the
       weights and summed. Empty while every weight is 0."""
    total = sum(weights.values())
    if total <= 0:
        return {s.id: {} for s in M.G.steps}
    out = {s.id: defaultdict(float) for s in M.G.steps}
    for m, w in weights.items():
        if w <= 0:
            continue
        by = rates(M, m)
        whole = process_rate(M, m)
        for s, agents in by.items():
            for a, r in agents.items():
                out[s][a] += w / total * r / whole if whole else 0.0
    return {s: dict(agents) for s, agents in out.items()}


# --------------------------------------------------------------------------------------------------


def process_rate(M, metric):
    """The metric's rate across the whole process: its total over every project's units delivered."""
    d = M.T.descriptors[0].name if M.T.descriptors else None
    total = sum(e.value for e in M.trace if e.metric == metric)
    projects = {e.project for e in M.trace if e.metric == metric}
    units = sum(M.selections.get(i, {}).get(d, 1) if d else 1 for i in projects)
    return total / units if units else 0.0
