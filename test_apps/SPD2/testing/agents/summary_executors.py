"""The weighted executor test summarised at one fixed weight, k = 20, across datasets: pooled, own and the mix with
own's share h / (h + 20), each step and band of past records with 30 or more cases; whether the mix is as good as the
better of pooled and own (within two points), and how often it beats both. Read from each dataset's
executors-weighted.txt; a fixed k rather than the best one, chosen after the fact.

   py -m testing.agents.summary_executors      writes data/prospectingclaude/executors-summary.txt"""

import re

from business import DATA
from simulation import results

ROW = re.compile(r"past records (\S+): pooled ([\d.]+|-) .*?\| own ([\d.]+|-) .*?\| w20 ([\d.]+|-) \([\d.]+, n (\d+)\)")


def main(placebo=False):
    """placebo: from executors-weighted-placebo.txt, the agents shuffled (testing.agents.executors placebo), how often the
       mix beats both by chance; written to executors-summary-placebo.txt."""
    tag = "-placebo" if placebo else ""
    lines = [f"Weighted executors at k = 20{', agents shuffled (placebo)' if placebo else ''}: per step and band of past "
             f"records with 30+ cases"]
    total = as_good = beats = 0
    for path in sorted(DATA.glob(f"*/prospectingclaude/executors-weighted{tag}.txt")):
        ds, step = path.parent.parent.name, None
        rows = []
        for line in path.read_text(encoding="utf-8").splitlines():
            if line and not line.startswith(" ") and len(line.split()) >= 3:
                step = line.split()[1]
            m = ROW.search(line)
            if "past records" in line and not m:
                lines.append(f"  not read, {ds}: {line.strip()[:90]}")   # a format the pattern misses
            if m and step and "-" not in (m.group(2), m.group(3), m.group(4)) and int(m.group(5)) >= 30:
                p, o, w = float(m.group(2)), float(m.group(3)), float(m.group(4))
                rows.append((step, m.group(1), p, o, w))
        if not rows:
            continue
        good = sum(w <= min(p, o) + 0.02 for _, _, p, o, w in rows)
        both = sum(w < min(p, o) for _, _, p, o, w in rows)
        total, as_good, beats = total + len(rows), as_good + good, beats + both
        lines.append(f"  {ds:<14} {len(rows):2} cells: mix as good as the better {good}, beats both {both}")
        for step, band, p, o, w in rows:
            lines.append(f"      {step:<12} {band:<7} pooled {p:.0%} own {o:.0%} mix {w:.0%}")
    lines.append(f"  all: {total} cells, mix as good as the better of the two in {as_good}, beats both in {beats}")
    text = "\n".join(lines)
    print(text)
    (results() / f"executors-summary{tag}.txt").write_text(text + "\n", encoding="utf-8")


if __name__ == "__main__":
    import sys
    main("placebo" in sys.argv[1:])
