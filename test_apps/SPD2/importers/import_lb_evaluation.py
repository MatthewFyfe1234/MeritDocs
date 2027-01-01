"""Imports the Open LLM Leaderboard's evaluation as its own process (2026-12-29, data/llm/CLAIMS.md 6 to 15): its
requests (data/llm/llm-training/source/leaderboard-requests) and its result files (leaderboard-results), one agent,
the leaderboard, doing the same work every time on what owners submit. Writes the model's JSON files to
data/llm/lb-evaluation/.

A project is one request, finished or failed, numbered ("q<n>"), as a model's name carries its owner's; pending and
deleted ones left out. The root, the model submitted, described as the request describes it: its parameters,
precision, weight type, architecture, the leaderboard's type, whether it is evaluated with its chat template, whether
its sender is its owner, and how many of its requests failed before (rework, known when it is submitted).

Steps, both the leaderboard's (Evaluation): Queue, from the submission to the job's start, the evaluator's backlog
(MODELLING.md: a resource's queue may be a step); and Evaluation, the job's run, timed by the harness (the result
file's total evaluation time), with whether the job failed. Minutes the one elapsed metric. A request with several
result files of its model at its precision and revision dated from its job's start on (re-runs of the same job, which
score identically) keeps each as a replicate of the run's time. Records dated at the step's start: the submission,
and the job's start (a failed job with no start, at its submission). Tools at Evaluation, on its time: the harness's
transformers version and the GPUs the result file names (none where it names none).

Usage:
    py -m importers.import_lb_evaluation     (re)import data/llm/lb-evaluation/ from its source
"""

import glob
import json
import re
from collections import Counter, defaultdict
from datetime import datetime, timezone

from business import DATA
from importers.common import build, declare_uses, instance, numbered, record, records_as

DATASET_ID = "lb-evaluation"
SOURCE = DATA / "llm" / "llm-training" / "source"
RECORDS = records_as("start", "minutes", 1 / 60)
NUM, CAT = "numerical", "categorical"
LEADERBOARD = "open-llm-leaderboard"
GPU = re.compile(r"GPU \d+: (.*)")
TYPES = (("pretrained", "pretrained"), ("continuously", "continued"), ("fine-tuned", "fine-tuned"),
         ("chat", "chat"), ("merge", "merge"), ("multimodal", "multimodal"))
ROOT = [("parameters", NUM), ("precision", CAT), ("weight type", CAT), ("architecture", CAT), ("type", CAT),
        ("chat template", CAT), ("sent by the owner", CAT), ("failed before", CAT)]   # (2026-12-29, SNN.md 10) a
# category, none, once or more: a categorical metric's forecast reads only categorical descriptors, so as a count it
# never reached the failure forecast (SNN.md 4)
USES = [f"model.{n}" for n, _ in ROOT]


def when(text):
    """A request's or a job's time as the trace writes it, in UTC."""
    t = datetime.fromisoformat(text.replace("Z", "+00:00"))
    if t.tzinfo:
        t = t.astimezone(timezone.utc).replace(tzinfo=None)
    return t.strftime("%Y-%m-%d %H:%M:%S")


def kind(text):
    text = (text or "").lower()
    return next((k for word, k in TYPES if word in text), "other")


def results():
    """{(model, dtype, revision): [(date, minutes, harness, gpus)]} from every result file with a total time."""
    out = defaultdict(list)
    for f in glob.glob(str(SOURCE / "leaderboard-results" / "*" / "*" / "*.json")):
        d = json.loads(open(f, encoding="utf-8").read())
        c = d.get("config") or {}
        try:
            minutes = float(d.get("total_evaluation_time_seconds")) / 60
        except (TypeError, ValueError):
            continue
        gpus = GPU.findall(d.get("pretty_env_info") or "")
        dtype = str(c.get("model_dtype") or "").replace("torch.", "")
        key = (d.get("model_name"), dtype, c.get("model_revision"))
        out[key].append((datetime.fromtimestamp(d.get("date") or 0, timezone.utc).replace(tzinfo=None), minutes,
                         f"transformers {d.get('transformers_version')}",
                         f"{len(gpus)} x {gpus[0].strip()}" if gpus else None))
    return out


