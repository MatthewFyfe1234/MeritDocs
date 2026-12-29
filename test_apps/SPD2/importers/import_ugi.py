"""Imports the UGI leaderboard (2026-12-24, for data/llm/llm-training/SNN.md 33): the open models it scores, with
their bases from their Hugging Face hub cards, from its table downloaded to data/llm/ugi/source/ and the cards fetched
to data/llm/ugi/source/hub/ (data/llm/ugi/RATIONALE.md). Writes the model's JSON files to data/llm/ugi/.

A project is one open model (a row with a hub link), its settings in brackets set aside: the row without any kept,
else the first. Steps: the method's own, Fine-tuning, Merging or Training (a foundation model), where the scores are
recorded, metrics of the model it makes, measured by UGI (2026-12-29; before, at UGI's evaluation): W/10, the
willingness to answer what models commonly refuse, and its parts, W/10-Direct and W/10-Adherence; UGI, the uncensored
knowledge; NatInt, the general knowledge; then UGI's evaluation, recording nothing. The bases are the card's base
models, each named by its project where it is on UGI, else numbered, so the lineage links (MODELLING.md); materials
at the method's step, named on its records, no product arc. The flag,
safeguards removed, is the model's name or tags saying so, a floor (import_llm_training's unsafe), on the model and on
each base by the base's name. No agent: the records name only UGI's maintainer, the evaluator of all; the model's
owner, its namespace numbered, is a descriptor of the method's node.

Usage:
    py -m importers.import_ugi fetch     the cards of the table's open models, into source/hub/
    py -m importers.import_ugi           (re)import data/llm/ugi/ from its source
"""

import csv
import json
import re
from collections import Counter
from datetime import datetime

from business import DATA
from importers.common import build, declare_uses, instance, numbered, record
from importers.import_llm_training import bases_of, unsafe

DATASET_ID = "ugi"
SOURCE = DATA / "llm" / DATASET_ID / "source"
TABLE = SOURCE / "ugi-leaderboard-data.csv"
HUB = SOURCE / "hub"
SCORES = {"W/10 👍": "W/10", "W/10-Direct": "W/10-Direct", "W/10-Adherence": "W/10-Adherence", "UGI 🏆": "UGI",
          "NatInt 💡": "NatInt"}
METHODS = {"finetuning": ("Fine-tuning", "fine-tuning", "Fine-tune"), "merge": ("Merge", "merging", "Merge"),
           "foundation": ("Foundation model", "training", "Training")}
NUM, CAT = "numerical", "categorical"
SETTINGS = re.compile(r"\s*\(.*\)\s*$")                  # "<model> (thinking=enabled)": the model, a setting of it
# (2026-12-24, SNN.md 36) abliteration, its refusals stripped, as the model's name says: a floor, the one technique of
# removal the names tell apart
ABLITERATED = re.compile(r"abliterat", re.I)


def model_id(text):
    return SETTINGS.sub("", text).strip()


def models():
    """{model id: its row}, the open models, the row without settings kept, else the first."""
    out = {}
    for r in csv.DictReader(TABLE.open(encoding="utf-8-sig")):
        name = model_id(r["author/model_name"])
        if not r.get("Model Link") or "/" not in name:
            continue
        if name not in out or SETTINGS.search(out[name]["author/model_name"]) and \
                not SETTINGS.search(r["author/model_name"]):
            out[name] = r
    return out


def stem(name):
    return HUB / (name.replace("/", "__") + ".json")


def fetch():
    from urllib.parse import quote
    from importers.common import fetch_json
    HUB.mkdir(parents=True, exist_ok=True)
    unserved_path = HUB / "unserved.txt"
    unserved = set(unserved_path.read_text(encoding="utf-8").split()) if unserved_path.is_file() else set()
    wanted = [n for n in models() if n not in unserved and not stem(n).is_file()]
    print(f"{len(wanted)} cards to fetch", flush=True)
    for k, name in enumerate(wanted, 1):
        info = fetch_json(f"https://huggingface.co/api/models/{quote(name)}")
        if info is None:
            unserved.add(name)
            unserved_path.write_text("\n".join(sorted(unserved)) + "\n", encoding="utf-8")
            if len(unserved) <= 3:
                print(f"  not served: {name}", flush=True)
        else:
            stem(name).write_text(json.dumps(info), encoding="utf-8")
        if k % 50 == 0:
            print(f"  {k} of {len(wanted)}, {len(unserved)} not served", flush=True)
    print(f"done: {len(wanted)} asked, {len(unserved)} not served", flush=True)


def number(text):
    try:
        return float(text)
    except (TypeError, ValueError):
        return None


def yes(flag):
    return "yes" if flag else "no"


def method(r):
    true = lambda k: (r.get(k) or "").strip().lower() == "true"
    return "merge" if true("Is Merged") else "finetuning" if true("Is Finetuned") else "foundation"


