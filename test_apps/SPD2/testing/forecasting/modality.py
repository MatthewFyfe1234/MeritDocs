"""Whether a step's spread around its forecast is unimodal once its descriptors and context are accounted for, and
whether a spread still multimodal marks a factor missing.

   errors      each record's log error, log(actual / the forecast's median), leave-one-out on up to 400 projects a
               step, in three settings: nothing (no descriptors or context), the descriptors, the descriptors and
               each of the dataset's contexts (the fallback where fewer than 20 other projects share its value); a
               metric in whole units is spread uniformly within its unit first, so rounding makes no modes
   modes       Silverman's test: the least bandwidth at which a Gaussian kernel density of the errors has one mode,
               and the share of 200 smoothed bootstrap samples with more than one mode at it; multimodal where the
               share is under 0.05 (a conservative test); a mode counted only where it holds 5% or more of the
               density between the antimodes either side, so an outlier on its own makes none
   missing     where a spread is multimodal without a factor and the factor is then added: the errors split at the
               antimode between the two largest modes, and how far the factor's values separate the sides (Cramer's
               V), against 200 shuffles of the values; a random label as context, as many values as the factor
               and as many records each, as the placebo

   py -m testing.forecasting.modality <dataset>              writes data/<dataset>/prospectingclaude/modality.txt
   py -m testing.forecasting.modality <dataset> <steps>      those steps only (comma-separated), modality-<steps>.txt"""

import math
import random
import statistics as st
import sys
from collections import Counter, defaultdict

import business
from business.analysis.forecasting import descriptor_values, percentile
from business.implementation.contexts import in_context_or_wider
from simulation import evenly, results
from simulation.contexting import labels
from simulation.descriptors import Nothing
from simulation.evaluation import case_mix
from simulation.progress import Progress
from simulation.scoring import cramers_v

TESTED, LEAST, STEP_LEAST, BOOT, GRID, ALPHA, MASS = 400, 20, 150, 200, 512, 0.05, 0.05

def contested(M, metric):
    """The mines: whether any of the inspection's violations was contested (ContestedViolations, by citation
       number); filed after the proposed assessment, during finalising, so known only within the step."""
    from importers.import_msha import SOURCE, extract
    from importers.common import cached
    violations = extract()["violations"]
    event = {no: v["event"] for no, v in violations.items()}

    def read():
        import csv, io, zipfile
        with zipfile.ZipFile(SOURCE / "ContestedViolations.zip") as z:
            text = io.TextIOWrapper(z.open("ContestedViolations.txt"), encoding="latin-1")
            reader = csv.reader(text, delimiter="|")
            head = next(reader)
            k = head.index("CITATION_NO")
            return sorted({event[r[k]] for r in reader if len(r) > k and r[k] in event})
    hit = set(cached(SOURCE.with_name("contested-events.json"), [SOURCE / "ContestedViolations.zip"], read))
    return {(r.project, r.step): "contested" if r.project in hit else "not" for r in M["trace"] if r.metric == metric}


def more_time(M, metric):
    """The courts (2026-12-30, data/scales/testing-ideas.md, From EVIDENCE.md: A spread still multimodal): the factor
       EVIDENCE.md names for the answer's second mode, more time or a waiver. At the answer: "more time" where the
       defendant moved for more time to answer before answering (testing.sources.scales.deadlines, its rule), else
       "waived" where service was waived (a waiver entry), else "neither"; other steps unlabelled. Filed during the
       step, so known only within it."""
    from testing.sources.scales.deadlines import BY_DEFENDANT, FOR_ANSWER, entries
    from datetime import date
    docket = entries()
    out = {}
    for r in M["trace"]:
        if r.metric != metric or r.step != "answer" or not r.time:
            continue
        a, es = date.fromisoformat(str(r.time)[:10]), docket.get(r.project, ())
        asked = any("motion_for_time_extension" in e["labels"] and e["date"] <= a and FOR_ANSWER.search(e["text"])
                    and BY_DEFENDANT.search(e["text"]) for e in es)
        waived = any("waiver" in e["labels"] and e["date"] <= a for e in es)
        out[(r.project, r.step)] = "more time" if asked else "waived" if waived else "neither"
    return out


