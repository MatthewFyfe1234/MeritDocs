"""Tasks marked by their history, against the model's forecast of the draft (2026-12-30, data/etp/testing-ideas.md,
SPD). Each test sorts the delivered tasks by one thing their records or timelines show, which the model does not read,
and asks whether those so marked run over the forecast of their draft: the draft's value against the model's
forecast of it (simulation.agent_view readings, leave-one-out, at r 0.5 and 0.8), by group, the median ratio of
actual to forecast and the share over r 0.8 (nominal 0.20); and each group's share over less the first group's within
each project, weighted by the group's tasks in the projects with FEW or more of both.

   released   Contracts released and taken again: never handed back, handed back and claimed again by the same
              contributor (a reset more than a release), handed back and taken by another (the importer's released
              records, each a hold ended by a disclaim, its contributor against the delivering claimant's). For those
              taken by another, the rank correlation of the hours the task was held before (the released records
              summed) with the draft's log ratio: whether the second holder's forecast should carry the first's time.
              The tasks handed back and never delivered are counted, having no draft to score.
   proposed   Delivery offered more than once: tasks whose timeline proposes two or more distinct pull requests
              ("propose #n" comments, as the importer reads them), against one or none. The contract's output rejected
              and offered again, rework under one contract, inside the draft's time.
   renamed    The specification re-stated: tasks renamed after the claim that delivered them, renamed before it only,
              never renamed (the timeline's renamed events). The need re-specified during execution.
   tactics    Tactics as tools: for each tactic in TACTICS, the tasks whose delivering pull request adds a Lean line
              using it (the patches of pulls/<n>-files.json, the pull as the importer finds it), against those that do
              not, the metric active by default (the effort from the commits' sittings). Whether a proof drawing on
              automation takes less effort within its kind; the kinds held as the projects are, and the proof's
              length by bands of the Lean lines added (a longer proof uses more tactics and takes more effort).
   lemmas     Who delivered the lemmas drawn on: tasks drawing on a blueprint lemma (\\uses) that their own claimant
              delivered before, against those drawing only on others' (each lemma's deliverer the claimant of the task
              whose issue names it, importers.import_etp linked). Secondary context on the products drawn on.

   py -m testing.sources.etp.marked etp <test> [metric]     writes data/etp/prospectingclaude/marked-<test>-<metric>.txt
                                                             (metric turnaround by default, active for tactics)"""

import json
import math
import re
import statistics as st
import sys
from collections import defaultdict
from datetime import datetime

import business
import preparation
from importers import import_etp as E
from simulation import results
from simulation.agent_view import readings, units
from simulation.scoring import beyond, spearman

DATASET = "etp"
STEP = "draft"
FEW = 5                                                  # tasks of each group a project needs to be weighed
TACTICS = ["grind", "aesop", "omega", "decide", "native_decide", "linarith", "nlinarith", "positivity", "norm_num",
           "ring", "field_simp", "gcongr", "bound", "simp"]
LEAST = 15                                               # tasks using a tactic for it to be read
BANDS = 4                                                # bands of the Lean lines added, the proof's length held
REPO = {v: k for k, v in E.PROJECT.items()}             # the task's project to its repository


def where(i):
    """(repository, its source folder, issue number) of task i ("etp-123")."""
    project, number = i.rsplit("-", 1)
    repo = REPO[project]
    return repo, E.SOURCE / repo.replace("/", "__"), int(number)


def timelines(M):
    """{task: its timeline}, read from the source."""
    print("reading the timelines", file=sys.stderr, flush=True)
    out = {}
    for i in M["selections"]:
        _, folder, n = where(i)
        path = folder / "timelines" / f"{n}.json"
        if path.exists():
            out[i] = json.loads(path.read_text(encoding="utf-8"))
    return out


def claimed(M):
    """{task: (delivering claimant, when the delivering claim was made)} from the draft's turnaround records."""
    return {r.project: (next(iter(r.agents)), str(r.time)[:19]) for r in M["trace"]
            if r.step == STEP and r.metric == "turnaround" and r.agents}


