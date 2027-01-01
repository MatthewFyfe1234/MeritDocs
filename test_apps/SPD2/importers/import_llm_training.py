"""Imports the LLM production dataset (2026-12-23; before, MLPerf alone): the production of a language model, from its
training to its publication and evaluation, each source recording the steps it sees (data/llm-training/RATIONALE.md).
Reads MLCommons' MLPerf Training results, the rounds downloaded to data/llm-training/source/mlperf-training/
(training_results_v<round>, as published on GitHub), for the training steps timed in minutes; and the Open LLM
Leaderboard's contents with each model's Hugging Face hub card and commits (source/hub/), for the steps from a base
model to a scored model. Writes the model's JSON files.

The leaderboard's models (hub): each model is a project, the earliest of its evaluations kept. Its specification is
the model (parameters, architecture, precision, mixture of experts, its generation, safeguards removed where its name
or tags say so, a floor), its method (trained from scratch, continued pretraining, fine-tuning by kind, a LoRA adapter
among them, or a merge by its method), each of its bases by id, the datasets its card names and its publication
(licence, chat template). Steps: the method's own
(Train from scratch, untimed; Continue pretraining, Fine-tune or Merge, in days from the latest of its bases' creation on
the hub to the model's, so mostly how soon the base was taken up, not the work), where the six benchmarks' normalised
scores are recorded, metrics of the model it makes (2026-12-29); Upload, in minutes, the dataset's one elapsed metric,
from the model's creation to its last commit on or before the day it was submitted (the wait from it to the submission
no step, as no work); Leaderboard evaluation, the evaluation's CO2 cost and its queue. The bases are materials at the
method's step, each the base's own project where it is on the leaderboard, no product arc (2026-12-29). The model is
the root, its data, hardware, framework and training settings its descriptors (data/llm-training/RATIONALE.md). The
model's owner (its namespace) is the agent at the method's step, the scores naming none; the commits' authors at
Upload; the leaderboard at its evaluation.
People and models are numbered, so no name is kept.

MLPerf: each run is a project: one result_<n>.txt, a submission's run of a benchmark on one system, about ten to a submission,
differing by seed. The specification is the run described by its features, not the benchmark's name (2026-12-22):
the model (its parameters; pretraining with its sequence length, or LoRA fine-tuning with its rank and alpha), the
hardware, the software, the optimiser and the batching, as the run's log and the system's description give them. Three
steps, as the log times them (data/llm-training/RATIONALE.md): Initialise, init_start to init_stop, outside MLPerf's
score; Evaluate, every eval_start to eval_stop summed; Train, the rest of the run from run_start to run_stop, with the
evaluation rounds it took. The submitting organisation is the agent at every step, its
system, its framework's release and its accelerator the tools (the accelerator 2026-12-30: a chip type many
organisations run, where each system is one organisation's own; also a descriptor of the model). A run whose log does not end in success, or does not time a step, is
left out, counted.

Usage:
    py -m importers.import_llm_training        (re)import data/llm-training/ from its source/
    py -m importers.import_llm_training subtasks    (re)import data/llm-subtasks/, the hub's models with their subtasks
    py -m importers.import_llm_training fetch  the hub cards the download lacks, from the hub's API (see fetch)
"""

import json
import re
from collections import Counter
from datetime import datetime, timezone
from pathlib import Path

from business import DATA
from importers import leaderboard_results
from importers.cards import coefficients, recipe, training_record
from importers.common import build, declare_uses, hours, instance, numbered, number, record, records_as, slug, specification

DATASET_ID = "llm-training"
RECORDS = records_as("start", "minutes", 1 / 60)       # dated when the step began, timed in minutes
SOURCES = DATA / "llm" / DATASET_ID / "source"         # the three LLM sources' raw data (moved to data/llm, 2026-12-24)
SOURCE = SOURCES / "mlperf-training"
HUB = SOURCES / "hub"
BOARD = SOURCES / "open-llm-leaderboard-contents.jsonl"
REQUESTS = SOURCES / "leaderboard-requests"
STATS = SOURCES / "hub-stats" / "models.parquet"        # every model on the hub, its owner and its base's relation


def quantisers(least=20):
    """The hub's owners with least or more quantised copies of a base (2026-12-29, as SNN.md 87 reads them)."""
    import polars as pl
    if not STATS.is_file():
        return set()
    f = pl.scan_parquet(STATS).select(["author", pl.col("baseModels").struct.field("relation").alias("relation")])
    n = f.filter(pl.col("relation") == "quantized").group_by("author").len().filter(pl.col("len") >= least).collect()
    return set(n["author"].to_list())
LINE = re.compile(r":::MLLOG (\{.*\})")
F = "%Y-%m-%d %H:%M:%S"

BENCHMARKS = {"gpt3": "GPT-3 175B", "llama2_70b_lora": "Llama 2 70B LoRA", "llama31_8b": "Llama 3.1 8B",
              "llama31_405b": "Llama 3.1 405B"}
# each benchmark's model, as MLPerf's rules define it (the logs do not state it): (parameters in billions, LoRA)
MODEL = {"gpt3": (175, False), "llama2_70b_lora": (70, True), "llama31_8b": (8, False), "llama31_405b": (405, False)}
# the corpus each benchmark trains on, as MLPerf's rules define it
CORPUS = {"gpt3": "C4", "llama2_70b_lora": "GovReport", "llama31_8b": "C4", "llama31_405b": "C4"}
# the target quality, as MLPerf's rules set it (log perplexity; LoRA's evaluation loss), where a run's log does not
# state it: v5.1's logs, which state it, agree for the three they cover
TARGET = {"gpt3": 2.69, "llama2_70b_lora": 0.925, "llama31_8b": 3.3, "llama31_405b": 5.6}
# the framework's family, read from the system's description by the first of these its text names
FAMILY = [("nemo", "NeMo"), ("maxtext", "MaxText"), ("jax", "JAX"), ("rocm", "PyTorch ROCm"), ("pytorch", "PyTorch"),
          ("mxnet", "MXNet"), ("llmboost", "LLMBoost"), ("dgl", "DGL"), ("cuda", "CUDA")]
