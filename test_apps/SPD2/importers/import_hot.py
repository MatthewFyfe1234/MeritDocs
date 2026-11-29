"""Imports the humanitarian mapping dataset: fetches HOT Tasking Manager projects from its public API, and writes the
model's JSON files from them.

Each task of a project is a project on one shared master process: mapped, then validated, each by a volunteer who
chose it, locking it while they work. A lock records when it began and how long it was held, so the time worked is
recorded apart from the time the task waited. The first pass is taken: a task invalidated and mapped again has its
later passes left out (counted). Volunteers are numbered, their names not kept.

The projects are chosen by a fixed rule, before any forecast: for each of YEARS, the first in the API's listing of
archived projects created that year that is wholly mapped and validated, has at least MIN_CONTRIBUTORS
contributors, and has no one who mapped more than MAX_SHARE of its tasks (a project worked through by one account,
as in a bulk import, is not volunteers choosing tasks).

Usage:
    py -m importers.import_hot fetch    fetch the projects not yet fetched into data/hot/source/
    py -m importers.import_hot          (re)import data/hot/ from data/hot/source/
"""

import json
import math
import sys
from collections import Counter, defaultdict
from urllib.parse import quote

from business import DATA
from importers.common import build, chain, fetch_json, hours, instance, numbered, record, records_as, specification

DATASET_ID = "hot"
RECORDS = records_as("start", "turnaround", 1)         # dated when the step was ready, in hours
SOURCE = DATA / DATASET_ID / "source"
API = "https://tasking-manager-production-api.hotosm.org/api/v2"
YEARS = range(2018, 2024)
MIN_CONTRIBUTORS = 50
MAX_SHARE = 0.25

STEPS = [("map", "Map", "MP", "Mapper", "LOCKED_FOR_MAPPING"),
         ("validate", "Validate", "VA", "Validator", "LOCKED_FOR_VALIDATION")]
OUTCOME = {"map": {"MAPPED", "BADIMAGERY"}, "validate": {"VALIDATED", "INVALIDATED"}}

METRICS = [
    {"name": "turnaround", "kind": "numerical"},                    # hours, from ready to the step's outcome
    {"name": "work", "kind": "numerical"},                          # hours locked
    {"name": "wait", "kind": "numerical"},                          # hours, from ready to the first lock
    {"name": "outcome", "kind": "categorical"},                     # the first pass's: mapped or bad imagery,
]                                                                   # validated or invalidated


# Fetching ------------------------------------------------------------------------------------------------------


def spread(project):
    """Whether no one mapped more than MAX_SHARE of the project's tasks."""
    mapped = [u["mapped"] for u in fetch_json(f"{API}/projects/{project}/contributions/")["userContributions"]]
    return sum(mapped) > 0 and max(mapped) <= MAX_SHARE * sum(mapped)


def chosen():
    """The projects the rule picks, one a year, in the listing's order."""
    found = []
    for year in YEARS:
        page, pick = 1, None
        while pick is None:
            listing = fetch_json(f"{API}/projects/?projectStatuses=ARCHIVED&createdFrom={year}-01-01"
                                 f"&createdTo={year}-12-31&page={page}")
            for p in listing["results"]:
                if (p["percentMapped"] == 100 and p["percentValidated"] == 100
                        and p["totalContributors"] >= MIN_CONTRIBUTORS and spread(p["projectId"])):
                    pick = p["projectId"]
                    break
            if pick is None and not listing["pagination"]["hasNext"]:
                break
            page += 1
        print(f"{year}: {pick}", flush=True)
        if pick is not None:
            found.append(pick)
    return found


def fetch_project(project):
    """A project's details (less its outline), its tasks with their outlines, and every activity on them."""
    details = fetch_json(f"{API}/projects/{project}/?abbreviated=true")
    details.pop("areaOfInterest", None)
    tasks = fetch_json(f"{API}/projects/{project}/tasks/")
    activity, page = [], 1
    while True:
        result = fetch_json(f"{API}/projects/{project}/activities/?page={page}")
        activity += result["activity"]
        if not result["pagination"]["hasNext"]:
            break
        page += 1
    return {"project": details, "tasks": tasks, "activity": activity}


