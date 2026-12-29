"""The master specification T = (N, A), its nodes' descriptors, and a project's selection T-hat."""

from dataclasses import dataclass, field, replace
from business.structure.process import evaluate


@dataclass
class Descriptor:
    """A descriptor d: an attribute attached to a node of the master specification, numerical or
       categorical. On an instance it may take a value. A descriptor may be derived from others, by a
       formula over the descriptors of its instance and the instances above it."""
    name: str
    kind: str                                    # "numerical" or "categorical"
    range: list | None = None                    # [low, high] a new selection's value must lie in, if set
                                                 # (numerical only)
    steps: frozenset | None = None               # the steps it informs, where named, any step of the master
                                                 # process; else every step its node serves (see
                                                 # forecasting.descriptor_values)
    formula: str | None = None                   # where derived, the formula giving its value


@dataclass
class Node:
    """A part, a feature or a condition of what lies above it in the master specification: one node x of
       N, with its descriptors and the materials it may require."""
    id: str
    name: str
    descriptors: list = field(default_factory=list)  # D_x = (d_1, ..., d_k)
    materials: dict = field(default_factory=dict)    # the materials w it may require, applied or embodied by
                                                     # its steps, {material id: the name of the descriptor
                                                     # giving its minimum quantity, or None, a minimum of
                                                     # zero}


@dataclass
class MasterSpecification:
    """T = (N, A): a rooted tree of nodes N joined by parent-child relations A."""
    root: str
    nodes: dict                                  # N, each node by its id
    relations: set                               # A, each as (parent id, child id)


@dataclass(slots=True)                           # compact, as a dataset's selections hold many
class Instance:
    """A node instance x-hat: one instance of node x in a selection, each of its descriptors taking a value
       or left unbound."""
    id: str
    node: str                                    # x
    parent: str | None                           # the instance it sits under; None for the root's
    values: dict                                 # {descriptor name: value}


@dataclass(slots=True)
class Selection:
    """T-hat: a forest of node instances, each of its trees an instance of a subtree of T containing its
       root, in which a node may be instanced any number of times."""
    roots: list                                  # the id of each tree's instance of T's root
    instances: dict                              # each instance by its id


def unbound(S, T):
    """The instances of S whose node's descriptors, those not derived, are not all bound to values. A
       selection is complete, and can be offered, once there are none."""
    return [x for x in S.instances.values()
            if not {d.name for d in T.nodes[x.node].descriptors if d.formula is None} <= set(x.values)]


def minimum(w, S, T):
    """The minimum quantity of material w the need T-hat, S, requires: over the instances whose node may
       require w, the value of the descriptor the node names for its minimum, none where it names none or the
       instance leaves it unbound. Waste, expected in the steps, comes on top, forecast as a metric."""
    total = 0
    for x in S.instances.values():
        named = T.nodes[x.node].materials.get(w, None)
        if named is not None and isinstance(x.values.get(named), (int, float)):
            total += x.values[named]
    return total


def with_derived(S, T):
    """T-hat with each derived descriptor's value, where its instance leaves it unbound, given by its
       formula over the descriptors of the instance and of the instances above it (see
       process.evaluate); left unbound where a descriptor the formula reads is. The selection
       given is not changed."""
    if not any(d.formula for x in T.nodes.values() for d in x.descriptors):
        return S
    instances = {}
    for x in S.instances.values():
        derived = [d for d in T.nodes[x.node].descriptors if d.formula and d.name not in x.values]
        values = dict(x.values)
        if derived:
            D, up = {}, x
            while up is not None:                        # the instance's own values and those above it
                for name, v in up.values.items():
                    D.setdefault((up.node, name), [v])
                up = S.instances.get(up.parent)
            for d in derived:
                if (v := evaluate(d.formula, D)) is not None:
                    values[d.name] = v
                    D[(x.node, d.name)] = [v]
        instances[x.id] = replace(x, values=values)
    return replace(S, instances=instances)


# --------------------------------------------------------------------------------------------------


def read_master_specification(tree):
    """Builds T from its nested JSON form, each node {id, name, descriptors, materials, children}, each
       descriptor {name, kind, range, steps, formula}, range, steps, formula and materials optional.

       Other fields a dataset's JSON may carry, such as a node's steps (the mapping), are left to their
       own definitions."""
    nodes, relations = {}, set()

    def add(item, parent):
        descriptors = [Descriptor(d["name"], d["kind"], d.get("range"),
                                  frozenset(d["steps"]) if "steps" in d else None, d.get("formula"))
                       for d in item.get("descriptors", [])]
        nodes[item["id"]] = Node(item["id"], item["name"], descriptors, dict(item.get("materials", {})))
        if parent is not None:
            relations.add((parent, item["id"]))
        for child in item.get("children", []):
            add(child, item["id"])

    add(tree, None)
    return MasterSpecification(tree["id"], nodes, relations)


def trees(forest):
    """The trees of a selection's JSON form: a list of trees, or a single tree on its own."""
    return forest if isinstance(forest, list) else [forest]


def read_selection(forest):
    """Builds T-hat from its nested JSON form, a list of trees (or a single tree), each instance {id,
       node, values, children}."""
    instances = {}

    def add(item, parent):
        i = item["id"]
        instances[i] = Instance(i, item["node"], parent, item.get("values", {}))
        for child in item.get("children", []):
            add(child, i)

    for tree in trees(forest):
        add(tree, None)
    return Selection([tree["id"] for tree in trees(forest)], instances)
