"""A placebo for context: each step the dataset gives a context is forecast instead in a fake one, the real context's
values shuffled across the records' times, so each value holds as many records as it really does (most work in
working hours, say) and the placebo thins the past records as the real context does, but means nothing. Where the
real context sharpens a step and the placebo does not, the gain is the context's information, not chance from the
narrower records.

   py -m simulation.placebo <dataset> <metric> <per_fold> [salt]
       writes data/<dataset>/prospectingclaude/evaluation-<metric>-placebo[salt].json and prints the steps beside the saved runs with
       the real context and none, where they exist; each salt a different fake split, so several runs show the
       spread a meaningless split gives
   py -m simulation.placebo <dataset> <metric> <per_fold> [salt] kind=<categorical|numerical> [offset=<n>]
       the context, its placebo and none, each reading only the descriptors of that kind (see of_kind); offset, the
       tested projects shifted (evaluation.OFFSET), a replication on others"""

import hashlib
import json
import sys

import business
from business.analysis import forecasting
from simulation import evaluation, results
from simulation.hooks import model

LEVELS = {"hour": 24, "weekday": 7, "month": 12}


def fake(n, salt):
    """A value from 0 to n - 1 for each time, unrelated to it: MD5 of the salt and the time, each salt a different
       random split. Every value thins the records alike, as no real context does: kept for the runs made with it;
       shuffled is the placebo to use."""
    return lambda time: str(int(hashlib.md5(f"{salt}|{time}".encode()).hexdigest(), 16) % n)


def key(time):
    """A time as one form whatever its source, a record's ("2022-05-01T08:00") or a step's start as preparation.began
       gives it ("2022-05-01 08:00:00"), so the two find the same placebo value."""
    from datetime import datetime
    try:
        return datetime.fromisoformat(str(time)[:19].replace(" ", "T")).isoformat(sep=" ")
    except ValueError:
        return str(time)


def shuffled(name, trace, salt=0):
    """The named context's real values (CONTEXTS) shuffled across the trace's record times, each salt a different
       shuffle: as many values as the real context, each as common, unrelated to the time. A time not among the
       records' (a step's start read back from an end-dated record) draws from the same shuffled values by a hash of
       it, so it too gets a value unrelated to the time rather than none."""
    import random
    real = forecasting.CONTEXTS[name]
    times = sorted({key(r.time) for r in trace if r.time})
    values = [real(t) for t in times]
    random.Random(f"{name}|{salt}").shuffle(values)
    mapping = dict(zip(times, values))
    drawn = lambda k: values[int(hashlib.md5(f"{salt}|{k}".encode()).hexdigest(), 16) % len(values)]
    return lambda time: mapping.get(key(time)) or drawn(key(time))


def main(dataset_id, metric, per_fold, salt=0):
    trace = business.load_model(dataset_id)["trace"]
    for name in LEVELS:
        forecasting.CONTEXTS["placebo-" + name] = shuffled(name, trace, salt)
    with model(contexts=lambda M: {s: "placebo-" + c for s, c in M["contexts"].items()}):
        e = evaluation.evaluation(dataset_id, per_fold=per_fold, metric=metric, contexts=True)
    folder = results(dataset_id)
    (folder / f"evaluation-{metric}-placebo{salt or ''}.json").write_text(json.dumps(e, indent=1, default=str),
                                                                       encoding="utf-8")
    saved = {k: json.loads(p.read_text(encoding="utf-8"))
             for k, p in [("context", folder / f"evaluation-{metric}.json"),
                          ("none", folder / f"evaluation-{metric}-nocontext.json")] if p.is_file()}
    pct = lambda x: "-" if x is None else f"{100 * x:.0f}%"
    two = lambda x: "-" if x is None else f"{x:.2f}"            # a step none of its forecasts reached
    contexts = business.load_model(dataset_id)["contexts"]
    print(f"{dataset_id} {metric}: typical error, over at r 0.8 in brackets")
    for s, v in e["steps"].items():
        if s not in contexts:
            continue
        cells = [f"{k} {pct(o['steps'][s]['typical']['model'])} ({two(o['steps'][s]['summary']['0.8']['model'])})"
                 for k, o in saved.items() if s in o["steps"]]
        print(f"  {s} ({contexts[s]}, n {v['n']}): placebo {pct(v['typical']['model'])} "
              f"({two(v['summary'][0.8]['model'])}) | " + " | ".join(cells))
    whole = lambda o: (o.get("every_step") or o)["typical"].get("model")   # scored by step: every step's together
    print(f"  {'every step' if 'every_step' in e else 'whole'}: placebo {pct(whole(e))} | "
          + " | ".join(f"{k} {pct(whole(o))}" for k, o in saved.items()))


def of_kind(dataset_id, metric, per_fold, kind, salt=0):
    """The context, its placebo and none, each with the forecast reading only the descriptors of one kind
       (descriptors.of_kind; 2026-12-01: whether a context and the descriptors that help combine), saved as
       evaluation-<metric>-<kind>-<arm>.json, and the steps and the whole (or every step) printed side by side."""
    from simulation.descriptors import of_kind as uses_of
    trace = business.load_model(dataset_id)["trace"]
    for name in LEVELS:
        forecasting.CONTEXTS["placebo-" + name] = shuffled(name, trace, salt)
    folder, runs = results(dataset_id), {}
    for arm in ("context", "placebo", "none"):
        change = {"uses": uses_of(metric, kind)}
        if arm == "placebo":
            change["contexts"] = lambda M: {s: "placebo-" + c for s, c in M["contexts"].items()}
        with model(**change):
            runs[arm] = evaluation.evaluation(dataset_id, per_fold=per_fold, metric=metric, contexts=arm != "none")
        offset = f"-offset{evaluation.OFFSET}" if evaluation.OFFSET else ""
        (folder / f"evaluation-{metric}-{kind}-{arm}{offset}.json").write_text(
            json.dumps(runs[arm], indent=1, default=str), encoding="utf-8")
    pct = lambda x: "-" if x is None else f"{100 * x:.0f}%"
    whole = lambda o: (o.get("every_step") or o)["typical"].get("model")
    print(f"{dataset_id} {metric}, reading the {kind} descriptors only: typical error, context | placebo | none")
    for s in runs["context"]["steps"]:
        print(f"  {s}: " + " | ".join(pct(runs[a]["steps"].get(s, {}).get("typical", {}).get("model")) for a in runs))
    print("  every step: " + " | ".join(f"{a} {pct(whole(e))}" for a, e in runs.items()))


if __name__ == "__main__":
    kind = next((a.split("=", 1)[1] for a in sys.argv[4:] if a.startswith("kind=")), None)
    evaluation.OFFSET = next((int(a.split("=", 1)[1]) for a in sys.argv[4:] if a.startswith("offset=")), 0)
    rest = [a for a in sys.argv[4:] if "=" not in a]
    salt = int(rest[0]) if rest else 0
    if kind:
        of_kind(sys.argv[1], sys.argv[2], int(sys.argv[3]), kind, salt)
    else:
        main(sys.argv[1], sys.argv[2], int(sys.argv[3]), salt)
