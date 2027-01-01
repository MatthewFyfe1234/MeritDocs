"""The reproduction check (2026-11-28): which result files the write-ups cite were made before their dataset's
current build, so their figures may no longer hold.

The write-ups read: EVIDENCE.md, EVIDENCE-SNN.md, IMPLEMENTATION.md and each dataset's RESULTS.md, REPORT.md and SNN.md; a result file is any
name ending .txt or .json they give that lies in a results folder (data/<id>/prospectingclaude/, or
data/prospectingclaude/ for those across datasets). A dataset's build is when its figures last could move: its
fingerprint, the trace, the master process, the master specification, the selections and dataset.json with every
name, description and credit left out (a rename moves no figure), kept in data/<id>/build.json with the time it was
first seen; where it has none yet, the last write of those files. A file across datasets is checked against each
dataset whose section it holds ("== <id>"), else the dataset whose write-up cites it, else every dataset. Since
2026-12-05 the shared forecasting code (CODE) counts too, its own ledger in data/prospectingclaude/code-build.json, so
a fix there (the fold leak) flags what came before it; IMPLEMENTATION.md read with the write-ups.

Since 2026-12-16 each section goes by its own date, in its heading ("(made <when>)"; before, by the file's, which a
rerun of one dataset renewed for all). A section written before headings were dated is dated by the suite's log
holding its text; else it was made between the commit before the first holding it and that commit (or between the
last commit and the file's last write); where the build lies in that window, its date cannot tell, and it is listed
as undated. Since 2026-12-17 a result goes by when its run started, and an empty file is stale. And the code the
tests share beyond CODE (SHARED) is followed, its comments aside: a result of a test importing a module changed since
is listed apart, to be looked at.

   py -m simulation.reproduce          writes data/prospectingclaude/reproduce.txt, the stale ones listed by dataset
   py -m simulation.reproduce accept "<reason>"     records the shared code's current change as moving no figure
   py -m simulation.reproduce accept <module> "<reason>"     the same for one module of SHARED"""

import ast
import hashlib
import json
import re
import subprocess
from datetime import datetime, timedelta
from pathlib import Path

from business import DATA, folders
from simulation import sections_of

ROOT = DATA.parent
PARTS = ("trace.json", "master_process.json", "master_specification.json", "selections.json", "dataset.json")
# the code every forecast and score runs through (2026-12-05): a change here can move any figure, as the fold-leak fix
# did, so an output made before it is stale whatever its dataset's build; a test's own module is not tracked
# (2026-12-30, after review: the fits and the model's entry were left out, so a changed fit could reuse old forecasts)
CODE = ("business/analysis", "business/structure", "business/project.py", "business/implementation",
        "business/__init__.py", "preparation/__init__.py", "simulation/evaluation.py", "simulation/progress.py",
        "simulation/scoring.py")
# the test code several tests share, beyond CODE: the model changed for a run, the steps still running, the records cut
# in half and the saved forecasts, contexts, checkpoints, and the SNN tests' outcomes
SHARED = ("hooks", "running_bound", "agent_view", "contexting", "unfolding", "outcomes", "fluids", "fit_trials",
          "prospecting", "descriptors", "window", "coupled")
NAMES = {"name", "description", "credit", "product"}              # fields no figure depends on
CITED = re.compile(r"[A-Za-z0-9][\w.+-]*\.(?:txt|json)")
WRITTEN = re.compile(r"""["']([^"'\s]*\.(?:txt|json))["']""")      # a file name in a test's code, f-string or not


def unnamed(x):
    """x with every naming field left out, at any depth."""
    if isinstance(x, dict):
        return {k: unnamed(v) for k, v in x.items() if k not in NAMES}
    if isinstance(x, list):
        return [unnamed(v) for v in x]
    return x


