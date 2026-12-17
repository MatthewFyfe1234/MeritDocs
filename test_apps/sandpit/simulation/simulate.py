"""The simulator: plays projects in the world (world.json, which the model never reads) and writes what they leave,
   the selections and the trace, in SPD2's formats.

   Each project selects the node with a value of its descriptor drawn at random, whole numbers across its range, and
   one agent qualified for the job, also at random, executes every step. Each metric at each step is recorded as
   (base + the sum of slope x descriptor value) x the agent's multiplier + noise, never below 0.

   py -m simulation.simulate [dataset] [n=N] [seed=S]
        dataset   default example
        n         projects to play, default 50
        seed      default the world's

   Replaces the dataset's selections.json and trace.json."""

import json
import random
import sys
from pathlib import Path

sys.dont_write_bytecode = True                   # no __pycache__ folders beside the code

DATA = Path(__file__).resolve().parent.parent / "data"


def read(folder, name):
    return json.loads((folder / name).read_text(encoding="utf-8"))


def simulate(dataset="example", n=50, seed=None):
    folder = DATA / dataset
    T, G, R, world = (read(folder, f) for f in ("master_specification.json", "master_process.json",
                                                "resources.json", "world.json"))
    rng = random.Random(world.get("seed", 1) if seed is None else seed)
    order = ordering(G)
    selections, trace = {}, []
    for k in range(1, n + 1):
        i = f"i{k}"
        values = {d["name"]: rng.randint(int(d["range"][0]), int(d["range"][1])) for d in T.get("descriptors", [])}
        selections[i] = {"id": f"{i}-{T['id']}", "node": T["id"], "values": values}
        takes = {j["id"]: rng.choice([a["id"] for a in R["agents"] if j["id"] in a["qualifications"]]) for j in G["jobs"]}
        for s in order:
            agent = takes[next(x["job"] for x in G["steps"] if x["id"] == s)]
            for m in G["metrics"]:
                rule = world["steps"][s][m["name"]]
                typical = rule["base"] + sum(slope * values[name.split(".", 1)[1]]
                                             for name, slope in rule.get("slopes", {}).items())
                value = typical * world["agents"][agent][m["name"]] + rng.gauss(0, rule["noise"])
                trace.append({"project": i, "step": s, "time": None, "agents": [agent], "tools": [], "materials": [],
                              "metric": m["name"], "value": round(max(0.0, value), 2)})
        if k % 10 == 0 or k == n:
            print(f"[{'#' * (10 * k // n):<10}] {k} of {n} projects", flush=True)
    write(folder / "selections.json", selections)
    write(folder / "trace.json", trace)
    print(f"{len(trace)} records written to {folder / 'trace.json'}")


def ordering(G):
    """The steps in an order where each comes after every step it draws a product from."""
    steps = [s["id"] for s in G["steps"]]
    inputs = {s: {a["src"] for a in G["arcs"] if a["tgt"] == s and a["src"] is not None} for s in steps}
    order = []
    while len(order) < len(steps):
        order += [s for s in steps if s not in order and inputs[s] <= set(order)]
    return order


def write(path, data):
    path.write_text(json.dumps(data, indent=1) + "\n", encoding="utf-8")


if __name__ == "__main__":
    args = sys.argv[1:]
    option = lambda key, default: next((int(a.split("=", 1)[1]) for a in args if a.startswith(key + "=")), default)
    simulate(next((a for a in args if "=" not in a), "example"), option("n", 50), option("seed", None))
