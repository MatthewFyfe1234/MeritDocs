"""Tools and conditions around the work (2026-12-29, data/llm/llm-training/SNN.md 93 and 94, data/llm/modded-nanogpt/SNN.md
12; data/llm/CLAIMS.md 47, 52 and
54), read from the sources directly, no forecast:

   libraries   the training library a leaderboard fine-tune's card names (unsloth, axolotl, trl, peft, LLaMA-Factory,
               AutoTrain) as the tool of its step: the libraries' median IFEval change over the base, their spread
               against the spread with the libraries shuffled among the same models (SNN.md 93)
   base_age    a leaderboard fine-tune's change over its base against the base's age when the fine-tune was
               submitted (the hub's statistics' creation date), by rank, each score (SNN.md 94)
   pressure    the speedrun's accepted records: the days since the record before against the share of the time it
               cut, by rank (modded-nanogpt SNN.md 12)
   association the speedrun's closed pull requests, accepted or not, by whether the author had one merged before
               (modded-nanogpt SNN.md 13; data/llm/CLAIMS.md 45)

Pass marks, fixed before their runs, in SNN.md with each.

   py -m testing.forecasting.conditions <mode>     writes data/llm/<dataset>/prospectingclaude/conditions-<mode>.txt"""

import json
import random
import statistics as st
import sys
from collections import defaultdict
from datetime import datetime

from business import DATA, dataset_dir
from simulation.scoring import interval, median, spearman
from testing.forecasting.hub_agents import HUB, SCORES, SOURCE, contents, tunes

LIBRARIES = {"unsloth": "unsloth", "axolotl": "axolotl", "trl": "trl", "peft": "peft",
             "llama-factory": "LLaMA-Factory", "llamafactory": "LLaMA-Factory", "autotrain": "AutoTrain"}


def card(name):
    path = SOURCE / "hub" / (name.replace("/", "__") + ".md")
    return path.read_text(encoding="utf-8", errors="replace").lower() if path.is_file() else None


def libraries():
    import re
    rows = []
    for r, change in tunes(contents()):
        text = card(r["fullname"])
        if text is None or "IFEval" not in change:
            continue
        named = {v for k, v in LIBRARIES.items() if re.search(r"\b" + re.escape(k) + r"\b", text)}
        for lib in named:
            rows.append((lib, change["IFEval"]))
    counts = defaultdict(int)
    for lib, _ in rows:
        counts[lib] += 1
    rows = [(lib, c) for lib, c in rows if counts[lib] >= 10]
    if len({lib for lib, _ in rows}) < 2:
        print(f"{len(rows)} fine-tunes naming a library with 10 or more, too few libraries")
        return
    spread = lambda rs: (lambda m: max(m) - min(m))([median([c for l, c in rs if l == lib]) for lib in {l for l, _ in rs}])
    actual = spread(rows)
    rng = random.Random(0)
    labels = [lib for lib, _ in rows]
    shuffled = []
    for _ in range(1000):
        rng.shuffle(labels)
        shuffled.append(spread(list(zip(labels, [c for _, c in rows]))))
    above = sum(actual > s for s in shuffled) / len(shuffled)
    print(f"{len(rows)} fine-tunes naming a library (a model naming two counts in each): " + "; ".join(
        f"{lib} {median([c for l, c in rows if l == lib]):+.2f} (n {counts[lib]})" for lib in sorted({l for l, _ in rows})))
    print(f"  the libraries' medians spread {actual:.2f} points, above {above:.0%} of 1,000 shuffles (median "
          f"{st.median(shuffled):.2f})")
    print(f"  pass mark above 95% of the shuffles: {'passed' if above >= 0.95 else 'not passed'}")


