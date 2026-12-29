"""Counts missing descriptor values, dataset by dataset, among the projects kept: how often each descriptor's value
was not given in the source.

A categorical value an importer records as "None" is read from the selections. A numerical value an importer
records as 0 when the source gives none is read from the source itself (SF buildings, MSHA, WAHIS), as a 0 in the
selections cannot tell a missing value from a real zero.

Usage:
    py -m testing.checks.missing_descriptors    writes data/prospectingclaude/missing-descriptors.txt
"""

import json
from collections import Counter

from business import DATA, folders
from simulation import results

OUT = results() / "missing-descriptors.txt"


def instances(tree):
    yield tree
    for c in tree.get("children", []):
        yield from instances(c)


def categorical_none(dataset):
    """Each descriptor's count of "None" values, over the instances of its node, and the instances counted."""
    S = json.loads((folders()[dataset] / "selections.json").read_text(encoding="utf-8"))
    none, seen = Counter(), Counter()
    for tree in S.values():
        for x in instances(tree):
            for d, v in (x.get("values") or {}).items():
                seen[(x["node"], d)] += 1
                none[(x["node"], d)] += v == "None"
    return {k: (none[k], seen[k]) for k in seen if none[k]}, len(S)


def sf():
    from importers.import_sf_buildings import extract
    data = extract()
    kept = set(json.loads((DATA / "sf-buildings" / "selections.json").read_text(encoding="utf-8")))
    p = [data["permits"][i] for i in kept if i in data["permits"]]
    return {f"permit.{d}": (sum(x[k] is None for x in p), len(p))
            for d, k in (("estimated cost", "cost"), ("stories", "stories"), ("units", "units"))}


def msha():
    from importers.common import number, zipped_rows
    from importers.import_msha import SOURCE, before, extract
    data = extract()
    kept = set(json.loads((DATA / "msha" / "selections.json").read_text(encoding="utf-8")))
    sections = {r["EVENT_NO"]: number(r["ACTIVE_SECTIONS"]) for r in zipped_rows(SOURCE / "Inspections.zip",
                                                                                lambda r: r["EVENT_NO"] in kept)}
    employees = sum(before(data["inspections"][e]["begin"]) not in data["employees"].get(data["inspections"][e]["mine"], {})
                    for e in kept)
    return {"inspection.active sections": (sum(v is None for v in sections.values()), len(sections)),
            "inspection.employees": (employees, len(kept))}


def wahis():
    from importers.import_wahis import SOURCE
    kept = set(json.loads((DATA / "wahis" / "selections.json").read_text(encoding="utf-8")))
    missing = n = 0
    for i in kept:
        detail = json.loads((SOURCE / "outbreaks" / f"{i}.json").read_text(encoding="utf-8"))
        q = [x["totalQuantities"] for x in detail.get("speciesQuantities") or [] if x.get("totalQuantities")]
        n += 1
        missing += all(x.get("susceptible") is None for x in q)
    return {"outbreak.susceptible": (missing, n)}


def main():
    lines = []
    say = lambda s="": (print(s, flush=True), lines.append(s))
    say("Missing descriptor values among the projects kept: count, of the instances, and share.")
    numeric = {"sf-buildings": sf, "msha": msha, "wahis": wahis}
    for d in sorted(n for n, p in folders().items() if (p / "selections.json").is_file()):
        cats, n = categorical_none(d)
        rows = {f"{node}.{name}": v for (node, name), v in cats.items()}
        if d in numeric:
            rows.update(numeric[d]())
        say(f"\n{d} ({n} projects)")
        if not any(m for m, _ in rows.values()):
            say("  none missing")
        for k, (m, total) in sorted(rows.items()):
            if m:
                say(f"  {k:<32} {m:7} of {total:7}  {m / total:6.1%}")
    OUT.write_text("\n".join(lines) + "\n", encoding="utf-8")


if __name__ == "__main__":
    main()