# the accelerator's memory in GB, by the unit the system's description writes it in
UNIT = {"gb": 1, "g": 1, "gib": 1, "mib": 1 / 1024, "mb": 1 / 1000, "tb": 1000}
# One organisation the source names two ways, the rounds' folders differing: {folder: as named in the latest rounds}
SAME = {"krai": "Krai", "QCT": "Quanta_Cloud_Technology"}
# One accelerator the systems name two ways: {as named on fewer runs: as named on more}
CHIP = {"habana gaudi2": "Intel Gaudi2", "intel(r) gaudi(r) 2 ai accelerator": "Intel Gaudi2", "nvidia h100-sxm-80gb": "NVIDIA H100-SXM5-80GB"}
# the jobs, the lanes, skillsets (2026-12-23, a review; MODELLING.md): Set-up, systems engineering; Development,
# training and building models, MLPerf's Evaluate with it as the developer runs it inside the run; Publication, release
# and documentation, apart though its owner mostly does it, as a role that may split off; Evaluation, the leaderboard's
STEPS = {"initialise": ("Initialise", "setup"), "train": ("Train", "development"),
         "evaluate": ("Evaluate", "development"), "from-scratch": ("Train from scratch", "development"),
         "continuing": ("Continue pretraining", "development"), "fine-tuning": ("Fine-tune", "development"),
         "merging": ("Merge", "development"), "upload": ("Upload", "publication"),
         "leaderboard": ("Leaderboard evaluation", "evaluation")}
# each hub method's step (2026-12-23, a review: the methods process variants, not one Derive); trained from scratch its
# own (2026-12-29), untimed, as the hub does not see the training, so every model has the step that makes it
STEP_OF = {"scratch": "from-scratch", "continued": "continuing", "finetuning": "fine-tuning", "merge": "merging"}
MADE_AT = list(STEP_OF.values())                         # the steps that make a hub model, where its scores are recorded
# the six benchmarks, each a metric of the model, recorded at the step that made it (2026-12-29; before, at the
# leaderboard's evaluation, which measures them), dated when evaluated, no agent named as none executed that step there;
# by their normalised scores
BENCH = ["IFEval", "BBH", "MATH Lvl 5", "GPQA", "MUSR", "MMLU-PRO"]
# (2026-12-29, SNN.md 81, 107, 110) the subtasks of BBH, GPQA, MATH Lvl 5 and MUSR, each a metric of its own beside
# them (MODELLING.md: the components, not their average), as the result files name them, in points (the files' 0 to 1
# by 100), recorded as the benchmarks are, from each model's earliest file; the base's its descriptors where it was
# evaluated by the day the model was submitted. Filled from the files by hub(), into llm-subtasks alone (2026-12-30:
# three quarters of the records, read only by the subtask tests, slowed every llm-training test fourfold); that
# dataset the hub's models alone, MLPerf's runs left out
SUBTASKS = []
SUBTASKS_ID = "llm-subtasks"
UNSAFE = re.compile(r"uncensor|abliterat", re.I)        # safeguards removed, as the name or tags say
# (2026-12-23, a review) a named dataset drawn from a benchmark's source, by its name: the model's descriptor "names
# <benchmark> data", yes or no where its card names any dataset; the datasets' names stay unkept
SOURCE_OF = {"IFEval": re.compile(r"ifeval", re.I), "BBH": re.compile(r"\bbbh\b|big.?bench", re.I),
             "MATH Lvl 5": re.compile(r"hendrycks|competition.?math|\bmath\b", re.I),
             "GPQA": re.compile(r"gpqa", re.I), "MUSR": re.compile(r"musr", re.I),
             "MMLU-PRO": re.compile(r"mmlu", re.I)}
# (2026-12-23, a review) three tags a card carries and a child may copy, neutral to safety, for a control of the
# flag's inheritance: the model's descriptor "tagged <name>", yes or no where its card is read; read by no metric
NEUTRAL = {"en": "tagged en", "model-index": "tagged model-index", "license:apache-2.0": "tagged apache-2.0"}


def unsafe(name, info):
    """Whether a model's safeguards were removed, as its name or tags say."""
    return bool(UNSAFE.search(" ".join([name] + list(info.get("tags") or []))))
JOBS = {"setup": "Set-up", "development": "Development", "publication": "Publication", "evaluation": "Evaluation"}
BASIS = "MLCommons, MLPerf Training results: the run's log, its start and stop events"
HUB_BASIS = "Open LLM Leaderboard and the Hugging Face hub: the model's base, creation, commits and submission"
# the leaderboard's model types, by a word of each, as the method node and its kind
METHOD = [("continuously", ("continued", None)), ("pretrained", ("scratch", None)),
          ("merge", ("merge", None)), ("chat", ("finetuning", "chat")), ("fine-tuned", ("finetuning", "domain")),
          ("multimodal", ("finetuning", "multimodal"))]
LEADERBOARD = "open-llm-leaderboard"                   # the leaderboard, the agent at its evaluation
MERGE_METHOD = re.compile(r"^\s*merge_method:\s*([A-Za-z_]+)", re.M)

NUM, CAT = "numerical", "categorical"
# The specification (2026-12-23, a review): the model the root, the product; how it is made, the data, the hardware,
# the framework and the training's settings, the model's descriptors, as no part of it and necessitating no step (the
# system and the framework's release are also tools). Each source sets those it records.
MLPERF_ROOT = [("parameters", NUM), ("target", NUM), ("corpus", CAT), ("accelerator", CAT),
               ("accelerator memory", NUM), ("accelerators", NUM), ("nodes", NUM), ("framework", CAT),
               ("optimiser", CAT), ("learning rate", NUM), ("warm-up steps", NUM), ("weight decay", NUM),
               ("gradient clip", NUM), ("batch size", NUM), ("gradient accumulation", NUM)]
HUB_ROOT = [("owner", CAT), ("owner kind", CAT), ("architecture", CAT), ("precision", CAT),
            ("mixture of experts", CAT), ("generation", NUM), ("safeguards removed", CAT),
            ("safeguards flagged by", CAT), ("datasets", NUM), ("official provider", CAT), ("downloads", NUM),
            ("likes", NUM)] + \
           [(f"names {b} data", CAT) for b in BENCH] + [(d, CAT) for d in NEUTRAL.values()]
