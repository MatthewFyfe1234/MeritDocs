"""The record guiding others (2026-12-29, data/llm/llm-training/SNN.md 95 to 97; data/llm/CLAIMS.md 56, 57 and 62):
whether what the leaderboard records about a model bears on what others do with it after, the hub's statistics giving
each model's children (models made from it, any relation) and when each was made.

   uptake      a leaderboard model's children against its average score's rank within its submission month and size
               band, by rank (SNN.md 95)
   stigmergy   the models of the saved IFEval run: whether a model scored above its forecast (r 0.5) has a child made
               within 30 days of its first result file more often than one below (SNN.md 96)
   targets     UGI's models with their own and every base's leaderboard and NatInt scores: the change over the bases
               on the leaderboard's average against on NatInt, by rank, whether a gain on the leaderboard is a gain
               the other measure sees (SNN.md 97)
   posted      children in the weeks after the leaderboard bot posted a model's scores to its card against before,
               less like models not yet posted over the same days (SNN.md 113; see posted)

Pass marks, fixed before their runs, in SNN.md with each.

   py -m testing.forecasting.record_guides <mode>     writes data/llm/llm-training/prospectingclaude/record-guides-<mode>.txt"""

import glob
import json
import math
import sys
from collections import defaultdict
from datetime import datetime, timedelta

import polars as pl

from business import dataset_dir
from importers.common import numbered
from simulation import saved_runs
from simulation.scoring import interval, median, spearman
from testing.forecasting.hub_agents import HUB, SCORES, SOURCE

BOARD = SOURCE / "open-llm-leaderboard-contents.jsonl"
WEEKS = 8                                                # either side of the card's posting (posted)


def board():
    """{fullname: row}, each model's earliest submission, in the order llm-training numbers them."""
    rows = [json.loads(line) for line in BOARD.open(encoding="utf-8")]
    first = {}
    for r in sorted(rows, key=lambda r: r.get("Submission Date") or "9999"):
        if r.get("Submission Date") and r["fullname"] not in first:
            first[r["fullname"]] = r
    return first


def children(names):
    """{model: [when each child was made]} from the hub's statistics."""
    f = pl.scan_parquet(HUB).select([
        "createdAt", pl.col("baseModels").struct.field("models").alias("models")]).filter(pl.col("models").is_not_null())
    f = f.explode("models").with_columns(pl.col("models").struct.field("id").alias("base")).filter(
        pl.col("base").is_in(list(names)))
    out = defaultdict(list)
    for when, _, base in f.collect().iter_rows():
        out[base].append(when)
    return out


def band(p):
    return "?" if not isinstance(p, (int, float)) else "<3" if p < 3 else "<10" if p < 10 else "<40" if p < 40 else "40+"


def uptake():
    first = board()
    kids = children(first)
    cells = defaultdict(list)
    for name, r in first.items():
        if isinstance(r.get("Average ⬆️"), (int, float)):
            cells[(r["Submission Date"][:7], band(r.get("#Params (B)")))].append((r["Average ⬆️"], name))
    pairs = []
    for rows in cells.values():
        if len(rows) < 5:
            continue
        rows.sort()
        for k, (_, name) in enumerate(rows):
            pairs.append((k / (len(rows) - 1), math.log1p(len(kids.get(name, ())))))
    rho = lambda ps: spearman([a for a, _ in ps], [b for _, b in ps])
    ci = interval(pairs, rho)
    print(f"{len(pairs)} leaderboard models in cells of month and size of 5 or more, {sum(b > 0 for _, b in pairs)} "
          f"with a child: the score's rank in its cell against the children, {rho(pairs):+.2f} ({ci[0]:+.2f} to "
          f"{ci[1]:+.2f})")
    print(f"  pass mark above zero, its interval above: {'passed' if ci[0] > 0 else 'not passed'}")


