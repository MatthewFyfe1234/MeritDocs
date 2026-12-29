"""What the importers share: fetching and reading sources once, parsing times and numbers, numbering people, and
building the model's parts (master process, master specification, selections, trace records, resources) in the forms
business reads. Each importer keeps only what is particular to its source: which fields mean what, and the basis for
the cut."""

import csv
import io
import json
import re
import time
import urllib.error
import urllib.request
import zipfile
from datetime import date, datetime

PAUSE = 1.0                                      # seconds between requests to a public API


def fetch_json(url, body=None, headers=None):
    """A public API's JSON response, PAUSE after the last request, retried on a failed connection; None where the
       API refuses the request (4xx), which retrying will not change. body, if given, is posted as JSON."""
    time.sleep(PAUSE)
    data = None if body is None else json.dumps(body).encode()
    request = urllib.request.Request(url, data=data, headers={
        "User-Agent": "research-client", "Accept": "application/json", "Content-Type": "application/json",
        **(headers or {})})
    for attempt in range(5):
        try:
            with urllib.request.urlopen(request, timeout=120) as response:
                return json.load(response)
        except urllib.error.HTTPError as e:
            if 400 <= e.code < 500 and e.code != 429:     # too many requests: wait and retry, as for a failure
                return None
            time.sleep(10 * (attempt + 1))
        except OSError:
            time.sleep(10 * (attempt + 1))
    raise RuntimeError(f"could not fetch {url}")


def cached(cache, sources, read):
    """read(), kept as JSON in cache and read again only when one of the sources is newer, so a re-import need not
       parse a large source a second time."""
    if cache.is_file() and all(cache.stat().st_mtime > s.stat().st_mtime for s in sources):
        return json.loads(cache.read_text(encoding="utf-8"))
    data = read()
    cache.write_text(json.dumps(data), encoding="utf-8")
    return data


def zipped_rows(path, keep=None, delimiter="|", encoding="latin-1"):
    """The rows of the one delimited file in a zip, as dicts by its header, keep(row) saying which to keep; a row
       short of more than three fields is left out as broken."""
    with zipfile.ZipFile(path) as z:
        with z.open(z.namelist()[0]) as raw:
            reader = csv.reader(io.TextIOWrapper(raw, encoding=encoding), delimiter=delimiter)
            head = next(reader)
            for r in reader:
                if len(r) >= len(head) - 3:
                    row = dict(zip(head, r))
                    if keep is None or keep(row):
                        yield row


def moment(text):
    """A time from ISO text, a trailing Z read as UTC."""
    return datetime.fromisoformat(text.replace("Z", "+00:00"))


def hours(a, b, digits=4):
    """The hours from time a to time b, ISO text."""
    return round((moment(b) - moment(a)).total_seconds() / 3600, digits)


def days(a, b):
    """The days from date a to date b, ISO text, negative where b is before a."""
    return (date.fromisoformat(b[:10]) - date.fromisoformat(a[:10])).days


def number(text):
    """A number from text, None where there is none."""
    try:
        return float(text)
    except (TypeError, ValueError):
        return None


def slug(name):
    """An id from a name: lower case, each run of other characters a hyphen."""
    return re.sub(r"[^a-z0-9]+", "-", name.lower()).strip("-")


def numbered(names, prefix):
    """Each name's id, prefix and a number in the order the names are given, so no name is kept in the model."""
    ids = {}
    for name in names:
        ids.setdefault(name, f"{prefix}{len(ids) + 1}")
    return ids


def in_order(found, order, when, dropped):
    """The stages found, {stage: info}, kept in order: a stage reached before the stage kept before it is out of
       order and left out, counted in dropped under "<stage> out of order". when(info) gives when it was reached."""
    kept, last = {}, None
    for s in order:
        if s not in found:
            continue
        if last is not None and when(found[s]) < when(kept[last]):
            dropped[f"{s} out of order"] += 1
            continue
        kept[s], last = found[s], s
    return kept


def moves(paths):
    """Each move from a step to the next reached, with those in (None, the step) and out (the step, None), over the
       projects' paths, each its steps reached in order."""
    found = set()
    for path in paths:
        steps = [None, *path, None]
        found |= set(zip(steps, steps[1:]))
    return found