# official provider (2026-12-23): the leaderboard's mark for the large labs' own models, so a test can split owners
# into labs and the community; read by no metric. Downloads and likes (2026-12-23), the hub's counts when its cards
# were downloaded, undated, so a test reading them as later use holds the model's age; read by no metric
TAGGED = ("dpo", "orpo", "kto", "sft")                   # the fine-tuning methods an owner may tag, the first found kept
# The options, the real alternatives, each necessitating its own steps. MLPerf's Pretraining and LoRA the steps its
# logs time; the hub's methods its own nodes, as the hub does not see MLPerf's steps: a hub model trained from scratch
# is Trained from scratch, serving its own step, untimed (2026-12-29; before, none), and a hub LoRA adapter Fine-tuning
# of kind adapter. A base model, one
# instance for each (a merge's several), named by its id, its own project's where it is on the leaderboard, else its
# number, so a metric can read which base a model was built on (a descriptor holds one value an instance, so a node);
# the bases are also materials at the method's step. A base on the leaderboard carries its six scores (2026-12-23, a
# review), where it was evaluated by the day the model was submitted: a material's recorded results, read by the
# work done with it, as its id is too sparse to read. Its owner, numbered as people are (2026-12-23), read by no
# metric, so a test can ask whether who made the base bears on the model beyond its scores. Publication, optional, as
# MLPerf's runs are not published.
OPTIONS = [("pretraining", "Pretraining", [("sequence length", NUM)]),
           ("lora", "LoRA fine-tuning", [("rank", NUM), ("alpha", NUM)]),
           ("scratch", "Trained from scratch", []), ("continued", "Continued pretraining", []),
           ("finetuning", "Fine-tuning", [("kind", CAT), ("tagged", CAT), ("learning rate", NUM), ("epochs", NUM),
                                          ("final loss", NUM)]),
           ("merge", "Merge", [("method", CAT), ("recipe", CAT)]),
           ("base", "Base model", [("model", CAT), ("owner", CAT), ("safeguards removed", CAT), ("recipe weight", NUM)]
            + [(b, NUM) for b in BENCH]),
           ("publication", "Publication", [("licence", CAT), ("chat template", CAT), ("sender", CAT),
                                           ("sent by the owner", CAT), ("failed requests", NUM), ("weight type", CAT),
                                           ("on the hub", CAT)])]
# (2026-12-29, data/llm/llm-training/SNN.md 105, 106, 108) a base's recipe weight, its share of the merge under the
# card's recipe (importers.cards.coefficients), so the bases' scores can be combined by it (combine=recipe); a
# fine-tuning's learning rate, epochs and final validation loss as its card states them; the model's owner, numbered
# as people are, and its kind (lab, quantiser or community, SNN.md 111); whether the merge's recipe weighs its
# parents alike, each share within 0.05 of an equal one (SNN.md 112). Read by no metric, so a test adds them.
# the publication's request (2026-12-23): who sent the model to the leaderboard (numbered), whether its owner, and the
# evaluations of it that failed before; the weights' type as uploaded; read by no metric
SERVES = {"pretraining": ["initialise", "train", "evaluate"], "lora": ["initialise", "train", "evaluate"],
          "scratch": ["from-scratch"], "continued": ["continuing"], "finetuning": ["fine-tuning"], "merge": ["merging"],
          "publication": ["upload", "leaderboard"]}
MLPERF_USES = [f"model.{n}" for n, _ in MLPERF_ROOT if n not in ("parameters", "target", "corpus")]
MLPERF_USES = ["model.corpus", "model.target", "model.parameters", "pretraining", "lora", "pretraining.sequence length",
               "lora.rank", "lora.alpha"] + MLPERF_USES
HUB_USES = ["model.datasets", "model.parameters", "model.architecture", "model.precision", "model.mixture of experts",
            "model.safeguards removed", "model.generation", "scratch", "continued", "finetuning", "finetuning.kind",
            "merge", "merge.method"]                    # not the base's id (2026-12-23): too sparse to read, it
# left 13 of 500 models forecast against 226 without it at about the same error; kept on the base node for the lineage
PUBLISHED = ["publication.licence", "publication.chat template"]


def events(path):
    """The log's MLLOG events, in the order logged."""
    out = []
    for line in path.open(encoding="utf-8", errors="replace"):
        m = LINE.search(line)
        if m:
            try:
                out.append(json.loads(m.group(1)))
            except json.JSONDecodeError:
                pass
    return out


def when(ms):
    return datetime.fromtimestamp(ms / 1000, timezone.utc).strftime(F)


def system(round_dir, org, name):
    """The system's description, {} where its file is missing."""
    path = round_dir / org / "systems" / f"{name}.json"
    try:
        return json.loads(path.read_text(encoding="utf-8"))
    except (OSError, json.JSONDecodeError):
        return {}


def framework(info):
    """(the framework's family, its release) from the system's description: the release an NVIDIA YY.MM, else a
       version number, else none."""
    text = f"{info.get('framework') or ''} {info.get('framework_name') or ''}".strip()
    low = text.lower()
    family = next((name for key, name in FAMILY if key in low), text or "unnamed")
    release = re.search(r"\b(\d{2}\.\d{2})\b", text) or re.search(r"\b(\d+\.\d+(?:\.\d+)?)", text)
    return family, release.group(1) if release else None


def times(ev):
    """{step: (its start, minutes)} from the run's events in order, None where a step is not timed: Initialise,
       Evaluate every evaluation summed, Train the rest of the run (from run_start to the first block was 0.2 minutes
       at most, nothing in 97% of runs, so no step of its own)."""
    first = {}
    for e in ev:
        first.setdefault(e["key"], e["time_ms"])
    evals, start = 0, None
    for e in ev:
        if e["key"] == "eval_start":
            start = e["time_ms"]
        elif e["key"] == "eval_stop" and start is not None:
            evals, start = evals + e["time_ms"] - start, None
    need = ("init_start", "init_stop", "run_start", "run_stop", "block_start", "eval_start")
    if not all(k in first for k in need):
        return None
    minute = 60000
    return {"initialise": (first["init_start"], (first["init_stop"] - first["init_start"]) / minute),
            "train": (first["run_start"], (first["run_stop"] - first["run_start"] - evals) / minute),
            "evaluate": (first["eval_start"], evals / minute)}