def base_age():
    import polars as pl
    cases = tunes(contents())
    first = contents()
    names = {(r.get("Base Model") or "").strip() for r, _ in cases}
    made = {i.lower(): t for i, t in pl.scan_parquet(HUB).select(["id", "createdAt"]).filter(
        pl.col("id").is_in(list(names))).collect().iter_rows()}
    passed = False
    for s in SCORES:
        pairs = []
        for r, change in cases:
            base, when = (r.get("Base Model") or "").strip().lower(), r.get("Submission Date")
            if s in change and base in made and when:
                age = (datetime.strptime(when[:10], "%Y-%m-%d") - made[base]).days
                if age >= 0:
                    pairs.append((age, change[s]))
        if len(pairs) < 20:
            print(f"  {s}: {len(pairs)} fine-tunes, too few")
            continue
        rho = lambda ps: spearman([a for a, _ in ps], [c for _, c in ps])
        ci = interval(pairs, rho)
        clear = ci[0] > 0 or ci[1] < 0
        passed |= clear and s == "IFEval"
        print(f"  {s} (n {len(pairs)}): the base's age in days against the change, rank correlation {rho(pairs):+.2f} "
              f"({ci[0]:+.2f} to {ci[1]:+.2f}); a median age of {median([a for a, _ in pairs]):.0f} days")
    print(f"pass mark on IFEval, its interval clear of zero: {'passed' if passed else 'not passed'}")


def association():
    """The speedrun's closed pull requests, accepted (merged) or not, by whether the author had one merged before it was
       opened: GitHub's author association is as of the download, so a merge makes its author a contributor by
       construction, and is not read."""
    from importers.import_modded_nanogpt import PRS
    pulls = sorted(json.loads((PRS / "pulls.json").read_text(encoding="utf-8")), key=lambda p: p["created_at"])
    merged_at = defaultdict(list)
    for p in pulls:
        if p["merged_at"]:
            merged_at[(p.get("user") or {}).get("login")].append(p["merged_at"])
    rows = []
    for p in pulls:
        if p.get("state") != "closed":
            continue
        who = (p.get("user") or {}).get("login")
        before = any(t < p["created_at"] for t in merged_at.get(who, ()))
        rows.append((before, p["merged_at"] is not None))
    share = lambda rs, side: (lambda v: sum(v) / len(v) if v else 0.0)([m for b, m in rs if b == side])
    diff = lambda rs: share(rs, True) - share(rs, False)
    ci = interval(rows, diff)
    print(f"{len(rows)} closed pull requests: by authors with one merged before {sum(b for b, _ in rows)}, accepted "
          f"{share(rows, True):.2f}; by the rest {sum(not b for b, _ in rows)}, accepted {share(rows, False):.2f}; "
          f"less {diff(rows):+.2f} ({ci[0]:+.2f} to {ci[1]:+.2f})")
    print(f"  pass mark above zero, its interval above: {'passed' if ci[0] > 0 else 'not passed'}")


def pressure():
    folder = dataset_dir("modded-nanogpt")
    trace = json.loads((folder / "trace.json").read_text(encoding="utf-8"))
    accepted = {r["project"]: r["time"] for r in trace if r["step"] == "review" and r["metric"] == "accepted"
                and r["value"] == "yes"}
    minutes = defaultdict(list)
    for r in trace:
        if r["step"] == "train" and r["metric"] == "minutes" and r["project"] in accepted:
            minutes[r["project"]].append(r["value"])
    records = sorted((accepted[p], st.median(v)) for p, v in minutes.items())
    pairs = []
    for (t0, m0), (t1, m1) in zip(records, records[1:]):
        gap = (datetime.fromisoformat(t1) - datetime.fromisoformat(t0)).days
        pairs.append((gap, (m0 - m1) / m0))
    rho = lambda ps: spearman([g for g, _ in ps], [c for _, c in ps])
    ci = interval(pairs, rho)
    print(f"{len(records)} accepted records with their training's minutes: the days since the record before against "
          f"the share of the time cut, rank correlation {rho(pairs):+.2f} ({ci[0]:+.2f} to {ci[1]:+.2f}); a median gap "
          f"of {median([g for g, _ in pairs]):.0f} days, a median cut of {median([c for _, c in pairs]):.1%}")
    print(f"  pass mark above zero, its interval above: {'passed' if ci[0] > 0 else 'not passed'}")


MODES = {"libraries": (libraries, "llm-training"), "base_age": (base_age, "llm-training"),
         "pressure": (pressure, "modded-nanogpt"), "association": (association, "modded-nanogpt")}

if __name__ == "__main__":
    import contextlib
    import io
    from simulation import results
    from simulation.prospecting import Tee
    run, dataset = MODES[sys.argv[1]]
    out = io.StringIO()
    with contextlib.redirect_stdout(Tee(sys.__stdout__, out)):
        run()
    (results(dataset) / f"conditions-{sys.argv[1]}.txt").write_text(out.getvalue(), encoding="utf-8")
