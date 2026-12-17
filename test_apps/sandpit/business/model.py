"""A master specification of a single node, with its descriptor; the master process of a single job, the steps
   the node necessitates, the products passed between them and the metrics recorded at each step; the agents
   qualified for the job; and the trace of past projects."""

from dataclasses import dataclass


@dataclass
class Descriptor:
    """A descriptor of the node: its name, its kind and, for a numerical one, its range."""
    name: str
    kind: str
    range: tuple = None


@dataclass
class Node:
    """The node, its descriptors and the steps it necessitates."""
    id: str
    name: str
    descriptors: list
    steps: list


@dataclass
class Job:
    """The job: a skillset, whose steps one agent takes together."""
    id: str
    name: str


@dataclass
class Step:
    """A step of the process and the job it belongs to."""
    id: str
    name: str
    job: str


@dataclass
class Arc:
    """A product passed from step src to step tgt; src None for one entering the process, tgt None for one leaving."""
    product: str
    src: str
    tgt: str


@dataclass
class Metric:
    """A metric recorded at each step, and its kind."""
    name: str
    kind: str


@dataclass
class Process:
    """The master process: its job, its steps, the products between them and the metrics recorded at each step."""
    jobs: list
    steps: list
    arcs: list
    metrics: list


@dataclass
class Agent:
    """A worker and the jobs it is qualified for."""
    id: str
    name: str
    qualifications: list


@dataclass
class Record:
    """One metric recorded at one execution of a step: the project, the step, the agents who executed it, the metric
       and its value."""
    project: str
    step: str
    agents: list
    metric: str
    value: float


@dataclass
class Model:
    """The master specification's node, the master process, the agents, each past project's descriptor values,
       {project: {descriptor: value}}, and the trace, its records."""
    T: Node
    G: Process
    agents: list
    selections: dict
    trace: list