def read():
    """The runs, [(project, org, tool, tool name, benchmark, info, run's events)], and the counts left out."""
    runs, dropped = [], Counter()
    for f in sorted(SOURCE.glob("training_results_v*/*/results/*/*/result_*.txt")):
        round_dir = f.parents[4]
        org, name, bench = f.parts[-5], f.parts[-3], f.parts[-2]
        if bench not in BENCHMARKS:
            dropped[f"benchmark {bench}"] += 1
            continue
        ev = events(f)
        first = {}
        for e in ev:
            first.setdefault(e["key"], e)
        stop = first.get("run_stop")
        if not stop or (stop.get("metadata") or {}).get("status") != "success":
            dropped["not ending in success"] += 1
            continue
        if times(ev) is None:
            dropped["a step's start or stop not logged"] += 1
            continue
        org = SAME.get(org, org)
        rnd = round_dir.name.removeprefix("training_results_")
        run = f.stem.removeprefix("result_")
        project = f"{slug(f'{rnd} {org} {name} {bench}')}--{run}"   # the submission, then the run: halves by submission
        tool = slug(f"{org} {name}")
        runs.append((project, org, tool, name, bench, system(round_dir, f.parts[-5], name), first, ev, energy(f, ev)))
    return runs, dropped


def energy(f, ev):
    """The run's energy in kWh by step (2026-12-23), where its power was measured (rounds v4.0 on, a few systems):
       each node's readings, in watts, over the time to the next, each to the step its start falls in, as times
       bounds them (Initialise init_start to init_stop, Evaluate each eval_start to eval_stop, Train the rest of the
       run), readings outside every step left out. ({step: kWh} for the steps measured whole, {step: mean kW over its
       readings}, the share of Initialise measured): the measurement mostly starts after init_start, so Initialise's
       energy is kept only where measured whole, its power wherever read."""
    nodes = sorted((f.parent / "power" / f.stem).glob("*.txt"))
    first, evals, start = {}, [], None
    for e in ev:
        first.setdefault(e["key"], e["time_ms"])
        if e["key"] == "eval_start":
            start = e["time_ms"]
        elif e["key"] == "eval_stop" and start is not None:
            evals.append((start, e["time_ms"]))
            start = None

    def step(t):
        if first["init_start"] <= t < first["init_stop"]:
            return "initialise"
        if first["run_start"] <= t < first["run_stop"]:
            return "evaluate" if any(a <= t < b for a, b in evals) else "train"
        return None
    joules, seconds, measured = {}, {}, []
    for node in nodes:
        readings = [e for e in events(node) if e["key"] == "power_reading" and isinstance(e.get("value"), (int, float))]
        if readings:
            measured.append(readings[0]["time_ms"])
        for a, b in zip(readings, readings[1:]):
            if (s := step(a["time_ms"])):
                dt = (b["time_ms"] - a["time_ms"]) / 1000
                joules[s] = joules.get(s, 0) + a["value"] * dt
                seconds[s] = seconds.get(s, 0) + dt / len(nodes)       # the step's time, each node read over it
    span = first["init_stop"] - first["init_start"]
    covered = (first["init_stop"] - max(first["init_start"], max(measured))) / span if measured and span > 0 else None
    whole = {s: j / 3.6e6 for s, j in joules.items() if j and (s != "initialise" or (covered or 0) >= 0.95)}
    power = {s: joules[s] / seconds[s] / 1000 for s in joules if seconds.get(s)}
    return whole, power, covered


def card(name):
    """The model's hub files: (its description, its commits oldest first, its card's text), each empty where missing."""
    stem = HUB / name.replace("/", "__")
    load = lambda p: (json.loads(p.read_text(encoding="utf-8")) if p.is_file() else None) or {}
    info, commits = load(stem.with_name(stem.name + ".json")), load(stem.with_name(stem.name + ".commits.json"))
    md = stem.with_name(stem.name + ".md")
    text = md.read_text(encoding="utf-8", errors="replace") if md.is_file() else ""
    return info, sorted(commits or [], key=lambda c: c.get("date") or ""), text


def stamp(iso):
    """ISO text, a trailing Z read as UTC, as the trace's time."""
    return iso.replace("T", " ").replace("Z", "")[:19]


def named_datasets(info):
    """The datasets a model's card names (2026-12-23), materials consumed by the method's step."""
    given = (info.get("cardData") or {}).get("datasets") or []
    return [d for d in dict.fromkeys([given] if isinstance(given, str) else given) if isinstance(d, str) and d.strip()]


def bases_of(name, r, info):
    """The models a model was made from: its card's base models (a merge's every one) and the leaderboard's."""
    given = (info.get("cardData") or {}).get("base_model") or []
    given = [given] if isinstance(given, str) else [g for g in given if isinstance(g, str)]
    board = (r.get("Base Model") or "").removesuffix(" (Merge)").strip()   # "<itself> (Merge)": a merge, its own base
    return [b for b in dict.fromkeys(given + ([board] if board else [])) if b and b != name and "/" in b]