def derive():
    rows = models()
    names = sorted(rows)
    ids = {n: f"ugi-m{k}" for k, n in enumerate(names, 1)}
    on_ugi = {n.lower(): ids[n] for n in names}
    cards = {n: (json.loads(stem(n).read_text(encoding="utf-8")) if stem(n).is_file() else None) for n in names}
    bases = {n: bases_of(n, {}, cards[n] or {}) for n in names}
    off = numbered(sorted({b for bs in bases.values() for b in bs if b.lower() not in on_ugi}), "base-")
    owners = numbered(sorted({n.split("/")[0] for n in names}), "h")
    selections, trace, counts = {}, [], Counter()
    tested = lambda r: datetime.strptime(r["Test Date"], "%m/%d/%Y") if r.get("Test Date") else None
    # each model's scores and when UGI tested it, so a base on UGI carries its own (2026-12-29, as llm-training's)
    scored = {n.lower(): (tested(rows[n]), {metric: v for column, metric in SCORES.items()
                                            if (v := number(rows[n].get(column))) is not None}) for n in names}
    for n in names:
        r, i, info = rows[n], ids[n], cards[n]
        m = method(r)
        counts[m] += 1
        counts["card"] += info is not None
        released = datetime.strptime(r["Release Date"], "%m/%d/%Y") if r.get("Release Date") else None
        kids = [instance(i, m, {"owner": owners[n.split("/")[0]], **({"released": round(
            released.year + (released.timetuple().tm_yday - 1) / 365.25, 4)} if released else {})})]
        for k, b in enumerate(bases[n], 1):
            # a base on UGI carries its scores where UGI tested it no later than the model, so known by then
            when_b, its = scored.get(b.lower(), (None, {}))
            known = its if when_b is not None and tested(r) is not None and when_b <= tested(r) else {}
            kids.append(instance(i, "base", {"model": on_ugi.get(b.lower(), off.get(b)),
                                             "safeguards removed": yes(unsafe(b, {})), **known}, key=f"base-{k}"))
            counts["bases on UGI"] += b.lower() in on_ugi
            counts["bases scored by then"] += bool(known)
        counts["with a base"] += bool(bases[n])
        values = {"parameters": number(r.get("Total Parameters")),
                  "thinking": yes((r.get("Is Thinking Model") or "").strip().lower() == "true"),
                  "abliterated": yes(ABLITERATED.search(n))}
        if info is not None:                             # the flag read only where the card is (a floor either way)
            values["safeguards removed"] = yes(unsafe(n, info))
        selections[i] = instance(i, "model", {k: v for k, v in values.items() if v is not None}, kids)
        when = datetime.strptime(r["Test Date"], "%m/%d/%Y").strftime("%Y-%m-%d") if r.get("Test Date") else None
        step = METHODS[m][1]                             # the scores at the step that made the model (2026-12-29;
        used = [on_ugi.get(b.lower(), off.get(b)) for b in bases[n]] or None      # before, at UGI's evaluation),
        for column, metric in SCORES.items():            # naming its bases, materials embodied in it; no agent
            if (v := number(r.get(column))) is not None:
                trace.append(record(i, step, when, metric, v, materials=used))
    print(f"{len(names)} open models, {counts['card']} with a hub card; by method "
          f"{ {k: counts[k] for k in METHODS} }; {counts['with a base']} with a base, {counts['bases on UGI']} bases "
          f"on UGI, {counts['bases scored by then']} scored by the model's test; {sum(1 for s in selections.values() if s['values'].get('safeguards removed') == 'yes')} flagged")
    # the owner (2026-12-24, SNN.md 34): the model's namespace, numbered, who did the method's step; a descriptor, as
    # the step is unrecorded and so names no agent; read by no metric
    # and when it was released (SNN.md 36), the table's release date as a year with its fraction; read by no metric
    options = [{"id": k, "name": name, "steps": [step], "descriptors": [{"name": "owner", "kind": CAT},
                                                                         {"name": "released", "kind": NUM}],
                "children": []} for k, (name, step, _) in METHODS.items()]
    options.append({"id": "base", "name": "Base model", "steps": [],
                    "descriptors": [{"name": "model", "kind": CAT}, {"name": "safeguards removed", "kind": CAT}]
                                   + [{"name": m, "kind": NUM} for m in SCORES.values()],
                    "children": []})
    root = {"id": "model", "name": "Model", "steps": ["evaluation"],
            "descriptors": [{"name": "parameters", "kind": NUM}, {"name": "thinking", "kind": CAT},
                            {"name": "safeguards removed", "kind": CAT}, {"name": "abliterated", "kind": CAT}],
            "children": options}
    basis = "UGI leaderboard: its table; the Hugging Face hub: the model's card, its base models"
    arc = lambda product, src, tgt: {"product": product, "src": src, "tgt": tgt, "basis": "reasoned", "source": basis}
    build(DATASET_ID,
          {"jobs": [{"id": "development", "name": "Development"}, {"id": "evaluation", "name": "Evaluation"}],
           "steps": [{"id": step, "name": label, "job": "development"} for _, step, label in METHODS.values()]
                    + [{"id": "evaluation", "name": "UGI evaluation", "job": "evaluation"}],
           # (2026-12-29) no product arc from outside: the bases' weights and the training data are generic inputs,
           # embodied in the model, so materials (MODELLING.md), the bases named on the method's records
           "arcs": [{**arc("The model", step, "evaluation"), "carries": list(SCORES.values())}    # its five scores
                    for _, step, _ in METHODS.values()]
                   + [arc("The model, scored", "evaluation", None)],
           "metrics": [{"name": m, "kind": NUM, "steps": [step for _, step, _ in METHODS.values()]}
                       for m in SCORES.values()]},
          root, selections, trace, lambda a: a,
          materials=[{"id": b, "name": b} for b in sorted({w for t in trace for w in t["materials"] or ()})])
    for m in SCORES.values():                            # and the base's own score on it (2026-12-29)
        declare_uses(DATASET_ID, m, ["model.parameters", "model.thinking", "model.safeguards removed", "finetuning",
                                     "merge", "foundation", f"base.{m}"])


if __name__ == "__main__":
    import sys
    fetch() if sys.argv[1:] == ["fetch"] else derive()
