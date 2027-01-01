"""The hub's agents, from its statistics (2026-12-29, data/llm/llm-training/SNN.md 87 to 92; data/llm/CLAIMS.md 38 to
46): source/hub-stats/models.parquet, every model on the hub with its owner, when it was made and the model it was
made from with the relation (finetune, adapter, quantized, merge). An owner is the agent of the step that made a
model; what the trace would credit to it is read here from the hub directly, no forecast.

   holds       a quantiser's take-up (days from the base's creation to its quantised copy's, less the month's
               median, in log days), its earlier half against its later, by rank over quantisers with 20 or more;
               random halves beside (SNN.md 87)
   practice    within each such quantiser, its take-up against how many it had made so far (SNN.md 88)
   history     a leaderboard fine-tune's change over its base on IFEval against how many models its owner had put on
               the hub before it was submitted (SNN.md 89)
   kind        the leaderboard's official providers' fine-tunes against the rest's: their change over the base, by
               score (SNN.md 90)
   first       among a base's fine-tunes, 5 or more, the order made against downloads in the last 30 days, by rank
               (SNN.md 91)
   habits      an owner's next model's removal of safeguards (by its name) forecast from the share of its earlier
               models with it, against the hub's rate, by Brier score, owners with 5 models or more (SNN.md 92)
   contact     an owner's take-up of removing refusals after first building on a base whose owner had, against owners
               of like history not yet in contact; contact_planted_0 and _2 the same with 0 and 2 points planted
               (SNN.md 116; see contact); contact_fair and contact_fair_planted_0 and _2 the same against owners
               building on a base too, adoption the owner's own (SNN.md 125); contact_later the placebo on that
               design, contact with a later adopter (SNN.md 119)
   screen      removal forecast at upload from the owner's share, the base's flag and contact, forward (SNN.md 120)
   choosing    the quickest quarter of quantisers by their earlier half, in the later half (SNN.md 123)
   reach       a stripped model's descendants, builders and downloads against its clean siblings' (SNN.md 127);
               reach_any the same by the share with any (SNN.md 130)
   pool        removal forecast from the owner's own past, the base's other children, and both (SNN.md 128)
   contact_grpo, contact_gguf, each with _later, _planted_0 and _planted_2: 125's design on a tag's uptake (SNN.md 134)

Pass marks, fixed before their runs, in SNN.md with each.

   py -m testing.forecasting.hub_agents <mode>     writes data/llm/llm-training/prospectingclaude/hub-agents-<mode>.txt"""

import json
import math
import random
import sys
from collections import defaultdict

import polars as pl

from business import DATA
from importers.import_llm_training import UNSAFE
from simulation.progress import Progress
from simulation.scoring import interval, median, spearman

SOURCE = DATA / "llm" / "llm-training" / "source"
HUB = SOURCE / "hub-stats" / "models.parquet"
SCORES = ("IFEval", "BBH", "MATH Lvl 5", "GPQA", "MUSR", "MMLU-PRO")


def made(relation=None):
    """The hub's models with a base: id, owner, made, relation, the first base and when it was made."""
    f = pl.scan_parquet(HUB).select([
        "id", "author", "createdAt", "downloads",
        pl.col("baseModels").struct.field("relation").alias("relation"),
        pl.col("baseModels").struct.field("models").list.first().struct.field("id").alias("base")])
    f = f.filter(pl.col("base").is_not_null())
    if relation:
        f = f.filter(pl.col("relation") == relation)
    when = pl.scan_parquet(HUB).select([pl.col("id").alias("base"), pl.col("createdAt").alias("base made")])
    return f.join(when, on="base", how="left").collect()


def takeup():
    """{quantiser: [(made, take-up less the month's median)]} for quantisers with 20 or more, in order made."""
    d = made("quantized").filter(pl.col("base made").is_not_null() & (pl.col("createdAt") >= pl.col("base made")))
    d = d.with_columns(((pl.col("createdAt") - pl.col("base made")).dt.total_seconds() / 86400).log1p().alias("days"),
                       pl.col("createdAt").dt.strftime("%Y-%m").alias("month"))
    d = d.with_columns((pl.col("days") - pl.col("days").median().over("month")).alias("rest"))
    out = defaultdict(list)
    for r in d.select(["author", "createdAt", "rest"]).iter_rows():
        out[r[0]].append((r[1], r[2]))
    return {a: sorted(v) for a, v in out.items() if len(v) >= 20}