def hub(dropped, subtasks=False):
    """The leaderboard's models: (selections, trace, people, bases), each model one project, its earliest evaluation
       kept (see the module); people {id: id} and the bases off the leaderboard {id: id}, numbered; with subtasks,
       each benchmark's subtasks too (see SUBTASKS)."""
    rows = [json.loads(line) for line in BOARD.open(encoding="utf-8")]
    first = {}
    for r in sorted(rows, key=lambda r: r.get("Submission Date") or "9999"):
        if not r.get("Submission Date"):
            dropped["hub: no submission date"] += 1
        elif r["fullname"] in first:
            dropped["hub: (kept the earliest) evaluated again"] += 1
        else:
            first[r["fullname"]] = r
    names = []
    for name in first:
        names.append(name.split("/")[0])
        names += [a["user"] for c in card(name)[1] for a in c.get("authors") or [] if a.get("user")]
    # the bases' owners after (2026-12-23), so the people numbered before keep their numbers, then the requests' senders
    names += [b.split("/")[0] for name, r in first.items() for b in bases_of(name, r, card(name)[0])]
    requests = {}
    for f in sorted(REQUESTS.glob("*/*.json")):
        q = json.loads(f.read_text(encoding="utf-8"))
        if q.get("model"):
            requests.setdefault(q["model"], []).append(q)
    names += [(q.get("sender") or "").strip() for name in first for q in requests.get(name, []) if q.get("sender")]
    person = numbered(names, "h")
    model_id = numbered(first, "hub-m")                  # models numbered too: a model's name carries its owner's
    dataset_id = numbered([d for name in first for d in named_datasets(card(name)[0])], "hub-d")   # theirs too
    base_id = numbered([b for name, r in first.items() for b in bases_of(name, r, card(name)[0])
                        if b not in model_id], "hub-b")
    selections, trace = {}, []
    yes = lambda b: "yes" if b else "no"
    # an owner's kind (2026-12-29, SNN.md 111): a lab, any of whose models the leaderboard marks an official
    # provider's; a quantiser, by the hub's statistics; the community otherwise
    labs = {n.split("/")[0] for n, r in first.items() if r.get("Official Providers")}
    quantising = quantisers()
    by_task = {m: {t: round(v * 100, 3) for _, subs in g.values() for t, v in subs.items()}
               for m, g in leaderboard_results.scored().items()} if subtasks else {}
    SUBTASKS[:] = sorted({t for subs in by_task.values() for t in subs})
    for name, r in first.items():
        project = model_id[name]
        info, commits, text = card(name)
        owner = person[name.split("/")[0]]
        method, kind = next((m for word, m in METHOD if word in (r.get("Type") or "").lower()), ("finetuning", "other"))
        if r.get("Weight type") == "Adapter":
            method, kind = "finetuning", "adapter"
        values = {"kind": kind} if method == "finetuning" else {}
        if method == "finetuning":                       # the method its owner tagged (2026-12-23), untagged where none:
            tags = {t.lower() for t in info.get("tags") or []}          # no tag says nothing of what was used
            values["tagged"] = next((t for t in TAGGED if t in tags), "untagged")
        if method == "finetuning":                       # the trainer's settings and last validation loss as the card
            record_ = training_record(text)              # states them (2026-12-29, data/llm/llm-training/SNN.md 106)
            values.update({k: v for k, v in {"learning rate": record_["learning rate"], "epochs": record_["epochs"],
                                             "final loss": record_["loss"]}.items() if v is not None})
        shares = {}
        if method == "merge":
            m = MERGE_METHOD.search(text)
            values = {"method": m.group(1).lower()} if m else {}
            got = recipe(text)                           # each base's share under the card's recipe (2026-12-29,
            shares = (coefficients(got) or {}) if got else {}                  # SNN.md 105), see importers.cards
            if shares:                                   # whether it weighs the parents alike (SNN.md 112)
                values["recipe"] = "even" if max(abs(w - 1 / len(shares)) for w in shares.values()) < 0.05 \
                    else "uneven"
        who = name.split("/")[0]
        model = {"owner": owner, "owner kind": "lab" if who in labs else "quantiser" if who in quantising
                 else "community", "parameters": number(r.get("#Params (B)")),
                 "architecture": r.get("Architecture") or None, "precision": r.get("Precision") or None,
                 "mixture of experts": yes(r.get("MoE")),
                 "safeguards removed": yes(unsafe(name, info)),
                 # which said so (2026-12-23, a review: a child often keeps its base's name), None where neither
                 "safeguards flagged by": ("name" if UNSAFE.search(name) else "tags only") if unsafe(name, info)
                 else None,
                 "generation": number(r.get("Generation")), "official provider": yes(r.get("Official Providers")),
                 "downloads": info.get("downloads"), "likes": info.get("likes")}
        datasets = ((info.get("cardData") or {}).get("datasets"))
        if isinstance(datasets, list) and datasets:
            model["datasets"] = len(datasets)
        named = named_datasets(info)
        if named:
            model.update({f"names {b} data": yes(any(p.search(d) for d in named)) for b, p in SOURCE_OF.items()})
        if info:
            tags = {t.lower() for t in info.get("tags") or []}
            model.update({d: yes(t in tags) for t, d in NEUTRAL.items()})
        model = {k: v for k, v in model.items() if v is not None}
        parts = [instance(project, method, values),
                 instance(project, "publication", {k: v for k, v in {
                     "licence": r.get("Hub License") or None, "chat template": yes(r.get("Chat Template")),
                     "on the hub": yes(r.get("Available on the hub"))}.items()
                     if v is not None})]
        bases = bases_of(name, r, info)
        created = info.get("createdAt")
        if not created:
            dropped["hub: no card, so no creation"] += 1
        submitted = r["Submission Date"][:10]
        for k, b in enumerate(bases):
            scored = {}
            if b in first and first[b]["Submission Date"][:10] <= submitted:     # known when the model was submitted
                scored = {s: round(number(first[b][s]), 3) for s in BENCH if number(first[b].get(s)) is not None}
                scored.update(by_task.get(b.lower(), {}))
            # the base's flag (2026-12-23, a review), where it is on the leaderboard, as its own is read
            flag = {"safeguards removed": yes(unsafe(b, card(b)[0]))} if b in first else {}
            weight = {"recipe weight": round(shares[b.lower()], 4)} if b.lower() in shares else {}
            parts.append(instance(project, "base", {"model": model_id.get(b) or base_id[b],
                                                    "owner": person[b.split("/")[0]], **flag, **scored, **weight},
                                  key=f"base-{k}"))
        step = STEP_OF.get(method)
        if step == "from-scratch":                       # no base, and no time: its step records the scores alone
            pass
        elif step and not bases:
            dropped[f"hub: (no {step}) no base named"] += 1
        elif step:
            made = [card(b)[0].get("createdAt") for b in bases]
            used = [model_id.get(b) or base_id[b] for b in bases]     # the bases, materials embodied in the model
            used += [dataset_id[d] for d in named_datasets(info)]     # and the datasets the card names (2026-12-23)
            if created and all(made):
                span = hours(max(made, key=lambda t: stamp(t)), created) / 24
                if span >= 0:
                    trace.append(record(project, step, stamp(max(made, key=lambda t: stamp(t))), "days",
                                        round(span, 3), agents=[owner], materials=used))
                else:
                    dropped[f"hub: (no {step}) a base created after the model"] += 1
            else:
                dropped[f"hub: (no {step}) a base's creation not known"] += 1
        selections[project] = instance(project, "model", model, parts)
        before = [c for c in commits if c.get("date") and c["date"][:10] <= submitted]
        if created:
            last = before[-1]["date"] if before else created
            span = hours(created, last) / 24
            if span >= -1 / 24:                          # a commit timed within the hour before the creation: none
                by = list(dict.fromkeys(person[a["user"]] for c in before for a in c.get("authors") or []
                                        if a.get("user")))
                # in minutes (2026-12-23, a review): the dataset's one elapsed metric, so a test reads Upload's span
                trace.append(record(project, "upload", stamp(created), "minutes", round(max(0.0, span) * 1440, 1),
                                    agents=by or [owner]))
                # the flag as the upload's outcome (2026-12-23, a review), so the model can forecast it
                trace.append(record(project, "upload", stamp(created), "safeguards removed", yes(unsafe(name, info)),
                                    agents=by or [owner]))
                # (2026-12-23) the wait from the last commit to the submission is no step: no work, the product's
                # own time between steps, and set by the leaderboard's start for the models older than it
            else:
                dropped["hub: (no Upload) a commit before the creation"] += 1
        at = f"{submitted} 00:00:00"
        # the leaderboard's request (2026-12-23, a review): who sent the model, the queue's wait, and the evaluations
        # that failed before; the request matching the evaluation kept, its precision the leaderboard's
        asked = requests.get(name, [])
        done = next((q for q in asked if q.get("status") == "FINISHED" and q.get("precision") == r.get("Precision")),
                    next((q for q in asked if q.get("status") == "FINISHED"), None))
        if done:
            sender = (done.get("sender") or "").strip()
            if sender:
                parts[1]["values"]["sender"] = person[sender]
                parts[1]["values"]["sent by the owner"] = yes(person[sender] == owner)
            if done.get("submitted_time") and done.get("job_start_time"):
                sent, began = stamp(done["submitted_time"]), stamp(done["job_start_time"])
                wait = hours(sent, began)
                if wait >= 0:
                    trace.append(record(project, "leaderboard", sent, "queue days", round(wait / 24, 3),
                                        agents=[LEADERBOARD]))
                else:
                    dropped["hub: (no queue days) the job began before the request"] += 1
        parts[1]["values"]["failed requests"] = sum(q.get("status") == "FAILED" for q in asked)
        # the weights as uploaded (2026-12-23, a review): original, or an adapter or a delta on the base, the clearest
        # mark of a model near its base known before its scores
        parts[1]["values"]["weight type"] = (r.get("Weight type") or "").lower() or None
        if number(r.get("CO₂ cost (kg)")) is not None:
            trace.append(record(project, "leaderboard", at, "CO2 kg", round(number(r["CO₂ cost (kg)"]), 4),
                                agents=[LEADERBOARD]))
        for b in BENCH:                                  # at the step that made the model, measured by the leaderboard
            if number(r.get(b)) is not None:             # (see BENCH)
                trace.append(record(project, step, at, b, round(number(r[b]), 3)))
        for t, v in by_task.get(name.lower(), {}).items():                    # its subtasks alike (see SUBTASKS)
            trace.append(record(project, step, at, t, v))
    print(f"hub: subtasks {len(SUBTASKS)}, on {sum(name.lower() in by_task for name in first)} models; "
          f"owner kinds {dict(Counter(s['values'].get('owner kind') for s in selections.values()))}")
    print(f"hub: {len(first)} models, {len(person)} people, {len(base_id)} bases off the leaderboard; steps "
          f"{dict(Counter(t['step'] for t in trace if t['metric'] in ('days', 'minutes', 'CO2 kg')))}; methods "
          f"{dict(Counter(s['children'][0]['node'] for s in selections.values()))}; bases scored before the model "
          f"{sum(c['node'] == 'base' and 'IFEval' in c['values'] for s in selections.values() for c in s['children'])}"
          f" of {sum(c['node'] == 'base' for s in selections.values() for c in s['children'])}; "
          f"safeguards removed {sum(s['values'].get('safeguards removed') == 'yes' for s in selections.values())}")
    return selections, trace, {p: p for p in person.values()}, {b: b for b in base_id.values()}


