"""Two agent types on one step, switched by rule (2026-12-30, data/taipei/testing-ideas.md, SPD: Eligibility and agents).
From 2010 the architects' association reviews the permit for the Construction Management Office (委託協審), on nearly
every permit from 2011 to 2020 and about half after: Approve permit held by two kinds of agent, a rule rather than a
choice deciding which. Whether the model's forecast of the step, which knows neither, holds alike for both: Approve
permit's days against its forecast, office against association, over all, within the same year and year by year
(testing.sources.taipei.source compare).

   py -m testing.sources.taipei.delegated taipei     writes data/taipei/prospectingclaude/delegated.txt"""

import business
from simulation import results
from testing.sources.taipei.source import compare, extras

DATASET = "taipei"


def main(*_):
    M = business.load_model(DATASET)
    group = {p: "association" if v["delegated"] else "office" for p, v in extras().items() if p in M["selections"]}
    lines = []
    say = lambda s="": (print(s, flush=True), lines.append(s))
    say("taipei: who reviewed the permit, the Construction Management Office or the architects' association")
    compare(M, "permit", group, ("office", "association"), say)
    (results(DATASET) / "delegated.txt").write_text("\n".join(lines) + "\n", encoding="utf-8")


if __name__ == "__main__":
    main()