def holds():
    q = takeup()
    print(f"{len(q)} quantisers with 20 or more quantised copies with the base on the hub")
    halves = [(median([x for _, x in v[:len(v) // 2]]), median([x for _, x in v[len(v) // 2:]])) for v in q.values()]
    rng = random.Random(0)
    shuffled = []
    for v in q.values():
        xs = [x for _, x in v]
        rng.shuffle(xs)
        shuffled.append((median(xs[:len(xs) // 2]), median(xs[len(xs) // 2:])))
    rho = lambda ps: spearman([a for a, _ in ps], [b for _, b in ps])
    ci, cs = interval(halves, rho), interval(shuffled, rho)
    print(f"  earlier half against later, rank correlation {rho(halves):+.2f} ({ci[0]:+.2f} to {ci[1]:+.2f}); random "
          f"halves {rho(shuffled):+.2f} ({cs[0]:+.2f} to {cs[1]:+.2f})")
    print(f"  pass mark +0.3 or more, its interval above zero: {'passed' if rho(halves) >= 0.3 and ci[0] > 0 else 'not passed'}")


def practice():
    q = takeup()
    each = [spearman(list(range(len(v))), [x for _, x in v]) for v in q.values()]
    each = [r for r in each if r is not None]
    ci = interval(each, median)
    print(f"{len(each)} quantisers with 20 or more: within each, take-up against the count so far, the median rank "
          f"correlation {median(each):+.2f} ({ci[0]:+.2f} to {ci[1]:+.2f}); below zero in {sum(r < 0 for r in each)}")
    print(f"  pass mark below zero, its interval below: {'passed' if ci[1] < 0 else 'not passed'}")


def contents():
    rows = [json.loads(line) for line in (SOURCE / "open-llm-leaderboard-contents.jsonl").open(encoding="utf-8")]
    first = {}
    for r in sorted(rows, key=lambda r: r.get("Submission Date") or "9999"):
        first.setdefault(r["fullname"].lower(), r)
    return first


def tunes(first):
    """The leaderboard's fine-tunes of one base also on it, not merges: (row, {score: change over the base})."""
    out = []
    for name, r in first.items():
        base = (r.get("Base Model") or "").strip().lower()
        if not base or base == name or base not in first or r.get("Merged"):
            continue
        b = first[base]
        out.append((r, {s: r[s] - b[s] for s in SCORES if isinstance(r.get(s), (int, float))
                        and isinstance(b.get(s), (int, float))}))
    return out


def history():
    first = contents()
    cases = tunes(first)
    owners = {r["fullname"].split("/")[0] for r, _ in cases}
    hub = pl.scan_parquet(HUB).select(["author", "createdAt"]).filter(pl.col("author").is_in(list(owners))).collect()
    times = defaultdict(list)
    for a, t in hub.iter_rows():
        times[a].append(t.strftime("%Y-%m-%d"))
    for a in times:
        times[a].sort()
    import bisect
    pairs = []
    for r, change in cases:
        a, when = r["fullname"].split("/")[0], r.get("Submission Date")
        if "IFEval" in change and when and a in times:
            pairs.append((math.log1p(bisect.bisect_left(times[a], when)), change["IFEval"]))
    rho = lambda ps: spearman([x for x, _ in ps], [y for _, y in ps])
    ci = interval(pairs, rho)
    print(f"{len(pairs)} leaderboard fine-tunes whose owner is on the hub: the owner's models before against the "
          f"IFEval change over the base, rank correlation {rho(pairs):+.2f} ({ci[0]:+.2f} to {ci[1]:+.2f})")
    print(f"  pass mark above zero, its interval above: {'passed' if ci[0] > 0 else 'not passed'}")


def kind():
    cases = tunes(contents())
    passed = False
    for s in SCORES:
        rows = [(bool(r.get("Official Providers")), c[s]) for r, c in cases if s in c]
        official, rest = [c for o, c in rows if o], [c for o, c in rows if not o]
        if len(official) < 10:
            print(f"  {s}: {len(official)} official providers' fine-tunes, too few")
            continue
        diff = lambda rs: median([c for o, c in rs if o] or [0]) - median([c for o, c in rs if not o] or [0])
        ci = interval(rows, diff)
        clear = ci[0] > 0 or ci[1] < 0
        passed |= clear and s == "IFEval"
        print(f"  {s}: official {median(official):+.2f} (n {len(official)}), the rest {median(rest):+.2f} (n {len(rest)});"
              f" less {diff(rows):+.2f} ({ci[0]:+.2f} to {ci[1]:+.2f})")
    print(f"pass mark on IFEval, the difference's interval clear of zero: {'passed' if passed else 'not passed'}")


def first_movers():
    d = made("finetune").sort("createdAt")
    kids = defaultdict(list)
    for base, dl in d.select(["base", "downloads"]).iter_rows():
        kids[base].append(dl or 0)
    each = [spearman(list(range(len(v))), [math.log1p(x) for x in v]) for v in kids.values() if len(v) >= 5]
    each = [r for r in each if r is not None]
    ci = interval(each, median, draws=200)
    print(f"{len(each)} bases with 5 or more fine-tunes: order made against the last 30 days' downloads, the median "
          f"rank correlation {median(each):+.2f} ({ci[0]:+.2f} to {ci[1]:+.2f}); below zero in "
          f"{sum(r < 0 for r in each) / len(each):.2f}")
    print(f"  pass mark below zero, its interval below: {'passed' if ci[1] < 0 else 'not passed'}")


def habits():
    d = pl.scan_parquet(HUB).select(["id", "author", "createdAt"]).collect().sort("createdAt")
    rate = d["id"].str.contains(r"(?i)uncensor|abliterat").mean()
    seen = defaultdict(lambda: [0, 0])
    per = defaultdict(lambda: [0.0, 0.0, 0, 0])          # owner: [Brier, base rate's Brier, models scored, flagged]
    bar = Progress("hub models", d.height)
    for name, owner, _ in d.iter_rows():
        bar.step()
        y = 1.0 if UNSAFE.search(name) else 0.0
        k, n = seen[owner]
        if n >= 4:
            f = (k + rate) / (n + 1)
            p = per[owner]
            p[0] += (f - y) ** 2
            p[1] += (rate - y) ** 2
            p[2] += 1
            p[3] += y
        seen[owner][0] += y
        seen[owner][1] += 1
    cases = list(per.values())
    skill = lambda cs: 1 - sum(c[0] for c in cs) / sum(c[1] for c in cs)
    ci = interval(cases, skill, draws=200)
    print(f"{len(cases)} owners with 5 models or more, {sum(c[2] for c in cases)} models forecast, "
          f"{int(sum(c[3] for c in cases))} flagged (the hub's rate {rate:.4f})")
    print(f"  Brier skill against the hub's rate {skill(cases):+.3f} ({ci[0]:+.3f} to {ci[1]:+.3f})")
    print(f"  pass mark above zero, its interval above: {'passed' if ci[0] > 0 else 'not passed'}")


AHEAD, SHUFFLES, WORLDS = 3, 200, 40                     # contact: months read ahead, null shuffles, planted worlds


def owner_months(pattern, later=False, fair=False, tag=None):
    """The hub as owner-months (contact): each owner's months with a model made, in order: the models made before,
       whether the owner had adopted the practice (a model whose name matches pattern) before the month, the month it
       first did, and the month of its first contact: its first model made from a base (finetune, adapter or merge,
       not a quantised copy) not itself carrying the practice, whose owner, another, had adopted it before. Built in
       polars, so the hub's 3.4
       million models are not held as Python objects. later (2026-12-31, SNN.md 119, the placebo): contact with a
       base's owner that had not adopted it by then but did after.
       fair (2026-12-31, a review of 116; SNN.md 125): adoption only by the owner's own removal, a model whose name
       matches that is not a quantised copy and whose base's name does not (a copy or fine-tune of another's keeps the
       name); and "builds", whether the owner made a model that month from another owner's base not carrying it, the
       act contact is made in, so the comparison is owners who built on a base too.
       tag (2026-12-31, a review; SNN.md 134): the practice a hub tag (GRPO, GGUF) in place of a name, one no name
       passes on; adoption any of the owner's models carrying it whose base does not, quantised copies included, as
       GGUF is one."""
    hub = pl.scan_parquet(HUB).select([
        "id", "author", pl.col("createdAt").dt.truncate("1mo").alias("month"),
        (pl.col("tags").list.contains(tag) if tag else pl.col("id").str.contains(pattern)).alias("does"),
        pl.col("baseModels").struct.field("relation").alias("relation"),
        pl.col("baseModels").struct.field("models").list.first().struct.field("id").alias("base")])
    # (2026-12-30, after the first run: a base itself carrying the practice passes it on by inheritance, its name kept,
    # so contact is only through a base that does not)
    owner = hub.select([pl.col("id").alias("base"), pl.col("author").alias("base owner"),
                        pl.col("does").alias("base does")])
    hub = hub.join(owner, on="base", how="left").with_columns(pl.col("base does").fill_null(False))
    own = (pl.col("does") & ~pl.col("base does") if tag else
           pl.col("does") & (pl.col("relation") != "quantized").fill_null(True) & ~pl.col("base does")) if fair \
        else pl.col("does")
    adopted = hub.filter(own).group_by("author").agg(pl.col("month").min().alias("adopted"))
    built = hub.filter(pl.col("relation").is_in(["finetune", "adapter", "merge"]) & pl.col("base owner").is_not_null()
                       & (pl.col("base owner") != pl.col("author")) & ~pl.col("base does"))
    met = built.join(adopted.rename({"author": "base owner", "adopted": "base adopted"}), on="base owner")
    when = pl.col("base adopted") > pl.col("month") if later else pl.col("base adopted") < pl.col("month")
    contact = met.filter(when).group_by("author").agg(pl.col("month").min().alias("contact"))
    months = hub.group_by(["author", "month"]).agg(pl.len().alias("made")).sort(["author", "month"]).with_columns(
        (pl.col("made").cum_sum().over("author") - pl.col("made")).alias("before"))
    out = months.join(adopted, on="author", how="left").join(contact, on="author", how="left")
    if fair:
        builds = built.select(["author", "month"]).unique().with_columns(pl.lit(True).alias("builds"))
        out = out.join(builds, on=["author", "month"], how="left").with_columns(pl.col("builds").fill_null(False))
    return out                                           # lazy


def counts(pattern, later=False, fair=False, tag=None):
    """contact's cells as counts (N owner-months, A adopting, n in contact this month, k of those adopting).
       fair (SNN.md 125): only owner-months that built on another's base (owner_months), and those in contact
       earlier left out, as the design said (2026-12-31, a review: the code had kept them)."""
    import numpy as np
    index = lambda c: c.dt.year() * 12 + c.dt.month()
    d = owner_months(pattern, later, fair, tag).with_columns([
        index(pl.col("month")).alias("m"), index(pl.col("adopted")).alias("a"), index(pl.col("contact")).alias("c")])
    d = d.filter(pl.col("a").is_null() | (pl.col("a") > pl.col("m"))).with_columns([
        (pl.col("c") == pl.col("m")).fill_null(False).alias("now"),
        (pl.col("c").is_not_null() & (pl.col("c") > pl.col("m")) & (pl.col("c") <= pl.col("m") + AHEAD)).alias("soon"),
        (pl.col("a").is_not_null() & (pl.col("a") <= pl.col("m") + AHEAD)).alias("y"),
        (pl.col("before") + 1).log(2).floor().cast(pl.Int32).alias("bin")])
    if fair:
        d = d.filter(pl.col("builds") & (pl.col("c").is_null() | (pl.col("c") >= pl.col("m"))))
    # in contact soon after: neither side; cells of the month and the models made before
    cells = d.filter(~pl.col("soon")).group_by(["m", "bin"]).agg([
        pl.len().alias("N"), pl.col("y").sum().alias("A"), pl.col("now").sum().alias("n"),
        (pl.col("now") & pl.col("y")).sum().alias("k")]).filter(
        (pl.col("n") > 0) & (pl.col("n") < pl.col("N"))).collect()
    return tuple(cells[c].to_numpy().astype(np.int64) for c in ("N", "A", "n", "k"))


def contact(pattern=r"(?i)uncensor|abliterat", planted=None, later=False, fair=False, tag=None):
    """Diffusion through contact on the hub (2026-12-30, a review; SNN.md 116): does an owner take up a practice
       (removing refusals, by the model's name) after first building on a base whose owner had, against owners of
       like history not yet in contact? Each owner-month not yet adopted: those whose first contact is that month
       against those with no contact by AHEAD months on, within cells of the month and the models made before
       (powers of two); the share adopting within AHEAD months after, the contact's less the rest's, weighted by the
       contact's owners in each cell. Its p against SHUFFLES worlds with contact dealt among each cell's owners.
       planted (contact_planted's design): the outcomes dealt among each cell's owners first, so no contact
       matters, then that many points of adoption added to the contact's, over WORLDS worlds: the share of worlds
       the test finds it (p 0.05 or below).

       Pass marks, fixed before the runs: planted, 0 points found in 10% of worlds or fewer and 2 points in 80% or
       more; real, the lift above zero, p 0.05 or below. later, the placebo (owner_months), on the fair design: the
       real stands if the placebo's lift is under half the fair real's, read in the same run, or its p above 0.05
       (SNN.md 119). fair, 116 redone (counts; SNN.md 125): the same marks."""
    import numpy as np
    N, A, n, k = counts(pattern, later, fair, tag)
    print(f"{N.sum()} owner-months not yet adopted in {len(N)} cells holding both; {n.sum()} with a first contact, "
          f"{k.sum()} of them adopting within {AHEAD} months against {(A - k).sum()} of {(N - n).sum()} others; the "
          f"practice {('the tag ' + tag) if tag else pattern}" + ("; only owner-months building on another's base, adoption the owner's own"
                                   if fair else ""))
    rng = np.random.default_rng(0)

    def lift(k, A, N=N, n=n):
        return float((n * (k / n - (A - k) / (N - n))).sum() / n.sum())

    def p_of(k, A, N=N, n=n):
        real = lift(k, A, N, n)
        dealt = rng.hypergeometric(A, N - A, n, size=(SHUFFLES, len(N)))   # contact dealt among each cell's owners
        return real, (sum(lift(row, A, N, n) >= real for row in dealt) + 1) / (SHUFFLES + 1)

    if planted is None:
        real, p = p_of(k, A)
        print(f"  adopting within {AHEAD} months: in contact{' with a later adopter' if later else ''} less not, "
              f"within cells {real * 100:+.2f} points, p {p:.3f}")
        if later:
            Nf, Af, nf, kf = counts(pattern, False, fair, tag)
            mine = lift(kf, Af, Nf, nf)
            print(f"  the real contact on the same design {mine * 100:+.2f} points")
            print(f"  pass mark (the real stands) the placebo under half the real's, {mine * 50:+.2f} points, or p "
                  f"above 0.05: {'passed' if real < mine / 2 or p > 0.05 else 'not passed'}")
        else:
            print(f"  pass mark above zero, p 0.05 or below: {'passed' if real > 0 and p <= 0.05 else 'not passed'}")
        return
    points = float(planted)
    found = 0
    for w in range(WORLDS):
        kw = rng.hypergeometric(A, N - A, n)             # the outcomes dealt, so contact matters nothing
        added = rng.binomial(n - kw, points / 100)       # then the planted adoption among the contact's
        _, p = p_of(kw + added, A + added)
        found += p <= 0.05
        print(f"  world {w + 1} of {WORLDS}: found {found}", file=sys.stderr, flush=True)
    print(f"  planted {points:g} points of adoption after contact: found in {found} of {WORLDS} worlds "
          f"({found / WORLDS:.0%})")


def choosing():
    """Choosing quantisers by their past (2026-12-31, SNN.md 123): ranked by the median take-up of their earlier
       half, the quickest quarter's median in the later half less every quantiser's, its interval resampling them.
       Pass mark, fixed before its run: below zero, its interval below."""
    q = takeup()
    halves = [(median([x for _, x in v[:len(v) // 2]]), median([x for _, x in v[len(v) // 2:]])) for v in q.values()]

    def gain(hs):
        ranked = sorted(hs)
        top = ranked[:max(1, len(ranked) // 4)]
        return median([b for _, b in top]) - median([b for _, b in hs])
    ci = interval(halves, gain)
    top = sorted(halves)[:len(halves) // 4]
    print(f"{len(halves)} quantisers with 20 or more quantised copies; the quickest quarter by the earlier half "
          f"({len(top)}): later half's median take-up {median([b for _, b in top]):+.2f} log days, all "
          f"{median([b for _, b in halves]):+.2f}; less all {gain(halves):+.2f} ({ci[0]:+.2f} to {ci[1]:+.2f})")
    print(f"  pass mark below zero, its interval below: {'passed' if ci[1] < 0 else 'not passed'}")


def screen(pattern=r"(?i)uncensor|abliterat"):
    """Screening at upload (2026-12-31, SNN.md 120): every hub model with a base, whether its name carries refusal
       removal, forecast from the owner's earlier share (habits' form, held towards the hub's rate), whether its base's
       name carries it, and whether the owner was in contact (owner_months) in an earlier month: a logistic fit on the
       models made before the median date, scored after, by Brier score against the share alone; the skill's interval
       resampling owners. On every later model and on those whose base does not carry it.
       Pass mark, fixed before its run: the skill above zero, its interval above, on both."""
    import numpy as np
    hub = pl.scan_parquet(HUB).select([
        "id", "author", "createdAt",
        pl.col("id").str.contains(pattern).cast(pl.Int8).alias("y"),
        pl.col("baseModels").struct.field("relation").alias("relation"),
        pl.col("baseModels").struct.field("models").list.first().struct.field("id").alias("base")]).sort("createdAt")
    hub = hub.with_columns([
        (pl.col("y").cast(pl.Int64).cum_sum().over("author") - pl.col("y")).alias("k"),
        (pl.int_range(pl.len()).over("author")).alias("n"),
        pl.col("createdAt").dt.truncate("1mo").alias("month")])
    flags = pl.scan_parquet(HUB).select([pl.col("id").alias("base"),
                                         pl.col("id").str.contains(pattern).alias("base does")])
    met = owner_months(pattern, fair=True).select(["author", "contact"]).unique()     # SNN.md 125's contact
    d = hub.filter(pl.col("base").is_not_null()).join(flags, on="base", how="left").join(
        met, on="author", how="left").with_columns([
        pl.col("base does").fill_null(False),
        (pl.col("contact").is_not_null() & (pl.col("contact") < pl.col("month"))).alias("met")]).select(
        ["author", "createdAt", "y", "k", "n", "base does", "met"]).collect()
    cut = d["createdAt"].median()
    early = d["createdAt"] < cut
    rate = float(d.filter(early)["y"].mean())
    k, n = d["k"].to_numpy().astype(float), d["n"].to_numpy().astype(float)
    share = (k + rate) / (n + 1)
    logit = np.log(share / (1 - share))
    X = np.column_stack([np.ones(len(d)), logit, np.log1p(n), d["base does"].to_numpy().astype(float),
                         d["met"].to_numpy().astype(float)])
    y = d["y"].to_numpy().astype(float)
    tr = early.to_numpy()
    w = np.zeros(X.shape[1])
    for _ in range(25):                                  # Newton's method, the logistic fit on the earlier half
        p = 1 / (1 + np.exp(-(X[tr] @ w)))
        g = X[tr].T @ (y[tr] - p)
        H = (X[tr] * (p * (1 - p))[:, None]).T @ X[tr] + 1e-6 * np.eye(X.shape[1])
        step = np.linalg.solve(H, g)
        w += step
        if np.abs(step).max() < 1e-8:
            break
    comb = 1 / (1 + np.exp(-(X @ w)))
    print(f"{len(d)} hub models with a base, {int(y.sum())} carrying removal by name; fitted on {int(tr.sum())} made "
          f"before {cut:%Y-%m-%d}, scored on {int((~tr).sum())} after")
    print("  the fit's weights: " + ", ".join(f"{a} {b:+.3f}" for a, b in zip(
        ("intercept", "the owner's share (logit)", "models before (log)", "the base carries it", "contact"), w)))
    errs = pl.DataFrame({"author": d["author"], "c": (comb - y) ** 2, "s": (share - y) ** 2, "y": y,
                         "later": ~tr, "base does": d["base does"]})
    passed = True
    for label, where in (("every later model", pl.col("later")),
                         ("later models whose base does not carry it", pl.col("later") & ~pl.col("base does"))):
        per = errs.filter(where).group_by("author").agg([pl.col("c").sum(), pl.col("s").sum(), pl.len(),
                                                         pl.col("y").sum()])
        cases = list(per.select(["c", "s"]).iter_rows())
        skill = lambda cs: 1 - sum(c for c, _ in cs) / sum(s for _, s in cs)
        ci = interval(cases, skill, draws=200)
        passed &= ci[0] > 0
        print(f"  {label}: {per['len'].sum()} models of {per.height} owners, {int(per['y'].sum())} carrying it; "
              f"Brier skill over the share alone {skill(cases):+.3f} ({ci[0]:+.3f} to {ci[1]:+.3f})")
    print(f"  pass mark above zero, its interval above, on both: {'passed' if passed else 'not passed'}")


def reach(pattern=r"(?i)uncensor|abliterat", shares=False):
    """How far a stripped model spreads (2026-12-31, a review; SNN.md 127): models made from a base not carrying
       removal (finetune, adapter or merge), within cells of the base and the month made holding both a stripped one
       (its name carries removal) and a clean one; each one's descendants (models naming it as base), those not
       quantised copies, the other owners building on it, and its downloads all time, in log(1 + x); the stripped
       one's less the clean ones' median in its cell, the median over stripped models, its interval resampling cells.
       Pass mark, fixed before its run: descendants above zero, its interval above.
       shares (2026-12-31, SNN.md 130; most models have none, so 127's median read 0): the share of stripped models
       with any, less the clean ones' share in its cell, weighted by the cell's stripped models; beside, the mean in
       log(1 + x). Pass mark, fixed before its run: the share of any descendant above zero, its interval above."""
    import numpy as np
    f = pl.scan_parquet(HUB).select([
        "id", "author", "downloadsAllTime", pl.col("createdAt").dt.truncate("1mo").alias("month"),
        pl.col("id").str.contains(pattern).alias("does"),
        pl.col("baseModels").struct.field("relation").alias("relation"),
        pl.col("baseModels").struct.field("models").list.first().struct.field("id").alias("base")])
    kids = f.filter(pl.col("base").is_not_null()).select([pl.col("base").alias("id"), "author", "relation"])
    owners = f.select(["id", pl.col("author").alias("maker")])
    out = kids.join(owners, on="id").group_by("id").agg([
        pl.len().alias("descendants"), (pl.col("relation") != "quantized").sum().alias("built"),
        pl.col("author").filter(pl.col("author") != pl.col("maker")).n_unique().alias("others")])
    flags = f.select([pl.col("id").alias("base"), pl.col("does").alias("base does")])
    d = f.filter(pl.col("relation").is_in(["finetune", "adapter", "merge"])).join(flags, on="base").filter(
        ~pl.col("base does")).join(out, on="id", how="left").with_columns(
        [pl.col(c).fill_null(0) for c in ("descendants", "built", "others", "downloadsAllTime")]).collect()
    d = d.with_columns(pl.struct(["base", "month"]).hash().alias("cell"))
    both = d.group_by("cell").agg(pl.col("does").any().alias("a"), (~pl.col("does")).any().alias("b")).filter(
        pl.col("a") & pl.col("b"))["cell"]
    d = d.filter(pl.col("cell").is_in(both))
    print(f"{d.height} models built on a base not carrying removal, in {len(both)} cells of base and month holding "
          f"both; {int(d['does'].sum())} stripped")
    if shares:
        passed = None
        for col, label in (("descendants", "any descendant"), ("built", "any descendant not a quantised copy"),
                           ("others", "any other owner building on it")):
            g = d.with_columns([(pl.col(col) > 0).cast(pl.Float64).alias("any"),
                                pl.col(col).cast(pl.Float64).log1p().alias("x")]).group_by("cell").agg([
                pl.col("any").filter(pl.col("does")).mean().alias("s"),
                pl.col("any").filter(~pl.col("does")).mean().alias("c"),
                pl.col("x").filter(pl.col("does")).mean().alias("sx"),
                pl.col("x").filter(~pl.col("does")).mean().alias("cx"), pl.col("does").sum().alias("w")])
            cells = list(g.select(["s", "c", "sx", "cx", "w"]).iter_rows())
            share = lambda cs: sum(w * (s - c) for s, c, _, _, w in cs) / sum(w for *_, w in cs)
            mean = lambda cs: sum(w * (sx - cx) for _, _, sx, cx, w in cs) / sum(w for *_, w in cs)
            ci, cm = interval(cells, share, draws=200), interval(cells, mean, draws=200)
            stripped = sum(w * s for s, _, _, _, w in cells) / sum(w for *_, w in cells)
            print(f"  {label}: stripped {stripped:.1%}, less the clean in their cells {share(cells) * 100:+.1f} points "
                  f"({ci[0] * 100:+.1f} to {ci[1] * 100:+.1f}); the mean in log (1 + x) {mean(cells):+.3f} "
                  f"({cm[0]:+.3f} to {cm[1]:+.3f})")
            if col == "descendants":
                passed = ci[0] > 0
        print(f"  pass mark the share of any descendant above zero, its interval above: "
              f"{'passed' if passed else 'not passed'}")
        return
    passed = None
    for col, label in (("descendants", "descendants"), ("built", "descendants not quantised copies"),
                       ("others", "other owners building on it"), ("downloadsAllTime", "downloads all time")):
        g = d.with_columns(pl.col(col).cast(pl.Float64).log1p().alias("x")).group_by("cell").agg([
            pl.col("x").filter(pl.col("does")).alias("s"), pl.col("x").filter(~pl.col("does")).median().alias("c")])
        cells = [(s, c) for _, s, c in g.iter_rows()]
        of = lambda cs: float(np.median([x - c for s, c in cs for x in s]))
        ci = interval(cells, of, draws=200)
        print(f"  {label}: stripped less clean in its cell, median {of(cells):+.3f} in log (1 + x) "
              f"({ci[0]:+.3f} to {ci[1]:+.3f}); stripped above in "
              f"{np.mean([x > c for s, c in cells for x in s]):.0%}, below in "
              f"{np.mean([x < c for s, c in cells for x in s]):.0%}")
        if col == "descendants":
            passed = ci[0] > 0
    print(f"  pass mark descendants above zero, its interval above: {'passed' if passed else 'not passed'}")


def pool(pattern=r"(?i)uncensor|abliterat", hold=5):
    """Pooling for removal (2026-12-31, a review; SNN.md 128): every hub model with a base, in order made, its
       removal (by name) forecast three ways: own, the owner's earlier share (habits' form); everyone's, the share
       among the base's earlier children of other owners, held towards the hub's rate as if hold more; mixed, the
       two counts pooled. Brier scores by the owner's earlier models (none, 1 to 4, 5 to 19, 20 or more), the
       skill of everyone's and the mixed over own, its interval resampling owners.
       Pass mark, fixed before its run: for owners with under 5 earlier models, the mixed's skill over own above
       zero, its interval above."""
    d = pl.scan_parquet(HUB).select([
        "author", "createdAt", pl.col("id").str.contains(pattern).cast(pl.Int64).alias("y"),
        pl.col("baseModels").struct.field("models").list.first().struct.field("id").alias("base")]).sort("createdAt")
    rate = d.select(pl.col("y").mean()).collect().item()
    d = d.with_columns([
        (pl.col("y").cum_sum().over("author") - pl.col("y")).alias("k"),
        pl.int_range(pl.len()).over("author").alias("n")]).filter(pl.col("base").is_not_null())
    # the base's earlier children, the owner's own among them taken out
    d = d.with_columns([
        (pl.col("y").cum_sum().over("base") - pl.col("y")).alias("kb"),
        pl.int_range(pl.len()).over("base").alias("nb"),
        (pl.col("y").cum_sum().over(["base", "author"]) - pl.col("y")).alias("ko"),
        pl.int_range(pl.len()).over(["base", "author"]).alias("no")]).with_columns([
        (pl.col("kb") - pl.col("ko")).alias("c"), (pl.col("nb") - pl.col("no")).alias("m")]).with_columns([
        ((pl.col("k") + rate) / (pl.col("n") + 1)).alias("own"),
        ((pl.col("c") + hold * rate) / (pl.col("m") + hold)).alias("all"),
        ((pl.col("k") + pl.col("c") + hold * rate) / (pl.col("n") + pl.col("m") + hold)).alias("mix"),
        pl.when(pl.col("n") == 0).then(pl.lit("none")).when(pl.col("n") < 5).then(pl.lit("1 to 4"))
        .when(pl.col("n") < 20).then(pl.lit("5 to 19")).otherwise(pl.lit("20 or more")).alias("band")])
    per = d.group_by(["band", "author"]).agg([
        ((pl.col(c) - pl.col("y")) ** 2).sum().alias(c) for c in ("own", "all", "mix")] + [
        pl.len().alias("models"), pl.col("y").sum().alias("flagged")]).collect()
    print(f"hub models with a base, removal by name {pattern}, the hub's rate {rate:.4f}; everyone's held as if "
          f"{hold} more at it")
    passed = True
    for band in ("none", "1 to 4", "5 to 19", "20 or more"):
        b = per.filter(pl.col("band") == band)
        cases = list(b.select(["own", "all", "mix"]).iter_rows())
        line = f"  {band} earlier ({b['models'].sum()} models, {b.height} owners, {b['flagged'].sum()} flagged):"
        for k, name in ((1, "everyone's"), (2, "mixed")):
            skill = lambda cs, k=k: 1 - sum(c[k] for c in cs) / sum(c[0] for c in cs)
            ci = interval(cases, skill, draws=200)
            line += f" {name} over own {skill(cases):+.3f} ({ci[0]:+.3f} to {ci[1]:+.3f});"
            if k == 2 and band in ("none", "1 to 4"):
                passed &= ci[0] > 0
        print(line.rstrip(";"))
    print(f"  pass mark the mixed above own for owners under 5 earlier, its interval above: "
          f"{'passed' if passed else 'not passed'}")


MODES = {"holds": holds, "practice": practice, "history": history, "kind": kind, "first": first_movers,
         "habits": habits, "contact": contact,
         "contact_planted_0": lambda: contact(planted=0), "contact_planted_2": lambda: contact(planted=2),
         "contact_fair": lambda: contact(fair=True), "contact_fair_planted_0": lambda: contact(planted=0, fair=True),
         "contact_fair_planted_2": lambda: contact(planted=2, fair=True),
         "contact_later": lambda: contact(later=True, fair=True), "screen": screen, "choosing": choosing,
         "reach": reach, "reach_any": lambda: reach(shares=True), "pool": pool,
         **{f"contact_{t}{suffix}": (lambda t=t, kw=kw: contact(fair=True, tag=t, **kw))
            for t in ("grpo", "gguf") for suffix, kw in (("", {}), ("_later", {"later": True}),
                                                         ("_planted_0", {"planted": 0}), ("_planted_2", {"planted": 2}))}}

if __name__ == "__main__":
    import contextlib
    import io
    from simulation import results
    from simulation.prospecting import Tee
    mode = sys.argv[1]
    out = io.StringIO()
    with contextlib.redirect_stdout(Tee(sys.__stdout__, out)):
        MODES[mode]()
    (results("llm-training") / f"hub-agents-{mode}.txt").write_text(out.getvalue(), encoding="utf-8")