def fingerprint(folder):
    h = hashlib.sha256()
    for part in PARTS:
        path = folder / part
        if not path.is_file():
            continue
        if part in ("trace.json", "selections.json"):
            h.update(path.read_bytes())
        else:
            h.update(json.dumps(unnamed(json.loads(path.read_text(encoding="utf-8"))), sort_keys=True).encode())
    return h.hexdigest()


def built(folder):
    """When the dataset's figures last could move, the ledger kept up to date."""
    ledger = folder / "build.json"
    now = fingerprint(folder)
    if ledger.is_file():
        kept = json.loads(ledger.read_text(encoding="utf-8"))
        if kept["fingerprint"] == now:
            return datetime.fromisoformat(kept["since"])
    since = datetime.fromtimestamp(max((folder / p).stat().st_mtime for p in PARTS if (folder / p).is_file()))
    ledger.write_text(json.dumps({"fingerprint": now, "since": since.isoformat(timespec="seconds")}) + "\n",
                      encoding="utf-8")
    return since


def code_files():
    for part in CODE:
        p = ROOT / part
        yield from (sorted(p.rglob("*.py")) if p.is_dir() else [p] if p.is_file() else [])


def code_built(accept=None, since_given=None):
    """When the shared forecasting code last changed (CODE), kept in data/prospectingclaude/code-build.json as the
       datasets' builds are: its fingerprint the files' bytes, so a comment or an option defaulting off moves it
       too. With accept (a reason), the current code is recorded as moving no figure: its fingerprint kept, its date
       the one before, the reason listed in the ledger's "accepted"."""
    h = hashlib.sha256()
    files = list(code_files())
    for f in files:
        h.update(f.relative_to(ROOT).as_posix().encode())
        h.update(f.read_bytes())
    now, ledger = h.hexdigest(), DATA / "prospectingclaude" / "code-build.json"
    kept = json.loads(ledger.read_text(encoding="utf-8")) if ledger.is_file() else {}
    if kept.get("fingerprint") == now and not accept:
        return datetime.fromisoformat(kept["since"])
    if accept:
        # the code's date before the changes accepted: given (since=<time>, the last change the check confirmed
        # moves no figure), else the one recorded before the latest change
        since = datetime.fromisoformat(since_given) if since_given else \
            datetime.fromisoformat(kept["before"]) if "before" in kept else \
            datetime.fromtimestamp(sorted(f.stat().st_mtime for f in files)[-2])
        note = {"at": datetime.now().isoformat(timespec="seconds"), "reason": accept}
        kept = {**kept, "fingerprint": now, "since": since.isoformat(timespec="seconds"),
                "accepted": kept.get("accepted", []) + [note]}
        kept.pop("before", None)
    else:
        since = datetime.fromtimestamp(max(f.stat().st_mtime for f in files))
        kept = {**kept, "fingerprint": now, "since": since.isoformat(timespec="seconds"),
                "before": kept.get("since", since.isoformat(timespec="seconds")),
                "accepted": kept.get("accepted", [])}
    ledger.write_text(json.dumps(kept, indent=1) + "\n", encoding="utf-8")
    return since


def module_built(accept=None, reason=None, since_given=None):
    """{module of SHARED: when its code last changed}, comments and docstrings aside, kept in the code's ledger. With
       accept, a module, its current code is recorded as moving no figure, the reason listed, its date the one before
       or the one given."""
    ledger = DATA / "prospectingclaude" / "code-build.json"
    kept = json.loads(ledger.read_text(encoding="utf-8"))
    held, out = kept.setdefault("modules", {}), {}
    for name in SHARED:
        path = ROOT / "simulation" / f"{name}.py"
        tree = ast.parse(path.read_text(encoding="utf-8"))
        for x in ast.walk(tree):                         # docstrings, and any other text standing alone
            if hasattr(x, "body") and isinstance(x.body, list):
                x.body = [y for y in x.body if not (isinstance(y, ast.Expr) and isinstance(y.value, ast.Constant))]
        now = hashlib.sha256(ast.dump(tree).encode()).hexdigest()
        old = held.get(name)
        if old is None or old["fingerprint"] != now:
            since = old["since"] if old and name == accept else \
                datetime.fromtimestamp(path.stat().st_mtime).isoformat(timespec="seconds")
            held[name] = {"fingerprint": now, "since": since, **({"before": old["since"]} if old else {})}
        elif name == accept and "before" in old:
            held[name] = {"fingerprint": now, "since": old["before"]}
        if name == accept and since_given:
            held[name] = {"fingerprint": now, "since": since_given}
        out[name] = datetime.fromisoformat(held[name]["since"])
    if accept:
        kept["accepted"].append({"at": datetime.now().isoformat(timespec="seconds"), "reason": f"{accept}: {reason}"})
    ledger.write_text(json.dumps(kept, indent=1) + "\n", encoding="utf-8")
    return out