def job_chain(order, job_of, jobs=None):
    """Each job's steps in turn: (u, v) for consecutive steps of a job in order, the jobs in the order given (by
       default, of their first step), so a project's skipped step passes the product on down the line."""
    jobs = jobs or list(dict.fromkeys(job_of[s] for s in order))
    return [(u, v) for j in jobs for steps in [[s for s in order if job_of[s] == j]] for u, v in zip(steps, steps[1:])]


def same_job(job_of, u, v):
    """Whether a move is between two steps of one job (not into or out of the process)."""
    return u is not None and v is not None and job_of[u] == job_of[v]


def chain(stages, products, metrics, basis="reasoned"):
    """G's JSON for steps done one after another: the stages, [(step, name, job, job name)], in order, each in its
       job, and an arc into the first, between each and the next, and out of the last, carrying products[k] on the
       k-th arc."""
    order = [s for s, *_ in stages]
    ends = [None, *order, None]
    jobs = {}
    for _, _, j, name in stages:
        jobs.setdefault(j, name)
    return {
        "jobs": [{"id": j, "name": name} for j, name in jobs.items()],
        "steps": [{"id": s, "name": name, "job": j} for s, name, j, _ in stages],
        "arcs": [{"product": p, "src": u, "tgt": v, "basis": basis}
                 for p, (u, v) in zip(products, zip(ends, ends[1:]))],
        "metrics": metrics,
    }


def specification(node):
    """T's JSON from a tree of nodes, each (id, name, steps, descriptors, children)."""
    id, name, steps, descriptors, children = node
    return {"id": id, "name": name, "steps": list(steps), "descriptors": list(descriptors),
            "children": [specification(c) for c in children]}


def instance(project, node, values=None, children=(), key=None):
    """A node's instance in a project's selection, its id the project's and the key's, the node's by default (a
       key told apart where the node has several instances)."""
    return {"id": f"{project}-{key or node}", "node": node, "values": values or {}, "children": list(children)}


def record(project, step, time, metric, value, agents=None, tools=None, materials=None, run=None):
    """A trace record: metric's value at the step in the project, at the time, naming its agents, tools and
       materials (None where unrecorded, as distinct from an empty list, none used); run, where given, the repeat
       of the step it records (business.analysis.trace)."""
    out = {"project": project, "step": step, "time": time, "agents": agents, "tools": tools, "materials": materials,
           "metric": metric, "value": value}
    if run is not None:
        out["run"] = run
    return out


def natural(id):
    """A sort key that orders ids by their numbers as numbers: u9 before u10."""
    return [int(p) if p.isdigit() else p for p in re.split(r"(\d+)", id)]


def agents_from(trace, process, name):
    """The agents the trace names, each qualified for the jobs of the steps it is recorded at, in natural order of
       id, name(id) its name."""
    job = {s["id"]: s["job"] for s in process["steps"]}
    jobs = {}
    for r in trace:
        for a in r["agents"] or ():
            jobs.setdefault(a, set()).add(job[r["step"]])
    return [{"id": a, "name": name(a), "qualifications": sorted(js)} for a, js in sorted(jobs.items(),
                                                                                       key=lambda kv: natural(kv[0]))]


def build(dataset_id, process, specification, selections, trace, name, tools=(), materials=(), records=None):
    """Writes a dataset's model: its master process, master specification, selections and trace as given, and its
       resources, the agents the trace names (see agents_from) with the tools and materials given; and records, how
       the importer dates its records, into dataset.json (see declare)."""
    from business import write_model
    write_model(dataset_id, master_process=process, master_specification=specification,
                resources={"agents": agents_from(trace, process, name), "tools": list(tools),
                           "materials": list(materials)},
                selections=selections, trace=trace)
    if records is not None:
        declare(dataset_id, records)


def records_as(dated, elapsed, hours_per_unit):
    """How an importer dates its records, for dataset.json's "records": dated "start" or "end" (a record's time its
       step's start or its end); elapsed, the metric whose value is the step's elapsed time; hours_per_unit, that
       metric's unit in hours (24 for days, 1/60 for minutes), None where it is not calendar time (working hours,
       work), so a step's end cannot be read from it."""
    if dated not in ("start", "end"):
        raise ValueError(f"records dated at the start or the end, not {dated!r}")
    return {"dated": dated, "elapsed": elapsed, "hours per unit": hours_per_unit}