def fetch():
    """The projects the rule picks, each kept in SOURCE once fetched."""
    SOURCE.mkdir(parents=True, exist_ok=True)
    for project in chosen():
        path = SOURCE / f"{project}.json"
        if not path.is_file():
            print(f"fetching {project}", flush=True)
            path.write_text(json.dumps(fetch_project(project)), encoding="utf-8")


# Importing -----------------------------------------------------------------------------------------------------


def held(text):
    """A lock's duration, "H:MM:SS.ffffff", in hours."""
    h, m, s = text.split(":")
    return int(h) + int(m) / 60 + float(s) / 3600


def area(geometry):
    """The task's area in square kilometres, from its outline in longitude and latitude."""
    total = 0.0
    for polygon in geometry["coordinates"]:
        ring = polygon[0]
        lat = math.radians(sum(y for _, y in ring) / len(ring))
        kx, ky = 111.32 * math.cos(lat), 110.57                     # km per degree
        total += abs(sum(x1 * kx * y2 * ky - x2 * kx * y1 * ky
                         for (x1, y1), (x2, y2) in zip(ring, ring[1:]))) / 2
    return round(total, 4)


def passes(history, dropped):
    """A task's first pass through each step, {step: {ready, first, outcome, done, work: {user: hours}}}, from its
       history in time order. Mapping is ready at the task's first lock, validation once it is mapped. A lock after
       the validation's outcome is a later pass, left out (counted)."""
    found, ready, done = {}, None, False
    for h in history:
        action, text, user, when = h["action"], h["actionText"], h["actionBy"], h["actionDate"]
        if done:
            if action.startswith("LOCKED_FOR"):
                dropped["later passes"] += 1
            continue
        for step, *_, lock in STEPS:
            if action == lock and text:
                if step == "validate" and ready is None:
                    continue                                     # locked for validation before it was mapped
                s = found.setdefault(step, {"ready": ready if step == "validate" else when, "first": when,
                                            "outcome": None, "done": None, "work": defaultdict(float)})
                if s["outcome"] is None:
                    s["work"][user] += held(text)
        if action == "STATE_CHANGE":
            for step, s in found.items():
                if s["outcome"] is None and text in OUTCOME[step]:
                    s["outcome"], s["done"] = text, when
                    if step == "map":
                        ready = when
                    else:
                        done = True
    return {s: v for s, v in found.items() if v["outcome"] and v["work"]}


def read_tasks():
    """Every task with both steps' first pass, with its project and area."""
    dropped, tasks = Counter(), {}
    for path in sorted(SOURCE.glob("*.json"), key=lambda p: int(p.stem)):
        d = json.loads(path.read_text(encoding="utf-8"))
        project = str(d["project"]["projectId"])
        history = defaultdict(list)
        for h in d["activity"]:
            history[h["taskId"]].append(h)
        outline = {f["properties"]["taskId"]: f["geometry"] for f in d["tasks"]["features"]}
        for task, hs in history.items():
            st = passes(sorted(hs, key=lambda h: h["actionDate"]), dropped)
            if "map" in st and "validate" in st and task in outline:
                tasks[f"{project}-{task}"] = {"project": project, "area": area(outline[task]), "steps": st}
            else:
                dropped["tasks without both steps"] += 1
    print(f"{len(tasks)} tasks; left out: {dict(dropped)}")
    return tasks


def derive():
    tasks = read_tasks()
    who = numbered((user for t in tasks.values() for s in t["steps"].values() for user in s["work"]), "v")
    build(DATASET_ID,
          chain([(s, name, j, job) for s, name, j, job, _ in STEPS], ["Task", "Mapped task", "Validated task"],
                METRICS, basis="data"),
          specification(("task", "Mapped area", ["map", "validate"],
                         [{"name": "project", "kind": "categorical"}, {"name": "area", "kind": "numerical"}], [])),
          {i: instance(i, "task", {"project": t["project"], "area": t["area"]}) for i, t in tasks.items()},
          derive_trace(tasks, who),
          lambda a: f"Volunteer {a[1:]}", records=RECORDS)