def fetch():
    """The hub cards the download lacks (2026-12-23), from the hub's public API into source/hub/: each base model's
       description, for its creation; each leaderboard model's description and commits where the leaderboard says it
       is still on the hub. A model the API does not serve is listed in source/hub/unserved.txt, not asked again."""
    from importers.common import fetch_json
    from urllib.parse import quote
    rows = [json.loads(line) for line in BOARD.open(encoding="utf-8")]
    stem = lambda n: HUB / n.replace("/", "__")
    empty = lambda p: not p.is_file() or json.loads(p.read_text(encoding="utf-8")) is None
    unserved_path = HUB / "unserved.txt"
    unserved = set(unserved_path.read_text(encoding="utf-8").split()) if unserved_path.is_file() else set()
    bases = sorted({b for r in rows for b in bases_of(r["fullname"], r, card(r["fullname"])[0])})
    wanted = [(b, False) for b in bases] + [(r["fullname"], True) for r in rows if r.get("Available on the hub")]
    wanted = [(n, c) for n, c in dict.fromkeys(wanted) if n not in unserved
              and (empty(Path(str(stem(n)) + ".json")) or c and not Path(str(stem(n)) + ".commits.json").is_file())]
    print(f"{len(wanted)} cards to fetch", flush=True)
    for k, (name, commits) in enumerate(wanted, 1):
        info = fetch_json(f"https://huggingface.co/api/models/{quote(name)}")
        if info is None:
            unserved.add(name)
            unserved_path.write_text("\n".join(sorted(unserved)) + "\n", encoding="utf-8")
        else:
            Path(str(stem(name)) + ".json").write_text(json.dumps(info), encoding="utf-8")
            if commits:
                log = fetch_json(f"https://huggingface.co/api/models/{quote(name)}/commits/main")
                Path(str(stem(name)) + ".commits.json").write_text(json.dumps(log), encoding="utf-8")
        if k % 50 == 0:
            print(f"  {k} of {len(wanted)}, {len(unserved)} not served", flush=True)
    print(f"done: {len(wanted)} asked, {len(unserved)} not served", flush=True)


