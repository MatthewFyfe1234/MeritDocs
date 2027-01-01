"""MLPerf's systems as tools and conditions (2026-12-29, data/llm/llm-training/SNN.md 101 to 103; data/llm/CLAIMS.md
48 to 50): each run's system file (source/mlperf-training/<round>/<organisation>/systems/<system>.json, joined to the
trace by the system's tool) gives its software stack, its host and its status. Each run's training minutes, in log,
less the median of its like cell (the same benchmark, accelerator and count of accelerators):

   stack     the CUDA version (major.minor): its versions' median deviations, their spread against 1,000 shuffles of
             the versions within each cell and organisation, so the stack is read apart from who ran it (SNN.md 101)
   host      the host processor's maker (Intel, AMD, NVIDIA's Grace, other), shuffled within cells (SNN.md 102)
   status    a system in preview or research against one available: the absolute deviation, the risk of a new
             option, its difference with a 95% interval over the runs (SNN.md 103)

Pass marks, fixed before their runs, in SNN.md with each.

   py -m testing.forecasting.mlperf_systems <mode>     writes data/llm/llm-training/prospectingclaude/mlperf-systems-<mode>.txt"""

import glob
import json
import math
import random
import re
import statistics as st
import sys
from collections import defaultdict

from business import dataset_dir
from simulation.scoring import interval, median
from testing.forecasting.hub_agents import SOURCE

slug = lambda text: re.sub(r"[^a-z0-9]+", "-", text.lower()).strip("-")


def systems():
    out = {}
    for f in glob.glob(str(SOURCE / "mlperf-training" / "*" / "*" / "systems" / "*.json")):
        parts = f.replace("\\", "/").split("/")
        try:
            d = json.loads(open(f, encoding="utf-8").read())
        except ValueError:
            continue
        out[slug(f"{parts[-3]}-{parts[-1].removesuffix('.json')}")] = d
    return out


def runs():
    """[(cell, organisation, system file, deviation)]: each MLPerf run's log minutes less its cell's median."""
    folder = dataset_dir("llm-training")
    selections = json.loads((folder / "selections.json").read_text(encoding="utf-8"))
    found = systems()
    rows = []
    for r in json.loads((folder / "trace.json").read_text(encoding="utf-8")):
        if r["step"] != "train" or r["metric"] != "minutes" or not r.get("tools") or r["project"] not in selections:
            continue
        system = next((found[t] for t in r["tools"] if t in found), None)
        if system is None:
            continue
        v = selections[r["project"]]["values"]
        cell = (v.get("corpus"), v.get("parameters"), v.get("accelerator"), v.get("accelerators"))
        rows.append((cell, (r.get("agents") or ["?"])[0], system, math.log(r["value"])))
    by = defaultdict(list)
    for cell, _, _, x in rows:
        by[cell].append(x)
    return [(c, o, s, x - st.median(by[c])) for c, o, s, x in rows if len(by[c]) >= 3]


def spread_test(rows, label, within):
    rows = [(within(r), label(r[2]), r[3]) for r in rows if label(r[2])]
    groups = defaultdict(list)
    for k, lab, x in rows:
        groups[k].append((lab, x))
    groups = {k: v for k, v in groups.items() if len({lab for lab, _ in v}) >= 2}
    rows = [(k, lab, x) for k, v in groups.items() for lab, x in v]
    counts = defaultdict(int)
    for _, lab, _ in rows:
        counts[lab] += 1

    def spread(rs):
        by = defaultdict(list)
        for _, lab, x in rs:
            by[lab].append(x)
        ms = [median(v) for lab, v in by.items() if counts[lab] >= 5]
        return max(ms) - min(ms) if len(ms) >= 2 else 0.0
    actual = spread(rows)
    rng = random.Random(0)
    shuffled = []
    for _ in range(1000):
        out = []
        for k, v in groups.items():
            labs = [lab for lab, _ in v]
            rng.shuffle(labs)
            out += [(k, lab, x) for lab, (_, x) in zip(labs, v)]
        shuffled.append(spread(out))
    above = sum(actual > s for s in shuffled) / len(shuffled)
    by = defaultdict(list)
    for _, lab, x in rows:
        by[lab].append(x)
    print(f"{len(rows)} runs in {len(groups)} groups with two values or more: " + "; ".join(
        f"{lab} {median(v):+.2f} (n {len(v)})" for lab, v in sorted(by.items()) if counts[lab] >= 5))
    print(f"  the medians' spread {actual:.3f} in log minutes, above {above:.0%} of 1,000 shuffles (median "
          f"{st.median(shuffled):.3f})")
    print(f"  pass mark above 95% of the shuffles: {'passed' if above >= 0.95 else 'not passed'}")


def cuda(system):
    v = (system.get("other_software_stack") or {})
    v = v.get("cuda_version") if isinstance(v, dict) else None
    m = re.match(r"(\d+)\.(\d+)", str(v or ""))
    return f"CUDA {m.group(1)}.{m.group(2)}" if m else None


def host(system):
    name = (system.get("host_processor_model_name") or "").lower()
    return ("Intel" if "intel" in name or "xeon" in name else "AMD" if "amd" in name or "epyc" in name else
            "Grace" if "grace" in name else "other" if name else None)


def status():
    rows = runs()
    new = lambda s: bool(re.search(r"preview|research|rdi", (s.get("status") or ""), re.I))
    pairs = [(new(s), abs(x)) for _, _, s, x in rows]
    diff = lambda ps: (lambda a, b: median(a) - median(b) if a and b else None)(
        [x for n, x in ps if n], [x for n, x in ps if not n])
    ci = interval(pairs, diff)
    print(f"{len(pairs)} runs: preview or research {sum(n for n, _ in pairs)}, the absolute deviation in log minutes "
          f"{median([x for n, x in pairs if n]):.3f}; available {median([x for n, x in pairs if not n]):.3f}; less "
          f"{diff(pairs):+.3f} ({ci[0]:+.3f} to {ci[1]:+.3f})")
    print(f"  pass mark above zero, its interval above: {'passed' if ci[0] > 0 else 'not passed'}")


MODES = {"stack": lambda: spread_test(runs(), cuda, lambda r: (r[0], r[1])),
         "host": lambda: spread_test(runs(), host, lambda r: r[0]), "status": status}

if __name__ == "__main__":
    import contextlib
    import io
    from simulation import results
    from simulation.prospecting import Tee
    out = io.StringIO()
    with contextlib.redirect_stdout(Tee(sys.__stdout__, out)):
        MODES[sys.argv[1]]()
    (results("llm-training") / f"mlperf-systems-{sys.argv[1]}.txt").write_text(out.getvalue(), encoding="utf-8")
