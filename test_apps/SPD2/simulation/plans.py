"""The planned work a selection carries for each step (2026-11-28), however a dataset carries it: a descriptor naming
the step it informs ("planned cost, vent-1", DSLIB construction's parts), or one on a node bringing the step (DSLIB
IT's, each subsystem's design, code and tests its own), its instances' summed. Not the root's, the project's
totals."""


def step_plans(S, T, mu, base):
    """{step: planned value} in selection S for the planned descriptor named base ("planned cost")."""
    out = {}
    for x in S.instances.values():
        if x.node == T.root:
            continue
        for d in T.nodes[x.node].descriptors:
            if d.name not in x.values or not (d.name == base or d.name.startswith(f"{base}, ")):
                continue
            for s in (d.steps if d.steps is not None else mu.steps.get(x.node, ())):
                out[s] = out.get(s, 0) + x.values[d.name]
    return out