def released(M, say):
    held, by = defaultdict(float), defaultdict(set)
    for r in M["trace"]:
        if r.step == STEP and r.metric == "released":
            held[r.project] += r.value
            by[r.project] |= set(r.agents or ())
    who = claimed(M)
    group = {i: "never handed back" if i not in held else
             "handed back, the same claimant" if by[i] <= {who[i][0]} else "handed back, taken by another"
             for i in who}
    say(f"handed back and never delivered: {len(set(held) - set(who))} tasks (no draft to score)")
    return group, ["never handed back", "handed back, the same claimant", "handed back, taken by another"], \
        {i: held[i] for i in who if group[i] == "handed back, taken by another"}


def proposed(M, say):
    T = timelines(M)
    group = {}
    for i in claimed(M):
        pulls = {int(n) for e in T.get(i, []) if e.get("event") == "commented"
                 for n in re.findall(r"propose\s+#(\d+)", e.get("body") or "", re.I)}
        group[i] = "two or more proposed" if len(pulls) >= 2 else "one or none proposed"
    return group, ["one or none proposed", "two or more proposed"], None


def renamed(M, say):
    T, who = timelines(M), claimed(M)
    group = {}
    for i, (_, start) in who.items():
        times = [(e.get("created_at") or "")[:19] for e in T.get(i, []) if e.get("event") == "renamed"]
        group[i] = "never renamed" if not times else "renamed after the claim" if max(times) > start \
            else "renamed before the claim only"
    return group, ["never renamed", "renamed before the claim only", "renamed after the claim"], None


def delivering(M):
    """{task: its delivering pull request's number}, found as the importer finds it (importers.import_etp task)."""
    print("finding the delivering pull requests", file=sys.stderr, flush=True)
    out, pulls = {}, {}
    for i in claimed(M):
        repo, folder, n = where(i)
        if repo not in pulls:
            pulls[repo] = {p["number"]: p for p in json.loads((folder / "pulls.json").read_text(encoding="utf-8"))}
            issues = {x["number"]: x for x in json.loads((folder / "issues.json").read_text(encoding="utf-8"))}
            pulls[repo, "issues"] = issues
        timeline = json.loads((folder / "timelines" / f"{n}.json").read_text(encoding="utf-8"))
        _, done, pull = E.task(repo, pulls[repo, "issues"][n], timeline, pulls[repo], folder)
        if done and pull:
            out[i] = pull
    return out


