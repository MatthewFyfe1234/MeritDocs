"""The validator's level as a context on the validation's outcome (2026-12-30, data/hot/testing-ideas.md, The
validator's level and the outcome). The Tasking Manager grades each volunteer beginner, intermediate, advanced or super
mapper, and the stricter grades invalidate more of what they check. Whether the grade of the validator who first
locked the task sharpens the forecast of its outcome, beyond everyone's records.

The level is each volunteer's at the fetch (importers.import_hot histories), not at the time of the validation, so a
volunteer who rose to it later carries it back: a context known after the event, which flatters it. The rework after
an invalidation is not in the trace (the first pass is taken), so its forecast is not tested here.

On the dataset's folds, each tested task's validation outcome forecast two ways, its share of invalidated:

   everyone   the model's forecast from every past validation (business distribution, the descriptors the outcome uses)
   level      the same from the past validations by validators of the task's validator's level, everyone's where
              fewer than LEAST past tasks share it (business.implementation.contexts in_context_or_wider)

Scored by the Brier score, as skill against the base rate (the step's share invalidated in the past), each arm and
level against everyone; and by level, the mean forecast of each arm against the share invalidated.

   py -m testing.sources.hot.validator_level hot     writes data/hot/prospectingclaude/validator-level.txt"""

import json
import statistics as st
import sys
from collections import defaultdict

import business
import preparation
from business.analysis.forecasting import distribution
from business.implementation.contexts import in_context_or_wider
from importers.common import numbered
from importers.import_hot import HISTORIES, read_tasks
from simulation import results
from simulation.progress import Memo, Progress, plan

DATASET = "hot"
STEP, METRIC, VALUE = "validate", "outcome", "invalidated"
LEAST = 20                                               # past tasks the level needs, as prospecting's fallback


def levels():
    """{agent: level}, the volunteers' levels at the fetch, by the importer's numbering."""
    tasks = read_tasks()
    who = numbered((u for t in tasks.values() for s in t["steps"].values() for u in s["work"]), "v")
    out = {}
    for path in HISTORIES.glob("*.json"):
        h = json.loads(path.read_text(encoding="utf-8"))
        if not h.get("missing") and h.get("user") in who and h.get("level"):
            out[who[h["user"]]] = h["level"].split()[0].lower()
    return out


def main(whose="validator"):
    """whose: the validator (the task's validation's own agent) or, mapper (2026-12-30, after the validator's level
       reached only 50 tasks), the mapper's: the sole agent of the task's mapping outcome, the producer's
       qualification forecasting the control; read alike, by the mapper's level. Writes validator-level.txt or
       mapper-level.txt."""
    M = business.load_model(DATASET)
    S, mu, T, uses = M["selections"], M["mu"], M["T"], M["uses"].get(METRIC)
    level = levels()
    sole = lambda r: next(iter(r.agents)) if r.agents and len(r.agents) == 1 else None   # agents are a set
    mapper = {r.project: sole(r) for r in M["trace"] if r.step == "map" and r.metric == METRIC}
    agent_of = sole if whose == "validator" else (lambda r: mapper.get(r.project))
    # one function a level, the same from call to call, so the memo keeps each level's records once
    context = {L: (lambda L: lambda r: level.get(agent_of(r)) == L)(L) for L in set(level.values())}
    actual = {r.project: (r.value, agent_of(r)) for r in M["trace"] if r.step == STEP and r.metric == METRIC}
    planned = plan(preparation.folds(M, preparation.settings(DATASET)), lambda i: i in actual)
    bar = Progress(f"{DATASET} {STEP} {METRIC} by level", sum(len(c) for _, c in planned))
    rows, memo = [], Memo()                              # (level, everyone, level's, base rate, invalidated)
    for fold, chosen in planned:
        shared = memo.of(fold.past)
        past = [r.value for r in fold.past if r.step == STEP and r.metric == METRIC]
        held = defaultdict(list)                         # each task's own value in the past, for the base rate
        for r in fold.past:
            if r.step == STEP and r.metric == METRIC:
                held[r.project].append(r.value)
        for i in chosen:
            bar.step()
            value, agent = actual[i]
            L = level.get(agent)
            if L is None:
                continue
            others = list(past)
            for v in held.get(i, []):
                others.remove(v)
            every = distribution(STEP, METRIC, i, fold.past, S, mu, T, uses=uses, memo=shared)
            own = in_context_or_wider(STEP, METRIC, i, fold.past, S, mu, T, context[L], LEAST, shared, uses=uses)
            if not others or not every or not own:
                continue
            share = lambda x: x.count(VALUE) / len(x)
            rows.append((L, share(every), share(own), share(others), value == VALUE))
    lines = []
    say = lambda s="": (print(s, flush=True), lines.append(s))
    say(f"hot: the validation's outcome, the share forecast {VALUE}, everyone's against the {whose}'s level "
        f"(everyone's below {LEAST} past tasks); {len(rows)} tasks with a level")
    if rows:
        brier = lambda k: st.mean((x[k] - x[4]) ** 2 for x in rows)
        base, every, own = brier(3), brier(1), brier(2)
        skill = lambda b, ref: f"{1 - b / ref:+.3f}" if ref else "-"
        say(f"  Brier: base rate {base:.4f}, everyone {every:.4f} (skill {skill(every, base)}), level {own:.4f} "
            f"(skill {skill(own, base)}; against everyone {skill(own, every)})")
        for L in sorted({x[0] for x in rows}):
            v = [x for x in rows if x[0] == L]
            say(f"  {L} ({len(v)}): forecast everyone {st.mean(x[1] for x in v):.2f}, level {st.mean(x[2] for x in v):.2f};"
                f" {VALUE} {st.mean(x[4] for x in v):.2f}")
    (results(DATASET) / f"{whose}-level.txt").write_text("\n".join(lines) + "\n", encoding="utf-8")


if __name__ == "__main__":
    main(*[a for a in sys.argv[1:] if a != DATASET])     # the dataset named first, for the suite's folders
