"""The blueprint proofs: exploratory tests, run through simulation.prospecting (py -m simulation.prospecting etp-<test>),
one at a time (moved here from simulation/etp_tests.py, 2026-12-05). Each leave-one-out (every other task's records),
each step's forecast formed as business.project forms it, with the project, size and module names and the descriptor
fallback (testing.sources.etp.specification). The tasks are the 449 delivered.

   contexts      the draft's wait on the board, each task forecast from the past tasks sharing its context's value,
                 with the fallback (fewer than 20 past tasks sharing it: none) and a placebo (the values shuffled
                 across the tasks): load (tasks open on the project's board when posted, in thirds), contributors
                 (distinct claimants in the project in the 14 days before), weekday and hour posted, phase (months
                 since the project's first task, in thirds)
   metrics       other metrics forecast at their step: lines and commits at the draft, rounds and comments at the
                 revision, checks failed at the merge; typical error and the median absolute error, in the metric's
                 own units, against the plain median of every other task's
   quality       rare outcomes after delivery as rates: reopened, misformalised, referenced later; each task's chance
                 its group's rate mixed with the base rate by h / (h + 20), h the group's other tasks, by kind, first
                 module and project; Brier skill against the base rate
   selection     what is claimed sooner: the share of the log wait on the board each attribute explains (kind, size in
                 thirds, first module, the blueprint written, modules touched), within each project, against 200
                 shuffles within the project; and the share of tasks handed back at least once, by the same

   misformalised the corrections (PrimeNumberTheorem+'s) linked to the delivered task they cite, or whose Lean
                 names they name: how often the task's statement is corrected during its delivery (the proof
                 exposing it) or after, by kind, module, claimant, AI prover
   chosen        whether the kinds and modules claimed soonest are the ones done fastest
   referenced    referenced within 90 days of closing, fair to time, as a rate by project, kind and module
   cold          each project's first month forecast from the other projects alone
   hours         the near-zero review steps scored in hours, not relative to the forecast
   domain        the domain's own contexts on the draft's work and effort: AI-assisted, familiar with the module,
                 the claimant's experience, summer, the weekday claimed; each with a placebo

   py -m simulation.prospecting etp-<test>      writes data/etp/prospectingclaude/etp-<test>.txt"""

import json
import math
import random
import statistics as st
from collections import Counter, defaultdict
from datetime import datetime, timedelta

import business
from business.analysis.forecasting import percentile
from business.implementation.fitting.matching import BASE_RATE_K
from importers import import_etp as E
from simulation import results
from testing.sources.etp.specification import NAMES
from simulation.hooks import descriptor_fallback
from simulation.progress import Progress
from simulation.prospecting import pct, two
from simulation.scoring import beyond, brier, error, skill

LEAST, SHUFFLES = 20, 200
K = BASE_RATE_K             # a rate mixed as the model mixes a categorical metric's (its expected share); the outcomes
                            # are read from the drafts, not the trace, so the model cannot forecast them itself


def load():
    """The model, the delivered tasks, and each task's draft records by metric, {task: {metric: value}}."""
    M = business.load_model("etp")
    rec = defaultdict(lambda: defaultdict(dict))         # task: step: metric: value
    for r in M["trace"]:
        if isinstance(r.value, (int, float)):
            rec[r.project][r.step][r.metric] = rec[r.project][r.step].get(r.metric, 0) + r.value
    tasks = sorted(i for i in rec if "merge" in rec[i])
    return M, tasks, rec


def write(name, lines):
    text = "\n".join(lines)
    print(text, flush=True)
    (results("etp") / f"etp-{name}.txt").write_text(text + "\n", encoding="utf-8")


def forecast(M, s, m, i, context=None):
    """Task i's forecast of metric m at step s, leave-one-out, as business.project forms it."""
    project = __import__("business.project", fromlist=["distribution"])
    past = [r for r in M["trace"] if r.project != i]
    return project.distribution(s, m, i, past, M["selections"], M["mu"], M["T"], context,
                                uses={*NAMES} if m != "x" else None)


