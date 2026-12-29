"""Replication (2026-12-09): the current business/ against the one last committed, on the same data and the same
   simulation/, so that a change meant to leave results alone (a reordering, a rename) is shown to, and one meant to
   change them (accumulation into star) changes only what it should. Each side runs in its own process: the committed
   business/ is taken from git (HEAD) into a temporary folder, with a least_squares.py there re-exporting the fit from
   where it then lived, so that today's simulation/ imports it alike. Nothing is written to data/
   but this test's own output.

   values      each project's Offer and Delivery values, r 0.8, for n projects evenly spaced by id (n=, 50)
   evaluation  every forecast of the evaluation (simulation.evaluation), contexts on, pf projects a fold (pf=, 60)

   py -m simulation.replication <dataset>|all [values|evaluation] [n=N] [pf=N]
        prints, for each dataset, how many projects match and each that does not, and writes the dataset's section
        of data/prospectingclaude/replication-<kind>.txt"""

import json
import subprocess
import sys
import tempfile
import time
from pathlib import Path

from simulation import across

ROOT = Path(__file__).resolve().parents[1]                       # SPD2
DATASETS = [("generic", "y"), ("dslib-it", "duration"), ("dslib-construction", "duration"),
            ("mimic-iv-hospital", "duration"), ("moodle", "turnaround"), ("bpic2012", "turnaround"),
            ("scales", "duration"), ("sf-buildings", "days"), ("levy", "hours"), ("pharma", "hours"),
            ("msha", "days"), ("hot", "work"), ("wahis", "days"), ("lade", "minutes"), ("etp", None)]

# Run in each side's own process: argv is the business root, the data folder, the dataset, the kind, n and pf; prints
# one JSON line, {project: result}, progress going to stderr
CHILD = r"""
import json, sys
from pathlib import Path
root, data, dataset, kind, n, pf, metric = sys.argv[1:8]
sys.path[:0] = [root, data.rsplit("data", 1)[0].rstrip("/\\")]
import business
business.DATA = Path(data)
M = business.load_model(dataset)
plain = lambda o: o if isinstance(o, (int, float, str, type(None))) else repr(o)
if kind == "values":
    ids = sorted(M["selections"])
    ids = [ids[k * len(ids) // int(n)] for k in range(int(n))] if len(ids) > int(n) else ids
    out = {}
    for k, i in enumerate(ids):
        o, d = business.offer(M, M["selections"], i, 0.8), business.delivered(M, i)
        out[i] = [{m: plain(v) for m, v in o.value.items()}, {m: plain(v) for m, v in d.value.items()},
                  {j: sorted(map(repr, c.outputs)) for j, c in o.contracts.items()}]
        if (k + 1) % 10 == 0:
            print(f"    {k + 1} of {len(ids)}", file=sys.stderr, flush=True)
else:
    from simulation import evaluation
    e = evaluation.evaluation(dataset, per_fold=int(pf), metric=None if metric == "-" else metric, contexts=True)
    out = {str(p.get("project", k)): json.loads(json.dumps(p, sort_keys=True, default=str))
           for k, p in enumerate(e["projects"])}
print(json.dumps(out, sort_keys=True, default=str))
"""


def committed(folder):
    """The business/ last committed, in folder, with implementation/fitting/least_squares.py standing in where it did
       not exist, re-exporting the fit from where it then lived (analysis/fitting.py, or before that forecasting.py)."""
    archive = subprocess.run(["git", "archive", "HEAD", "business"], cwd=ROOT, capture_output=True, check=True)
    subprocess.run(["tar", "-x", "-C", str(folder)], input=archive.stdout, check=True)
    business = folder / "business"
    fitting = business / "implementation" / "fitting" / "least_squares.py"
    if not fitting.exists():
        lived = "fitting" if (business / "analysis" / "fitting.py").exists() else "forecasting"
        fitting.parent.mkdir(parents=True, exist_ok=True)
        for package in (fitting.parent.parent, fitting.parent):
            (package / "__init__.py").touch()
        fitting.write_text(f"from business.analysis.{lived} import independent, least_squares  # noqa: F401\n")


def side(root, dataset, kind, n, pf, metric, label):
    """One side's results, {project: result}, its progress shown as it runs."""
    print(f"  {label}: running", flush=True)
    start = time.time()
    done = subprocess.run([sys.executable, "-I", "-c", CHILD, str(root), str(ROOT / "data"), dataset, kind, str(n),
                           str(pf), metric or "-"], capture_output=False, stdout=subprocess.PIPE, text=True)
    if done.returncode:
        raise SystemExit(f"{dataset}: the {label} side failed")
    print(f"  {label}: done in {time.time() - start:.0f}s", flush=True)
    return json.loads(done.stdout.strip().splitlines()[-1])


def run(dataset, metric, kind, n, pf, old):
    print(f"{dataset} {kind}: committed business/ against the current", flush=True)
    a = side(old, dataset, kind, n, pf, metric, "committed")
    b = side(ROOT, dataset, kind, n, pf, metric, "current")
    differ = sorted(i for i in set(a) | set(b) if a.get(i) != b.get(i))
    print(f"  {len(set(a) | set(b)) - len(differ)} of {len(set(a) | set(b))} projects match", flush=True)
    for i in differ[:20]:
        print(f"    {i}: committed {json.dumps(a.get(i), default=str)[:200]}", flush=True)
        print(f"    {i}: current   {json.dumps(b.get(i), default=str)[:200]}", flush=True)
    if len(differ) > 20:
        print(f"    and {len(differ) - 20} more", flush=True)


def main(which, kind="values", n=50, pf=60):
    with tempfile.TemporaryDirectory() as folder:
        old = Path(folder)
        committed(old)
        for dataset, metric in DATASETS:
            if which in ("all", dataset) and (ROOT / "data" / dataset / "dataset.json").is_file():
                if kind == "evaluation" and metric is None:
                    continue
                with across(f"replication-{kind}.txt", dataset, [d for d, _ in DATASETS]):
                    run(dataset, metric, kind, n, pf, old)


if __name__ == "__main__":
    args = sys.argv[2:]
    value = lambda key, default: int(next((a.split("=", 1)[1] for a in args if a.startswith(key + "=")), default))
    main(sys.argv[1] if len(sys.argv) > 1 else "all", "evaluation" if "evaluation" in args else "values",
         value("n", 50), value("pf", 60))