def tactics(M, say):
    used, size = {}, {}
    for i, pull in delivering(M).items():
        _, folder, _ = where(i)
        path = folder / "pulls" / f"{pull}-files.json"
        if not path.exists():
            continue
        added = "\n".join(line[1:] for f in json.loads(path.read_text(encoding="utf-8"))
                          if f["filename"].endswith(".lean") for line in (f.get("patch") or "").splitlines()
                          if line.startswith("+") and not line.startswith("+++"))
        used[i] = {t for t in TACTICS if re.search(rf"(?<![\w.']){re.escape(t)}(?![\w'])", added)}
        size[i] = sum(1 for line in added.splitlines() if line.strip())
    cuts = sorted(size.values())
    band = {i: sum(n > cuts[len(cuts) * q // BANDS] for q in range(1, BANDS)) for i, n in size.items()}
    say(f"delivering pull requests with their patches read: {len(used)}; a longer proof uses more tactics and takes "
        f"more effort, so each tactic is compared within projects and {BANDS} bands of Lean lines added")
    return {t: ({i: f"with {t}" if t in u else f"without {t}" for i, u in used.items()},
                [f"without {t}", f"with {t}"], None, band)
            for t in TACTICS if sum(t in u for u in used.values()) >= LEAST}


def lemmas(M, say):
    who, times = claimed(M), preparation.step_times(M)
    print("reading the blueprints", file=sys.stderr, flush=True)
    graphs = {repo: E.blueprint(repo) for repo in E.BLUEPRINTS}
    issues = {repo: {x["number"]: x for x in json.loads((E.SOURCE / repo.replace("/", "__") / "issues.json")
                                                        .read_text(encoding="utf-8"))} for repo in E.BLUEPRINTS}
    own, uses = {}, {}                                   # task -> its labels; task -> the labels its proof draws on
    for i in who:
        repo, _, n = where(i)
        if repo in graphs and n in issues[repo]:
            issue = issues[repo][n]
            own[i], uses[i] = E.linked(issue, graphs[repo]), set(E.lemmas_used(issue, graphs[repo]))
    done = {i: max(e for (p, _), (_, e) in times.items() if p == i) for i in own}
    deliverer = {(where(i)[0], label): (who[i][0], done[i]) for i, labels in own.items() for label in labels}
    group = {}
    for i, drawn in uses.items():
        before = [deliverer[(where(i)[0], u)] for u in drawn if (where(i)[0], u) in deliverer
                  and deliverer[(where(i)[0], u)][1] < datetime.fromisoformat(who[i][1])]
        if before:
            group[i] = "draws on a lemma of its own claimant's" if any(a == who[i][0] for a, _ in before) \
                else "draws on others' lemmas only"
    say(f"tasks drawing on a lemma delivered before their claim: {len(group)}")
    return group, ["draws on others' lemmas only", "draws on a lemma of its own claimant's"], None


def score(M, metric, group, order, held, say, band=None):
    value = {(i, s): v for i, s, _, _, v in units(M, metric, steps=[STEP], field=None)}
    keys = sorted(k for k in value if k[0] in group)
    f = readings(M, metric, keys, (0.5, 0.8), f"{DATASET} {STEP} {metric}")
    project = {i: next(x.values.get("project") for x in S.instances.values() if x.node == "task")
               for i, S in M["selections"].items()}
    rows = [(i, group[i], value[(i, s)], *f[(i, s)]) for i, s in keys if (i, s) in f]
    for g in order:
        v = [r for r in rows if r[1] == g]
        if len(v) < FEW:
            say(f"  {g}: {len(v)}, too few")
            continue
        logs = [math.log(y / m) for _, _, y, m, _ in v if y > 0 and m > 0]
        ratio = math.exp(st.median(logs)) if logs else float("nan")
        over = sum(beyond(y, h) for _, _, y, _, h in v) / len(v)
        say(f"  {g} ({len(v)}): median actual / forecast {ratio:.2f}, over at r 0.8 {over:.2f}")
    for g in order[1:]:
        cells = defaultdict(lambda: ([], []))
        for i, k, y, _, h in rows:
            if k in (order[0], g) and (band is None or i in band):
                cells[(project[i], None if band is None else band[i])][k == g].append(beyond(y, h))
        used = [(a, b) for a, b in cells.values() if len(a) >= FEW and len(b) >= FEW]
        w = sum(len(b) for _, b in used)
        diff = sum(len(b) * (st.mean(b) - st.mean(a)) for a, b in used) / w if w else None
        where = "projects" if band is None else "projects and bands of lines added"
        say(f"  within {where} ({len(used)} with {FEW}+ of each, {w} tasks): over at r 0.8, {g} less {order[0]}, "
            f"{'-' if diff is None else f'{diff:+.3f}'}")
    if held:
        v = [(held[i], math.log(y / m)) for i, _, y, m, _ in rows if i in held and y > 0 and m > 0]
        rho = spearman([a for a, _ in v], [b for _, b in v]) if len(v) >= FEW else None
        say(f"  taken by another ({len(v)}): hours held before against the draft's log ratio, rank correlation "
            f"{'-' if rho is None else f'{rho:+.2f}'}")


TESTS = {"released": released, "proposed": proposed, "renamed": renamed, "tactics": tactics, "lemmas": lemmas}


def main(test, metric=None):
    metric = metric or ("active" if test == "tactics" else "turnaround")
    M = business.load_model(DATASET)
    lines = []
    say = lambda s="": (print(s, flush=True), lines.append(s))
    say(f"etp {metric} at the draft, the delivered tasks marked by {test}, against the model's forecast")
    found = TESTS[test](M, say)
    for name, (group, order, *rest) in (found.items() if test == "tactics" else [(test, found)]):
        if test == "tactics":
            say(f"{name}:")
        score(M, metric, group, order, rest[0] if rest else None, say, rest[1] if len(rest) > 1 else None)
    (results(DATASET) / f"marked-{test}-{metric}.txt").write_text("\n".join(lines) + "\n", encoding="utf-8")


if __name__ == "__main__":
    main(*[a for a in sys.argv[1:] if a != DATASET])     # the dataset named first, for the suite's folders
