"""Three jobs, often one agent (2026-12-30, data/taipei/testing-ideas.md, SPD: Eligibility and agents). Each building
has a designer, a supervisor (監造人) and a contractor; the supervisor is mostly the designer's own firm or name, one
agent holding two skillsets, and on the rest a third firm. Whether the steps the supervisor oversees run otherwise
against the model's forecast, which knows neither, where a third firm supervises: Build and Approve occupancy, each
against its forecast, supervised by the designer against by another, over all, within the same year and year by year
(testing.sources.taipei.source compare). Buildings whose supervisor or designer is not named are left out.

   py -m testing.sources.taipei.supervisor taipei     writes data/taipei/prospectingclaude/supervisor.txt"""

import business
from simulation import results
from testing.sources.taipei.source import compare, extras

DATASET = "taipei"
BANDS = 4                                                # of the permit's floor area


def main(*_):
    M = business.load_model(DATASET)
    x = extras()
    group = {p: "by another" if v["supervisor"] == "other" else "by the designer"
             for p, v in x.items() if p in M["selections"] and v["supervisor"]}
    area = sorted(x[p]["permitted"] for p in group if x[p]["permitted"])
    cuts = [area[len(area) * q // BANDS] for q in range(1, BANDS)]
    band = {p: sum(x[p]["permitted"] > c for c in cuts) for p in group if x[p]["permitted"]}
    lines = []
    say = lambda s="": (print(s, flush=True), lines.append(s))
    say("taipei: who supervised the building, the designer's own firm or name, or another; also within "
        f"{BANDS} bands of the permit's floor area (cut at {', '.join(f'{c:,.0f}' for c in cuts)} m2), larger "
        "buildings perhaps the ones to hire one")
    for step in ("build", "approve"):
        compare(M, step, group, ("by the designer", "by another"), say, bands=band)
    (results(DATASET) / "supervisor.txt").write_text("\n".join(lines) + "\n", encoding="utf-8")


if __name__ == "__main__":
    main()
