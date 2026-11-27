"""The blueprint projects: collaborative proofs in Lean run from a dependency graph of lemmas, each outstanding task
   posted as a GitHub issue that a contributor claims by commenting "claim" (a bot assigning them), proposes a pull
   request for, and closes once it is merged. Each task's history, time-stamped by GitHub, is a contract offered,
   self-selected, executed and delivered.

   REPOS       the projects fetched: the Equational Theories Project first (Tao and others, 2024; described in
               arXiv 2512.07087), then the Fermat's Last Theorem project and PrimeNumberTheorem+, all Apache-2.0

   Only fetching so far: each project's issues and pull requests, and every issue's timeline (its claims,
   assignments, cross-references, closing), saved as GitHub gives them under data/etp/source/<owner>__<repo>/. The
   token (data/etp/source/github-token.txt, read-only, public repositories) is read, never printed or written
   elsewhere; the source folder is not committed.

   py -m importers.import_etp fetch [repo]     fetches every repo in REPOS, or the one named; resumes where it
                                               stopped, timelines already saved kept
   py -m importers.import_etp pulls [repo]     then each pull request's details, reviews and CI checks (fetch_pulls),
                                               three calls each, resuming likewise
   py -m importers.import_etp public           the timelines the token hides cross-references in, for the tasks not
                                               yet linked to a pull request, fetched without it (fetch_public)
   py -m importers.import_etp                  builds the model (derive): each claimed task a project, its work
                                               step the claimant's, its review the reviewers' and merger's; the wait
                                               on the board a metric of the work step, as Moodle's; agents numbered,
                                               no account names kept"""

import json
import sys
import time
import urllib.error
import urllib.request

from business import DATA

DATASET_ID = "etp"
SOURCE = DATA / DATASET_ID / "source"
REPOS = ["teorth/equational_theories", "ImperialCollegeLondon/FLT", "AlexKontorovich/PrimeNumberTheoremAnd"]
API = "https://api.github.com"


def get(url, token):
    """(the JSON at url, the next page's url or None), waiting where the rate limit is reached."""
    request = urllib.request.Request(url, headers={"Authorization": f"Bearer {token}", "User-Agent": "SPD2-research",
                                                   "Accept": "application/vnd.github+json"})
    for attempt in range(6):
        try:
            with urllib.request.urlopen(request, timeout=60) as response:
                if int(response.headers.get("X-RateLimit-Remaining", "1")) == 0:
                    wait = int(response.headers.get("X-RateLimit-Reset", time.time() + 60)) - time.time()
                    print(f"  rate limit reached, waiting {max(wait, 0) / 60:.0f} min", flush=True)
                    time.sleep(max(wait, 0) + 5)
                link = response.headers.get("Link", "")
                following = next((part.split(";")[0].strip(" <>") for part in link.split(",")
                                  if 'rel="next"' in part), None)
                return json.loads(response.read().decode("utf-8")), following
        except urllib.error.HTTPError as e:
            if e.code in (403, 429):                     # secondary rate limit: back off and try again
                print(f"  GitHub asked to slow down ({e.code}), waiting a minute", flush=True)
                time.sleep(60)
                continue
            raise
        except (TimeoutError, urllib.error.URLError, ConnectionError) as e:   # a slow or dropped read: try again
            print(f"  {type(e).__name__} on a page, retrying ({attempt + 1} of 6)", flush=True)
            time.sleep(10 * (attempt + 1))
    raise RuntimeError(f"gave up on {url.split('?')[0]} after six tries")


def every_page(url, token):
    out = []
    while url:
        page, url = get(url, token)
        out += page
    return out