def test_code():
    """{path: the module as the suite names it}: the tests (testing/, by kind, since 2026-12-28) and the code they
       share (simulation/), the app's simulator, the suite and this check aside."""
    out = {}
    for base in ("simulation", "testing"):
        for p in (ROOT / base).rglob("*.py"):
            if "simulator" not in p.parts and "__pycache__" not in p.parts and p.name not in ("reproduce.py",
                                                                                               "suite.py"):
                out[p] = ".".join(p.relative_to(ROOT / base).with_suffix("").parts)
    return out


def writers():
    """[(a pattern of the result files a test's code names, the modules of SHARED it runs through)], a module's own
       modules followed. A name too short to tell, or put together in pieces, is not followed."""
    code = {p: p.read_text(encoding="utf-8") for p in test_code()}

    def imports(text):
        found = set(re.findall(r"from simulation\.(\w+) import", text))
        for names in re.findall(r"from simulation import ([^\n(]+)", text):
            found |= {x.strip().split(" as ")[0] for x in names.split(",")}
        return found & set(SHARED)
    direct = {p.stem: imports(t) for p, t in code.items() if p.stem in SHARED}
    out = []
    for p, text in code.items():
        through, todo = set(), list(imports(text) | ({p.stem} & set(SHARED)))
        while todo:
            m = todo.pop()
            if m not in through:
                through.add(m)
                todo += direct.get(m, ())
        for name in set(WRITTEN.findall(text)):
            plain = re.split(r"\{[^{}]*\}", name)
            if through and len("".join(plain)) >= len(".txt") + 5:
                out.append((re.compile("[\\w.+-]*".join(map(re.escape, plain)) + "$"), frozenset(through)))
        if through and f'"{own(p.stem)}' in text:
            out.append((re.compile(re.escape(own(p.stem)) + r"[\w.+-]*\.txt$"), frozenset(through)))
    return out


own = lambda module: module.replace("_", "-")            # the name a test gives its files where it builds the rest


def committed(path):
    """The commits holding the file, oldest first: [(when, its text)]."""
    git = lambda *a: subprocess.run(["git", *a], cwd=ROOT, capture_output=True)
    out = []
    for line in git("log", "--reverse", "--format=%H %cI", "--", path.relative_to(ROOT).as_posix()).stdout.decode(
            ).splitlines():
        h, when = line.split()
        shown = git("show", f"{h}:./{path.relative_to(ROOT).as_posix()}")
        if shown.returncode == 0:
            out.append((datetime.fromisoformat(when).astimezone().replace(tzinfo=None),
                        shown.stdout.decode("utf-8", "replace")))
    return out


same = lambda text: " ".join(text.split())
_logs = []                                               # the suite's logs, read once: [(when, text)], oldest first


def logged():
    """What each test run by the suite printed (<test>.log), [(when it last wrote, the text)], oldest first."""
    if not _logs:
        for path in [*(p for d in folders().values() for p in (d / "prospectingclaude").glob("*.log")),
                     *DATA.glob("prospectingclaude/*.log")]:
            if path.stat().st_size:
                _logs.append((datetime.fromtimestamp(path.stat().st_mtime),
                              same(path.read_text(encoding="utf-8", errors="replace"))))
        _logs.sort(key=lambda x: x[0])
    return _logs


