"""A known answer for credit backwards (2026-12-22, after a review: the net reading holds only in the permits, and
without a planted check its failure elsewhere cannot be told from blindness). Each dataset's residuals as they are
(simulation.outcomes residuals, every project step), so the real ties between a project's steps stay; its outcomes
dealt afresh among the projects, so no step is tied to the outcome; then at one step, in turn each of the PLANTED with
most projects, a project in that step's longest quarter made a bad outcome with chance LIFT more. Read as
testing.handovers.credit_backwards reads it, alone (longest quarter less shortest) and net of how the case ran at its other
steps (together), over WORLDS worlds of each lift: how often the planted step has the most credit of all the steps.

Pass mark, fixed before its first run: with a lift of 10 points the net reading gives the planted step the most credit
in 80% of worlds or more at each step planted; with none, in no more than twice the share chance gives (one in the
number of steps).

Severity alone (`severity`, 2026-12-22, after a review: outcomes dealt afresh carry no severity, so the arm above
cannot show severity handing credit to a step): each project given a severity of its own, drawn afresh, added to
every residual it has (its spread the spread of the projects' own mean residuals) and making a bad outcome likelier
by SEVERITY for each of its standard deviations, from the real rate; no step tied to the outcome but through it. Read
as testing.handovers.credit_backwards reads it, in its halves: how often the credits hold between halves (+0.5 or more,
that test's mark), alone and net. Pass mark, fixed before its first run: net, in no more than 10% of worlds.

Real outcomes (`real`, 2026-12-22, after a review): as the first arm, but the outcomes kept as recorded, the bad
outcome planted on top, so the planted credit is read through whatever ties the real outcomes have to the steps.
A power check only: with nothing planted the step coming first is the real reading's, true or false. Pass mark, fixed
before its first run: with a lift of 10 points the net reading gives the planted step the most credit in 80% of
worlds or more at each step planted.

   py -m testing.planted.credit_backwards_planted <dataset>|all [severity|real]     writes the dataset's section of
                                                    data/prospectingclaude/credit-backwards-planted.txt"""

import random
import statistics
import sys

from simulation import across
from testing.handovers.credit_backwards import STEP, credit, together
from simulation.outcomes import OUTCOMES, half, load, outcome, residuals
from simulation.progress import Progress
from simulation.scoring import q, spearman

SEVERITY, HOLDS = 0.10, 0.5

WORLDS, PLANTED = 40, 3
LIFTS = (0.0, 0.05, 0.10)


def run(dataset, say, real=False):
    M = load(dataset)
    out = outcome(M, dataset)
    at, sums = {}, {}                                    # step -> [(project, residual)]; project -> step -> residuals
    for p, s, _, e in residuals(M, dataset, field=None):
        if p in out:
            at.setdefault(s, []).append((p, e))
            sums.setdefault(p, {}).setdefault(s, []).append(e)
    own = {p: {s: sum(v) / len(v) for s, v in x.items()} for p, x in sums.items()}
    steps = sorted(s for s, v in at.items() if len(v) >= STEP)
    if len(steps) < 5:
        say(f"{dataset}: {len(steps)} steps with {STEP}+ projects, too few")
        return
    projects = sorted(own)
    rate = sum(out[p] for p in projects) / len(projects)
    planted = sorted(steps, key=lambda s: -len(at[s]))[:PLANTED]
    say(f"{dataset}: {len(steps)} steps, {len(projects)} projects, bad outcome rate {rate:.0%}; outcomes "
        f"{'as recorded' if real else 'dealt afresh'}, a bad outcome planted in the longest quarter at one step; "
        f"{WORLDS} worlds each")
    bar = Progress(f"{dataset} worlds", len(planted) * len(LIFTS) * WORLDS)
    found = {}
    for s in planted:
        high = q([e for _, e in at[s]], 0.75)
        longest = {p for p, e in at[s] if e >= high}
        for lift in LIFTS:
            first = {"alone": 0, "net": 0}
            for w in range(WORLDS):
                bar.step()
                rng = random.Random(f"{dataset} {s} {lift} {w}")
                dealt = [out[p] for p in projects]
                if not real:
                    rng.shuffle(dealt)
                made = {p: 1 if (p in longest and rng.random() < lift) else o for p, o in zip(projects, dealt)}
                mean = sum(made.values()) / len(made)
                gap = {p: made[p] - mean for p in projects}
                alone = {t: credit([(e, gap[p]) for p, e in at[t]]) for t in steps}
                net = together(own, gap, steps, lambda p: True)
                first["alone"] += max(steps, key=lambda t: alone[t]) == s
                ranked = [t for t in steps if net[t] is not None]
                first["net"] += bool(ranked) and max(ranked, key=lambda t: net[t]) == s
            found[(s, lift)] = first["net"] / WORLDS
            say(f"  {s} ({len(at[s])} projects), {100 * lift:.0f} points more bad in its longest quarter: the most "
                f"credit in {first['alone'] / WORLDS:.0%} of worlds alone, {first['net'] / WORLDS:.0%} net")
    chance = 1 / len(steps)
    if real:
        ok = all(found[(s, 0.10)] >= 0.8 for s in planted)
        say(f"  pass mark (net: 10 points found first in 80%+ at each step): {'passed' if ok else 'not passed'}")
        return
    ok = all(found[(s, 0.10)] >= 0.8 for s in planted) and all(found[(s, 0.0)] <= 2 * chance for s in planted)
    say(f"  pass mark (net: 10 points found first in 80%+ at each step; none in {2 * chance:.0%} or fewer): "
        f"{'passed' if ok else 'not passed'}")