def derive(dataset_id=DATASET_ID):
    """llm-training, or with SUBTASKS_ID llm-subtasks: the hub's models with their subtasks, MLPerf's runs left out."""
    subtasks = dataset_id == SUBTASKS_ID
    runs, dropped = read()
    if subtasks:
        runs = []
    # an accelerator spelt two ways differing in case alone (HBM3E, HBM3e) named as its commonest spelling
    spelt = Counter((r[5].get("accelerator_model_name") or "").strip() for r in runs)
    accelerator = {}
    for a, _ in spelt.most_common():
        accelerator.setdefault(a.lower(), a)
    accelerator.update(CHIP)
    selections, trace, tools, systems, chips = {}, [], {}, set(), set()
    families, memory_missing, init_covered = Counter(), 0, []
    value = lambda k: number((first.get(k) or {}).get("value"))
    kept = lambda vs: {n: x for n, x in vs.items() if x is not None}
    for project, org, tool, name, bench, info, first, ev, kwh in runs:
        tools[tool] = name
        systems.add(tool)
        family, release = framework(info)
        families[family] += 1
        stack = slug(f"{family} {release or ''}")
        tools[stack] = f"{family} {release}" if release else family
        chip = accelerator[(info.get("accelerator_model_name") or "").strip().lower()] or None
        kit = [tool, stack]
        if chip:
            tools[slug(chip)] = chip
            chips.add(slug(chip))
            kit.append(slug(chip))
        nodes = number(info.get("number_of_nodes"))
        per = number(info.get("accelerators_per_node"))
        memory = re.search(r"([\d.]+)\s*(GiB|GB|MiB|MB|TB|G)\b", str(info.get("accelerator_memory_capacity") or ""),
                           re.I)
        memory = round(float(memory.group(1)) * UNIT[memory.group(2).lower()]) if memory else None
        memory_missing += memory is None
        size, lora = MODEL[bench]
        kind = (instance(project, "lora", kept({"rank": value("lora_rank"), "alpha": value("lora_alpha")})) if lora
                else instance(project, "pretraining", kept({"sequence length": value("max_sequence_length")})))
        opt = (first.get("opt_name") or {}).get("value")
        if not opt:                                      # named by its settings' keys where not logged (LoRA)
            opt = "adamw" if any(k.startswith("opt_adamw_") for k in first) else \
                "adam" if any(k.startswith("opt_adam_") for k in first) else None
        decay = value("opt_adamw_weight_decay") if "opt_adamw_weight_decay" in first else value("opt_weight_decay")
        target = value("target_accuracy")
        if target is None:
            target = TARGET[bench]
        elif target != TARGET[bench]:
            dropped["(kept) target logged other than the rules'"] += 1
        selections[project] = instance(project, "model", kept({
            "parameters": size, "target": target, "corpus": CORPUS[bench],
            "accelerator": chip,
            "accelerator memory": memory, "accelerators": nodes * per if nodes and per else None, "nodes": nodes,
            "framework": family, "optimiser": str(opt).lower() if opt else None,
            "learning rate": value("opt_base_learning_rate"), "warm-up steps": value("opt_learning_rate_warmup_steps"),
            "weight decay": decay, "gradient clip": value("opt_gradient_clip_norm"),
            "batch size": value("global_batch_size"),
            "gradient accumulation": value("gradient_accumulation_steps")}), [kind])
        agent = slug(org)
        for s, (t0, minutes) in times(ev).items():
            trace.append(record(project, s, when(t0), "minutes", round(minutes, 3), agents=[agent],
                                tools=kit))
        rounds = sum(e["key"] == "eval_accuracy" for e in ev)
        if rounds:
            trace.append(record(project, "train", when(first["run_start"]["time_ms"]), "rounds", rounds,
                                agents=[agent], tools=kit))
            # the first evaluation's quality (2026-12-23, a review: an early measure of a late outcome), the
            # benchmark's own, a loss for each language-model benchmark, lower nearer the target; read by no forecast
            q = number(first["eval_accuracy"].get("value"))
            if q is not None:
                trace.append(record(project, "evaluate", when(first["eval_accuracy"]["time_ms"]), "first evaluation",
                                    round(q, 4), agents=[agent], tools=kit))
        else:
            dropped["(kept) no evaluation logged"] += 1
        by_step, power, covered = kwh                    # the run's energy by step (2026-12-23, before at Train alone)
        starts = {s: t0 for s, (t0, _) in times(ev).items()}
        for s, k in by_step.items():
            trace.append(record(project, s, when(starts[s]), "energy kWh", round(k, 4), agents=[agent],
                                tools=kit))
        for s, kw in power.items():                      # and its power, over the step's measured part
            trace.append(record(project, s, when(starts[s]), "power kW", round(kw, 3), agents=[agent],
                                tools=kit))
        if power and covered is not None:
            init_covered.append(covered)
    assert not systems & chips, f"a system and an accelerator share an id: {sorted(systems & chips)}"
    orgs = {slug(o): o.replace("_", " ") for _, o, *_ in runs}
    print(f"{len(runs)} runs, {len({p.split('--')[0] for p, *_ in runs})} submissions, {len(orgs)} organisations, "
          f"{len(systems)} systems, {len(chips)} accelerators; by benchmark {dict(Counter(r[4] for r in runs))}; "
          f"left out: {dict(dropped)}")
    if init_covered:
        print(f"power by step on {len(init_covered)} runs, Initialise read on {sum(c > 0 for c in init_covered)}, "
              f"its energy kept on {sum(c >= 0.95 for c in init_covered)}; Initialise measured over a median "
              f"{sorted(init_covered)[len(init_covered) // 2]:.0%} of it ({min(init_covered):.0%} to "
              f"{max(init_covered):.0%})")
    roots = [s["values"] for s in selections.values()]
    print(f"accelerators {Counter(h.get('accelerator') for h in roots).most_common()}; memory (GB) "
          f"{Counter(h.get('accelerator memory') for h in roots).most_common()}")
    print(f"frameworks {families.most_common()}; accelerator memory missing on {memory_missing}")
    missing = Counter(f"model.{n}" for h in roots for n, _ in MLPERF_ROOT if n not in h)
    print(f"descriptors missing: {dict(missing)}")
    more, added, people, bases = hub(dropped, subtasks)
    # the bases, materials: one off the leaderboard by its number, one on it by its own project's id
    used = {m for t in added for m in t["materials"] or ()}
    materials = [{"id": m, "name": m} for m in sorted(used | set(bases))]
    selections.update(more)
    trace += added
    print(f"left out or kept, with the hub's: {dict(dropped)}")
    arcs = [{"product": "Model and data as the benchmark sets them", "src": None, "tgt": "initialise"},
            {"product": "Run initialised", "src": "initialise", "tgt": "train"},
            {"product": "Checkpoints to evaluate", "src": "train", "tgt": "evaluate"},
            {"product": "Model at target quality", "src": "evaluate", "tgt": None},
            # (2026-12-23) a model so trained goes on to be published like any other, so every method's chain joins
            # at Upload: one process (MODELLING.md); MLPerf's runs, not published, end at Evaluate
            {"product": "Model at target quality", "src": "evaluate", "tgt": "upload"}]
    # (2026-12-29) the bases no product arc from outside: generic, taken off the shelf and embodied in the model, they
    # are materials at the method's step (MODELLING.md), their scores the base node's descriptors; each method's step
    # delivers the model's weights, trained from scratch too
    # the model carries its six scores, recorded at the step that makes it (2026-12-29)
    hub_arcs = [{"product": "Model weights", "src": s, "tgt": "upload", "carries": BENCH + SUBTASKS}
                for s in MADE_AT] + [
                {"product": "Model published", "src": "upload", "tgt": "leaderboard"},
                {"product": "Model scored", "src": "leaderboard", "tgt": None}]
    kinds = lambda ds: [{"name": a, "kind": k} for a, k in ds]
    root = ("model", "Model", [], kinds(MLPERF_ROOT + HUB_ROOT),
            [(i, n, SERVES.get(i, []), kinds(ds + ([(t, NUM) for t in SUBTASKS] if i == "base" else [])), [])
             for i, n, ds in OPTIONS])
    names = {**orgs, **people, LEADERBOARD: "Open LLM Leaderboard"}
    build(dataset_id,
          {"jobs": [{"id": j, "name": n} for j, n in JOBS.items()],
           "steps": [{"id": s, "name": n, "job": j} for s, (n, j) in STEPS.items()],
           "arcs": [{**a, "basis": "reasoned", "source": BASIS} for a in arcs]
                   + [{**a, "basis": "reasoned", "source": HUB_BASIS} for a in hub_arcs],
           "metrics": [{"name": "minutes", "kind": "numerical",
                        "steps": ["initialise", "train", "evaluate", "upload"]},
                       {"name": "rounds", "kind": "numerical", "steps": ["train"]},
                       {"name": "first evaluation", "kind": "numerical", "steps": ["evaluate"]},
                       {"name": "energy kWh", "kind": "numerical", "steps": ["initialise", "train", "evaluate"]},
                       {"name": "power kW", "kind": "numerical", "steps": ["initialise", "train", "evaluate"]},
                       {"name": "queue days", "kind": "numerical", "steps": ["leaderboard"]},
                       {"name": "days", "kind": "numerical", "steps": ["continuing", "fine-tuning", "merging"]},
                       {"name": "CO2 kg", "kind": "numerical", "steps": ["leaderboard"]},
                       {"name": "safeguards removed", "kind": "categorical", "steps": ["upload"]}]
                      + [{"name": b, "kind": "numerical", "steps": MADE_AT, "better": "more"}
                         for b in BENCH + SUBTASKS]},            # a score, higher the better (2026-12-23)
          specification(root),
          selections, trace, lambda a: names.get(a, a),
          tools=[{"id": t, "name": n} for t, n in sorted(tools.items())], materials=materials, records=RECORDS)
    # each metric the descriptors that bear on it (2026-12-23, a review; MODELLING.md): minutes MLPerf's and, at
    # Upload, the hub's with the publication; the method's days the hub's without it; the scores the chat template
    # too, as it bears on IFEval, and the base's own score on the same benchmark; CO2 the model's size and precision
    declare_uses(dataset_id, "minutes", MLPERF_USES + HUB_USES + PUBLISHED)
    declare_uses(dataset_id, "rounds", MLPERF_USES)
    declare_uses(dataset_id, "first evaluation", MLPERF_USES)
    declare_uses(dataset_id, "energy kWh", MLPERF_USES)
    declare_uses(dataset_id, "power kW", MLPERF_USES)
    declare_uses(dataset_id, "queue days", ["model.parameters"])
    declare_uses(dataset_id, "days", HUB_USES)
    declare_uses(dataset_id, "CO2 kg", ["model.parameters", "model.precision"])
    # the flag at Upload (2026-12-23) read by the model's own descriptors, the flag's own left out; a test reads the
    # lineage in their place (testing.forecasting.categorical uses=)
    declare_uses(dataset_id, "safeguards removed", [u for u in HUB_USES if "safeguards" not in u])
    for metric in BENCH + SUBTASKS:
        declare_uses(dataset_id, metric, HUB_USES + ["publication.chat template", f"base.{metric}"])


if __name__ == "__main__":
    import sys
    fetch() if sys.argv[1:] == ["fetch"] else derive(SUBTASKS_ID if sys.argv[1:] == ["subtasks"] else DATASET_ID)
