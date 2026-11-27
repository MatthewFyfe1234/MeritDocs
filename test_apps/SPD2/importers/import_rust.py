"""Rust's issues open to newcomers or mentored: in rust-lang/rust anyone takes an issue by commenting "@rustbot claim"
   (the bot assigning it, or a team member assigning someone with "@rustbot assign"), hands it back with "@rustbot
   release-assignment", and delivers it as a pull request reviewed and merged by the team. Each issue's history,
   time-stamped by GitHub, is a contract offered, self-selected or assigned, executed, reviewed and delivered.

   LABELS      the cut: closed issues labelled E-easy, E-mentor or E-help-wanted (about 3,500)

   Only fetching so far: the issues, every issue's timeline (claims, assignments, releases, the cross-referenced pull
   requests, closing), and each merged pull request a timeline cross-references, its details and reviews, saved as
   GitHub gives them under data/rust/source/rust-lang__rust/. The token (data/rust/source/github-token.txt, a classic
   token with no scopes: a fine-grained one hides cross-references) is read, never printed or written elsewhere; the
   source folder is not committed.

   py -m importers.import_rust fetch     the issues and their timelines, then the pull requests; resumes, files
                                         already saved kept"""

import json
import sys
import time
import urllib.error

from business import DATA
from importers.import_etp import API, every_page, get

DATASET_ID = "rust"
SOURCE = DATA / DATASET_ID / "source"
REPO = "rust-lang/rust"
LABELS = ["E-easy", "E-mentor", "E-help-wanted"]


def bar(k, n, start, what):
    if k % max(1, n // 20) == 0 or k == n:
        print(f"  [{k * 10 // n * '#'}{(10 - k * 10 // n) * '-'}] {k} of {n} {what}, {(time.time() - start) / 60:.0f} min",
              flush=True)


def fetch(token):
    folder = SOURCE / REPO.replace("/", "__")
    (folder / "timelines").mkdir(parents=True, exist_ok=True)
    (folder / "pulls").mkdir(exist_ok=True)
    path = folder / "issues.json"
    if path.exists():
        issues = json.loads(path.read_text(encoding="utf-8"))
    else:
        found = {}
        for label in LABELS:
            print(f"{REPO}: closed issues labelled {label}", flush=True)
            for x in every_page(f"{API}/repos/{REPO}/issues?state=closed&labels={label}&per_page=100", token):
                if "pull_request" not in x:
                    found[x["number"]] = x
        issues = sorted(found.values(), key=lambda x: x["number"])
        path.write_text(json.dumps(issues, indent=1), encoding="utf-8")
    print(f"{REPO}: {len(issues)} issues; timelines", flush=True)
    start = time.time()
    for k, x in enumerate(issues, 1):
        p = folder / "timelines" / f"{x['number']}.json"
        if not p.exists():
            p.write_text(json.dumps(every_page(f"{API}/repos/{REPO}/issues/{x['number']}/timeline?per_page=100",
                                               token), indent=1), encoding="utf-8")
        bar(k, len(issues), start, "timelines")
    pulls = sorted({e["source"]["issue"]["number"]
                    for x in issues for e in json.loads((folder / "timelines" / f"{x['number']}.json")
                                                        .read_text(encoding="utf-8"))
                    if e.get("event") == "cross-referenced" and "pull_request" in (e.get("source") or {}).get("issue", {})
                    and ((e["source"]["issue"].get("pull_request") or {}).get("merged_at"))
                    # in this repository: a cross-reference from another (cargo, a fork) has another's numbers
                    and (e["source"]["issue"].get("repository_url") or "").endswith(f"/repos/{REPO}")})
    print(f"{REPO}: {len(pulls)} merged pull requests cross-referenced; details and reviews", flush=True)
    start = time.time()
    for k, n in enumerate(pulls, 1):
        p = folder / "pulls" / f"{n}.json"
        if not p.exists():
            try:
                pull, _ = get(f"{API}/repos/{REPO}/pulls/{n}", token)
                reviews = every_page(f"{API}/repos/{REPO}/pulls/{n}/reviews?per_page=100", token)
            except urllib.error.HTTPError as e:      # gone: saved empty, so it is not asked for again
                if e.code not in (404, 410):
                    raise
                pull, reviews = {}, []
            p.write_text(json.dumps({"pull": pull, "reviews": reviews}, indent=1), encoding="utf-8")
        bar(k, len(pulls), start, "pull requests")
    print(f"{REPO}: done", flush=True)


if __name__ == "__main__":
    if sys.argv[1:2] != ["fetch"]:
        sys.exit(__doc__)
    fetch((SOURCE / "github-token.txt").read_text(encoding="utf-8").strip())
