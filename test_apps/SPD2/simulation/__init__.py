"""The model run against the datasets: the app's simulator (simulator/), and the tests of what the paper claims.

   The tests' shared parts: evaluation (the forecasting test), prospecting (tasks and the helpers they share), hooks
   (changing the model for a run), scoring (the measures), progress (bounds and progress bars), contexting (contexts
   read from the trace). The tests across datasets sit here; a dataset's own in its folder.

   Every test's output goes to prospectingclaude/, in the dataset's folder or, for a test across datasets, in
   data/: unchecked until copied by hand to prospectingverify/."""

import contextlib
import io
import sys

import business

HEAD = "== "


def results(dataset_id=None):
    """The folder a test writes its output to: data/<dataset>/prospectingclaude/, or data/prospectingclaude/."""
    path = (business.dataset_dir(dataset_id) if dataset_id else business.DATA) / "prospectingclaude"
    path.mkdir(exist_ok=True)
    return path


@contextlib.contextmanager
def across(name, dataset, order):
    """A test across datasets: what it prints for one dataset becomes that dataset's section of
       data/prospectingclaude/<name>, replacing any earlier one and keeping the others, in the order of the datasets
       given."""
    from simulation.prospecting import Tee
    buf = io.StringIO()
    with contextlib.redirect_stdout(Tee(sys.__stdout__, buf)):
        yield
    section(results(None) / name, dataset, buf.getvalue(), order)


def section(path, key, text, order=()):
    """text written as the section key of the file at path, replacing any earlier one and keeping the others (each
       headed "== key"), in the order given, the rest after in the order they were written: a test run several ways
       into one file, so a rerun replaces its own part rather than adding to the file. Text before any heading, as
       files appended to before, is not kept. A lock file held while it reads and writes (2026-12-07), so tests run
       side by side cannot drop one another's sections."""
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
        sections, current = {}, None
        if path.exists():
            for line in path.read_text(encoding="utf-8").splitlines(keepends=True):
                if line.startswith(HEAD):
                    current = line[len(HEAD):].strip()
                    sections[current] = ""
                elif current:
                    sections[current] += line
        sections[key] = text.rstrip("\n") + "\n\n"
        rank = {d: i for i, d in enumerate(order)}
        keys = sorted(sections, key=lambda d: rank.get(d, len(rank)))
        path.write_text("".join(f"{HEAD}{d}\n{sections[d]}" for d in keys), encoding="utf-8")
    finally:
        try:
            os.remove(lock)
        except OSError:
            pass