_runs, _names = [], []                                   # read once: the suite's runs, and the files each test names


def runs():
    """The suite's finished runs, [(started, ended, test)] (testing/log.txt)."""
    if not _runs:
        started, log = {}, ROOT / "testing" / "log.txt"
        for line in log.read_text(encoding="utf-8").splitlines() if log.is_file() else ():
            when, event, test, *_ = line.split("\t")
            if event == "start":
                started[test] = datetime.fromisoformat(when)
            elif event == "done" and test in started:
                _runs.append((started.pop(test), datetime.fromisoformat(when), test))
    return _runs


def began(name, when, dataset=None):
    """When the run that wrote the result file name at the time when started, as its code was read then and a change
       made while it ran is not in it (2026-12-17; before, the time it ended stood): the earliest start of the suite's
       runs under way then whose test names the file, in its code or in how it was run, on the dataset where its
       arguments give one; else when."""
    if not _names:
        for p, module in test_code().items():
            text = p.read_text(encoding="utf-8")
            for found in set(WRITTEN.findall(text)):
                plain = re.split(r"\{[^{}]*\}", found)
                if len("".join(plain)) >= len(".txt") + 5:
                    _names.append((module, re.compile("[\\w.+-]*".join(map(re.escape, plain)) + "$")))
            if f'"{own(p.stem)}' in text:
                _names.append((module, re.compile(re.escape(own(p.stem)) + r"[\w.+-]*\.txt$")))
    writes = {module for module, pattern in _names if pattern.fullmatch(name)}
    ids = set(folders())
    starts = []
    for start, end, test in runs():
        if start <= when <= end + timedelta(minutes=1):
            module, *args = test.split()
            on = [a for a in args if a in ids]
            if (module in writes or Path(name).stem in re.split(r"[\s=]+|\.txt", test)) and \
                    (dataset is None or not on or dataset in on):
                starts.append(start)
    return min(starts, default=when)


def dates(path):
    """When a result file across datasets was made, {section: (no later than, after)}: both its own date where the
       heading gives it, or that of the suite's log holding the same text; else no later than the first commit holding
       it, after the commit before that, or for one not committed as it stands no later than the file's last write,
       after the last commit (None where no earlier commit is known)."""
    written = datetime.fromtimestamp(path.stat().st_mtime)
    found = sections_of(path.read_text(encoding="utf-8", errors="replace"))
    out, history = {}, None
    for key, (made, text) in found.items():
        if made:
            made = began(path.name, made, key.split()[0] if key.split() else None)
        elif same(text):
            made = next((when for when, log in logged() if same(text) in log), None)
        if made:
            out[key] = (made, made)
            continue
        if history is None:
            history = [(when, {k: same(t) for k, (_, t) in sections_of(x).items()}) for when, x in committed(path)]
        # the first commit holding it says only that it existed by then: made after the commit before, if any
        at = next((k for k, (_, held) in enumerate(history) if held.get(key) == same(text)), None)
        if at is not None:
            out[key] = (min(history[at][0], written), history[at - 1][0] if at else None)
        else:
            out[key] = (written, history[-1][0] if history else None)
    return out


