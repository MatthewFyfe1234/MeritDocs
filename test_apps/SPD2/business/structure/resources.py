"""Agents a, tools g and materials w, the qualifications each holds, and their secondary context, what is known
   of each beyond the trace."""

from dataclasses import dataclass, field
from datetime import datetime

from business.structure.process import Qualification


@dataclass
class Agent:
    """Any entity, such as a person, a crew or an autonomous system, that can select itself for work and
       performs steps using tools and materials: one agent a, with its skillsets, its jobs', and any other
       qualifications, such as a licence."""
    id: str
    name: str
    skillsets: frozenset = frozenset()           # a subset of N_j: the ids of the jobs whose skillset it holds
    qualifications: frozenset = frozenset()      # its other qualifications, Qualifications of context "agent"
    secondary: dict = field(default_factory=dict)   # its secondary context, {attribute: value}: training,
                                                    # experience elsewhere, an autonomous agent's version


@dataclass
class Tool:
    """A generic input, not made for the project, that provides a function a step requires, such as equipment,
       software, a vehicle or a consumable: one tool g, its functions its qualifications."""
    id: str
    name: str
    qualifications: frozenset = frozenset()      # Qualifications of context "tool", the functions it provides
    secondary: dict = field(default_factory=dict)   # its secondary context: its age, maintenance, supplier


@dataclass
class Material:
    """A generic input, not made for the project, that a node may require, applied or embodied by its steps,
       such as timber, a fastener, paint or a dose of a drug: one material w, holding any qualifications, such
       as a certificate. Its quantity is a metric, with a minimum derivable from the node's descriptors (see
       specification.minimum)."""
    id: str
    name: str
    qualifications: frozenset = frozenset()      # Qualifications of context "material"
    secondary: dict = field(default_factory=dict)   # its secondary context: its supplier, its batch


def admits(agent, step):
    """Whether an agent meets Qual_a(s): the skillset of the step's job, J(s), and every qualification of
       context "agent" the step requires."""
    return step.job in agent.skillsets and {q for q in step.requires if q.context == "agent"} <= agent.qualifications


def qualified(item, step):
    """Whether a tool or material meets Qual_g(s) or Qual_w(s): every qualification of its kind of context the
       step requires, except that a tool, serving some of the step's functions, need provide only one of them."""
    kind = "tool" if isinstance(item, Tool) else "material"
    wanted = {q for q in step.requires if q.context == kind}
    if kind == "tool":
        return not wanted or bool(item.qualifications & wanted)
    return wanted <= item.qualifications


def covers(tools, step):
    """Whether tools, between them, provide every function the step requires, Qual_g(s) (2026-12-29): a step
       may need several tools, each providing some of its functions (see qualified)."""
    wanted = {q for q in step.requires if q.context == "tool"}
    return wanted <= set().union(*(t.qualifications for t in tools))


def in_window(time, step, windows):
    """Whether a time meets Qual_t(s): its hour within every window the step requires (qualifications of
       context "time", windows giving each one's hours, start to end), any time where it requires none."""
    wanted = [windows[q.name] for q in step.requires if q.context == "time"]
    if not wanted:
        return True
    hour = datetime.fromisoformat(time).hour if isinstance(time, str) else time.hour
    return all(start <= hour < end for start, end in wanted)


def having(items, attribute, value):
    """The ids of the agents, tools or materials whose secondary context reads value for attribute, as a set,
       which a context naming any of them matches (see project.naming)."""
    return {x.id for x in items.values() if x.secondary.get(attribute) == value}


# --------------------------------------------------------------------------------------------------


def read_resources(data):
    """Builds the agents, tools and materials, each by its id, from their JSON form, {agents: [{id, name,
       qualifications (its skillsets, by job id), holds, about}], tools: [{id, name, functions, about}],
       materials: [{id, name, holds, about}]}, holds and functions lists of qualification names, about the
       secondary context, and every field but id and name optional."""
    held = lambda item, kind, key: frozenset(Qualification(kind, q) for q in item.get(key, []))
    agents = {item["id"]: Agent(item["id"], item["name"], frozenset(item.get("qualifications", [])),
                                held(item, "agent", "holds"), dict(item.get("about", {})))
              for item in data.get("agents", [])}
    tools = {item["id"]: Tool(item["id"], item["name"], held(item, "tool", "functions"), dict(item.get("about", {})))
             for item in data.get("tools", [])}
    materials = {item["id"]: Material(item["id"], item["name"], held(item, "material", "holds"),
                                      dict(item.get("about", {})))
                 for item in data.get("materials", [])}
    return agents, tools, materials
