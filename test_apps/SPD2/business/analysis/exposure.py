"""Exposure n_c(s), an agent's n_a(s), measured in a descriptor n_c,d(s), and eligibility
   Elig(j, T-hat), with criteria, here floors lambda_x,d on exposure (a floor on performance, which needs a
   forecast, is project.performing)."""

from business.structure.resources import admits

EXECUTIONS = "executions"                        # a floor's measure where it counts the agent's executions of the
                                                 # step, the projects its records there name it, not a descriptor


def exposure(trace, steps, context, credited=None, recorded=None, bound=None, selections=None, mu=None):
    """n_c(s) = n_c^tau(s) + n-tilde_c(s): the exposure of a context c to a step s, or to a set of steps
       (such as all those a tool is used in), its extent in the trace plus any credited by hand.

       context(record) says whether a record names c, and credited gives what is credited to c by step,
       {step: amount}, for exposure gained outside the trace, such as a hired tool's prior wear or an
       agent's previous role. Its extent in the trace is measured in one of:
         recorded   a metric's name: its values, once per record;
         bound      a numerical descriptor d, by its name, or (node id, name) where a floor names it,
                    n_c,d^tau(s): d's values on the instances that necessitate s, s in mu(x), whichever
                    nodes carry d, each instance once, summed over P_c(s), the projects whose records at s
                    name c.
                    selections gives each project's selection by its id, and mu the mapping.
       Which is measured is a modelling choice the paper leaves open."""
    steps = {steps} if isinstance(steps, str) else set(steps)
    credited = credited or {}
    total = sum(credited.get(s, 0) for s in steps)
    for s in steps:
        records = [r for r in trace if r.step == s and context(r)]
        if recorded is not None:
            total += sum(r.value for r in records if r.metric == recorded)
        else:
            name = bound[1] if isinstance(bound, tuple) else bound
            total += sum(x.values[name]                  # an instance leaving it unbound adds none
                         for i in {r.project for r in records}
                         for x in selections[i].instances.values()
                         if s in mu.steps[x.node] and name in x.values)
    return total


def agent_exposure(trace, a, steps, credited=None, **quantity):
    """n_a(s): agent a's exposure to a step or set of steps, totalling what it has delivered, with any
       credited to it by hand. credited gives n-tilde_a(s) by (agent id, step id), and quantity is what
       is measured (see exposure). Each agent a record names is credited, so a crew's members are each
       credited in full."""
    return named_exposure(trace, "agents", a, steps, credited, **quantity)


def named_exposure(trace, field, x, steps, credited=None, **quantity):
    """n_x(s) for a single agent, tool or material x, named in the records' field ("agents", "tools" or
       "materials"): its exposure to a step or set of steps, such as a tool's wear, with any credited to it
       by hand, credited giving n-tilde_x(s) by (its id, step id) (see exposure)."""
    own = {s: n for (b, s), n in (credited or {}).items() if b == x}
    return exposure(trace, steps, lambda r: getattr(r, field) is not None and x in getattr(r, field), own, **quantity)


def floors_at(s, i, floors, selections, mu):
    """The floors on exposure applying at step s in project i, each lambda_x,d as ((x, d), floor): those set on
       a node x the project selects whose mapping includes s. floors gives each floored node's floors by the
       node's id, (descriptor, floor) or a list of them; a descriptor with no floor set has lambda_x,d = 0,
       imposing nothing. A floor on performance, which needs a forecast, is project.performing's."""
    nodes = {x.node for x in selections[i].instances.values()}
    return [((x, d), floor) for x in sorted(nodes) if x in floors and s in mu.steps[x] for d, floor in each(floors[x])]


def each(criteria):
    """A node's floors as a list, (descriptor, floor) or a list of them given."""
    return criteria if isinstance(criteria, list) else [criteria]


