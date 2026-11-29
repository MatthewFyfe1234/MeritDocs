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
   py -m importers.import_etp files <token>    the files each delivering pull request changed (fetch_files), with a
                                               token's file (data/etp/source/github-token.txt)
   py -m importers.import_etp commits <token>  its commits, when the work was done (fetch_commits)
   py -m importers.import_etp public [token]   the timelines the token hides cross-references in, for the tasks not
                                               yet linked to a pull request, fetched without it (fetch_public), or
                                               with a classic token's file
   py -m importers.import_etp                  builds the model (derive): each claimed task a project, its draft
                                               the claimant's (to the pull request opened), then awaiting the first
                                               review, revision to the last review and the merge, the reviewers' and
                                               merger's; the wait on the board a metric of the draft, as Moodle's;
                                               agents numbered, no account names kept"""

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


def delivering():
    """[(repo, folder, pull number)]: the pull request delivering each task, as task() links them."""
    out = []
    for repo in REPOS:
        folder = SOURCE / repo.replace("/", "__")
        pulls = {p["number"]: p for p in json.loads((folder / "pulls.json").read_text(encoding="utf-8"))}
        for issue in json.loads((folder / "issues.json").read_text(encoding="utf-8")):
            if "pull_request" in issue or upkeep(issue):
                continue
            timeline = json.loads((folder / "timelines" / f"{issue['number']}.json").read_text(encoding="utf-8"))
            _, delivered, pull = task(repo, issue, timeline, pulls, folder)
            if delivered:
                out.append((repo, folder, pull))
    return out


def fetch_files(token):
    """The files each delivering pull request changed, saved as pulls/<n>-files.json, as GitHub lists them (each
       file's path, status, lines added and deleted): which parts of the library the task built. Resumes."""
    todo = delivering()
    print(f"{len(todo)} delivering pull requests' files", flush=True)
    start = time.time()
    for k, (repo, folder, n) in enumerate(todo, 1):
        path = folder / "pulls" / f"{n}-files.json"
        if not path.exists():
            path.write_text(json.dumps(every_page(f"{API}/repos/{repo}/pulls/{n}/files?per_page=100", token),
                                       indent=1), encoding="utf-8")
        if k % max(1, len(todo) // 10) == 0 or k == len(todo):
            print(f"  [{k * 10 // len(todo) * '#'}{(10 - k * 10 // len(todo)) * '-'}] {k} of {len(todo)} pull "
                  f"requests, {(time.time() - start) / 60:.0f} min", flush=True)


def fetch_commits(token):
    """Each delivering pull request's commits, saved as pulls/<n>-commits.json, as GitHub lists them (up to 250; each
       commit's author and committer dates): when the work on it was done. Resumes."""
    todo = delivering()
    print(f"{len(todo)} delivering pull requests' commits", flush=True)
    start = time.time()
    for k, (repo, folder, n) in enumerate(todo, 1):
        path = folder / "pulls" / f"{n}-commits.json"
        if not path.exists():
            path.write_text(json.dumps(every_page(f"{API}/repos/{repo}/pulls/{n}/commits?per_page=100", token),
                                       indent=1), encoding="utf-8")
        if k % max(1, len(todo) // 10) == 0 or k == len(todo):
            print(f"  [{k * 10 // len(todo) * '#'}{(10 - k * 10 // len(todo)) * '-'}] {k} of {len(todo)} pull "
                  f"requests, {(time.time() - start) / 60:.0f} min", flush=True)


def fetch_public(token=None):
    """The timelines of the tasks claimed and closed as completed with no merged pull request found, fetched without
       the token (a fine-grained token's timelines leave out cross-references, which link most tasks to the pull
       request delivering them), saved as timelines-public/<n>.json: GitHub's 60 calls an hour, so slow, resuming.
       token: a classic token with no scopes, which keeps the cross-references, at 5,000 calls an hour."""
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
                                                      "Accept": "application/vnd.github+json",
                                                      **({"Authorization": f"Bearer {token}"} if token else {})})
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

# What each step records, all numerical: the hours (calendar) from ready to done; at the draft the wait on the board,
# the holds handed back, the pull request's size and what followed delivery; at revision the review rounds; at the
# merge the checks failed
METRICS = [{"name": n, "kind": "numerical"} for n in (
    "turnaround",      # hours from the step ready to done: draft, from the claim that delivered (the contract taken)
                       # to its pull request opened, the wait on the board before it apart (wait);
                       # await review, from opened to the first review; revise, from the first review to the last;
                       # merge, from the last review to merged (no review: awaiting and revising 0, the merge from
                       # opened)
    "wait",            # draft: hours on the board before the claim that delivered, summed over every spell open
    "work",            # draft: hours from that claim to the pull request opened
    "released",        # draft: hours a claimant held the task before handing it back (a disclaim), one record each
    "lines",           # draft: lines added and deleted in the pull request
    "files",           # draft: files it changed
    "rounds",          # revise: reviews requesting changes
    "comments",        # revise: review comments
    "ci failures",     # merge: CI check runs failed on its last commit
    "reopened",        # draft: times the task was reopened after closing, the delivery not holding
    "referenced later",  # draft: later issues and pull requests referring to the task after it closed
    "misformalised",   # draft: 1 where the task is labelled a misformalisation, the delivered statement wrong
    "commits",         # draft: the delivering pull request's commits
    "active",          # draft: hours at the work, read from the commits' times (sittings, see active_hours): effort,
                       # where turnaround and work are elapsed
)]
SITTING, BEFORE = 2.0, 0.5   # commits under 2 hours apart one sitting; each sitting half an hour before its first commit


def active_hours(times):
    """Hours at the work from commit times (datetimes, sorted): commits less than SITTING hours apart one sitting,
       each sitting its span from first to last commit plus BEFORE for the work before its first. A rough effort:
       the time in sittings, not the time passing."""
    total, start = 0.0, None
    for k, t in enumerate(times):
        if start is None:
            start = t
        if k + 1 == len(times) or (times[k + 1] - t).total_seconds() / 3600 >= SITTING:
            total += (t - start).total_seconds() / 3600 + BEFORE
            start = None
    return total
# the revision the claimant's: mostly the claimant answering the review, so in the claimant's job, beside the draft
STAGES = [("draft", "Proof drafted", "CL", "Claimant"), ("await", "Awaiting review", "RV", "Reviewer"),
          ("revise", "Revised under review", "CL", "Claimant"), ("merge", "Merged", "RV", "Reviewer")]
PRODUCTS = ["Posted task", "Pull request", "Reviewed pull request", "Approved pull request", "Merged proof"]
TWO = False                  # the two steps first built, the review whole ("two"): to compare the forecasts
STAGES_TWO = [("work", "Proof and pull request", "CL", "Claimant"), ("review", "Review and merge", "RV", "Reviewer")]
PRODUCTS_TWO = ["Posted task", "Pull request", "Merged proof"]
PROJECT = {"teorth/equational_theories": "etp", "ImperialCollegeLondon/FLT": "flt",
           "AlexKontorovich/PrimeNumberTheoremAnd": "pnt"}
TOOLS = {"aristotle": "Aristotle (AI prover)"}           # a label naming a tool the claimant drew on

# A task: its project, its kind (the title's prefix, such as FINITE or [MERTENS-MATHLIB], or FLT's labels), and its
# size where the title states it (the implications to establish or refute); known when it is posted
#   module      each Lean module the issue names (a file or directory under the project's package, such as
#               FLT/NumberField or PrimeNumberTheoremAnd/Mertens), one instance each, its name a descriptor: what the
#               task builds, as known when it is posted (named); with "delivered", those its pull request changed,
#               read back, an upper bound
#   blueprint   with "delivered", where the pull request wrote the blueprint's LaTeX; not otherwise, as the word is in
#               most issues' template
STEPS = [s for s, *_ in STAGES]
SPECIFICATION = ("task", "Proof", STEPS, [{"name": "project", "kind": "categorical"},
                                         {"name": "kind", "kind": "categorical"},
                                         {"name": "size", "kind": "numerical"}],
                 [("module", "Lean module", STEPS, [{"name": "module", "kind": "categorical"}], []),
                  ("blueprint", "Blueprint", STEPS, [], [])])
PACKAGE = {"teorth/equational_theories": "equational_theories", "ImperialCollegeLondon/FLT": "FLT",
           "AlexKontorovich/PrimeNumberTheoremAnd": "PrimeNumberTheoremAnd"}


READ_BACK = False            # the modules read back from the delivery ("delivered"), an upper bound, not those named

# The lemmas a task's proof draws on, from each blueprint's LaTeX (a sparse clone of its blueprint/src under
# source/blueprint-<owner>_<repo>/, read only): generic to the task, not made to deliver it, and not consumed by its
# use, so tools of its draft. PrimeNumberTheorem+'s blueprint carries no \uses.
BLUEPRINTS = ["teorth/equational_theories", "ImperialCollegeLondon/FLT"]


def blueprint(repo):
    """{label: (Lean names, labels used)} from the blueprint's LaTeX, each environment holding a \\label; {} where
       the blueprint is not cloned."""
    import re
    src = SOURCE / f"blueprint-{repo.replace('/', '_')}" / "blueprint" / "src"
    nodes = {}
    for tex in src.rglob("*.tex") if src.exists() else []:
        text = tex.read_text(encoding="utf-8", errors="replace")
        for block in re.split(r"\\begin\{", text):
            label = re.search(r"\\label\{([^}]+)\}", block)
            if not label:
                continue
            names = {n.strip() for m in re.findall(r"\\lean\{([^}]+)\}", block) for n in m.split(",") if n.strip()}
            uses = {u.strip() for m in re.findall(r"\\uses\{([^}]+)\}", block) for u in m.split(",") if u.strip()}
            old = nodes.get(label.group(1), (set(), set()))
            nodes[label.group(1)] = (old[0] | names, old[1] | uses)
    return nodes


def linked(issue, nodes):
    """The blueprint nodes an issue names: by label, or by the last part of a Lean name they are proved as."""
    import re
    text = f"{issue.get('title') or ''} {issue.get('body') or ''}"
    by_name = {n.split(".")[-1]: label for label, (names, _) in nodes.items() for n in names}
    found = {label for label in nodes if re.search(rf"(?<![\w.:-]){re.escape(label)}(?![\w.:-])", text)}
    found |= {by_name[w] for w in re.findall(r"[A-Za-z_][\w']*", text) if w in by_name and len(w) > 4}
    return found


def lemmas_used(issue, nodes):
    """The lemmas the task's own nodes use, its own left out: the proof's tools."""
    own = linked(issue, nodes)
    return sorted({u for label in own for u in nodes[label][1]} - own)


def named(issue, vocabulary):
    """(the Lean modules the issue names, whether it names the blueprint): known when the task is posted. A module is
       named where its last part (FLT/NumberField's NumberField) appears in the title or body as a word; the
       vocabulary every module a delivering pull request changed."""
    import re
    text = f"{issue.get('title') or ''} {issue.get('body') or ''}"
    found = sorted(m for m in vocabulary if re.search(rf"(?<![\w]){re.escape(m.split('/')[-1])}(?![\w])", text))
    return found, bool(re.search(r"\bblueprint\b", text, re.I))


def parts(repo, folder, pull):
    """(the Lean modules the pull request changed, whether it changed the blueprint), from pulls/<n>-files.json."""
    path = folder / "pulls" / f"{pull}-files.json"
    files = json.loads(path.read_text(encoding="utf-8")) if pull and path.exists() else []
    modules = sorted({f"{PACKAGE[repo]}/{p[1].removesuffix('.lean')}" for f in files
                      for p in [f["filename"].split("/")] if p[0] == PACKAGE[repo] and len(p) >= 2})
    return modules, any(f["filename"].startswith("blueprint/") for f in files)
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
    """The task's records, [(step, time, metric, value, agents, tools)], whether it was delivered, and the pull
       request delivering it (None if none)."""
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
            out.append(("draft", start, "released", hours(start, end), [who], tools))
    if not holds or not pull:
        return out, False, None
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
    # the contract starts when it is taken: the draft from the claim that delivered, the wait on the board before it
    # a metric of its own (the self-selection's latency), not in the draft's elapsed time
    work = [("turnaround", hours(start, opened)), ("wait", sum(waits)), ("work", hours(start, opened)),
            ("reopened", sum(1 for e in timeline if e.get("event") == "reopened")), ("referenced later", later),
            ("misformalised", int(any(l["name"] == "misformalisation" for l in issue["labels"])))]
    if p:
        work += [("lines", p.get("additions", 0) + p.get("deletions", 0)), ("files", p.get("changed_files", 0))]
    commits = folder / "pulls" / f"{pull['number']}-commits.json"
    if commits.exists():
        from datetime import datetime
        times = sorted(datetime.fromisoformat(c["commit"]["author"]["date"][:19])
                       for c in json.loads(commits.read_text(encoding="utf-8")))
        if times:
            work += [("commits", len(times)), ("active", active_hours(times))]
    out += [("draft", start, m, v, [who], tools) for m, v in work]
    # the review in its parts, by the reviews' own times: the first and last by someone other than the claimant
    # before the merge; none, the pull request merged unreviewed, awaiting and revising take no time
    times = sorted(when(r["submitted_at"]) for r in reviews if r.get("submitted_at") and r.get("user")
                   and r["user"]["login"] != who and when(r["submitted_at"]) <= merged)
    first, last = (times[0], times[-1]) if times else (opened, opened)
    revise = [("turnaround", hours(first, last))]
    merge = [("turnaround", hours(last, merged))]
    if detail:
        revise += [("rounds", sum(r.get("state") == "CHANGES_REQUESTED" for r in reviews)),
                   ("comments", p.get("review_comments", 0))]
        merge += [("ci failures", sum(r.get("conclusion") == "failure" for r in runs))]
    first_by = sorted({r["user"]["login"] for r in reviews if r.get("user") and when(r.get("submitted_at")) == first}
                      - {who}) or reviewers
    merger = [p["merged_by"]["login"]] if p.get("merged_by") else reviewers
    if TWO:                                              # the review whole, as first built: one step, opened to merged
        out += [("review", opened, m, v, reviewers, []) for m, v in
                [("turnaround", hours(opened, merged))] + revise[1:] + merge[1:]]
        return out, True, pull["number"]
    out += [("await", opened, "turnaround", hours(opened, first), first_by, [])]
    out += [("revise", first, m, v, [who], tools) for m, v in revise]
    out += [("merge", last, m, v, merger, []) for m, v in merge]
    return out, True, pull["number"]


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
            records, delivered, pull = task(repo, issue, timeline, pulls, folder)
            if not records:
                dropped["never claimed, or claimed and neither delivered nor handed back"] += 1
                continue
            tasks.append((f"{PROJECT[repo]}-{issue['number']}", repo, issue, records, delivered,
                          parts(repo, folder, pull)))
    ids = numbered(sorted({a for *_, rs, _, _ in tasks for *_, agents, _ in rs for a in agents or []}), "a")
    vocabulary = {repo: {m for _, r, _, _, _, (ms, _) in tasks if r == repo for m in ms} for repo in REPOS}
    graphs = {repo: blueprint(repo) for repo in BLUEPRINTS}
    lemma_tools = set()
    selections, trace = {}, []
    for i, repo, issue, records, _, (modules, written) in tasks:
        used = [f"lemma:{PROJECT[repo]}:{u}" for u in lemmas_used(issue, graphs[repo])] if repo in graphs else []
        lemma_tools |= set(used)
        if not READ_BACK:                                # what the issue names, known when it is posted; the word
            modules, _ = named(issue, vocabulary[repo])  # "blueprint" is in most issues' template, so tells nothing,
            written = False                              # the node left to the delivery's reading
        children = [instance(i, "module", {"module": m}, key=f"module-{k}") for k, m in enumerate(modules)]
        children += [instance(i, "blueprint")] if written else []
        selections[i] = instance(i, "task", {"project": PROJECT[repo], "kind": kind_of(repo, issue),
                                             "size": size_of(issue)}, children)
        for step, t, metric, value, agents, tools in records:
            step = "work" if TWO and step == "draft" else step    # the first build's name for the draft
            named_tools = [tool.split()[0].lower() for tool in tools]
            if step in ("draft", "work"):                # the lemmas the proof draws on, its tools beside the prover
                named_tools += used
            trace.append(record(i, step, t, metric, value, [ids[a] for a in agents] if agents else None,
                                named_tools))
    print(f"{len(tasks)} tasks kept, {sum(d for *_, d, _ in tasks)} delivered; left out: {dict(dropped)}; "
          f"{len(ids)} agents")
    stages, products = (STAGES_TWO, PRODUCTS_TWO) if TWO else (STAGES, PRODUCTS)
    stage_ids = [s for s, *_ in stages]
    # the blueprint node only where the delivery is read back (READ_BACK): otherwise nothing known at posting selects it
    spec = (SPECIFICATION[0], SPECIFICATION[1], stage_ids, SPECIFICATION[3],
            [(c[0], c[1], stage_ids) + c[3:] for c in SPECIFICATION[4] if READ_BACK or c[0] != "blueprint"])
    build(DATASET_ID, chain(stages, products, METRICS), specification(spec), selections, trace,
          lambda a: f"Contributor {a[1:]}", tools=[{"id": k, "name": v} for k, v in TOOLS.items()]
          + [{"id": t, "name": f"Lemma {t.split(':', 2)[2]} ({t.split(':')[1]})"} for t in sorted(lemma_tools)],
          records=records_as("start", "turnaround", 1))


if __name__ == "__main__":
    if sys.argv[1:2] in (["fetch"], ["pulls"]):
        token = (SOURCE / "github-token.txt").read_text(encoding="utf-8").strip()
        for repo in (sys.argv[2:3] or REPOS):
            (fetch if sys.argv[1] == "fetch" else fetch_pulls)(repo, token)
    elif sys.argv[1:2] in (["files"], ["commits"]):     # a token's file, read, never printed
        (fetch_files if sys.argv[1] == "files" else fetch_commits)(
            (DATA.parent / sys.argv[2]).read_text(encoding="utf-8").strip())
    elif sys.argv[1:2] == ["public"]:                   # with a classic token's file, read, never printed
        fetch_public((DATA.parent / sys.argv[2]).read_text(encoding="utf-8").strip() if sys.argv[2:3] else None)
    elif not sys.argv[1:] or sys.argv[1:] in (["two"], ["delivered"]):
        TWO, READ_BACK = sys.argv[1:] == ["two"], sys.argv[1:] == ["delivered"]
        derive()
    else:
        sys.exit(__doc__)