def fetch(repo, token):
    folder = SOURCE / repo.replace("/", "__")
    (folder / "timelines").mkdir(parents=True, exist_ok=True)
    print(f"{repo}: issues and pull requests", flush=True)
    items = every_page(f"{API}/repos/{repo}/issues?state=all&per_page=100", token)
    (folder / "issues.json").write_text(json.dumps(items, indent=1), encoding="utf-8")
    pulls = every_page(f"{API}/repos/{repo}/pulls?state=all&per_page=30", token)   # large pages time out
    (folder / "pulls.json").write_text(json.dumps(pulls, indent=1), encoding="utf-8")
    issues = [x["number"] for x in items if "pull_request" not in x]
    print(f"{repo}: {len(issues)} issues, {len(pulls)} pull requests; timelines", flush=True)
    start, done = time.time(), 0
    for k, n in enumerate(issues, 1):
        path = folder / "timelines" / f"{n}.json"
        if not path.exists():
            path.write_text(json.dumps(every_page(f"{API}/repos/{repo}/issues/{n}/timeline?per_page=100", token),
                                       indent=1), encoding="utf-8")
            done += 1
        if k % max(1, len(issues) // 10) == 0 or k == len(issues):
            minutes = (time.time() - start) / 60
            print(f"  [{k * 10 // len(issues) * '#'}{(10 - k * 10 // len(issues)) * '-'}] {k} of {len(issues)} "
                  f"timelines, {minutes:.0f} min", flush=True)
    print(f"{repo}: done, {done} timelines fetched now", flush=True)


def fetch_pulls(repo, token):
    """Each pull request's measures of how its delivery went, saved as pulls/<n>.json, {pull, reviews, checks}: its
       details (lines added and deleted, files, commits, review comments, when and by whom merged), its reviews (each
       approval or request for changes) and the CI check runs on its last commit. Resumes, those saved kept."""
    folder = SOURCE / repo.replace("/", "__")
    (folder / "pulls").mkdir(exist_ok=True)
    numbers = [p["number"] for p in json.loads((folder / "pulls.json").read_text(encoding="utf-8"))]
    print(f"{repo}: {len(numbers)} pull requests' details, reviews and checks", flush=True)
    start = time.time()
    for k, n in enumerate(numbers, 1):
        path = folder / "pulls" / f"{n}.json"
        if not path.exists():
            pull, _ = get(f"{API}/repos/{repo}/pulls/{n}", token)
            reviews = every_page(f"{API}/repos/{repo}/pulls/{n}/reviews?per_page=100", token)
            sha = pull.get("head", {}).get("sha")
            try:
                checks, _ = get(f"{API}/repos/{repo}/commits/{sha}/check-runs?per_page=100", token) if sha else ({}, None)
            except urllib.error.HTTPError as e:      # the commit gone (a force-push, a deleted fork): no checks to read
                if e.code not in (404, 422):
                    raise
                checks = {}
            path.write_text(json.dumps({"pull": pull, "reviews": reviews, "checks": checks}, indent=1),
                            encoding="utf-8")
        if k % max(1, len(numbers) // 10) == 0 or k == len(numbers):
            minutes = (time.time() - start) / 60
            print(f"  [{k * 10 // len(numbers) * '#'}{(10 - k * 10 // len(numbers)) * '-'}] {k} of {len(numbers)} "
                  f"pull requests, {minutes:.0f} min", flush=True)


def fetch_public():
    """The timelines of the tasks claimed and closed as completed with no merged pull request found, fetched without
       the token (a fine-grained token's timelines leave out cross-references, which link most tasks to the pull
       request delivering them), saved as timelines-public/<n>.json: GitHub's 60 calls an hour, so slow, resuming."""
    todo = []
    for repo in REPOS:
        folder = SOURCE / repo.replace("/", "__")
        pulls = {p["number"]: p for p in json.loads((folder / "pulls.json").read_text(encoding="utf-8"))}
        for issue in json.loads((folder / "issues.json").read_text(encoding="utf-8")):
            if "pull_request" in issue or upkeep(issue) or issue.get("state_reason") != "completed":
                continue
            timeline = json.loads((folder / "timelines" / f"{issue['number']}.json").read_text(encoding="utf-8"))
            if any(says(e, "claim") for e in timeline) and not task(repo, issue, timeline, pulls, folder)[1]:
                todo.append((repo, folder, issue["number"]))
    print(f"{len(todo)} timelines to fetch without the token", flush=True)
    start = time.time()
    for k, (repo, folder, n) in enumerate(todo, 1):
        path = folder / "timelines-public" / f"{n}.json"
        path.parent.mkdir(exist_ok=True)
        while not path.exists():
            request = urllib.request.Request(f"{API}/repos/{repo}/issues/{n}/timeline?per_page=100",
                                             headers={"User-Agent": "SPD2-research",
                                                      "Accept": "application/vnd.github+json"})
            try:
                with urllib.request.urlopen(request, timeout=60) as response:
                    path.write_text(response.read().decode("utf-8"), encoding="utf-8")
            except urllib.error.HTTPError as e:
                if e.code not in (403, 429):
                    raise
                print(f"  {k - 1} of {len(todo)} done, rate limit reached: waiting, {(time.time() - start) / 60:.0f} "
                      f"min so far", flush=True)
                time.sleep(300)
            except (TimeoutError, urllib.error.URLError, ConnectionError):
                time.sleep(30)
    print(f"done, {len(todo)} timelines", flush=True)


# ---------------------------------------------------------------------------------------------------- the model

RECORDS = None                                           # set in derive, from importers.common.records_as

# Issues raised by bots or for upkeep, not contracts anyone chose: left out
UPKEEP_LABELS = {"dependency-incompatibility", "auto-update-lean", "auto-update-lean-fail"}
UPKEEP_TITLES = ("updates available", "bumping mathlib", "[test]")

# What each step records, all numerical: the hours (calendar) from ready to done, waiting first, then working; at
# the work step the pull request's size, the holds handed back and what followed delivery, at review its rounds
METRICS = [{"name": n, "kind": "numerical"} for n in (
    "turnaround",      # hours from the step ready to done: work, from the task posted to its pull request opened;
                       # review, from the pull request opened to merged
    "wait",            # work: hours on the board before the claim that delivered, summed over every spell open
    "work",            # work: hours from that claim to the pull request opened; review: as turnaround
    "released",        # work: hours a claimant held the task before handing it back (a disclaim), one record each
    "lines",           # work: lines added and deleted in the pull request
    "files",           # work: files it changed
    "rounds",          # review: reviews requesting changes
    "comments",        # review: review comments
    "ci failures",     # review: CI check runs failed on its last commit
    "reopened",        # work: times the task was reopened after closing, the delivery not holding
    "referenced later",  # work: later issues and pull requests referring to the task after it closed
    "misformalised",   # work: 1 where the task is labelled a misformalisation, the delivered statement wrong
)]
STAGES = [("work", "Proof and pull request", "CL", "Claimant"), ("review", "Review and merge", "RV", "Reviewer")]
PRODUCTS = ["Posted task", "Pull request", "Merged proof"]
PROJECT = {"teorth/equational_theories": "etp", "ImperialCollegeLondon/FLT": "flt",
           "AlexKontorovich/PrimeNumberTheoremAnd": "pnt"}
TOOLS = {"aristotle": "Aristotle (AI prover)"}           # a label naming a tool the claimant drew on

# A task: its project, its kind (the title's prefix, such as FINITE or [MERTENS-MATHLIB], or FLT's labels), and its
# size where the title states it (the implications to establish or refute); known when it is posted
SPECIFICATION = ("task", "Task", ["work", "review"], [{"name": "project", "kind": "categorical"},
                                                      {"name": "kind", "kind": "categorical"},
                                                      {"name": "size", "kind": "numerical"}], [])
FLT_KINDS = ("straightforward", "Big Proof", "Logos Workshop", "technical-debt", "assumption")


def when(text):
    return text[:19] if text else None


def kind_of(repo, issue):
    title, labels = issue["title"].strip(), {l["name"] for l in issue["labels"]}
    import re
    if repo.endswith("PrimeNumberTheoremAnd"):
        m = re.match(r"\[([^\]]+)\]", title)
        return m.group(1).upper() if m else "other"
    if repo.endswith("FLT"):
        return next((k for k in FLT_KINDS if k in labels), "other")
    m = re.match(r"([A-Z][A-Z0-9_]+):", title)
    return m.group(1) if m else "other"


def size_of(issue):
    return max(1, issue["title"].count("->") + issue["title"].count("→"))


def upkeep(issue):
    return (issue["user"].get("type") == "Bot" or {l["name"] for l in issue["labels"]} & UPKEEP_LABELS
            or issue["title"].strip().lower().startswith(UPKEEP_TITLES))


def says(event, word):
    """Whether a timeline event is a comment of the one word (claim, disclaim), as the claim bot reads them."""
    return event.get("event") == "commented" and (event.get("body") or "").strip().lower().rstrip(".!") == word


def task(repo, issue, timeline, pulls, folder):
    """The task's records, [(step, time, metric, value, agents, tools)], and whether it was delivered."""
    from importers.common import hours
    created, holds, open_since, waits = when(issue["created_at"]), [], when(issue["created_at"]), []
    for e in sorted(timeline, key=lambda e: e.get("created_at") or ""):
        t, who = when(e.get("created_at")), (e.get("user") or e.get("actor") or {}).get("login")
        if says(e, "claim") and not (holds and holds[-1][2] is None):
            waits.append(hours(open_since, t))
            holds.append([who, t, None])
        elif says(e, "disclaim") and holds and holds[-1][2] is None:
            holds[-1][2] = t
            open_since = t
    # the pull request delivering it: proposed in a comment ("propose #1009", the projects' workflow), naming the issue
    # in its title or body ("closes #987"), or merged as the commit that closed it (the token's timelines carry no
    # cross-references); merged, and opened after the claim that delivered
    import re
    named = {int(n) for e in timeline if e.get("event") == "commented"
             for n in re.findall(r"propose\s+#(\d+)", e.get("body") or "", re.I)}
    named |= {n for n, p in pulls.items() if re.search(rf"#{issue['number']}\b", f"{p.get('title')} {p.get('body')}")}
    closing = {e.get("commit_id") for e in timeline if e.get("event") == "closed" and e.get("commit_id")}
    named |= {n for n, p in pulls.items() if p.get("merge_commit_sha") in closing}
    public = folder / "timelines-public" / f"{issue['number']}.json"   # fetched without the token, which hides
    if public.exists():                                                # cross-references (fetch_public)
        named |= {(e.get("source") or {}).get("issue", {}).get("number")
                  for e in json.loads(public.read_text(encoding="utf-8")) if e.get("event") == "cross-referenced"}
    proposed = [p for n in named for p in [pulls.get(n)]
                if p and p.get("merged_at") and (not holds or when(p["created_at"]) >= holds[-1][1])]
    pull = min(proposed, key=lambda p: p["created_at"], default=None)
    tools = sorted(TOOLS[l["name"]] for l in issue["labels"] if l["name"] in TOOLS) or []
    out = []
    for who, start, end in holds[:-1] if pull else holds:
        if end:
            out.append(("work", start, "released", hours(start, end), [who], tools))
    if not holds or not pull:
        return out, False
    who, start, _ = holds[-1]
    opened, merged = when(pull["created_at"]), when(pull["merged_at"])
    detail = {}
    path = folder / "pulls" / f"{pull['number']}.json"
    if path.exists():
        detail = json.loads(path.read_text(encoding="utf-8"))
    p = detail.get("pull", {})
    reviews = [r for r in detail.get("reviews", []) if (r.get("user") or {}).get("type") != "Bot"]
    runs = (detail.get("checks") or {}).get("check_runs", [])
    reviewers = sorted(({r["user"]["login"] for r in reviews if r.get("user")} |
                        ({p["merged_by"]["login"]} if p.get("merged_by") else set())) - {who}) or None
    closed = when(issue.get("closed_at")) or merged
    later = sum(1 for e in timeline if e.get("event") == "referenced" and when(e.get("created_at")) > closed) + \
        sum(1 for n, q in pulls.items() if n != pull["number"] and when(q["created_at"]) > closed
            and re.search(rf"#{issue['number']}\b", f"{q.get('title')} {q.get('body')}"))
    work = [("turnaround", hours(created, opened)), ("wait", sum(waits)), ("work", hours(start, opened)),
            ("reopened", sum(1 for e in timeline if e.get("event") == "reopened")), ("referenced later", later),
            ("misformalised", int(any(l["name"] == "misformalisation" for l in issue["labels"])))]
    if p:
        work += [("lines", p.get("additions", 0) + p.get("deletions", 0)), ("files", p.get("changed_files", 0))]
    out += [("work", created, m, v, [who], tools) for m, v in work]
    review = [("turnaround", hours(opened, merged)), ("work", hours(opened, merged))]
    if detail:
        review += [("rounds", sum(r.get("state") == "CHANGES_REQUESTED" for r in reviews)),
                   ("comments", p.get("review_comments", 0)),
                   ("ci failures", sum(r.get("conclusion") == "failure" for r in runs))]
    out += [("review", opened, m, v, reviewers, []) for m, v in review]
    return out, True


def derive():
    from collections import Counter
    from importers.common import build, chain, instance, numbered, record, records_as, specification
    tasks, dropped = [], Counter()
    for repo in REPOS:
        folder = SOURCE / repo.replace("/", "__")
        pulls = {p["number"]: p for p in json.loads((folder / "pulls.json").read_text(encoding="utf-8"))}
        for issue in json.loads((folder / "issues.json").read_text(encoding="utf-8")):
            if "pull_request" in issue:
                continue
            if upkeep(issue):
                dropped["upkeep"] += 1
                continue
            timeline = json.loads((folder / "timelines" / f"{issue['number']}.json").read_text(encoding="utf-8"))
            records, delivered = task(repo, issue, timeline, pulls, folder)
            if not records:
                dropped["never claimed, or claimed and neither delivered nor handed back"] += 1
                continue
            tasks.append((f"{PROJECT[repo]}-{issue['number']}", repo, issue, records, delivered))
    ids = numbered(sorted({a for *_, rs, _ in tasks for *_, agents, _ in rs for a in agents or []}), "a")
    selections, trace = {}, []
    for i, repo, issue, records, _ in tasks:
        selections[i] = instance(i, "task", {"project": PROJECT[repo], "kind": kind_of(repo, issue),
                                             "size": size_of(issue)})
        for step, t, metric, value, agents, tools in records:
            trace.append(record(i, step, t, metric, value, [ids[a] for a in agents] if agents else None,
                                [tool.split()[0].lower() for tool in tools]))
    print(f"{len(tasks)} tasks kept, {sum(d for *_, d in tasks)} delivered; left out: {dict(dropped)}; "
          f"{len(ids)} agents")
    build(DATASET_ID, chain(STAGES, PRODUCTS, METRICS), specification(SPECIFICATION), selections, trace,
          lambda a: f"Contributor {a[1:]}", tools=[{"id": k, "name": v} for k, v in TOOLS.items()],
          records=records_as("start", "turnaround", 1))


if __name__ == "__main__":
    if sys.argv[1:2] in (["fetch"], ["pulls"]):
        token = (SOURCE / "github-token.txt").read_text(encoding="utf-8").strip()
        for repo in (sys.argv[2:3] or REPOS):
            (fetch if sys.argv[1] == "fetch" else fetch_pulls)(repo, token)
    elif sys.argv[1:2] == ["public"]:
        fetch_public()
    elif not sys.argv[1:]:
        derive()
    else:
        sys.exit(__doc__)
