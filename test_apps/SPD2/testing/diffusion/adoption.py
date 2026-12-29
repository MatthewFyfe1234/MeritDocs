"""A method's record holds for those who adopt it (2026-12-24, the SNN paper's LLM example, its Figure 10:
data/llm-training/SNN.md 29): each finer method a step records (SOURCES: the node and the descriptor naming it), a
project's gain over its bases (lineage.gains) less the median of its kind (all the node's projects with a gain). Each
method's projects in date order (the dated step's time), split at the median; the later half only its owners (the
owner step's agent) new to the method, none of them in the earlier half. The methods' median advantage, early against
late. Pass mark, fixed before its first run: a rank correlation of +0.5 or more over LEAST_METHODS or more methods with
LEAST or more projects in each half.

   py -m testing.diffusion.adoption <dataset>     writes its section of data/prospectingclaude/adoption.txt"""

import sys

import business
from simulation import across
from testing.forecasting.lineage import SOURCES as LINEAGE
from testing.forecasting.lineage import gains
from simulation.outcomes import at_step
from simulation.scoring import median, spearman

SOURCES = {"llm-training": {"kinds": {"merge": "method", "finetuning": "tagged"}, "none": ("untagged",),
                            "dated": "upload", "owner": "upload"}}
LEAST, LEAST_METHODS = 10, 5


def run(M, c, lineage, say):
    gain = gains(M, lineage)
    owner = at_step(M, c["owner"])
    when = {}
    for r in M["trace"]:
        if r.step == c["dated"] and r.time:
            when[r.project] = min(when.get(r.project, r.time), r.time)
    rows, kind_gains = {}, {}                              # (kind, method): [(when, owner, gain)]; kind: [gain]
    for i, sel in M["selections"].items():
        if (g := gain(i)) is None or i not in when:
            continue
        for x in sel.instances.values():
            if x.node in c["kinds"]:
                kind_gains.setdefault(x.node, []).append(g)
                m = x.values.get(c["kinds"][x.node])
                if m is not None and m not in c["none"]:
                    rows.setdefault((x.node, m), []).append((when[i], owner.get(i), g))
                break
    typical = {k: median(v) for k, v in kind_gains.items()}
    say("the median gain over the bases (the six scores' mean, in points) by kind: "
        + ", ".join(f"{k} {v:+.2f} ({len(kind_gains[k])})" for k, v in typical.items()))
    say("each method's median advantage over its kind, the earlier half against the later half's owners new to it:")
    pairs = []
    for (kind, m), rs in sorted(rows.items(), key=lambda kv: -len(kv[1])):
        rs.sort(key=lambda r: r[0])
        early, late = rs[:len(rs) // 2], rs[len(rs) // 2:]
        known = {o for _, o, _ in early}
        new = [r for r in late if r[1] is None or r[1] not in known]
        a = median([g for *_, g in early])
        b = median([g for *_, g in new])
        say(f"  {kind} {m} ({len(rs)}): early {'-' if a is None else f'{a - typical[kind]:+.2f}'} ({len(early)}, "
            f"to {early[-1][0][:10] if early else '-'}), late new {'-' if b is None else f'{b - typical[kind]:+.2f}'} "
            f"({len(new)} of {len(late)})")
        if len(early) >= LEAST and len(new) >= LEAST:
            pairs.append((a - typical[kind], b - typical[kind]))
    rho = spearman(*zip(*pairs)) if len(pairs) >= 3 else None
    same = sum((x > 0) == (y > 0) for x, y in pairs)
    say(f"{len(pairs)} methods with {LEAST} or more in each half: rank correlation "
        f"{'-' if rho is None else f'{rho:+.2f}'}, the same side of the kind in {same} of {len(pairs)}")
    say(f"pass mark +0.5 or more over {LEAST_METHODS} or more methods: "
        f"{'not readable' if len(pairs) < LEAST_METHODS or rho is None else 'passed' if rho >= 0.5 else 'not passed'}")


def main(dataset):
    if dataset not in SOURCES:
        sys.exit(f"adoption: one of {', '.join(SOURCES)}")
    M = business.load_model(dataset)
    with across("adoption.txt", dataset, list(SOURCES)):
        run(M, SOURCES[dataset], LINEAGE[dataset], lambda s="": print(s, flush=True))


if __name__ == "__main__":
    main(*sys.argv[1:])
