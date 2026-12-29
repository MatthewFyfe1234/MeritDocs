"""The blueprint proofs' inferred specification: does knowing what a task builds sharpen its forecast? Leave-one-out
(simulation.window.others), so the short forward window does not enter, three variants of what the forecast reads,
scored on the tasks all three forecast:

   none      the project and the task's size (dataset.json before the modules)
   counts    and how many Lean modules the task changed, and whether it wrote the blueprint (node counts)
   names     and the modules' names (a categorical descriptor: like work told apart, but split fine)
   names, fallback   the same, a task whose modules have no past forecast without their names
                     (simulation.hooks.descriptor_fallback), so none is left without a forecast

The modules are those the dataset holds: as imported, those the issue names (known when the task is posted); with
"delivered" (2026-11-29), those the delivering pull request changed (importers.import_etp.READ_BACK), an upper bound
read after the fact, the dataset imported so into a scratch folder for the run, data/ unchanged.

   py -m testing.sources.etp.specification                       writes data/etp/prospectingclaude/etp-specification.txt
   py -m testing.sources.etp.specification named                 the same, as etp-specification-named.txt
   py -m testing.sources.etp.specification delivered <scratch>   the modules the delivery changed, etp-specification-delivered.txt"""

import contextlib

import business
import preparation
from simulation import evaluation, results
from simulation.hooks import descriptor_fallback, model
from simulation.prospecting import pct, two
from simulation.window import others

BASE = [("task", "project"), ("task", "size")]
NAMES = BASE + ["module", "blueprint", ("module", "module")]
VARIANTS = {"none": BASE, "counts": BASE + ["module", "blueprint"], "names": NAMES, "names, fallback": NAMES}


@contextlib.contextmanager
def delivered(folder):
    """The blueprint proofs imported with the delivery read back (READ_BACK) into folder/etp, business.DATA pointed
       there for the run; data/ untouched."""
    import shutil
    from pathlib import Path
    import importers.import_etp as imp
    real, root = business.DATA, Path(folder).resolve()
    (root / "etp").mkdir(parents=True, exist_ok=True)
    shutil.copy(real / "etp" / "dataset.json", root / "etp" / "dataset.json")
    business.DATA, imp.READ_BACK = root, True
    try:
        imp.derive()
        yield
    finally:
        business.DATA, imp.READ_BACK = real, False


def main(read=None, folder=None):
    """read: None or "named", the dataset as imported; "delivered", the modules the delivery changed (folder, a
       scratch folder to import into)."""
    out = results("etp") / f"etp-specification{'-' + read if read else ''}.txt"   # data/'s, read before any switch
    if read == "delivered":
        with delivered(folder):
            text = run()
    else:
        text = run()
    out.write_text(text + "\n", encoding="utf-8")


def run():
    M = business.load_model("etp")
    ids = preparation.projects(M, preparation.settings("etp"))
    runs = {}
    with others(ids):
        for name, uses in VARIANTS.items():
            fall = descriptor_fallback(("module", "module")) if "fallback" in name else contextlib.nullcontext()
            with model(uses=lambda M, uses=uses: {"turnaround": set(uses)}), fall:
                e = evaluation.evaluation("etp", metric="turnaround", contexts=False, cap=None)
            runs[name] = {p["project"]: p for p in e["projects"] if p["model"][0.5] is not None}
    shared = sorted(set.intersection(*(set(r) for k, r in runs.items() if k != "names")))
    score = lambda r, ids: evaluation.scores([{"actual": r[i]["actual"], "model": r[i]["model"],
                                               "baseline": r[i]["baseline"]} for i in ids], evaluation.RS)
    cell = lambda s: (f"model {pct(s['typical']['model'])} ({two(s['summary'][0.8]['model'])}), baseline "
                      f"{pct(s['typical']['baseline'])} ({two(s['summary'][0.8]['baseline'])})")
    lines = [f"etp turnaround, leave-one-out: {len(ids)} tasks; forecast by each: "
             + ", ".join(f"{k} {len(v)}" for k, v in runs.items())
             + f"; on the {len(shared)} every variant but the names alone forecast, typical error (share over at r"
             " 0.8):"]
    for name, r in runs.items():
        if name != "names":
            lines.append(f"  {name}: {cell(score(r, shared))}")
    alone = sorted(set(runs["names"]) & set(shared))
    lines.append(f"  on the {len(alone)} the names alone forecast: "
                 + "; ".join(f"{k} {cell(score(r, alone))}" for k, r in runs.items()))
    text = "\n".join(lines)
    print(text)
    return text


def parts(multi=False):
    """The draft's two parts forecast apart, leave-one-out, with the module names and the fallback: the wait on the
       board before the claim that delivered (metric wait), and the work from that claim to the pull request
       (metric work), against the draft whole (turnaround): which part the error lies in."""
    M = business.load_model("etp")
    ids = preparation.projects(M, preparation.settings("etp"))
    lines = ["etp, the draft's parts, leave-one-out, project, size and module names with the fallback: typical error"
             f" (share over at r 0.8){'; pull requests of two or more commits only' if multi else ''}"]
    from business.analysis.forecasting import percentile
    from simulation.progress import Progress
    from simulation.scoring import beyond, error
    actual = {}                                          # (project, metric): the draft's recorded value
    PARTS = ("turnaround", "wait", "work", "active")   # active: hours at the work from the commits, the effort
    for r in M["trace"]:
        if r.step == "draft" and r.metric in PARTS:
            actual[(r.project, r.metric)] = actual.get((r.project, r.metric), 0) + r.value
    uses = {m: set(NAMES) for m in PARTS}
    commits = {r.project: r.value for r in M["trace"] if r.step == "draft" and r.metric == "commits"}
    # multi: only pull requests of two or more commits, whose effort is measured, not the single commit's floor
    tested = [i for i in ids if all((i, m) in actual for m in PARTS) and (not multi or commits.get(i, 0) >= 2)]
    rows, bar = {m: [] for m in PARTS}, Progress("etp draft parts", len(tested))
    # the draft's own forecast of each metric, as business.project forms it: offer keeps a metric only where every
    # step has a forecast, and wait and work are recorded at the draft alone
    project = __import__("business.project", fromlist=["distribution"])
    memo = {}
    with descriptor_fallback(("module", "module")):
        for i in tested:                                 # leave-one-out: every other task's records
            past = [r for r in M["trace"] if r.project != i]
            for m in rows:
                x = project.distribution("draft", m, i, past, M["selections"], M["mu"], M["T"], None, uses=uses[m])
                if x:
                    rows[m].append((actual[(i, m)], percentile(x, 0.5), percentile(x, 0.8)))
            bar.step()
    import statistics as st
    for m, rs in rows.items():
        err = st.median(error(a, f) for a, f, _ in rs)
        over = sum(beyond(a, f8) for a, _, f8 in rs) / len(rs)
        plain = sorted(a for a, _, _ in rs)
        med = plain[len(plain) // 2]
        lines.append(f"  {m}: {len(rs)} forecast, typical error {pct(err)} ({two(over)}); the plain median of all"
                     f" {pct(st.median(error(a, med) for a, _, _ in rs))}")
    text = "\n".join(lines)
    print(text)
    (results("etp") / f"etp-parts{'-multi' if multi else ''}.txt").write_text(text + "\n", encoding="utf-8")


if __name__ == "__main__":
    import sys
    if sys.argv[1:2] == ["parts"]:
        parts("multi" in sys.argv[2:])
    elif sys.argv[1:2] in (["named"], ["delivered"]):
        main(sys.argv[1], sys.argv[2] if len(sys.argv) > 2 else None)
    else:
        main()
