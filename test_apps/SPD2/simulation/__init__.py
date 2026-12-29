"""The model run against the datasets: the app's simulator (simulator/), and the tests of what the paper claims.

   The tests' shared parts: evaluation (the forecasting test), prospecting (tasks and the helpers they share), hooks
   (changing the model for a run), scoring (the measures), progress (bounds and progress bars), contexting (contexts
   read from the trace). The tests across datasets sit here; a dataset's own in its folder.

   Every test's output goes to prospectingclaude/, in the dataset's folder or, for a test across datasets, in
   data/: unchecked until copied by hand to prospectingverify/."""

import contextlib
import io
import json
import pathlib
import re
import sys
import traceback
from datetime import datetime

import business

STARTED = datetime.now()                                 # when this run started, its code read then: what dates a result
HEAD = "== "
MADE = re.compile(r"^(.*?)  \(made (\d{4}-\d\d-\d\d \d\d:\d\d)\)$")     # a section's heading: its key, when it was made


class Outdated(Exception):
    """Saved runs that cannot be read or compared: one is missing, or made before the dataset's build or otherwise
       than the rest."""


class _Named(type(pathlib.Path())):
    """A folder whose files are named from metrics: a slash in a name (UGI's W/10) becomes "-" rather than a folder."""
    def __truediv__(self, name):
        return _Named(self, str(name).replace("/", "-"))


def results(dataset_id=None):
    """The folder a test writes its output to: data/<dataset>/prospectingclaude/, or data/prospectingclaude/."""
    path = (business.dataset_dir(dataset_id) if dataset_id else business.DATA) / "prospectingclaude"
    path.mkdir(exist_ok=True)
    return _Named(path)


@contextlib.contextmanager
def across(name, dataset, order):
    """A test across datasets: what it prints for one dataset becomes that dataset's section of
       data/prospectingclaude/<name>, replacing any earlier one and keeping the others, in the order of the datasets
       given."""
    from simulation.prospecting import Tee
    buf = io.StringIO()
    with contextlib.redirect_stdout(Tee(sys.__stdout__, buf)):
        yield
    if not buf.getvalue().strip():
        sys.exit(f"nothing printed for {dataset}, so {name} is left as it was")
    section(results(None) / name, dataset, buf.getvalue(), order)


def group(p):
    """The id random halves and folds are drawn by: the part before "--", where ids are "<group>--<n>" (MLPerf: a
       submission's runs, so they fall together; 2026-12-22), else the id (no other dataset's has one)."""
    return p.split("--", 1)[0]


def hashed(p, n=2):
    """The project's share of n by crc32 of its group: 0 the first half where n is 2."""
    import zlib
    return zlib.crc32(group(p).encode()) % n


def evenly(items, n):
    """At most n of the items, evenly spaced over them all (2026-12-16; items[::len // n][:n], used before, kept only
       the earliest where the stride rounds down, the first half of them at 1.9 n)."""
    items = list(items)
    return items if n is None or len(items) <= n else [items[k * len(items) // n] for k in range(n)]


def ran():
    """How this run was started, for the first line of a result file whose settings its name does not give
       (2026-12-16), so a short run cannot pass for a full one."""
    import os
    module = os.path.splitext(os.path.relpath(sys.argv[0], business.DATA.parent))[0].replace(os.sep, ".")
    return f"run as: py -m {module} {' '.join(sys.argv[1:])}, {STARTED:%Y-%m-%d %H:%M}"


def each(items, act):
    """act(item) for every item, one that fails not stopping the rest; the process then ends as failed, naming them
       (2026-12-16; before, thirteen tests wrote "failed" over the earlier result and ended well). What act would have
       written is not written, so an earlier result stands."""
    failed = []
    for x in items:
        try:
            act(x)
        except Exception as e:
            traceback.print_exc()
            failed.append(f"{' '.join(map(str, x)) if isinstance(x, (tuple, list)) else x} ({type(e).__name__}: {e})")
    if failed:
        sys.exit(f"failed, any earlier result left as it was: {'; '.join(failed)}")


def saved_runs(dataset, names, alike=("per_fold", "cap", "preparation")):
    """The dataset's saved runs, {name: run}, names the files in its prospectingclaude/. Outdated is raised where one
       is missing or was made before the dataset's current build, where some were made before the shared forecasting
       code last changed and some after, or where the settings named in alike differ between them (2026-12-16; before,
       a run was read whatever its age)."""
    from simulation import reproduce
    folder, names = results(dataset), list(names)
    gone = [n for n in names if not (folder / n).is_file()]
    if gone:
        raise Outdated(f"{dataset}: no saved run {', '.join(gone)}")
    made = {n: datetime.fromtimestamp((folder / n).stat().st_mtime) for n in names}
    build, code = reproduce.built(folder.parent), reproduce.code_built()
    old = [n for n in names if made[n] < build]
    if old:
        raise Outdated(f"{dataset}: made before its build of {build:%Y-%m-%d %H:%M}, to be run again: {', '.join(old)}")
    before = [n for n in names if made[n] < code]
    if before and len(before) < len(names):
        raise Outdated(f"{dataset}: not to be compared, made before the forecasting code of {code:%Y-%m-%d %H:%M} and "
                       f"the others after: {', '.join(before)}")
    runs = {n: json.loads((folder / n).read_text(encoding="utf-8")) for n in names}
    for k in alike:
        values = {n: e["settings"][k] for n, e in runs.items() if k in (e.get("settings") or {})}
        if len({json.dumps(v, sort_keys=True) for v in values.values()}) > 1:
            raise Outdated(f"{dataset}: not to be compared, {k} differs: "
                           + "; ".join(f"{n} {json.dumps(v)}" for n, v in values.items()))
    return runs


def sections_of(text):
    """A file's sections, {key: (when made, its text)}, when None for one written before they were dated
       (2026-12-16)."""
    out, current = {}, None
    for line in text.splitlines(keepends=True):
        if line.startswith(HEAD):
            current = line[len(HEAD):].strip()
            dated = MADE.match(current)
            current, made = (dated[1], datetime.fromisoformat(dated[2])) if dated else (current, None)
            out[current] = (made, "")
        elif current:
            out[current] = (out[current][0], out[current][1] + line)
    return out


def section(path, key, text, order=()):
    """text written as the section key of the file at path, replacing any earlier one and keeping the others (each
       headed "== key  (made <when>)", when the run started since 2026-12-17, before when it ended), in the order
       given, the rest after in the order they were written: a test run several ways into one file, so a rerun
       replaces its own part rather than adding to the file. Text before any heading, as files appended to before, is
       not kept. A lock file held while it reads and writes (2026-12-07), so tests run side by side cannot drop one
       another's sections."""
    import os
    import time
    lock = path.with_name(path.name + ".lock")
    for _ in range(6000):                                # up to ten minutes
        try:
            os.close(os.open(lock, os.O_CREAT | os.O_EXCL))
            break
        except FileExistsError:
            time.sleep(0.1)
    try:
        sections = sections_of(path.read_text(encoding="utf-8")) if path.exists() else {}
        sections[key] = (STARTED, text.rstrip("\n") + "\n\n")
        rank = {d: i for i, d in enumerate(order)}
        keys = sorted(sections, key=lambda d: rank.get(d, len(rank)))
        stamp = lambda d: f"  (made {sections[d][0]:%Y-%m-%d %H:%M})" if sections[d][0] else ""
        path.write_text("".join(f"{HEAD}{d}{stamp(d)}\n{sections[d][1]}" for d in keys), encoding="utf-8")
    finally:
        try:
            os.remove(lock)
        except OSError:
            pass