def eligible(j, project, i, G, agents, trace, floors, credited, selections, mu, memo=None):
    """Elig(j, T-hat): the agents a meeting Qual_a(s) at each step of j in project i, its process project (its
       steps N_T-hat), the job's skillset and any other qualification the step requires of agents (see
       resources.admits), whose exposure n_a,d(s) reaches every floor lambda_x,d applying there.

       At each step, exposure is measured in each applying floor's descriptor (see floors_at, exposure),
       or, for a floor on EXECUTIONS, in the projects whose records at the step name the agent, the extent
       of its records there, with n-tilde_a(s), credited by (agent id, step id). memo, for the
       trace, keeps each step's executions once read (see executed)."""
    steps = [s for s in project.steps if G.steps[s].job == j]

    def reach(a, s, d):
        if d[1] == EXECUTIONS:
            return len(executed(s, trace, memo).get(a, ())) + credited.get((a, s), 0)
        return agent_exposure(trace, a, s, credited, bound=d, selections=selections, mu=mu)

    def clears(a, s):
        return all(reach(a, s, d) >= value for d, value in floors_at(s, i, floors, selections, mu))

    return {a.id for a in agents.values()
            if j in a.skillsets and all(admits(a, G.steps[s]) and clears(a.id, s) for s in steps)}


def gained(a, steps, i, trace, floors, selections, mu):
    """The exposure agent a gained in project i at each of the steps, in executions and in each
       measure eligibility reads it in (see measures), {step: {measure name: amount}}: its exposure in
       that project's records."""
    own = [r for r in trace if r.project == i]
    return {s: {named(m): amount(own, a, s, m, selections, mu) for m in measures(s, floors, mu)}
            for s in steps}


# --------------------------------------------------------------------------------------------------


def measures(s, floors, mu):
    """What exposure at step s is measured in: executions, None, and, as eligibility reads it, the
       descriptor of each floor set on a node whose mapping includes s, (node id, name), a floor on
       executions adding none."""
    return [None] + [(x, d) for x in sorted(floors) if s in mu.steps[x] for d, _ in each(floors[x]) if d != EXECUTIONS]


def executed(s, trace, memo=None, field="agents"):
    """The projects in which each agent executed step s, those whose records at s name it, {agent: {project}}, read
       once a memo where one is given (one memo, one trace); with field "tools" or "materials", those in which
       each tool or material was used at s."""
    named = None if memo is None else memo.get((field, s))
    if named is None:
        named = {}
        for r in trace:
            if r.step == s and getattr(r, field):
                for a in getattr(r, field):
                    named.setdefault(a, set()).add(r.project)
        if memo is not None:
            memo[(field, s)] = named
    return named


def amount(trace, a, s, measure, selections, mu):
    """Agent a's exposure at step s in trace, in one measure (see measures): a floored descriptor's
       extent, or, for None, the number of projects in which it executed s (see executed)."""
    if measure is None:
        return len(executed(s, trace).get(a, ()))
    return agent_exposure(trace, a, s, bound=measure, selections=selections, mu=mu)


def named(measure):
    """A measure's name: a floored descriptor as "x.d", executions as "executions"."""
    return "executions" if measure is None else ".".join(measure)


def exposure_table(agents, steps, trace, floors, credited, selections, mu):
    """Each agent's exposure so far at each step it has any, in executions and in each measure
       eligibility reads it in, each with what is credited by hand, as eligibility counts it, {agent: {step:
       {measure name: amount}}}."""
    table = {}
    naming = {}                                          # the records naming each agent, read once
    for r in trace:
        for a in r.agents or ():
            naming.setdefault(a, []).append(r)
    for a in agents:
        own = naming.get(a, [])
        for s in steps:
            amounts = {named(m): amount(own, a, s, m, selections, mu) + credited.get((a, s), 0)
                       for m in measures(s, floors, mu)}
            if any(amounts.values()):
                table.setdefault(a, {})[s] = amounts
    return table
