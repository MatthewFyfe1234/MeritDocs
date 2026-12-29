"""The blueprint proofs' dependencies: does a task wait longer on the board while what it builds on is unproved?

Each blueprint's LaTeX (data/etp/source/blueprint-<owner>_<repo>/blueprint/src, a sparse clone, read only) marks
its statements with \\label, the Lean declarations proving them with \\lean, and what each uses with \\uses. A task
is linked to the blueprint nodes whose label or Lean name its issue's title or body names. A linked task's
prerequisites are the nodes its nodes use; one is open when the task is posted where a task linked to it was merged
after. The wait on the board (the draft's metric wait) and the work, for tasks with an open prerequisite against
those with none. PrimeNumberTheorem+'s blueprint carries no \\uses, so only the Equational Theories Project and FLT.

   py -m testing.sources.etp.dependencies     writes data/etp/prospectingclaude/etp-dependencies.txt"""

import json
import re
import statistics as st
from collections import defaultdict

import business
from importers import import_etp as E
from simulation import results

REPOS = {"teorth/equational_theories": "etp", "ImperialCollegeLondon/FLT": "flt"}


graph = E.blueprint                                     # the blueprint's nodes, as the importer reads them


def main():
    M = business.load_model("etp")
    value = defaultdict(dict)
    for r in M["trace"]:
        if r.step == "draft" and r.metric in ("wait", "work"):
            value[r.project][r.metric] = r.value
    lines = ["etp, dependencies from the blueprints: the draft's wait and work (hours, median and quartiles) for"
             " tasks posted with a prerequisite still open, against those with none"]
    for repo, short in REPOS.items():
        nodes = graph(repo)
        by_name = {n.split(".")[-1]: label for label, (names, _) in nodes.items() for n in names}
        folder = E.SOURCE / repo.replace("/", "__")
        issues = {f"{short}-{x['number']}": x for x in json.loads((folder / "issues.json").read_text(encoding="utf-8"))
                  if "pull_request" not in x}
        linked = {}                                       # task: the blueprint nodes it names
        for i in value:
            if not i.startswith(short + "-"):
                continue
            x = issues[i]
            text = f"{x.get('title') or ''} {x.get('body') or ''}"
            found = {label for label in nodes if re.search(rf"(?<![\w.:-]){re.escape(label)}(?![\w.:-])", text)}
            found |= {by_name[w] for w in re.findall(r"[A-Za-z_][\w']*", text) if w in by_name and len(w) > 4}
            if found:
                linked[i] = found
        # when each node was proved: the merge of the last task linked to it
        merged = {}
        for i, labels in linked.items():
            t = (issues[i].get("closed_at") or "")[:19]
            for label in labels:
                merged[label] = max(merged.get(label, ""), t)
        open_, none = [], []
        for i, labels in linked.items():
            posted = issues[i]["created_at"][:19]
            needs = {u for label in labels for u in nodes[label][1]} - labels
            (open_ if any(merged.get(u, "") > posted for u in needs) else none).append(value[i])
        q = lambda xs: "-" if not xs else f"{st.median(xs):.0f} ({sorted(xs)[len(xs) // 4]:.0f}-{sorted(xs)[3 * len(xs) // 4]:.0f})"
        lines.append(f"\n{short}: {len(nodes)} blueprint nodes, {sum(len(u) for _, u in nodes.values())} uses; "
                     f"{len(linked)} of {sum(1 for i in value if i.startswith(short + '-'))} tasks linked")
        for name, group in (("a prerequisite open", open_), ("none open", none)):
            lines.append(f"  {name}: {len(group)} tasks, wait {q([v['wait'] for v in group if 'wait' in v])}, "
                         f"work {q([v['work'] for v in group if 'work' in v])}")
    text = "\n".join(lines)
    print(text)
    (results("etp") / "etp-dependencies.txt").write_text(text + "\n", encoding="utf-8")


if __name__ == "__main__":
    main()