def thirds(values):
    """{key: low, mid or high} within the values' own thirds, a value most share (size 1) wholly in its third."""
    vs = sorted(values.values())
    lo, hi = vs[len(vs) // 3], vs[2 * len(vs) // 3]
    return {k: "low" if v <= lo else "mid" if v <= hi else "high" for k, v in values.items()}


def issues():
    """{task: (issue, project short name)} for every task."""
    out = {}
    for repo in E.REPOS:
        folder = E.SOURCE / repo.replace("/", "__")
        for x in json.loads((folder / "issues.json").read_text(encoding="utf-8")):
            if "pull_request" not in x:
                out[f"{E.PROJECT[repo]}-{x['number']}"] = (x, E.PROJECT[repo])
    return out


def labels(M, tasks, rec):
    """{context: {task: value}} for the context test."""
    iss = issues()
    posted = {i: datetime.fromisoformat(iss[i][0]["created_at"][:19]) for i in tasks}
    group = {i: iss[i][1] for i in tasks}
    # claimed: the claim that delivered, the time the draft's records are dated at (the contract taken)
    claimed = {r.project: datetime.fromisoformat(str(r.time)[:19]) for r in M["trace"]
               if r.step == "draft" and r.metric == "work" and r.project in posted}
    claimed = {i: claimed.get(i, posted[i]) for i in tasks}
    first = {g: min(posted[i] for i in tasks if group[i] == g) for g in set(group.values())}
    load = {i: sum(1 for j in tasks if group[j] == group[i] and j != i and posted[j] <= posted[i] < claimed[j])
            for i in tasks}
    people = {}
    claims = defaultdict(list)                           # project: [(claim time, claimant)]
    for r in M["trace"]:
        if r.step == "draft" and r.metric == "work" and r.agents and r.project in claimed:
            claims[group[r.project]].append((claimed[r.project], min(r.agents)))
    for i in tasks:
        people[i] = len({a for t, a in claims[group[i]] if posted[i] - timedelta(days=14) <= t < posted[i]})
    phase = {i: (posted[i] - first[group[i]]).days / 30 for i in tasks}
    return {"load": thirds(load), "contributors": thirds(people), "weekday": {i: posted[i].strftime("%a") for i in tasks},
            "hour": {i: f"{posted[i].hour:02d}" for i in tasks}, "phase": thirds(phase)}


def score(rows):
    """Typical error and share over at r 0.8 of [(actual, samples)], and the median absolute error in the metric's
       own units (hours): the typical error, relative to the forecast, saturates near 100% where many actuals are
       near 0, and the hours tell forecasts apart there."""
    if not rows:
        return "-"
    err = st.median(error(a, percentile(x, 0.5)) for a, x in rows)
    over = sum(beyond(a, percentile(x, 0.8)) for a, x in rows) / len(rows)
    off = st.median(abs(a - percentile(x, 0.5)) for a, x in rows)
    return f"{pct(err)} ({two(over)}), off by {off:.2f} h"


def contexts():
    M, tasks, rec = load()
    lab = labels(M, tasks, rec)
    rng = random.Random(0)
    lines = ["etp, the draft's wait on the board by context, leave-one-out, project, size and module names with the"
             f" fallback, {len(tasks)} tasks; typical error (share over at r 0.8)"]
    bar = Progress("etp contexts", len(tasks) * (2 * len(lab) + 1))
    with descriptor_fallback(("module", "module")):
        none = []
        for i in tasks:
            x = forecast(M, "draft", "wait", i)
            if x:
                none.append((rec[i]["draft"]["wait"], x))
            bar.step()
        lines.append(f"  none: {score(none)}, {len(none)} forecast")
        for name, values in lab.items():
            keys, vs = list(values), list(values.values())
            rng.shuffle(vs)
            fake = dict(zip(keys, vs))
            for label, given in ((name, values), (f"{name} placebo", fake)):
                rows = []
                for i in tasks:
                    v = given[i]
                    share = sum(1 for j in tasks if j != i and given[j] == v)
                    ctx = (lambda r, v=v, g=given: g.get(r.project) == v) if share >= LEAST else None
                    x = forecast(M, "draft", "wait", i, ctx) or (forecast(M, "draft", "wait", i) if ctx else None)
                    if x:
                        rows.append((rec[i]["draft"]["wait"], x))
                    bar.step()
                lines.append(f"  {label}: {score(rows)}, {len(rows)} forecast; values {dict(Counter(given.values()))}"
                             if label == name else f"  {label}: {score(rows)}")
    write("contexts", lines)


def metrics():
    M, tasks, rec = load()
    which = [("draft", "lines"), ("draft", "commits"), ("revise", "rounds"), ("revise", "comments"),
             ("merge", "ci failures")]
    lines = ["etp, other metrics at their step, leave-one-out, project, size and module names with the fallback;"
             " typical error (share over at r 0.8), median absolute error in the metric's units, against the plain"
             " median of every other task's"]
    bar = Progress("etp metrics", len(tasks) * len(which))
    with descriptor_fallback(("module", "module")):
        for s, m in which:
            have = [i for i in tasks if m in rec[i][s]]
            rows, plain = [], []
            for i in have:
                a = rec[i][s][m]
                x = forecast(M, s, m, i)
                if x:
                    rows.append((a, x))
                others = sorted(rec[j][s][m] for j in have if j != i)
                plain.append((a, others[len(others) // 2]))
                bar.step()
            mae = lambda ps: st.median(abs(a - f) for a, f in ps) if ps else None
            zero = sum(1 for i in have if rec[i][s][m] == 0)
            lines.append(f"  {s} {m} ({len(have)} tasks, {zero} at 0, median {st.median(rec[i][s][m] for i in have):g}):"
                         f" model {score(rows)}, off by {mae([(a, percentile(x, 0.5)) for a, x in rows]):g};"
                         f" plain {pct(st.median(error(a, f) for a, f in plain))}, off by {mae(plain):g}")
    write("metrics", lines)


def quality():
    M, tasks, rec = load()
    iss = issues()
    first_module = {i: next((x.values["module"] for x in M["selections"][i].instances.values() if x.node == "module"),
                            "none") for i in tasks}
    task_of = lambda i, k: next(x.values.get(k) for x in M["selections"][i].instances.values() if x.node == "task")
    groups = {"kind": {i: task_of(i, "kind") for i in tasks}, "first module": first_module,
              "project": {i: task_of(i, "project") for i in tasks}}
    outcomes = {"reopened": lambda i: rec[i]["draft"].get("reopened", 0) > 0,
                "misformalised": lambda i: rec[i]["draft"].get("misformalised", 0) > 0,
                "referenced later": lambda i: rec[i]["draft"].get("referenced later", 0) > 0}
    lines = ["etp, outcomes after delivery as rates, leave-one-out: each task's chance its group's rate mixed with"
             " the base rate by h / (h + 20); Brier skill against the base rate"]
    for name, took in outcomes.items():
        y = {i: int(took(i)) for i in tasks}
        lines.append(f"  {name}: {sum(y.values())} of {len(tasks)} ({sum(y.values()) / len(tasks):.0%})")
        if sum(y.values()) < 2:
            lines.append("    too few to score")
            continue
        for gname, g in groups.items():
            pairs, base_pairs = [], []
            for i in tasks:
                others = [j for j in tasks if j != i]
                base = sum(y[j] for j in others) / len(others)
                mine = [y[j] for j in others if g[j] == g[i]]
                h = len(mine)
                p = (h / (h + K)) * (sum(mine) / h) + (K / (h + K)) * base if h else base
                pairs.append((p, y[i]))
                base_pairs.append((base, y[i]))
            b, b0 = brier(pairs), brier(base_pairs)
            lines.append(f"    by {gname}: Brier {b:.4f}, base rate {b0:.4f}, skill {skill(b, b0):+.2f}")
    write("quality", lines)


def selection():
    M, tasks, rec = load()
    iss = issues()
    attr = lambda i, k: next(x.values.get(k) for x in M["selections"][i].instances.values() if x.node == "task")
    mods = {i: [x.values["module"] for x in M["selections"][i].instances.values() if x.node == "module"] for i in tasks}
    blueprint = {i: any(x.node == "blueprint" for x in M["selections"][i].instances.values()) for i in tasks}
    project = {i: attr(i, "project") for i in tasks}
    sizes = thirds({i: attr(i, "size") for i in tasks})
    by = {"kind": {i: attr(i, "kind") for i in tasks}, "size": sizes,
          "first module": {i: (mods[i] or ["none"])[0] for i in tasks},
          "blueprint written": {i: str(blueprint[i]) for i in tasks},
          "modules touched": {i: str(min(len(mods[i]), 2)) for i in tasks}}
    wait = {i: math.log(rec[i]["draft"]["wait"] + 0.1) for i in tasks}
    released = {i: "released" in rec[i]["draft"] for i in tasks}

    def explained(ys, gs):
        m = st.mean(ys)
        tot = sum((y - m) ** 2 for y in ys)
        g = defaultdict(list)
        for y, k in zip(ys, gs):
            g[k].append(y)
        return sum(len(v) * (st.mean(v) - m) ** 2 for v in g.values()) / tot if tot else 0.0

    rng = random.Random(0)
    lines = ["etp, what is claimed sooner: the share of the log wait on the board each attribute explains within the"
             f" projects (each project's mean taken out), against {SHUFFLES} shuffles within the project; and the share"
             " of tasks handed back at least once, by the attribute's commonest values"]
    centred = {}
    for p in set(project.values()):
        own = [i for i in tasks if project[i] == p]
        m = st.mean(wait[i] for i in own)
        centred.update({i: wait[i] - m for i in own})
    order = sorted(tasks)
    ys = [centred[i] for i in order]
    lines.append(f"  handed back at least once: {sum(released.values())} of {len(tasks)}")
    for name, g in by.items():
        gs = [(project[i], g[i]) for i in order]
        obs = explained(ys, gs)
        sh = []
        for _ in range(SHUFFLES):
            fake = []
            for p in set(project.values()):
                vals = [g[i] for i in order if project[i] == p]
                rng.shuffle(vals)
                fake.append(iter(vals))
            it = {p: f for p, f in zip(set(project.values()), fake)}
            sh.append(explained(ys, [(project[i], next(it[project[i]])) for i in order]))
        p_value = (1 + sum(s >= obs for s in sh)) / (1 + SHUFFLES)
        common = Counter(g.values()).most_common(4)
        back = ", ".join(f"{v} {sum(released[i] for i in tasks if g[i] == v)}/{n}" for v, n in common)
        lines.append(f"  {name}: {obs:.1%} of the wait (shuffles {st.mean(sh):.1%}, p {p_value:.3f}); handed back: {back}")
    write("selection", lines)


def lean_names(text):
    """The Lean declarations a text names: identifiers in backticks, and the blueprint-style names (thm_14,
       lemma_3_2, corollary_9_1_explicit) wherever they stand."""
    import re
    found = {n.split(".")[-1] for n in re.findall(r"`([A-Za-z_][\w.']*)`", text)}
    found |= set(re.findall(r"\b((?:thm|theorem|lem|lemma|cor|corollary|prop|proposition|def)_[\w']+)", text))
    return {n for n in found if len(n) > 4}


def misformalised():
    """Each pull request or issue labelled a misformalisation (PrimeNumberTheorem+'s), linked to the delivered task
       whose statement it corrects: the task's issue naming a Lean declaration the correction names, or the
       correction citing the task's issue, the task merged before the correction was opened. Then how often a
       delivered task is later corrected, overall and by kind, first module named, claimant and the AI prover's
       label."""
    import re
    M, tasks, rec = load()
    iss = issues()
    repo = "AlexKontorovich/PrimeNumberTheoremAnd"
    folder = E.SOURCE / repo.replace("/", "__")
    items = json.loads((folder / "issues.json").read_text(encoding="utf-8"))
    fixes = [x for x in items if any(l["name"] == "misformalisation" for l in x["labels"])]
    mine = [i for i in tasks if i.startswith("pnt-")]
    text = lambda x: f"{x.get('title') or ''} {x.get('body') or ''}"
    names = {i: lean_names(text(iss[i][0])) for i in mine}
    closed = {i: (iss[i][0].get("closed_at") or "")[:19] for i in mine}
    corrected = defaultdict(list)                        # task: the corrections linked to it, while it was open
    after = defaultdict(list)                            # and after it closed
    for x in fixes:
        t, said = x["created_at"][:19], text(x)
        cited = {f"pnt-{n}" for n in re.findall(r"#(\d+)", said)}
        fixed = lean_names(said)
        for i in mine:
            if i in cited:                               # the correction cites the task: its delivery, or after it
                (after if closed[i] and closed[i] < t else corrected)[i].append(x["number"])
            elif closed[i] and closed[i] < t and names[i] & fixed - {"sorry"}:
                after[i].append(x["number"])             # names its declaration, later: a delivered statement wrong
    task_of = lambda i, k: next(x.values.get(k) for x in M["selections"][i].instances.values() if x.node == "task")
    first_module = {i: next((x.values["module"] for x in M["selections"][i].instances.values() if x.node == "module"),
                            "none") for i in mine}
    claimant = {r.project: min(r.agents) for r in M["trace"] if r.step == "draft" and r.metric == "work" and r.agents}
    tool = {r.project: bool(r.tools) for r in M["trace"] if r.step == "draft" and r.metric == "work"}
    linked = sum(1 for x in fixes if any(x["number"] in v for v in (*corrected.values(), *after.values())))
    lines = [f"etp, misformalisations: {len(fixes)} items labelled in PrimeNumberTheorem+ ({sum('pull_request' in x for x in fixes)}"
             f" pull requests), {linked} linked to a delivered task; of {len(mine)} delivered tasks, the statement"
             f" corrected during the delivery in {len(corrected)} ({len(corrected) / len(mine):.0%}), after it closed in"
             f" {len(after)}; by group, corrected during delivery / tasks"]
    for gname, g in (("kind", {i: task_of(i, "kind") for i in mine}), ("first module named", first_module),
                     ("claimant", {i: claimant.get(i, "?") for i in mine}), ("AI prover", {i: str(tool.get(i)) for i in mine})):
        counts = Counter(g.values())
        cells = [f"{v} {sum(1 for i in mine if g[i] == v and i in corrected)}/{n}" for v, n in counts.most_common(6)]
        lines.append(f"  by {gname}: " + ", ".join(cells))
    # did the corrected tasks take longer, or change less (a fix rather than a proof)? their medians against the others'
    for m in ("wait", "work", "active", "lines"):
        a = [rec[i]["draft"][m] for i in mine if i in corrected and m in rec[i]["draft"]]
        b = [rec[i]["draft"][m] for i in mine if i not in corrected and m in rec[i]["draft"]]
        unit = "" if m == "lines" else " h"
        lines.append(f"  {m}: corrected median {st.median(a):.1f}{unit} (n {len(a)}), the others {st.median(b):.1f}{unit}"
                     f" (n {len(b)})")
    # the AI prover's share corrected against chance: its tasks' label shuffled among the project's delivered tasks
    rng = random.Random(0)
    ai = [i for i in mine if tool.get(i)]
    seen = sum(1 for i in ai if i in corrected)
    as_few = 0
    for _ in range(1000):
        drawn = rng.sample(mine, len(ai))
        as_few += sum(1 for i in drawn if i in corrected) <= seen
    lines.append(f"  the AI prover's tasks: {seen} of {len(ai)} corrected; 1,000 random draws of as many tasks as"
                 f" few in {as_few} (p {(1 + as_few) / 1001:.2f}, one-sided)")
    write("misformalised", lines)


def chosen():
    """Do contributors claim soonest what they do fastest? For each kind and first module named with five or more
       tasks, its median wait on the board and its median work, each project's median taken out (log hours), and
       the rank correlation across them: positive, the kinds left waiting longer are also the slower to do."""
    M, tasks, rec = load()
    attr = lambda i, k: next(x.values.get(k) for x in M["selections"][i].instances.values() if x.node == "task")
    project = {i: attr(i, "project") for i in tasks}
    first_module = {i: next((x.values["module"] for x in M["selections"][i].instances.values() if x.node == "module"),
                            "none") for i in tasks}
    log = lambda v: math.log(v + 0.1)
    centred = {}
    for m in ("wait", "work"):
        for p in set(project.values()):
            own = [i for i in tasks if project[i] == p]
            mid = st.median(log(rec[i]["draft"][m]) for i in own)
            centred.update({(i, m): log(rec[i]["draft"][m]) - mid for i in own})
    from simulation.scoring import spearman
    lines = ["etp, claimed soonest against done fastest: each group's median wait on the board and median work, log"
             " hours less the project's median, groups of five or more tasks"]
    for gname, g in (("kind", {i: attr(i, "kind") for i in tasks}), ("first module named", first_module)):
        groups = [v for v, n in Counter(g.values()).items() if n >= 5]
        w = [st.median(centred[(i, "wait")] for i in tasks if g[i] == v) for v in groups]
        k = [st.median(centred[(i, "work")] for i in tasks if g[i] == v) for v in groups]
        lines.append(f"  by {gname}: {len(groups)} groups, rank correlation of wait and work {spearman(w, k):+.2f}")
    write("chosen", lines)


def referenced():
    """Referenced later, fair to time: whether another issue or pull request refers to a task within 90 days of its
       closing, from its timeline's times, on the tasks closed at least 90 days before the data end; by project,
       kind and first module named, leave-one-out rates mixed with the base rate by h / (h + 20), Brier skill."""
    M, tasks, rec = load()
    iss = issues()
    attr = lambda i, k: next(x.values.get(k) for x in M["selections"][i].instances.values() if x.node == "task")
    end = max(datetime.fromisoformat(x["updated_at"][:19]) for x, _ in iss.values())
    y = {}
    for i in tasks:
        x, short = iss[i]
        if not x.get("closed_at"):
            continue
        shut = datetime.fromisoformat(x["closed_at"][:19])
        if shut > end - timedelta(days=90):
            continue
        repo = next(r for r, s in E.PROJECT.items() if s == short)
        tl = json.loads((E.SOURCE / repo.replace("/", "__") / "timelines" / f"{x['number']}.json").read_text(encoding="utf-8"))
        y[i] = int(any(e.get("event") in ("referenced", "cross-referenced") and e.get("created_at")
                       and shut < datetime.fromisoformat(e["created_at"][:19]) <= shut + timedelta(days=90) for e in tl))
    kept = sorted(y)
    first_module = {i: next((x.values["module"] for x in M["selections"][i].instances.values() if x.node == "module"),
                            "none") for i in kept}
    lines = [f"etp, referenced within 90 days of closing, {len(kept)} tasks closed 90 days or more before the data end:"
             f" {sum(y.values())} referenced ({sum(y.values()) / len(kept):.0%}); Brier skill against the base rate"]
    for gname, g in (("project", {i: attr(i, "project") for i in kept}), ("kind", {i: attr(i, "kind") for i in kept}),
                     ("first module named", first_module)):
        pairs, base_pairs = [], []
        for i in kept:
            others = [j for j in kept if j != i]
            base = sum(y[j] for j in others) / len(others)
            same = [y[j] for j in others if g[j] == g[i]]
            p = (len(same) / (len(same) + K)) * (sum(same) / len(same)) + (K / (len(same) + K)) * base if same else base
            pairs.append((p, y[i]))
            base_pairs.append((base, y[i]))
        b, b0 = brier(pairs), brier(base_pairs)
        lines.append(f"  by {gname}: Brier {b:.4f}, base rate {b0:.4f}, skill {skill(b, b0):+.2f}")
    write("referenced", lines)


def specialise():
    """Contributors' choice, three ways.
       sticking   how often a contributor's task shares its kind (or its first module named) with one of their
                  earlier tasks, against 200 shuffles of the claimants among each project's tasks
       hard       whether the tasks a contributor left longest on the board took them longest to do: each
                  contributor's rank correlation of wait and work over their own tasks (five or more), the median
                  across them; positive, the tasks waited on are the harder for the same person, not only for the
                  crowd
       (the corrected tasks' lines changed, against the others': in misformalised)"""
    from simulation.scoring import spearman
    M, tasks, rec = load()
    attr = lambda i, k: next(x.values.get(k) for x in M["selections"][i].instances.values() if x.node == "task")
    project = {i: attr(i, "project") for i in tasks}
    first_module = {i: next((x.values["module"] for x in M["selections"][i].instances.values() if x.node == "module"),
                            None) for i in tasks}
    who, when = {}, {}
    for r in M["trace"]:
        if r.step == "draft" and r.metric == "work" and r.agents and r.project in rec:
            who[r.project], when[r.project] = min(r.agents), str(r.time)
    tasks = [i for i in tasks if i in who]
    lines = ["etp, contributors' choice"]

    def sticking(owner, g):
        hits = n = 0
        for a in set(owner.values()):
            mine = sorted((when[i], i) for i in tasks if owner[i] == a)
            seen = set()
            for _, i in mine:
                if g[i] is not None:
                    if seen:
                        n += 1
                        hits += g[i] in seen
                    seen.add(g[i])
        return hits / n if n else 0.0, n

    rng = random.Random(0)
    for gname, g in (("kind", {i: attr(i, "kind") for i in tasks}), ("first module named", first_module)):
        obs, n = sticking(who, g)
        sh = []
        for _ in range(SHUFFLES):
            fake = {}
            for p in set(project.values()):
                own = [i for i in tasks if project[i] == p]
                names = [who[i] for i in own]
                rng.shuffle(names)
                fake.update(zip(own, names))
            sh.append(sticking(fake, g)[0])
        lines.append(f"  sticking, by {gname}: {obs:.0%} of {n} later tasks share it with an earlier one of the same"
                     f" contributor; shuffles {st.mean(sh):.0%} (as high in {sum(s >= obs for s in sh)} of {SHUFFLES})")
    log = lambda v: math.log(v + 0.1)
    rhos = []
    for a in set(who.values()):
        mine = [i for i in tasks if who[i] == a]
        if len(mine) >= 5:
            rhos.append(spearman([log(rec[i]["draft"]["wait"]) for i in mine], [log(rec[i]["draft"]["work"]) for i in mine]))
    rhos = [r for r in rhos if r == r]
    lines.append(f"  hard: {len(rhos)} contributors with five or more tasks, their own rank correlation of wait and work"
                 f" median {st.median(rhos):+.2f}, positive in {sum(r > 0 for r in rhos)}")
    write("specialise", lines)


def sittings():
    """How much the effort figure rests on its two choices: the gap that ends a sitting (1, 2, 4 hours) and the work
       before a sitting's first commit (0.25, 0.5, 1 hour). For each, the median effort, the share at the floor (a
       single sitting of one commit), and how well the plain median of every other task's forecasts it (typical
       error): the effort's own spread, the part the choices could move."""
    from importers.import_etp import delivering
    import importers.import_etp as I
    times = []
    for repo, folder, pull in delivering():
        path = folder / "pulls" / f"{pull}-commits.json"
        if path.exists():
            ts = sorted(datetime.fromisoformat(c["commit"]["author"]["date"][:19])
                        for c in json.loads(path.read_text(encoding="utf-8")))
            if ts:
                times.append(ts)
    lines = [f"etp, the effort measure's choices, {len(times)} delivering pull requests: median effort (hours), share"
             " a single one-commit sitting, and the plain median of every other task's typical error"]
    keep = (I.SITTING, I.BEFORE)
    for gap in (1.0, 2.0, 4.0):
        for before in (0.25, 0.5, 1.0):
            I.SITTING, I.BEFORE = gap, before
            v = sorted(I.active_hours(t) for t in times)
            floor = sum(1 for t in times if len(t) == 1) / len(times)
            med = v[len(v) // 2]
            err = st.median(error(x, med) for x in v)
            lines.append(f"  gap {gap:g} h, before {before:g} h: median {med:.2f} h, single commit {floor:.0%},"
                         f" plain median's error {pct(err)}")
    I.SITTING, I.BEFORE = keep
    write("sittings", lines)


def cold():
    """Cold start: each project's first month (history only in the evaluation) forecast from the other projects'
       tasks alone, size the only descriptor (the project unseen), the draft's work; against the same tasks'
       leave-one-out forecast from every other task, their own project's included."""
    from simulation.progress import Progress
    M, tasks, rec = load()
    import preparation
    young = preparation.history(M, preparation.settings("etp"), preparation.filed(M), tasks)
    attr = lambda i, k: next(x.values.get(k) for x in M["selections"][i].instances.values() if x.node == "task")
    project = __import__("business.project", fromlist=["distribution"])
    rows = {"other projects": [], "every other task": []}
    bar = Progress("etp cold start", len(young))
    for i in sorted(young):
        p = attr(i, "project")
        for name, keep in (("other projects", lambda r: attr(r.project, "project") != p if r.project in M["selections"] else False),
                           ("every other task", lambda r: r.project != i)):
            past = [r for r in M["trace"] if keep(r)]
            x = project.distribution("draft", "work", i, past, M["selections"], M["mu"], M["T"], None,
                                     uses={("task", "size")} if name == "other projects" else {("task", "project"), ("task", "size")})
            if x:
                rows[name].append((rec[i]["draft"]["work"], x))
        bar.step()
    lines = [f"etp, cold start: {len(young)} tasks in each project's first month, the draft's work; typical error"
             " (share over at r 0.8)"] + [f"  {k}: {score(v)}, {len(v)} forecast" for k, v in rows.items()]
    write("cold", lines)


def hours():
    """The near-zero steps scored in hours: awaiting review, revision and the merge, leave-one-out, the median
       absolute error in hours and the share over at r 0.8, against the plain median of every other task's."""
    from simulation.progress import Progress
    M, tasks, rec = load()
    lines = ["etp, the review's steps in hours, leave-one-out with the project and size: median absolute error"
             " (share over at r 0.8), against the plain median"]
    project = __import__("business.project", fromlist=["distribution"])
    bar = Progress("etp review hours", 3 * len(tasks))
    for s in ("await", "revise", "merge"):
        have = [i for i in tasks if "turnaround" in rec[i][s]]
        model, plain = [], []
        for i in have:
            a = rec[i][s]["turnaround"]
            past = [r for r in M["trace"] if r.project != i]
            x = project.distribution(s, "turnaround", i, past, M["selections"], M["mu"], M["T"], None,
                                     uses={("task", "project"), ("task", "size")})
            if x:
                model.append((a, percentile(x, 0.5), percentile(x, 0.8)))
            others = sorted(rec[j][s]["turnaround"] for j in have if j != i)
            plain.append((a, others[len(others) // 2], others[int(0.8 * len(others))]))
            bar.step()
        cell = lambda rs: (f"{st.median(abs(a - m) for a, m, _ in rs):.2f} h "
                           f"({sum(beyond(a, m8) for a, _, m8 in rs) / len(rs):.2f})") if rs else "-"
        zero = sum(1 for i in have if rec[i][s]["turnaround"] == 0)
        lines.append(f"  {s} ({len(have)} tasks, {zero} at 0, median {st.median(rec[i][s]['turnaround'] for i in have):.2f} h):"
                     f" model {cell(model)}; plain {cell(plain)}")
    write("hours", lines)


def by_context(M, tasks, rec, step, metric, given, bar):
    """[(actual, samples)]: each task's metric at the step forecast from the past tasks sharing its label (given,
       {task: value}), leave-one-out, with the fallback (fewer than LEAST sharing: none)."""
    rows = []
    for i in tasks:
        if metric not in rec[i][step]:
            bar.step()
            continue
        v = given[i]
        share = sum(1 for j in tasks if j != i and given[j] == v)
        ctx = (lambda r, v=v: given.get(r.project) == v) if share >= LEAST else None
        x = forecast(M, step, metric, i, ctx) or (forecast(M, step, metric, i) if ctx else None)
        if x:
            rows.append((rec[i][step][metric], x))
        bar.step()
    return rows


def domain():
    """The domain's own contexts on the draft's work (claim to pull request) and its effort (active, from the
       commits): AI-assisted (the delivering pull request or the task naming an AI prover or assistant), familiar
       (the claimant had delivered a task in the same first named module before), the claimant's experience (tasks
       delivered before: 0, 1-4, 5+), term or summer (July to September claimed), the weekday claimed; each with the
       fallback and a placebo (the values shuffled across the tasks)."""
    import re
    M, tasks, rec = load()
    iss = issues()
    AI = re.compile(r"\b(gemini|claude|gpt|chatgpt|openai|aristotle|copilot|llm|o3|deepseek|ai[- ]assisted|"
                    r"co-authored with)\b", re.I)
    pulled = {}
    for repo, folder, pull in E.delivering():
        detail = folder / "pulls" / f"{pull}.json"
        p = json.loads(detail.read_text(encoding="utf-8")).get("pull", {}) if detail.exists() else {}
        pulled[pull, repo] = f"{p.get('title') or ''} {p.get('body') or ''}"
    by_repo = {r: s for r, s in E.PROJECT.items()}
    # each task's delivering pull request's text, through the importer's own linking
    text_of = {}
    for repo in E.REPOS:
        folder = E.SOURCE / repo.replace("/", "__")
        pulls = {p["number"]: p for p in json.loads((folder / "pulls.json").read_text(encoding="utf-8"))}
        for x in json.loads((folder / "issues.json").read_text(encoding="utf-8")):
            i = f"{by_repo[repo]}-{x['number']}"
            if i in rec and "pull_request" not in x:
                tl = json.loads((folder / "timelines" / f"{x['number']}.json").read_text(encoding="utf-8"))
                _, ok, pull = E.task(repo, x, tl, pulls, folder)
                text_of[i] = (pulled.get((pull, repo), "") if ok else "") + f" {x.get('title') or ''} {x.get('body') or ''}"
    claimant, claimed = {}, {}
    for r in M["trace"]:
        if r.step == "draft" and r.metric == "work" and r.agents and r.project in rec:
            claimant[r.project], claimed[r.project] = min(r.agents), datetime.fromisoformat(str(r.time)[:19])
    tasks = [i for i in tasks if i in claimant]
    first_module = {i: next((x.values["module"] for x in M["selections"][i].instances.values() if x.node == "module"),
                            None) for i in tasks}
    before = lambda i: [j for j in tasks if claimant[j] == claimant[i] and claimed[j] < claimed[i]]
    tooled = {r.project for r in M["trace"] if r.step == "draft" and r.tools}   # the AI prover's label
    labels = {
        "AI-assisted": {i: str(bool(AI.search(text_of.get(i, ""))) or i in tooled) for i in tasks},
        "familiar": {i: str(bool(first_module[i]) and any(first_module[j] == first_module[i] for j in before(i)))
                     for i in tasks},
        "experience": {i: (lambda n: "0" if n == 0 else "1-4" if n < 5 else "5+")(len(before(i))) for i in tasks},
        "summer": {i: str(claimed[i].month in (7, 8, 9)) for i in tasks},
        "weekday claimed": {i: claimed[i].strftime("%a") for i in tasks}}
    rng = random.Random(0)
    lines = [f"etp, the domain's contexts on the draft, leave-one-out with the module names and the fallback,"
             f" {len(tasks)} tasks; typical error (share over at r 0.8)"]
    bar = Progress("etp domain contexts", len(tasks) * 2 * (1 + 2 * len(labels)))
    with descriptor_fallback(("module", "module")):
        for metric in ("work", "active"):
            none = by_context(M, tasks, rec, "draft", metric, {i: "all" for i in tasks}, bar)
            values = sorted(rec[i]["draft"][metric] for i in tasks if metric in rec[i]["draft"])
            plain = st.median(abs(v - values[len(values) // 2]) for v in values)
            lines.append(f"\n  {metric}, none: {score(none)}, {len(none)} forecast; the plain median off by {plain:.2f} h")
            for name, given in labels.items():
                keys, vs = list(given), list(given.values())
                rng.shuffle(vs)
                real = by_context(M, tasks, rec, "draft", metric, given, bar)
                fake = by_context(M, tasks, rec, "draft", metric, dict(zip(keys, vs)), bar)
                lines.append(f"  {metric}, {name}: {score(real)} (placebo {score(fake)}); values"
                             f" {dict(Counter(given.values()))}")
    write("domain", lines)


def issue_text():
    """The issue's text as context (2026-12-30, data/etp/testing-ideas.md, From EVIDENCE.md: title words and issue
       length, reactions before the claim). Known at posting: the title's first word that LEAST or more other titles
       share (lower case, four letters or more, the kind's prefix left out), else "other"; the body's length in
       thirds. Reactions are counted on the issue now, undated, so read as an upper bound: none, one or more. Each on
       the draft's work and active hours, with the fallback and a placebo (the values shuffled), as domain reads its
       contexts."""
    import re
    M, tasks, rec = load()
    iss = issues()
    tasks = [i for i in tasks if i in iss]
    word = re.compile(r"[a-z]{4,}")
    words = {i: word.findall(re.sub(r"^\s*(\[[^\]]*\]|[A-Z][A-Z0-9_]+:)", "", iss[i][0]["title"]).lower())
             for i in tasks}
    common = Counter(w for ws in words.values() for w in set(ws))
    labels = {
        "title word": {i: next((w for w in words[i] if common[w] > LEAST), "other") for i in tasks},
        "issue length": thirds({i: len(iss[i][0].get("body") or "") for i in tasks}),
        "reactions": {i: "none" if not (iss[i][0].get("reactions") or {}).get("total_count") else "one or more"
                      for i in tasks}}
    rng = random.Random(0)
    lines = [f"etp, the issue's text as context on the draft, leave-one-out with the module names and the fallback,"
             f" {len(tasks)} tasks; typical error (share over at r 0.8)"]
    bar = Progress("etp issue text", len(tasks) * 2 * (1 + 2 * len(labels)))
    with descriptor_fallback(("module", "module")):
        for metric in ("work", "active"):
            none = by_context(M, tasks, rec, "draft", metric, {i: "all" for i in tasks}, bar)
            lines.append(f"\n  {metric}, none: {score(none)}, {len(none)} forecast")
            for name, given in labels.items():
                keys, vs = list(given), list(given.values())
                rng.shuffle(vs)
                real = by_context(M, tasks, rec, "draft", metric, given, bar)
                fake = by_context(M, tasks, rec, "draft", metric, dict(zip(keys, vs)), bar)
                lines.append(f"  {metric}, {name}: {score(real)} (placebo {score(fake)}); values"
                             f" {dict(Counter(given.values()).most_common(12))}")
    write("issue-text", lines)


RECENT = 60                                              # days a delivery on a module counts as recent


def _contexts_on(name, step, metric, labels, M, tasks, rec):
    """Each label set as context on the step's metric, with the fallback and a placebo, as domain reads them."""
    rng = random.Random(0)
    lines = [f"etp, {name} as context on the {step}'s {metric}, leave-one-out with the module names and the fallback,"
             f" {len(tasks)} tasks; typical error (share over at r 0.8)"]
    bar = Progress(f"etp {name}", len(tasks) * (1 + 2 * len(labels)))
    with descriptor_fallback(("module", "module")):
        none = by_context(M, tasks, rec, step, metric, {i: "all" for i in tasks}, bar)
        lines.append(f"  none: {score(none)}, {len(none)} forecast")
        for label, given in labels.items():
            keys, vs = list(given), list(given.values())
            rng.shuffle(vs)
            real = by_context(M, tasks, rec, step, metric, given, bar)
            fake = by_context(M, tasks, rec, step, metric, dict(zip(keys, vs)), bar)
            lines.append(f"  {label}: {score(real)} (placebo {score(fake)}); values {dict(Counter(given.values()))}")
    return lines


def continuing():
    """Continuing one's own work (2026-12-30, data/etp/testing-ideas.md, From EVIDENCE.md): the claimant revising
       their own pull request after review, against another committing to it too. Each delivered task's pull
       request, its commits after the first review (the revise step's start): all by the pull request's author
       ("own"), one or more by someone else ("another's too"), or none after the review. A label known only as the
       revision runs, so read as a mark on the revise step's turnaround, with the fallback and a placebo."""
    M, tasks, rec = load()
    began = {r.project: datetime.fromisoformat(str(r.time)[:19]) for r in M["trace"]
             if r.step == "revise" and r.metric == "turnaround" and r.time}
    label = {}
    for repo in E.REPOS:
        folder = E.SOURCE / repo.replace("/", "__")
        pulls = {p["number"]: p for p in json.loads((folder / "pulls.json").read_text(encoding="utf-8"))}
        for x in json.loads((folder / "issues.json").read_text(encoding="utf-8")):
            i = f"{E.PROJECT[repo]}-{x['number']}"
            if i not in began or "pull_request" in x:
                continue
            tl = json.loads((folder / "timelines" / f"{x['number']}.json").read_text(encoding="utf-8"))
            _, ok, pull = E.task(repo, x, tl, pulls, folder)
            path = folder / "pulls" / f"{pull}-commits.json"
            if not ok or pull not in pulls or not path.exists():
                continue
            author = (pulls[pull].get("user") or {}).get("login")
            after = [(c.get("author") or {}).get("login") for c in json.loads(path.read_text(encoding="utf-8"))
                     if datetime.fromisoformat(c["commit"]["author"]["date"][:19]) > began[i]]
            label[i] = ("none after the review" if not after else "own" if all(a == author for a in after)
                        else "another's too")
    tasks = [i for i in tasks if i in label]
    write("continuing", _contexts_on("continuing", "revise", "turnaround", {"continuing": label}, M, tasks, rec))


def uptake():
    """The record guiding others (2026-12-30, data/etp/testing-ideas.md, From EVIDENCE.md): after a quick delivery on
       a module, do others claim that module's tasks sooner? Each task labelled at posting by the latest delivery
       merged on its first named module in the RECENT days before: quick (its draft's work in the lowest third of
       all tasks'), not quick, or none; as context on the draft's wait on the board (posting to claim), with the
       fallback and a placebo. Only another's delivery counts: the claimant's own last delivery is left out."""
    M, tasks, rec = load()
    iss = issues()
    posted = {i: datetime.fromisoformat(iss[i][0]["created_at"][:19]) for i in tasks if i in iss}
    module = {i: next((x.values["module"] for x in M["selections"][i].instances.values() if x.node == "module"), None)
              for i in tasks}
    merged, claimant = {}, {}
    for r in M["trace"]:
        if r.project in rec and r.step == "merge" and r.metric == "turnaround" and r.time:
            merged[r.project] = datetime.fromisoformat(str(r.time)[:19]) + timedelta(hours=r.value)
        if r.project in rec and r.step == "draft" and r.metric == "work" and r.agents:
            claimant[r.project] = min(r.agents)
    work = {i: rec[i]["draft"]["work"] for i in tasks if "work" in rec[i]["draft"]}
    cut = sorted(work.values())[len(work) // 3] if work else 0
    label = {}
    for j in tasks:
        if j not in posted or not module[j]:
            continue
        prior = [(merged[i], i) for i in tasks if i != j and i in merged and module[i] == module[j]
                 and claimant.get(i) != claimant.get(j)
                 and posted[j] - timedelta(days=RECENT) <= merged[i] <= posted[j]]
        if not prior:
            label[j] = "none recent"
        else:
            last = max(prior)[1]
            label[j] = "after a quick delivery" if work.get(last, cut + 1) <= cut else "after a slower delivery"
    tasks = [i for i in tasks if i in label]
    write("uptake", _contexts_on("uptake", "draft", "wait", {"uptake": label}, M, tasks, rec))


def signals():
    """Signals before the work (2026-12-30, data/etp/testing-ideas.md, From EVIDENCE.md): comments on the issue before
       its claim (the timeline's commented events, by anyone, before the draft's start), counted first: none, one,
       two or more; as context on the draft's wait, with the fallback and a placebo. A comment made just before the
       claim may be the claim's own request, so the count is read beside its kind."""
    M, tasks, rec = load()
    claimed = {r.project: datetime.fromisoformat(str(r.time)[:19]) for r in M["trace"]
               if r.step == "draft" and r.metric == "work" and r.time}
    label = {}
    for repo in E.REPOS:
        folder = E.SOURCE / repo.replace("/", "__")
        for x in json.loads((folder / "issues.json").read_text(encoding="utf-8")):
            i = f"{E.PROJECT[repo]}-{x['number']}"
            if i not in claimed or "pull_request" in x:
                continue
            tl = json.loads((folder / "timelines" / f"{x['number']}.json").read_text(encoding="utf-8"))
            n = sum(1 for e in tl if e.get("event") == "commented" and e.get("created_at")
                    and datetime.fromisoformat(e["created_at"][:19]) < claimed[i])
            label[i] = "none" if n == 0 else "one" if n == 1 else "two or more"
    tasks = [i for i in tasks if i in label]
    write("signals", _contexts_on("comments before the claim", "draft", "wait", {"comments": label}, M, tasks, rec))


def kind():
    """The task's kind as a descriptor (2026-12-30, after gcongr and bound ran 0.13 to 0.17 more over within bands of
       lines added, inequality proofs taking longer). The blueprint does not state a statement's form apart, so the
       nearest known at posting is the task's kind, its title's prefix (importers.import_etp kind_of: ZETABOUND,
       CHEBYSHEV, BKLNW), which the dataset holds but the forecast does not read. Each delivered task's turnaround
       at each step, leave-one-out, as the other tests here form it, with the dataset's names and with the kind too
       (categorical): each's typical error, over at r 0.8 and hours off (score), and the kind closer or further at
       r 0.5 (sign test)."""
    from simulation.scoring import sign_test
    M, tasks, rec = load()
    project = __import__("business.project", fromlist=["distribution"])
    bar = Progress("etp kind", len(tasks))
    rows = defaultdict(list)                             # step: [(actual, names' samples, with the kind's)]
    for i in tasks:
        bar.step()
        past = [r for r in M["trace"] if r.project != i]
        for s, got in rec[i].items():
            a = got.get("turnaround")
            if a is None:
                continue
            f = [project.distribution(s, "turnaround", i, past, M["selections"], M["mu"], M["T"], None, uses=u)
                 for u in ({*NAMES}, {*NAMES, ("task", "kind")})]
            if all(f):
                rows[s].append((a, *f))
    lines = ["etp turnaround: each delivered task's steps, the dataset's names against the names and the task's kind"]
    for s, v in sorted(rows.items()):
        if len(v) < 30:
            continue
        w = sum(abs(a - percentile(k, 0.5)) < abs(a - percentile(n, 0.5)) for a, n, k in v)
        l = sum(abs(a - percentile(k, 0.5)) > abs(a - percentile(n, 0.5)) for a, n, k in v)
        lines.append(f"  {s} ({len(v)}): names {score([(a, n) for a, n, _ in v])} | with the kind "
                     f"{score([(a, k) for a, _, k in v])}; the kind closer {w}, further {l}, p {sign_test(w, l):.3g}")
    write("kind", lines)