def declare(dataset_id, records):
    """dataset.json's "records" set to records (see records_as), the rest of the file kept as it is: written at
       ingestion, so the tests read how the records are dated from the importer that dated them."""
    import json
    from business import dataset_dir
    path = dataset_dir(dataset_id) / "dataset.json"
    raw = path.read_bytes().decode("utf-8")
    eol = "\r\n" if "\r\n" in raw else "\n"             # the file's own line endings kept
    text = raw.replace("\r\n", "\n")
    if json.loads(text).get("records") == records:
        return
    line = f'  "records": {json.dumps(records, ensure_ascii=False)}'
    if re.search(r'^  "records": .*$', text, re.M):     # one line, replaced; the hand-written rest kept as it is
        text = re.sub(r'^  "records": .*?(,?)$', lambda m: line + m.group(1), text, count=1, flags=re.M)
    else:                                               # added as the file's last entry
        body = text.rstrip()
        if not body.endswith("}"):
            raise ValueError(f"{path}: not a JSON object")
        text = body[:-1].rstrip() + ",\n" + line + "\n}\n"
    json.loads(text)                                    # still valid
    path.write_bytes(text.replace("\n", eol).encode("utf-8"))


def declare_uses(dataset_id, metric, keys):
    """dataset.json's uses for one metric set to keys ("node.descriptor" and node ids), written by the importer where
       the list names every node (2026-12-02, mimic-iv-hospital's duration), so it cannot go stale on a rebuild: one
       line, the first entry of "uses", replaced where it is there; the hand-written rest kept as it is."""
    import json
    from business import dataset_dir
    path = dataset_dir(dataset_id) / "dataset.json"
    raw = path.read_bytes().decode("utf-8")
    eol = "\r\n" if "\r\n" in raw else "\n"
    text = raw.replace("\r\n", "\n")
    if json.loads(text).get("uses", {}).get(metric) == keys:
        return
    line = f'           {json.dumps(metric)}: {json.dumps(keys, ensure_ascii=False)}'
    own = re.compile(r'^\s+' + re.escape(json.dumps(metric)) + r': \[.*\](,?)$', re.M)
    if own.search(text):                                # its comma kept, so the last entry stays the last
        text = own.sub(lambda m: line + m.group(1), text, count=1)
    elif '"uses": {' in text:
        text = text.replace('"uses": {', '"uses": {\n' + line + ',', 1)
    else:
        raise ValueError(f"{path}: no uses to add {metric!r} to")
    json.loads(text)                                    # still valid
    path.write_bytes(text.replace("\n", eol).encode("utf-8"))


def process_from_moves(stages, made, product, metrics):
    """G's JSON: the stages, [(step, name, job, job name)], in order, each in its job, and an arc for each move made
       (see moves), in that order, each carrying product[the step it leaves] (product[None] for what comes in)."""
    order = [s for s, *_ in stages]
    rank = lambda s: -1 if s is None else order.index(s)
    jobs = {}
    for _, _, j, name in stages:
        jobs.setdefault(j, name)
    return {
        "jobs": [{"id": j, "name": name} for j, name in jobs.items()],
        "steps": [{"id": s, "name": name, "job": j} for s, name, j, _ in stages],
        "arcs": [{"product": product[u], "src": u, "tgt": v, "basis": "data"}
                 for u, v in sorted(made, key=lambda m: (rank(m[0]), rank(m[1]) if m[1] else 99))],
        "metrics": metrics,
    }


def declare_all():
    """Each dataset's "records" written from its importer's RECORDS, without re-importing: what build writes at
       ingestion, for datasets imported before it did."""
    import importlib
    from business import folders
    for path in sorted(d / "dataset.json" for d in folders().values()):
        name = json.loads(path.read_text(encoding="utf-8")).get("importer")
        if not name:
            continue
        module = importlib.import_module(name)
        if hasattr(module, "RECORDS"):
            declare(module.DATASET_ID, module.RECORDS)
            print(f"{module.DATASET_ID}: {module.RECORDS}")


if __name__ == "__main__":
    import sys
    if sys.argv[1:] == ["declare"]:
        declare_all()
