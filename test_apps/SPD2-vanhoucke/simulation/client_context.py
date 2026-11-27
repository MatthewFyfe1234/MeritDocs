"""The client as context: does a step's forecast gain from the client's own past projects, as an agent's own record
   is tested (simulation.executors)? On the dataset's folds, each project's step forecast three ways through the model
   (business.analysis.forecasting.distribution):

   pooled   from every past project's records at the step
   client   the client's own past projects' records mixed with pooled, their share h / (h + K) for a client with
            h past projects at the step
   agent    likewise the past records of the agent doing the step, over all clients, those whose steps ended before
            the project forecast began, as the client's are, so that a client's gain is not an agent's: where one
            agent does all of a client's work, the client is the agent. In MIMIC-IV, its dates shifted per patient,
            the agent's other stays, unordered (a patient's own stays share a shift, so the client's stay ordered)

   For each step, by how many past projects the client had there: the typical error (median |actual - forecast| /
   forecast at r 0.5) and the share over the forecast at r 0.8 (nominal 0.20), on the projects all three forecast;
   and how much the two overlap, the share of the client's past projects at the step done by the same agent.

   py -m simulation.client_context <dataset>|all     writes the dataset's section of
                                                     data/prospectingclaude/client-context.txt"""

import random
import statistics as st
import sys

import business
import preparation
from business.analysis.forecasting import distribution, recorded_value
from simulation import across
from simulation.progress import Memo, Progress, plan, records_by_project
from simulation.scoring import beyond, error

K, SAMPLES, CAP = 20, 2000, 500
BINS = [(1, 2), (2, 4), (4, 10 ** 9)]


def msha_clients():
    from importers import import_msha
    return {e: v["mine"] for e, v in import_msha.extract()["inspections"].items()}


def mimic_clients():
    """Each admission's patient, from the admissions table (the cases keyed by case type and admission)."""
    import csv
    import gzip
    from business import DATA
    path = DATA / "mimic-iv" / "source" / "hosp" / "admissions.csv.gz"
    patient = {r["hadm_id"]: r["subject_id"] for r in csv.DictReader(gzip.open(path, "rt"))}
    M = business.load_model("mimic-iv")
    return {i: patient[i.split("-", 1)[1]] for i in M["selections"] if i.split("-", 1)[1] in patient}


def scales_clients():
    """Each case's first listed defendant, by name, its case and punctuation ignored (SCALES names parties, giving
       no identity across cases)."""
    import csv
    import re
    from business import DATA
    out = {}
    for path in sorted((DATA / "scales").glob("ilnd-*/parties.csv")):
        with open(path, encoding="utf-8") as f:
            for r in csv.DictReader(f):
                case = r["case"].split(":", 1)[-1]
                if r["side"] == "defendant" and case not in out and r["name"].strip():
                    out[case] = re.sub(r"[^a-z0-9]+", " ", r["name"].lower()).strip()
    return out


# dataset: (metric, the client of each project, what the client is). A client's past is its projects begun before
# the one forecast, the dates within a client being comparable even where they are shifted per patient (MIMIC-IV).
CLIENTS = {"msha": (("days", "hours"), msha_clients, "the mine"),
           "mimic-iv": (("duration",), mimic_clients, "the patient"),
           "scales": (("duration",), scales_clients, "the first defendant")}


def q(xs, p):
    xs = sorted(xs)
    return xs[min(len(xs) - 1, int(p * len(xs)))]