def severity(dataset, say):
    M = load(dataset)
    out = outcome(M, dataset)
    rows = [(p, s, e) for p, s, _, e in residuals(M, dataset, field=None) if p in out]
    sums = {}
    for p, s, e in rows:
        sums.setdefault(p, {}).setdefault(s, []).append(e)
    real = {p: {s: sum(v) / len(v) for s, v in x.items()} for p, x in sums.items()}
    projects = sorted(real)
    count = {}
    for p in projects:
        for s in real[p]:
            count.setdefault(s, [0, 0])[0 if half(p) else 1] += 1
    steps = sorted(s for s, (a, b) in count.items() if a >= STEP // 2 and b >= STEP // 2)
    if len(steps) < 5:
        say(f"{dataset}: {len(steps)} steps with {STEP // 2}+ projects in each half, too few")
        return
    rate = sum(out[p] for p in projects) / len(projects)
    spread = statistics.pstdev([sum(x.values()) / len(x) for x in real.values()])
    say(f"{dataset}: {len(steps)} steps, {len(projects)} projects, bad outcome rate {rate:.0%}; a severity of each "
        f"project's own (sd {spread:.2f} in log) added to its residuals, {100 * SEVERITY:.0f} points more bad for each "
        f"sd; no step tied to the outcome; {WORLDS} worlds")
    bar = Progress(f"{dataset} worlds", WORLDS)
    held = {"alone": 0, "net": 0}
    positive = {"alone": [], "net": []}
    for w in range(WORLDS):
        bar.step()
        rng = random.Random(f"{dataset} severity {w}")
        z = {p: rng.gauss(0, 1) for p in projects}
        own = {p: {s: e + spread * z[p] for s, e in real[p].items()} for p in projects}
        made = {p: 1 if rng.random() < min(1.0, max(0.0, rate + SEVERITY * z[p])) else 0 for p in projects}
        mean = sum(made.values()) / len(made)
        gap = {p: made[p] - mean for p in projects}
        rows_at = lambda s, h: [(own[p][s], gap[p]) for p in projects if s in own[p] and half(p) == h]
        a = [credit(rows_at(s, True)) for s in steps]
        b = [credit(rows_at(s, False)) for s in steps]
        r = spearman(a, b)
        held["alone"] += r is not None and r >= HOLDS
        positive["alone"].append(sum(credit(rows_at(s, True) + rows_at(s, False)) > 0 for s in steps) / len(steps))
        ja, jb = together(own, gap, steps, half), together(own, gap, steps, lambda p: not half(p))
        both = [s for s in steps if ja[s] is not None and jb[s] is not None]
        r = spearman([ja[s] for s in both], [jb[s] for s in both]) if len(both) >= 5 else None
        held["net"] += r is not None and r >= HOLDS
        joint = together(own, gap, steps, lambda p: True)
        known = [s for s in steps if joint[s] is not None]
        positive["net"].append(sum(joint[s] > 0 for s in known) / len(known) if known else 0.0)
    for how in ("alone", "net"):
        say(f"  {how}: credit holds between halves (+{HOLDS} or more) in {held[how] / WORLDS:.0%} of worlds; "
            f"positive at {statistics.mean(positive[how]):.0%} of steps on average")
    ok = held["net"] / WORLDS <= 0.10
    say(f"  pass mark (net: holds in 10% of worlds or fewer): {'passed' if ok else 'not passed'}")


def main(which, *how):
    if which not in ("all", *OUTCOMES):
        sys.exit(f"credit_backwards_planted: {which} is not one of {', '.join(OUTCOMES)}")
    arm = "severity" if "severity" in how else "real" if "real" in how else None
    for dataset in OUTCOMES:
        if which in ("all", dataset):
            with across("credit-backwards-planted.txt", f"{dataset} {arm}" if arm else dataset, list(OUTCOMES)):
                say = lambda s="": print(s, flush=True)
                severity(dataset, say) if arm == "severity" else run(dataset, say, arm == "real")


if __name__ == "__main__":
    main(*sys.argv[1:])
