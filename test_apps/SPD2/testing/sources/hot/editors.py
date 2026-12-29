"""The tool a mapper used, and how the mapping went (HOT): OpenStreetMap records the editor each changeset was made with
(its created_by tag: iD, JOSM, Rapid), and the Tasking Manager when each task was locked for mapping, by whom and for
how long. A lock's editor is that of the mapper's changesets for the project (its hashtag in the comment) closed
between the lock's start and an hour after it ended.

For each task's first mapping pass (the locks before it was first marked mapped), by the editor its mapper used:

   speed       hours locked per km2 of the task, compared within each mapper who mapped at least MIN tasks with each
               of two editors: the median log ratio across mappers, how many were quicker with each, a sign test
   validation  the share of the task's first validations that invalidated it, within the same mappers

The same mapper on both tools, so who they are, and how practised, is held; the tasks they took with each are not
assigned at random.

   py -m testing.sources.hot.editors fetch     fetch each mapper's changesets into data/hot/source/changesets/ (OSM API)
   py -m testing.sources.hot.editors           writes data/hot/prospectingclaude/editors.txt"""

import json
import math
import statistics as st
import sys
from datetime import datetime, timedelta
from urllib.parse import urlencode

from importers.common import fetch_json
from importers.import_hot import SOURCE, area, held
from simulation import results

OSM = "https://api.openstreetmap.org/api/0.6/changesets.json"
CACHE = SOURCE / "changesets"
MIN = 3
AFTER = timedelta(hours=1)


def when(text):
    return datetime.fromisoformat(text.replace("Z", "+00:00"))


def first_passes(d):
    """{task: {"locks": [(user, start, end)], "outcome": VALIDATED or INVALIDATED or None, "area": km2}}"""
    outline = {f["properties"]["taskId"]: f["geometry"] for f in d["tasks"]["features"]}
    by = {}
    for h in d["activity"]:
        by.setdefault(h["taskId"], []).append(h)
    out = {}
    for task, hs in by.items():
        locks, mapped, outcome = [], False, None
        for h in sorted(hs, key=lambda h: h["actionDate"]):
            if not mapped and h["action"] == "LOCKED_FOR_MAPPING" and h["actionText"]:
                start = when(h["actionDate"])
                locks.append((h["actionBy"], start, start + timedelta(hours=held(h["actionText"]))))
            elif h["action"] == "STATE_CHANGE" and h["actionText"] == "MAPPED" and not mapped:
                mapped = True
            elif mapped and h["action"] == "STATE_CHANGE" and h["actionText"] in ("VALIDATED", "INVALIDATED"):
                outcome = h["actionText"]
                break
        if mapped and locks and task in outline:
            out[task] = {"locks": locks, "outcome": outcome, "area": area(outline[task])}
    return out


def changesets(user, start, end, depth=0):
    """The user's changesets closed after start and created before end, the window halved where the API's 100 are
       reached."""
    q = urlencode({"display_name": user, "time": f"{start.isoformat()},{end.isoformat()}"})
    got = fetch_json(f"{OSM}?{q}")
    if got is None:
        return []
    cs = got.get("changesets", [])
    if len(cs) >= 100 and depth < 12:
        mid = start + (end - start) / 2
        return changesets(user, start, mid, depth + 1) + changesets(user, mid, end, depth + 1)
    return [{"id": c["id"], "created": c.get("created_at"), "closed": c.get("closed_at"),
             "editor": c.get("tags", {}).get("created_by", ""), "comment": c.get("tags", {}).get("comment", "")}
            for c in cs]


