"""The reproduction check (2026-11-28): which result files the write-ups cite were made before their dataset's
current build, so their figures may no longer hold.

The write-ups read: EVALUATION.md, EVIDENCE.md and each dataset's RESULTS.md and REPORT.md; a result file is any
name ending .txt or .json they give that lies in a results folder (data/<id>/prospectingclaude/, or
data/prospectingclaude/ for those across datasets). A dataset's build is when its figures last could move: its
fingerprint, the trace, the master process, the master specification, the selections and dataset.json with every
name, description and credit left out (a rename moves no figure), kept in data/<id>/build.json with the time it was
first seen; where it has none yet, the last write of those files. A file across datasets is checked against each
dataset whose section it holds ("== <id>"), else every dataset.

   py -m simulation.reproduce          writes data/prospectingclaude/reproduce.txt, the stale ones listed by dataset"""

import hashlib
import json
import re
from datetime import datetime
from pathlib import Path

from business import DATA

ROOT = DATA.parent
PARTS = ("trace.json", "master_process.json", "master_specification.json", "selections.json", "dataset.json")
NAMES = {"name", "description", "credit", "product"}              # fields no figure depends on
CITED = re.compile(r"[A-Za-z0-9][\w.+-]*\.(?:txt|json)")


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


def main():
    datasets = sorted(p.name for p in DATA.iterdir() if (p / "trace.json").is_file() and p.name != "generic")
    builds = {d: built(DATA / d) for d in datasets}
    docs = [ROOT / "EVALUATION.md", ROOT / "EVIDENCE.md"] + [DATA / d / f for d in datasets
                                                            for f in ("RESULTS.md", "REPORT.md")]
    cited = {}                                           # result file: the write-ups citing it
    for doc in docs:
        if not doc.is_file():
            continue
        here = doc.parent.name if doc.parent.parent == DATA else None
        for name in set(CITED.findall(doc.read_text(encoding="utf-8"))):
            places = ([DATA / here / "prospectingclaude" / name] if here else []) + \
                     [DATA / "prospectingclaude" / name] + \
                     ([DATA / d / "prospectingclaude" / name for d in datasets] if not here else [])
            for path in places:
                if path.is_file():
                    cited.setdefault(path, set()).add(doc.relative_to(ROOT).as_posix())
                    break
    stale, fresh = {}, 0
    for path, by in sorted(cited.items()):
        made = datetime.fromtimestamp(path.stat().st_mtime)
        owner = path.parent.parent.name
        if owner in builds:
            against = [owner]
        else:                                            # across datasets: those whose section it holds
            sections = re.findall(r"^== ([\w-]+)", path.read_text(encoding="utf-8", errors="replace"), re.M)
            against = [d for d in dict.fromkeys(sections) if d in builds] or datasets
        late = [d for d in against if made < builds[d]]
        if late:
            for d in late:
                stale.setdefault(d, []).append((path.relative_to(DATA).as_posix(), made, sorted(by)))
        else:
            fresh += 1
    lines = [f"Result files the write-ups cite: {len(cited)}, {fresh} made since their dataset's build, "
             f"{sum(map(len, stale.values()))} made before it (a file across datasets counted for each)"]
    for d in datasets:
        if d in stale:
            lines.append(f"\n== {d} (built {builds[d]:%Y-%m-%d %H:%M}): {len(stale[d])} stale")
            for name, made, by in stale[d]:
                lines.append(f"  {name} (made {made:%m-%d %H:%M}; cited in {', '.join(by)})")
    text = "\n".join(lines)
    print(text)
    (DATA / "prospectingclaude" / "reproduce.txt").write_text(text + "\n", encoding="utf-8")


if __name__ == "__main__":
    main()
