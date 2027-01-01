"""A criterion added (2026-12-30, data/taipei/testing-ideas.md, SPD: Qualifications). From about 2011 the occupancy
permit's applicable law cites the seismic design code (建築物耐震設計), a criterion added to the permit and the
building. Whether it costs time the model misses can be read only if citing it follows the permit, when the building
was specified; read at the occupancy permit, it may instead follow the day the building was approved, so that within a
permit year the buildings citing it are those finishing later, the slow ones, and Build against its forecast would
show the lateness by construction (a review, 2026-12-30).

So the check first: the share of buildings citing the code by the year of the permit (Start work's record) and by the
year of the occupancy permit's approval (Approve occupancy's record). Where the switch is sharp by approval and
gradual by permit, citing marks the approval date, and the step's time is not compared: within an approval year almost
every building is on one side.

   py -m testing.sources.taipei.seismic taipei     writes data/taipei/prospectingclaude/seismic.txt"""

from collections import defaultdict

import business
from simulation import results
from testing.sources.taipei.source import extras

DATASET = "taipei"


def main(*_):
    M = business.load_model(DATASET)
    x = {p: v for p, v in extras().items() if p in M["selections"]}
    year = {"start": {}, "approve": {}}
    for r in M["trace"]:
        if r.project in x and r.metric == "days" and r.time and r.step in year:
            year[r.step][r.project] = str(r.time)[:4]
    lines = []
    say = lambda s="": (print(s, flush=True), lines.append(s))
    say(f"taipei: the seismic design code cited in the occupancy permit's applicable law, {sum(v['seismic'] for v in x.values())} "
        f"of {len(x)} buildings; the share citing it by year (citing / buildings)")
    for step, label in (("start", "by the permit's year (Start work)"), ("approve", "by the approval's year (Approve occupancy)")):
        by = defaultdict(lambda: [0, 0])
        for p, y in year[step].items():
            by[y][0] += x[p]["seismic"]
            by[y][1] += 1
        say(f"  {label}: " + ", ".join(f"{y} {a}/{n}" for y, (a, n) in sorted(by.items())))
        mixed = [y for y, (a, n) in by.items() if 0.1 <= a / n <= 0.9]
        say(f"    years with between 10% and 90% citing: {len(mixed)} ({', '.join(sorted(mixed)) or 'none'})")
    (results(DATASET) / "seismic.txt").write_text("\n".join(lines) + "\n", encoding="utf-8")


if __name__ == "__main__":
    main()