def derive_trace(tasks, who):
    """For each step, dated by when it was ready: a work record for each volunteer who locked it, and a turnaround,
       a wait and an outcome record naming the volunteer who first locked it."""
    trace = []
    for i, t in tasks.items():
        for s, *_ in STEPS:
            st = t["steps"][s]
            first = [who[next(iter(st["work"]))]]
            trace += [record(i, s, st["ready"], "work", round(h, 4), [who[user]]) for user, h in st["work"].items()]
            trace += [record(i, s, st["ready"], "turnaround", hours(st["ready"], st["done"]), first),
                      record(i, s, st["ready"], "wait", hours(st["ready"], st["first"]), first),
                      record(i, s, st["ready"], "outcome", st["outcome"].lower().replace("badimagery", "bad imagery"),
                             first)]
    return trace


HISTORIES = SOURCE / "histories"
TOKEN = SOURCE / "tm-token.txt"                  # a Tasking Manager login token, kept out of the repository
BEFORE = "2024-01-01"


def fetch_histories():
    """Each person in the projects' activity, their Tasking Manager history before BEFORE: the tasks they mapped and
       validated in any project, each with its date (the user endpoints need a login token, TOKEN), kept in
       HISTORIES/<n>.json once fetched, so a fetch broken off resumes where it stopped."""
    from importers import common
    common.PAUSE = 0.5                           # half the usual pause: some 8,000 small requests
    token = TOKEN.read_text(encoding="utf-8").strip().strip('"')
    auth = {"Authorization": token if token.lower().startswith("token ") else f"Token {token}"}
    people = sorted({a["actionBy"] for path in SOURCE.glob("*.json")
                     for a in json.loads(path.read_text(encoding="utf-8"))["activity"] if a.get("actionBy")})
    HISTORIES.mkdir(exist_ok=True)
    todo = [(n, u) for n, u in enumerate(people) if not (HISTORIES / f"{n:05}.json").is_file()]
    print(f"{len(people) - len(todo)} of {len(people)} people fetched already", file=sys.stderr, flush=True)
    done = [0]

    def one(job):
        n, user = job
        try:
            fetch_person(n, user, people, auth)
        except RuntimeError as e:                    # a page the server keeps failing: skipped, retried next run
            print(f"person {n} skipped: {e}", file=sys.stderr, flush=True)
            if "token" in str(e):
                raise
        done[0] += 1
        if done[0] % 50 == 0:
            print(f"{done[0]} of {len(todo)} more people fetched", file=sys.stderr, flush=True)

    from concurrent.futures import ThreadPoolExecutor
    with ThreadPoolExecutor(WORKERS) as pool:          # the task lists are slow to answer: a few at a time
        list(pool.map(one, todo))


WORKERS = 10


def fetch_person(n, user, people, auth):
    """One person's history, kept in HISTORIES/<n>.json."""
    path = HISTORIES / f"{n:05}.json"
    if True:
        name = quote(user, safe="")                  # usernames may hold spaces and other characters
        found = fetch_json(f"{API}/users/queries/{name}/", headers=auth)
        if found is None:
            stats = fetch_json(f"{API}/users/{name}/statistics/", headers=auth)
            if stats is None and fetch_json(f"{API}/users/queries/{quote(people[0], safe='')}/", headers=auth) is None:
                raise RuntimeError("the token is refused: log in again and save a new one")
            path.write_text(json.dumps({"user": user, "missing": True}), encoding="utf-8")
            return
        history = {"user": user, "level": found.get("mappingLevel")}
        for status in ("MAPPED", "VALIDATED"):
            tasks, page = [], 1
            while True:
                got = fetch_json(f"{API}/users/{found['id']}/tasks/?status={status}&end_date={BEFORE}"
                                 f"&sort_by=action_date&page_size=1000&page={page}", headers=auth)
                if got is None:
                    break
                tasks += [(t["projectId"], t["taskId"], t["lastUpdated"]) for t in got["tasks"]]
                if not got["pagination"].get("hasNext"):
                    break
                page += 1
            history[status.lower()] = tasks
        path.write_text(json.dumps(history), encoding="utf-8")


if __name__ == "__main__":
    {"fetch": fetch, "histories": fetch_histories}.get(sys.argv[1] if len(sys.argv) > 1 else "", derive)()