def run(dataset, metric, client, what, say):
    M = business.load_model(dataset)
    S, mu, T, G = M["selections"], M["mu"], M["T"], M["G"]
    own = records_by_project(M["trace"])
    steps = [s for s in sorted(G.steps) if G.metrics[metric].steps is None or s in G.metrics[metric].steps]
    actual = {(i, s): y for i, rs in own.items() for s in steps if (y := recorded_value(rs, s, i, metric)) is not None}
    # when each project began, and when each record's step ended (preparation.step_times): a past record counts
    # once its step had ended before the project forecast began, its value known only then
    times = preparation.step_times(M)
    began = {}
    for (p, _), (a, _) in times.items():
        began[p] = min(began.get(p, a.isoformat()), a.isoformat())
    end_of = lambda r: times[(r.project, r.step)][1].isoformat() if (r.project, r.step) in times else "~"
    shifted = dataset == "mimic-iv"                      # dates shifted per patient: not comparable across them
    firsts = {}
    for i, c in client.items():
        if i in began:
            firsts.setdefault(c, []).append(began[i])
    earlier = {i for i, c in client.items() if i in began and min(firsts[c]) < began[i]}
    planned = plan(preparation.folds(M, preparation.settings(dataset)),
                   lambda i: i in earlier and any((i, s) in actual for s in steps), cap=CAP)
    bar = Progress(f"{dataset} {metric}", sum(len(c) for _, c in planned))
    rng = random.Random(0)
    rows = {}                                            # (step, bin): [(actual, {kind: (r 0.5, r 0.8)})]
    memo = Memo()
    for fold, chosen in planned:
        shared = memo.of(fold.past)
        by, by_agent = {}, {}
        for r in fold.past:
            if r.project in client:
                by.setdefault(client[r.project], []).append(r)
            for a in r.agents or ():
                by_agent.setdefault(a, []).append(r)
        for i in chosen:
            bar.step()
            mine = [r for r in by.get(client[i], []) if r.project != i and end_of(r) < began[i]]
            for s in steps:
                if (i, s) not in actual:
                    continue
                at = lambda rs: {r.project for r in rs if r.step == s and r.metric == metric}
                h = len(at(mine))
                b = next((b for b in BINS if b[0] <= h < b[1]), None)
                a = next((min(r.agents) for r in own[i] if r.step == s and r.agents), None)
                if b is None or a is None:
                    continue
                # the agent's earlier work; where dates are shifted per patient (MIMIC) no order holds across
                # patients, so the agent's other stays, as MIMIC's leave-one-out folds take them
                theirs = [r for r in by_agent.get(a, []) if r.project != i and (shifted or end_of(r) < began[i])]
                same = len(at(mine) & at(theirs)) / h
                args = (s, metric, i)
                pooled = distribution(*args, fold.past, S, mu, T, uses=M["uses"].get(metric), samples=SAMPLES,
                                      memo=shared)
                fc = distribution(*args, mine, S, mu, T, uses=M["uses"].get(metric), samples=SAMPLES)
                fa = distribution(*args, theirs, S, mu, T, uses=M["uses"].get(metric), samples=SAMPLES)
                if pooled is None or fc is None or fa is None:
                    continue
                mix = lambda f, n: [rng.choice(f) if rng.random() < n / (n + K) else rng.choice(pooled)
                                    for _ in range(SAMPLES)]
                rows.setdefault((s, b), []).append(
                    (actual[(i, s)], {k: (q(f, 0.5), q(f, 0.8)) for k, f in
                                      (("pooled", pooled), ("client", mix(fc, h)), ("agent", mix(fa, len(at(theirs)))))},
                     same))
    say(f"{dataset} {metric}, client {what}, at most {CAP} projects")
    for s in steps:
        cells = []
        for b in BINS:
            rs = rows.get((s, b), [])                            # a forecast of 0 or less kept, a miss
            if len(rs) < 10:
                continue
            part = []
            for k in ("pooled", "client", "agent"):
                e = st.median(error(y, f[k][0]) for y, f, _ in rs)
                o = st.mean(beyond(y, f[k][1]) for y, f, _ in rs)
                part.append(f"{k} {e:.0%} ({o:.2f})")
            hi = "+" if b[1] > 10 ** 6 else f"-{b[1] - 1}"
            cells.append(f"{b[0]}{hi} past (n {len(rs)}, {st.mean(r[2] for r in rs):.0%} by the same agent): "
                         + ", ".join(part))
        if cells:
            say(f"  {s}: " + " | ".join(cells))


def main(which):
    for dataset, (metrics, clients, what) in CLIENTS.items():
        if which in ("all", dataset):
            client = clients()
            with across("client-context.txt", dataset, list(CLIENTS)):
                for metric in metrics:
                    run(dataset, metric, client, what, lambda s="": print(s, flush=True))


if __name__ == "__main__":
    main(sys.argv[1])