# dataset: (metric, {context: builder(M, metric) -> {(project, step): value}})
generic = lambda kind: lambda M, metric: labels(M, metric, kind)
RUNS = {"moodle": ("turnaround", {"weekday": generic("weekday")}),
        "bpic2012": ("work", {"hour": generic("hour"), "staff": generic("agent")}),
        "hot": ("work", {"hour": generic("hour"), "mapper": generic("agent")}),
        "lade": ("minutes", {"hour": generic("hour"), "courier": generic("agent")}),
        "levy": ("hours", {"weekday": generic("weekday"), "worker": generic("agent")}),
        "msha": ("days", {"office": generic("agent"), "contested": contested}),
        "pharma": ("hours", {"weekday": generic("weekday")}),
        "scales": ("duration", {"month": generic("month"), "agent": generic("agent"),    # the step's, often a lawyer
                                "more time": more_time}),
        "sf-buildings": ("days", {"month": generic("month"), "contractor": generic("agent")}),
        "wahis": ("days", {"month": generic("month"), "reporter": generic("agent")}),
        "cincinnati-fleet": ("days", {"weekday": generic("weekday"), "shop": generic("agent")}),     # 2026-12-23
        "llm-training": ("minutes", {"month": generic("month"), "organisation": generic("agent")})}


# ---- the modes ---------------------------------------------------------------------------------------------------

def binned(xs, lo, hi):
    w = (hi - lo) / GRID
    c = [0] * GRID
    for x in xs:
        c[min(GRID - 1, max(0, int((x - lo) / w)))] += 1
    return c, w


def density(counts, w, h):
    """The Gaussian kernel density over the bins, bandwidth h."""
    reach = max(1, int(4 * h / w))
    kernel = [math.exp(-0.5 * (j * w / h) ** 2) for j in range(-reach, reach + 1)]
    out = [0.0] * len(counts)
    for i, c in enumerate(counts):
        if c:
            for j, k in enumerate(kernel):
                t = i + j - reach
                if 0 <= t < len(out):
                    out[t] += c * k
    return out


