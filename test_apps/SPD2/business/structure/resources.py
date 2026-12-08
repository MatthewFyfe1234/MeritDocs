"""Agents a and their qualifications Qual(a), tools g and their functions Qual(g), and materials w."""

from dataclasses import dataclass


@dataclass
class Agent:
    """An autonomous actor, such as a person or a crew, that performs steps using tools and materials: one
       agent a, holding a set of skillsets, its qualifications."""
    id: str
    name: str
    qualifications: frozenset = frozenset()      # Qual(a), a subset of N_j: the ids of its jobs' skillsets


@dataclass
class Tool:
    """What provides a function a step requires, such as equipment, software, a vehicle or a consumable:
       one tool g, providing its functions, its qualifications."""
    id: str
    name: str
    functions: frozenset = frozenset()           # Qual(g), the functions it provides (2026-12-07)


def qualified(tool, step):
    """Whether a tool g is qualified for a step s: Qual(g) and F(s) meet, it providing a function the step
       requires."""
    return bool(tool.functions & step.functions)


@dataclass
class Material:
    """What a node may require, applied or embodied by its steps, such as timber, a fastener, paint or a
       dose of a drug: one material w. Its quantity may have a minimum derivable from the node's
       descriptors, and is forecast from the trace conditioned on it (open: no minimum is derived here; a
       material's quantity is forecast as a metric of its step)."""
    id: str
    name: str


# --------------------------------------------------------------------------------------------------


def read_resources(data):
    """Builds the agents, tools and materials, each by its id, from their JSON form, {agents: [{id,
       name, qualifications}], tools: [{id, name, functions}], materials: [{id, name}]}, a tool's functions
       optional."""
    agents = {item["id"]: Agent(item["id"], item["name"], frozenset(item.get("qualifications", [])))
              for item in data.get("agents", [])}
    tools = {item["id"]: Tool(item["id"], item["name"], frozenset(item.get("functions", [])))
             for item in data.get("tools", [])}
    materials = {item["id"]: Material(item["id"], item["name"]) for item in data.get("materials", [])}
    return agents, tools, materials