def derive():
    files = sorted(glob.glob(str(SOURCE / "leaderboard-requests" / "*" / "*.json")))
    asked = [json.loads(open(f, encoding="utf-8").read()) for f in files]
    dropped = Counter(q.get("status") for q in asked if q.get("status") not in ("FINISHED", "FAILED"))
    asked = sorted((q for q in asked if q.get("status") in ("FINISHED", "FAILED") and q.get("submitted_time")),
                   key=lambda q: q["submitted_time"])
    ids = numbered([f"{q['model']}|{q['submitted_time']}|{q.get('precision')}" for q in asked], "q")
    found, used = results(), set()
    selections, trace, tools, counts = {}, [], {}, Counter()
    failed_so_far = Counter()
    for q in asked:
        i = ids[f"{q['model']}|{q['submitted_time']}|{q.get('precision')}"]
        owner = q["model"].split("/")[0]
        values = {"parameters": q.get("params") if isinstance(q.get("params"), (int, float)) else None,
                  "precision": (q.get("precision") or "").lower() or None,
                  "weight type": (q.get("weight_type") or "").lower() or None,
                  "architecture": q.get("architectures") or None, "type": kind(q.get("model_type")),
                  "chat template": "yes" if q.get("use_chat_template") else "no",
                  "sent by the owner": "yes" if (q.get("sender") or "").strip() == owner else "no",
                  "failed before": ("none", "once")[failed_so_far[q["model"]]] if failed_so_far[q["model"]] < 2
                                   else "more"}
        selections[i] = instance(i, "model", {k: v for k, v in values.items() if v is not None})
        sent = when(q["submitted_time"])
        began = when(q["job_start_time"]) if q.get("job_start_time") else None
        if began and began >= sent:
            wait = (datetime.fromisoformat(began) - datetime.fromisoformat(sent)).total_seconds() / 60
            trace.append(record(i, "queue", sent, "minutes", round(wait, 2), agents=[LEADERBOARD]))
        else:
            counts["no queue: no job start, or before the request"] += 1
        failed = q["status"] == "FAILED"
        at = began or sent
        trace.append(record(i, "evaluation", at, "failed", "yes" if failed else "no", agents=[LEADERBOARD]))
        if failed:
            failed_so_far[q["model"]] += 1
            counts["failed"] += 1
            continue
        key = (q["model"], (q.get("precision") or "").lower(), q.get("revision"))
        runs = [r for r in found.get(key, []) if began is None or r[0] >= datetime.fromisoformat(began)]
        runs = [r for r in runs if (key, r[0]) not in used]
        if not runs:
            counts["finished, no result file timed"] += 1
            continue
        for k, (d, minutes, harness, gpus) in enumerate(sorted(runs), 1):
            used.add((key, d))
            names = [harness] + ([gpus] if gpus else [])
            for n in names:
                tools.setdefault(n, n)
            trace.append(record(i, "evaluation", at, "minutes", round(minutes, 2), agents=[LEADERBOARD],
                                tools=names, run=str(k)))
        counts["finished, timed"] += 1
        counts["with re-runs"] += len(runs) > 1
    print(f"{len(selections)} requests; {dict(counts)}; left out {dict(dropped)}; tools {len(tools)}")
    root = {"id": "model", "name": "Model submitted", "steps": ["queue", "evaluation"],
            "descriptors": [{"name": n, "kind": k} for n, k in ROOT], "children": []}
    basis = "Open LLM Leaderboard: its requests and result files"
    build(DATASET_ID,
          {"jobs": [{"id": "evaluation", "name": "Evaluation"}],
           "steps": [{"id": "queue", "name": "Queue", "job": "evaluation"},
                     {"id": "evaluation", "name": "Evaluation", "job": "evaluation"}],
           "arcs": [{"product": "Model submitted", "src": None, "tgt": "queue", "basis": "reasoned", "source": basis},
                    {"product": "Model in its job", "src": "queue", "tgt": "evaluation", "basis": "reasoned",
                     "source": basis},
                    {"product": "Model scored", "src": "evaluation", "tgt": None, "basis": "reasoned",
                     "source": basis}],
           "metrics": [{"name": "minutes", "kind": NUM, "steps": ["queue", "evaluation"]},
                       {"name": "failed", "kind": CAT, "steps": ["evaluation"]}]},
          root, selections, trace, lambda a: "Open LLM Leaderboard" if a == LEADERBOARD else a,
          tools=[{"id": t, "name": t} for t in sorted(tools)], records=RECORDS)
    for m in ("minutes", "failed"):
        declare_uses(DATASET_ID, m, USES)


if __name__ == "__main__":
    derive()