def main():
    F = folders()
    datasets = sorted(n for n, p in F.items() if (p / "trace.json").is_file() and n != "generic")
    code = code_built()
    builds = {d: max(built(F[d]), code) for d in datasets}     # the later of the data's build and the code's
    docs = [ROOT / "EVIDENCE.md", ROOT / "EVIDENCE-SNN.md", ROOT / "IMPLEMENTATION.md"] + [
        F[d] / f for d in datasets for f in ("RESULTS.md", "REPORT.md", "SNN.md")]
    cited = {}                                           # result file: the write-ups citing it
    for doc in docs:
        if not doc.is_file():
            continue
        here = doc.parent.name if F.get(doc.parent.name) == doc.parent else None
        for name in set(CITED.findall(doc.read_text(encoding="utf-8"))):
            places = ([F[here] / "prospectingclaude" / name] if here else []) + \
                     [DATA / "prospectingclaude" / name] + \
                     ([F[d] / "prospectingclaude" / name for d in datasets] if not here else [])
            for path in places:
                if path.is_file():
                    cited.setdefault(path, set()).add(doc.relative_to(ROOT).as_posix())
                    break
    modules, wrote = module_built(), writers()
    stale, undated, look, fresh = {}, {}, {}, 0          # each {dataset: [a line]}
    for path, by in sorted(cited.items()):
        written = datetime.fromtimestamp(path.stat().st_mtime)
        owner, name = path.parent.parent.name, path.relative_to(DATA).as_posix()
        if not path.stat().st_size:                      # no result, whatever its date (2026-12-17)
            stale.setdefault(owner if owner in builds else datasets[0], []).append(
                f"  {name} (empty; cited in {', '.join(sorted(by))})")
            continue
        if owner in builds:
            written = began(path.name, written, owner)
            made = [(owner, name, written, written)]
        else:                                            # across datasets: each section its dataset's
            made = [(key.split()[0], f"{name}, {key}", last, after) for key, (last, after) in dates(path).items()
                    if key.split() and key.split()[0] in builds]
            if not made:
                theirs = [d for d in datasets if any(b.startswith(f"data/{d}/") for b in by)]
                made = [(d, name, written, written) for d in theirs or datasets]
        through = frozenset().union(*(m for pattern, m in wrote if pattern.fullmatch(path.name)))
        well = True
        for d, what, last, after in made:
            line = f"  {what} (made {last:%m-%d %H:%M}; cited in {', '.join(sorted(by))})"
            changed = sorted(m for m in through if last < modules[m])
            if last < builds[d]:
                stale.setdefault(d, []).append(line)
            elif after != last and (after is None or after < builds[d]):
                undated.setdefault(d, []).append(line.replace("(made ", "(made by "))
            elif changed:
                look.setdefault(d, []).append(line + f": {', '.join(changed)} changed since")
            else:
                continue
            well = False
        fresh += well
    count = lambda x: sum(map(len, x.values()))
    lines = [f"Result files the write-ups cite: {len(cited)}, {fresh} made since their dataset's build; "
             f"{count(stale)} made before it (a file across datasets counted for each section), {count(undated)} whose "
             f"date cannot tell, {count(look)} made since it but before shared test code they run through changed; a "
             f"build is the later of the data's and the shared forecasting code's (last changed {code:%Y-%m-%d %H:%M})"]
    for d in datasets:
        for title, found in (("stale", stale), ("undated", undated), ("to look at", look)):
            if d in found:
                lines.append(f"\n== {d} (built {builds[d]:%Y-%m-%d %H:%M}): {len(found[d])} {title}")
                lines += found[d]
    text = "\n".join(lines)
    print(text)
    (DATA / "prospectingclaude" / "reproduce.txt").write_text(text + "\n", encoding="utf-8")


if __name__ == "__main__":
    import sys
    if sys.argv[1:2] == ["accept"]:     # py -m simulation.reproduce accept "<why no figure moves>" [since=<time>]
        given = next((a.split("=", 1)[1] for a in sys.argv[2:] if a.startswith("since=")), None)
        words = [a for a in sys.argv[2:] if not a.startswith("since=")]
        if words and words[0] in SHARED:
            reason = " ".join(words[1:]) or "no reason given"
            print(f"accepted; {words[0]}'s code now of {module_built(words[0], reason, given)[words[0]]}")
        else:
            print(f"accepted; the code's build now {code_built(' '.join(words) or 'no reason given', given)}")
    else:
        main()
