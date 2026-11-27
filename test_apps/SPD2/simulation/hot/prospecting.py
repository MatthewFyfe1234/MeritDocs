"""HOT's Tasking Manager: exploratory tests, run through simulation.prospecting (py -m simulation.prospecting hot-...)."""


def contexts():
    """The agent's day as context (simulation.contexting)."""
    from simulation.contexting import explore
    explore("hot", "work", "hours", None, "evaluation-work.json", ["agentday"])


def teams():
    """Mappers on a task (simulation.teams)."""
    from simulation.teams import main
    main("hot", "work", None, elapsed="turnaround", design="by design", size=("task", "area"))