def stigmergy(within=False):
    """within (SNN.md 98): the difference taken within each quarter of the actual score, weighted by the quarter's
       models, so a score above the forecast is not read for a high score."""
    first = board()
    ids = numbered(first, "hub-m")
    name_of = {v: k for k, v in ids.items()}
    saved = saved_runs("llm-training", ["descriptors-on-IFEval.json"])["descriptors-on-IFEval.json"]
    posted = {}
    for f in glob.glob(str(SOURCE / "leaderboard-results" / "*" / "*" / "*.json")):
        parts = f.replace("\\", "/").split("/")
        stamp = parts[-1].removeprefix("results_").removesuffix(".json")[:19]
        try:
            when = datetime.strptime(stamp, "%Y-%m-%dT%H-%M-%S")
        except ValueError:
            continue
        key = f"{parts[-3]}/{parts[-2]}"
        posted[key] = min(posted.get(key, when), when)
    rows = []
    for p in saved["projects"]:
        name = name_of.get(p["project"])
        f = p["model"].get("0.5")
        if name and f is not None and isinstance(p["actual"], (int, float)) and name in posted:
            rows.append((name, p["actual"] > f, p["actual"]))
    kids = children({n for n, _, _ in rows})
    cuts = sorted(a for _, _, a in rows)
    quarter = lambda a: sum(a > cuts[k * len(cuts) // 4] for k in (1, 2, 3))
    got = [(above, any(posted[n] <= w < posted[n] + timedelta(days=30) for w in kids.get(n, ())), quarter(a))
           for n, above, a in rows]
    share = lambda rs, side: (lambda v: sum(v) / len(v) if v else 0.0)([k for a, k, _ in rs if a == side])

    def diff(rs):
        if not within:
            return share(rs, True) - share(rs, False)
        total, weight = 0.0, 0
        for q in range(4):
            part = [r for r in rs if r[2] == q]
            if any(r[0] for r in part) and not all(r[0] for r in part):
                total += len(part) * (share(part, True) - share(part, False))
                weight += len(part)
        return total / weight if weight else None
    if within:
        print("within quarters of the actual IFEval: " + "; ".join(
            f"quarter {q + 1} above {share([r for r in got if r[2] == q], True):.2f}, below "
            f"{share([r for r in got if r[2] == q], False):.2f}" for q in range(4)))
    ci = interval(got, diff)
    print(f"{len(got)} models of the saved IFEval run with a result file, {sum(a for a, _, _ in got)} above their "
          f"forecast: a child within 30 days of the score, above {share(got, True):.2f}, below {share(got, False):.2f}; "
          f"less {diff(got):+.2f} ({ci[0]:+.2f} to {ci[1]:+.2f})")
    print(f"  pass mark above zero, its interval above: {'passed' if ci[0] > 0 else 'not passed'}")


def targets():
    selections = json.loads((dataset_dir("ugi") / "selections.json").read_text(encoding="utf-8"))
    nat, board = {}, {}                                  # the model's own leaderboard scores, in its trace (2026-12-30;
    for r in json.loads((dataset_dir("ugi") / "trace.json").read_text(encoding="utf-8")):    # before, descriptors)
        if r["metric"] == "NatInt":
            nat.setdefault(r["project"], r["value"])
        elif r["metric"].startswith("leaderboard "):
            board.setdefault(r["project"], {})[r["metric"]] = r["value"]
    lb = lambda v: [v.get(f"leaderboard {s}") for s in SCORES]
    pairs = []
    for i, s in selections.items():
        bases = [c["values"] for c in s["children"] if c["node"] == "base"]
        own = lb(board.get(i, {}))
        if i not in nat or not bases or None in own:
            continue
        if any(None in lb(b) or b.get("NatInt") is None for b in bases):
            continue
        d_lb = sum(own) / 6 - sum(sum(lb(b)) / 6 for b in bases) / len(bases)
        d_nat = nat[i] - sum(b["NatInt"] for b in bases) / len(bases)
        pairs.append((d_lb, d_nat))
    if len(pairs) < 20:
        print(f"{len(pairs)} models on UGI with their own and every base's leaderboard and NatInt scores, too few")
        return
    rho = lambda ps: spearman([a for a, _ in ps], [b for _, b in ps])
    ci = interval(pairs, rho)
    print(f"{len(pairs)} models on UGI with their own and every base's leaderboard and NatInt scores: the change on the "
          f"leaderboard's average against on NatInt, {rho(pairs):+.2f} ({ci[0]:+.2f} to {ci[1]:+.2f}); median changes "
          f"{median([a for a, _ in pairs]):+.2f} and {median([b for _, b in pairs]):+.2f} points")
    print(f"  pass mark above zero, its interval above: {'passed' if ci[0] > 0 else 'not passed'}")


def card_posted():
    """({fullname: when the leaderboard bot's "Adding Evaluation Results" commit reached the model's card, the
       earliest}, the fullnames whose commits are held), from source/hub/*.commits.json."""
    when, held = {}, set()
    for f in glob.glob(str(SOURCE / "hub" / "*.commits.json")):
        stem = f.replace("\\", "/").split("/")[-1].removesuffix(".commits.json")
        name = stem.replace("__", "/", 1)
        commits = json.loads(open(f, encoding="utf-8").read())
        if not commits:                                  # null where the history was not fetched: not held
            continue
        held.add(name)
        for c in commits:
            if (c.get("title") or "").startswith("Adding Evaluation Results") and c.get("date"):
                t = naive(datetime.fromisoformat(c["date"].replace("Z", "+00:00")))
                when[name] = min(when.get(name, t), t)
    return when, held


def naive(t):
    return t.replace(tzinfo=None) if t.tzinfo else t


def posted(weeks=WEEKS):
    """Stigmergy before and after the score was posted (2026-12-30, a review: 96 and 98 found children come sooner
       to well-scored models, and that it is the score; neither shows that publishing the score drew the builders).
       For each leaderboard model whose card gained the bot's evaluation results, its children made in the weeks
       before that commit and in as many after, both windows within its life on the hub and the hub's records; against
       like models (uploaded the same month, in the same quarter of that month's average scores) with commits held
       whose card was not yet posted by the end of the after window, counted over the same days. Each model's log
       ratio of after to before (each count plus one) less its like models' median; the median over the models,
       with its interval, over those with any child in either window. Pass mark, fixed before the run: the median
       above zero, its interval above zero."""
    first = board()
    when, held = card_posted()
    kids = children(set(first))
    end = naive(pl.scan_parquet(HUB).select(pl.col("createdAt").max()).collect().item())
    W = timedelta(weeks=weeks)
    made, cell = {}, {}
    months = defaultdict(list)
    for n, r in first.items():
        up = r.get("Upload To Hub Date")
        if up and isinstance(r.get("Average ⬆️"), (int, float)):
            made[n] = datetime.fromisoformat(up[:10])
            months[up[:7]].append((r["Average ⬆️"], n))
    for m, rows in months.items():
        rows.sort()
        for k, (_, n) in enumerate(rows):
            cell[n] = (m, 4 * k // len(rows))
    like = defaultdict(list)
    for n, c in cell.items():
        if n in held:
            like[c].append(n)
    count = lambda n, a, b: sum(a <= naive(w) < b for w in kids.get(n, ()))
    ratio = lambda n, t: math.log((count(n, t, t + W) + 1) / (count(n, t - W, t) + 1))
    rows, sides, framed = [], 0, 0
    for n, t in when.items():
        if n not in cell or made[n] > t - W or t + W > end:
            continue
        framed += 1
        b, a = count(n, t - W, t), count(n, t, t + W)
        sides += a > 0 and b > 0
        if a + b == 0:
            continue
        others = [ratio(m, t) for m in like[cell[n]] if m != n and made[m] <= t - W
                  and (m not in when or when[m] >= t + W)]
        if others:
            rows.append(ratio(n, t) - median(others))
    print(f"{len(when)} leaderboard models with the bot's evaluation results on their card ({len(held)} with commits "
          f"held); {framed} with {weeks} weeks either side within their life and the hub's records, {sides} with "
          f"children on both sides; {len(rows)} with a child in either window and like models not yet posted")
    if len(rows) < 20:
        print("  too few")
        return
    ci = interval(rows, median)
    print(f"  children after the posting against before, less like models' over the same days, in log: median "
          f"{median(rows):+.3f} ({ci[0]:+.3f} to {ci[1]:+.3f}); above zero in {sum(d > 0 for d in rows) / len(rows):.2f}")
    print(f"  pass mark above zero, its interval above: {'passed' if ci[0] > 0 else 'not passed'}")


MODES = {"uptake": uptake, "stigmergy": stigmergy, "stigmergy_within": lambda: stigmergy(True), "targets": targets,
         "posted": posted}

if __name__ == "__main__":
    import contextlib
    import io
    from simulation import results
    from simulation.prospecting import Tee
    out = io.StringIO()
    with contextlib.redirect_stdout(Tee(sys.__stdout__, out)):
        MODES[sys.argv[1]]()
    (results("llm-training") / f"record-guides-{sys.argv[1]}.txt").write_text(out.getvalue(), encoding="utf-8")