def peaks(d):
    """The bins of the density's local maxima, a plateau counted once."""
    out, i = [], 1
    while i < len(d) - 1:
        j = i
        while j + 1 < len(d) and d[j + 1] == d[i]:
            j += 1
        if d[i] > d[i - 1] and (j + 1 == len(d) or d[i] > d[j + 1]) and d[i] > 1e-12 * max(d):
            out.append((i + j) // 2)
        i = j + 1
    return out


def modes(xs, h, lo, hi):
    """The modes holding MASS or more of the density: an outlier on its own makes no mode."""
    c, w = binned(xs, lo, hi)
    return merged(density(c, w, h))


def merged(d, keep=False):
    """The number of modes once each holding less than MASS is merged, smallest first, into the neighbour across
       the shallower antimode; with keep, the merged modes as [(peak bin, share)]."""
    p = peaks(d)
    if not p:
        return [] if keep else 0
    cuts = [min(range(a, b + 1), key=lambda i: d[i]) for a, b in zip(p, p[1:])]
    total = sum(d)
    bounds = [0] + cuts + [len(d)]
    b = [[i, sum(d[x:y]) / total] for i, x, y in zip(p, bounds, bounds[1:])]   # [peak, share]
    valley = [d[c] for c in cuts]                                                # between b[j] and b[j + 1]
    while len(b) > 1:
        j = min(range(len(b)), key=lambda k: b[k][1])
        if b[j][1] >= MASS:
            break
        left = valley[j - 1] if j > 0 else -1
        right = valley[j] if j < len(valley) else -1
        k = j - 1 if left >= right else j + 1                                    # its neighbour, shallower side
        top = b[j][0] if d[b[j][0]] > d[b[k][0]] else b[k][0]
        lo_, hi_ = min(j, k), max(j, k)
        b[lo_:hi_ + 1] = [[top, b[j][1] + b[k][1]]]
        del valley[lo_]
    return [tuple(x) for x in b] if keep else len(b)


def critical(xs, lo, hi):
    """The least bandwidth giving one mode, by bisection (the mode count falls as the bandwidth grows)."""
    s = st.pstdev(xs) or 1.0
    a, b = s * 1e-3, s * 2
    if modes(xs, a, lo, hi) <= 1:
        return a
    for _ in range(25):
        m = math.sqrt(a * b)
        a, b = (m, b) if modes(xs, m, lo, hi) > 1 else (a, m)
    return b


def silverman(xs, rng):
    """(the critical bandwidth, the bootstrap share with more than one mode at it, the spread's bounds)."""
    lo, hi = min(xs), max(xs)
    pad = (hi - lo) * 0.25 + 1e-9
    lo, hi = lo - pad, hi + pad
    h = critical(xs, lo, hi)
    mean, var = st.mean(xs), st.pvariance(xs) or 1.0
    scale = 1 / math.sqrt(1 + h * h / var)
    more = 0
    for _ in range(BOOT):
        ys = [mean + (rng.choice(xs) - mean + h * rng.gauss(0, 1)) * scale for _ in xs]
        more += modes(ys, h, lo, hi) > 1
    return h, more / BOOT, (lo, hi)


def antimode(xs, h, lo, hi):
    """The lowest point of the density between its two largest modes, at just under the critical bandwidth."""
    c, w = binned(xs, lo, hi)
    d = density(c, w, h * 0.98)
    p = sorted(i for i, _ in sorted(merged(d, keep=True), key=lambda b: -b[1])[:2])
    if len(p) < 2:
        return None
    k = min(range(p[0], p[1] + 1), key=lambda i: d[i])
    return lo + (k + 0.5) * w


# ---- the errors --------------------------------------------------------------------------------------------------

def actuals(M, metric):
    out = defaultdict(float)
    for r in M["trace"]:
        if r.metric == metric and isinstance(r.value, (int, float)):
            out[(r.project, r.step)] += r.value
    return out


def whole(values):
    return all(float(v).is_integer() for v in values)


def factor_label(s, p, S, mu, T, uses, bands):
    """The descriptors' values the forecast reads at step s in project p, the numerical ones in quarters of the
       step's values (bands)."""
    kinds = {(x.id, d.name): d.kind for x in T.nodes.values() for d in x.descriptors}
    D = descriptor_values(s, p, S, mu)
    out = []
    for k in sorted(D):
        if uses is not None and k not in uses:
            continue
        if kinds.get(k) == "categorical":
            out.append(str(sorted(map(str, D[k]))))
        elif kinds.get(k) == "numerical" and k in bands:
            v = sum(x for x in D[k] if isinstance(x, (int, float)))
            out.append(str(sum(v > b for b in bands[k])))
    return "|".join(out) or "none"


def main(dataset, only=None):
    metric, builders = RUNS[dataset]
    only = only.split(",") if only else None
    M = business.load_model(dataset)
    S, mu, T, trace = M["selections"], M["mu"], M["T"], M["trace"]
    uses = case_mix(M, metric)                              # the root's descriptors where the forecast reads none
    A = actuals(M, metric)
    unit = whole(A.values())
    ctx = {n: b(M, metric) for n, b in builders.items()}
    rng = random.Random(0)
    lines = []
    say = lambda s="": (print(s, flush=True), lines.append(s))
    steps = Counter(s for (p, s), v in A.items() if v > 0)
    steps = sorted(s for s, n in steps.items() if n >= STEP_LEAST and (only is None or s in only))
    say(f"{dataset}, {metric}: {len(steps)} steps with {STEP_LEAST}+ records above zero; log errors leave-one-out, up "
        f"to {TESTED} projects a step; Silverman's test, multimodal where the bootstrap share < {ALPHA}"
        + ("; whole units spread within the unit" if unit else ""))
    tally = defaultdict(Counter)
    for s in steps:
        keys = sorted(k for k in A if k[1] == s and A[k] > 0)
        tested = evenly(keys, TESTED)
        # numerical descriptors in quarters, for the factor's label
        kinds = {(x.id, d.name): d.kind for x in T.nodes.values() for d in x.descriptors}
        vals = defaultdict(list)
        for p, _ in tested:
            for k, v in descriptor_values(s, p, S, mu).items():
                if kinds.get(k) == "numerical" and (uses is None or k in uses):
                    vals[k].append(sum(x for x in v if isinstance(x, (int, float))))
        bands = {k: [sorted(v)[len(v) * q // 4] for q in (1, 2, 3)] for k, v in vals.items() if len(set(v)) > 1}
        desc = {k: factor_label(s, k[0], S, mu, T, uses, bands) for k in tested}
        # a placebo with as many values as the first context, as many records each
        first = next(iter(ctx.values()))
        shuffled = [first.get(k, "?") for k in keys]
        rng.shuffle(shuffled)
        placebo = dict(zip(keys, shuffled))

        made = {}

        def context_of(name, k):
            """The case's value of the context, one function per value; None where the case has none."""
            c = ctx.get(name, placebo) if name != "placebo" else placebo
            g = c.get(k)
            if g in (None, "?"):
                return None
            if (name, g) not in made:
                made[(name, g)] = lambda r, c=c, g=g: c.get((r.project, r.step)) == g
            return made[(name, g)]

        settings = {"nothing": (Nothing().get(metric), None), "descriptors": (uses, None),
                    **{f"descriptors and {n}": (uses, n) for n in [*ctx, "placebo"]}}
        errors = {n: {} for n in settings}
        memo = defaultdict(dict)
        bar = Progress(f"{dataset} {s}", len(tested))
        for k in tested:
            bar.step()
            a = A[k]
            if unit:
                a = max(1e-3, a + rng.random() - 0.5)
            for n, (u, c) in settings.items():
                cf = context_of(c, k) if c else None
                f = in_context_or_wider(s, metric, k[0], trace, S, mu, T, cf, LEAST, memo["x" if u is uses else "n"],
                                        uses=u, samples=1001)
                m = percentile(f, 0.5) if f else None
                if m and m > 0:
                    errors[n][k] = math.log(a / m)
        say(f"\n{s} ({len(tested)} tested)")
        found = {}
        for n in settings:
            xs = list(errors[n].values())
            if len(xs) < STEP_LEAST:
                say(f"  {n}: {len(xs)} forecast, too few")
                continue
            h, share, (lo, hi) = silverman(xs, rng)
            many = share < ALPHA
            found[n] = (many, h, lo, hi)
            tally[n][many] += 1
            say(f"  {n}: {len(xs)}; {'multimodal' if many else 'unimodal'} (bootstrap share {share:.2f}, "
                f"critical bandwidth {h:.2f}, spread sd {st.pstdev(xs):.2f})")
            cut = antimode(xs, h, lo, hi) if many else None
            if cut is not None:                             # what the smaller mode's records are
                hi_side = [k for k, x in errors[n].items() if x > cut]
                lo_side = [k for k, x in errors[n].items() if x <= cut]
                minor = min(hi_side, lo_side, key=len)
                rest = hi_side if minor is lo_side else lo_side
                say(f"    the smaller mode, {'below' if minor is lo_side else 'above'} {cut:+.2f}: {len(minor)} "
                    f"records ({len(minor) / len(xs):.0%}), median actual {st.median(A[k] for k in minor):.3g} "
                    f"against {st.median(A[k] for k in rest):.3g}")
        # missing: a factor absent, then added
        pairs = [("nothing", "descriptors", desc, "the descriptors")] + \
                [("descriptors", f"descriptors and {n}", ctx[n], n) for n in ctx] + \
                [("descriptors", "descriptors and placebo", placebo, "placebo")]
        for without, with_, label, name in pairs:
            if without not in found or not found[without][0]:
                continue
            _, h, lo, hi = found[without]
            xs = errors[without]
            cut = antimode(list(xs.values()), h, lo, hi)
            if cut is None:
                continue
            side = [(str(label.get(k)), x > cut) for k, x in xs.items()]
            v = cramers_v(side, pool=10)
            null = []
            for _ in range(200):
                ls = [l for l, _ in side]
                rng.shuffle(ls)
                null.append(cramers_v(list(zip(ls, [b for _, b in side])), pool=10) or 0)
            beyond = sum(x >= (v or 0) for x in null) / len(null)
            after = found.get(with_)
            say(f"  without {name}, the sides of the antimode ({cut:+.2f}) by its value: Cramer's V "
                f"{'-' if v is None else f'{v:.2f}'} (shuffles as high {beyond:.2f}); with it "
                f"{'not tested' if after is None else 'multimodal' if after[0] else 'unimodal'}")
            tally[f"separates: {name}"][beyond < ALPHA] += 1
    say("\nSteps multimodal, by setting")
    for n, c in tally.items():
        if not n.startswith("separates"):
            say(f"  {n}: {c[True]} of {c[True] + c[False]}")
    for n, c in tally.items():
        if n.startswith("separates"):
            say(f"  a multimodal spread's sides told apart by {n[11:]}: {c[True]} of {c[True] + c[False]}")
    name = "modality.txt" if only is None else f"modality-{'-'.join(only)}.txt"
    (results(dataset) / name).write_text("\n".join(lines) + "\n", encoding="utf-8")


if __name__ == "__main__":
    main(*sys.argv[1:3])
