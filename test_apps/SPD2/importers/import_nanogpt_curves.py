"""Imports the NanoGPT speedrun's training runs (2026-12-29, data/llm/llm-training/SNN.md 70, after a review: the work
as it runs): the short track's accepted records' run logs, from the repository downloaded to
data/llm/llm-training/source/modded-nanogpt, read as importers.import_modded_nanogpt reads them. Writes the model's
JSON files to data/llm/nanogpt-curves/.

A project is one run, a seed, of an accepted record ("r<n>-<k>"): training a GPT-2 small model to 3.28 validation
loss on FineWeb, on 8 H100s. Its one step, Train (Research), is repeated: each block of training steps between two
validation evaluations (125 or 250 training steps, 5 in the earliest logs, the last block shorter where the
schedule does not divide) is a record of the step, its minutes (the block's training time,
summing to the run's) and the validation loss of the checkpoint it delivers (the product Checkpoint, y_m(e), so the
loss is the checkpoint's, not the step's). Each record dated by the record's day and the run's elapsed training time
at the block's end, a system time, which orders the blocks. The model and each Checkpoint leave from Train. The root's descriptors: the steps the run plans
(its schedule's length, the logs' "step:x/N"), and its record (read by no metric). No agent (the contributors are the
record's, not the run's), no tools or materials (the speedrun dataset holds them).

Left out, counted: the evaluation at step 0 (no training before it); a run on other than 8 GPUs; a log with no last
step, or evaluating only at its ends.

Usage:
    py -m importers.import_nanogpt_curves     (re)import data/llm/nanogpt-curves/ from its source
"""

from collections import Counter
from datetime import datetime, timedelta

from importers.common import build, declare_uses, instance, record, records_as
from importers.import_modded_nanogpt import GPU, STEP, contributors, logs, table

DATASET_ID = "nanogpt-curves"
RECORDS = records_as("end", "minutes", 1 / 60)
NUM, CAT = "numerical", "categorical"


def blocks(text):
    """[(step, planned steps, loss, ms)] of a log's validation evaluations, in order; None where it has no last step."""
    out = [(int(s), int(n), float(loss), int(ms)) for s, n, loss, ms in STEP.findall(text)]
    return out if out and out[-1][0] == out[-1][1] else None


def derive():
    rows, dropped = table(), Counter()
    rows = [r for r in rows if contributors(r[4]) is not None]
    selections, trace, lengths = {}, [], Counter()
    for n, when, _, link, _ in rows:
        k = 0
        for p in logs(link) if link else []:
            text = p.read_text(encoding="utf-8", errors="replace")
            if len(GPU.findall(text)) not in (0, 8):
                dropped["a run on other than 8 GPUs"] += 1
                continue
            got = blocks(text)
            if not got:
                dropped["a log with no last step"] += 1
                continue
            if len(got) < 3:
                dropped["a log evaluating only at its ends, no curve"] += 1
                continue
            k += 1
            i = f"r{n}-{k}"
            planned = got[-1][1]
            selections[i] = instance(i, "model", {"planned steps": planned, "record": f"r{n}"})
            start = datetime.combine(when, datetime.min.time())
            for (s0, _, _, ms0), (s1, _, loss, ms1) in zip(got, got[1:]):
                at = (start + timedelta(milliseconds=ms1)).isoformat(sep=" ")
                trace.append(record(i, "train", at, "minutes", round((ms1 - ms0) / 60000, 5)))
                trace.append({**record(i, "train", at, "loss", loss), "product": "Checkpoint"})
                lengths[s1 - s0] += 1
            dropped["the evaluation at step 0"] += got[0][0] == 0
    print(f"{len(selections)} runs of {len({s['values']['record'] for s in selections.values()})} records; "
          f"{len(trace) // 2} blocks, by length {dict(lengths)}; left out {dict(dropped)}")
    root = {"id": "model", "name": "Model", "steps": ["train"],
            "descriptors": [{"name": "planned steps", "kind": NUM}, {"name": "record", "kind": CAT}],
            "children": []}
    build(DATASET_ID,
          {"jobs": [{"id": "research", "name": "Research"}],
           "steps": [{"id": "train", "name": "Train", "job": "research"}],
           "arcs": [{"product": p, "src": "train", "tgt": None, "basis": "reasoned",
                     "source": "modded-nanogpt: the runs' logs"} for p in ("The model", "Checkpoint")],
           "metrics": [{"name": "minutes", "kind": NUM, "steps": ["train"]},
                       {"name": "loss", "kind": NUM, "steps": ["train"]}]},
          root, selections, trace, lambda a: a, records=RECORDS)
    for m in ("minutes", "loss"):
        declare_uses(DATASET_ID, m, ["model.planned steps"])


if __name__ == "__main__":
    derive()