def fetch():
    CACHE.mkdir(exist_ok=True)
    for path in sorted(SOURCE.glob("*.json"), key=lambda p: int(p.stem)):
        out = CACHE / path.name
        have = json.loads(out.read_text(encoding="utf-8")) if out.is_file() else {}
        d = json.loads(path.read_text(encoding="utf-8"))
        spans = {}
        for t in first_passes(d).values():
            for user, start, end in t["locks"]:
                lo, hi = spans.get(user, (start, end))
                spans[user] = (min(lo, start), max(hi, end))
        for k, (user, (lo, hi)) in enumerate(sorted(spans.items())):
            if user in have:
                continue
            have[user] = changesets(user, lo - AFTER, hi + AFTER)
            if k % 25 == 0:
                out.write_text(json.dumps(have), encoding="utf-8")
                print(f"  {path.stem}: {k + 1} of {len(spans)} mappers", flush=True)
        out.write_text(json.dumps(have), encoding="utf-8")


def editor(name):
    n = name.lower()
    return "iD" if n.startswith("id") else "JOSM" if n.startswith("josm") else "Rapid" if n.startswith("rapid") else None


def main():
    rows = []                                    # (mapper, editor, hours per km2, invalidated or None)
    unmatched = 0
    for path in sorted(SOURCE.glob("*.json"), key=lambda p: int(p.stem)):
        d = json.loads(path.read_text(encoding="utf-8"))
        tag = f"hotosm-project-{path.stem}"
        cs = json.loads((CACHE / path.name).read_text(encoding="utf-8"))
        for t in first_passes(d).values():
            users = {u for u, _, _ in t["locks"]}
            if len(users) != 1:
                continue                         # one mapper's pass only
            user = users.pop()
            eds = []
            for _, start, end in t["locks"]:
                for c in cs.get(user, []):
                    if tag in c["comment"] and c["closed"] and start <= when(c["closed"]) <= end + AFTER:
                        eds.append(editor(c["editor"]))
            eds = [e for e in eds if e]
            if not eds or t["area"] <= 0:
                unmatched += 1
                continue
            e = max(set(eds), key=eds.count)
            hours = sum((b - a).total_seconds() / 3600 for _, a, b in t["locks"])
            rows.append((user, e, hours / t["area"], None if t["outcome"] is None else t["outcome"] == "INVALIDATED"))
    lines = []
    say = lambda s="": (print(s, flush=True), lines.append(s))
    count = {}
    for _, e, _, _ in rows:
        count[e] = count.get(e, 0) + 1
    say(f"HOT, the editor behind each task's first mapping pass: {len(rows)} tasks matched to an editor "
        f"({', '.join(f'{e} {n}' for e, n in sorted(count.items()))}), {unmatched} not matched")
    for a, b in (("iD", "JOSM"), ("iD", "Rapid"), ("JOSM", "Rapid")):
        by = {}
        for u, e, x, inv in rows:
            if e in (a, b):
                by.setdefault(u, {a: [], b: []})[e].append((x, inv))
        both = {u: v for u, v in by.items() if len(v[a]) >= MIN and len(v[b]) >= MIN}
        if not both:
            say(f"  {a} against {b}: no mapper with {MIN}+ tasks on each")
            continue
        ratios = [math.log(st.median(x for x, _ in v[b]) / st.median(x for x, _ in v[a])) for v in both.values()]
        quicker_b = sum(r < 0 for r in ratios)
        n = len(ratios)
        p = min(1.0, 2 * sum(math.comb(n, k) for k in range(min(quicker_b, n - quicker_b) + 1)) / 2 ** n)
        share = lambda xs: sum(1 for _, i in xs if i) / max(1, sum(1 for _, i in xs if i is not None))
        inv = [(share(v[a]), share(v[b])) for v in both.values()]
        say(f"  {a} against {b}, {n} mappers with {MIN}+ tasks on each: hours per km2 with {b} {math.exp(st.median(ratios)):.2f} "
            f"times {a}'s (median across mappers); quicker with {b} {quicker_b}, with {a} {n - quicker_b}, sign test "
            f"p {p:.3f}; invalidated {st.mean(x for x, _ in inv):.0%} with {a}, {st.mean(y for _, y in inv):.0%} with {b}")
    (results("hot") / "editors.txt").write_text("\n".join(lines) + "\n", encoding="utf-8")


if __name__ == "__main__":
    fetch() if len(sys.argv) > 1 and sys.argv[1] == "fetch" else main()
