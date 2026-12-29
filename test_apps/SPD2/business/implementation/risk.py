"""Reading a distribution at risk, where the papers leave it open: samples outside the metric's range. dataset.json's
   "risk" sets "clamp", true: a numerical step's samples below zero raised to zero, the rest as they are (2026-12-23;
   the fleet's 29.5% of step samples below zero, IMPLEMENTATION-CHANGES.md, Keep samples above zero); and with it
   "ceiling", a number the samples above are lowered to (a score's 100)."""

from business import implementation


def bounded(T, samples):
    """A numerical step's samples within the metric's range where the dataset clamps them; as they are otherwise."""
    chosen = implementation.settings(T, "risk")
    if not chosen.get("clamp") or not samples or any(isinstance(y, str) for y in samples):
        return samples
    ceiling = chosen.get("ceiling")
    return [max(0.0, y) if ceiling is None else min(ceiling, max(0.0, y)) for y in samples]
