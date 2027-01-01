"""The material's certificate and the batch's quality (2026-12-30, data/pharma/testing-ideas.md, Materials: The
material's certificate). Each lot comes with its laboratory tests, a step's qualification on the material it uses;
the batch's quality results (dissolution, yield, impurities) are recorded but are not a metric the model forecasts
(importers.import_pharma), so this reads the certificate against quality directly, the model's own reading waiting on
quality being imported as a metric.

The source states no limits for the lots' tests, so a lot near its limits is read as one at either tail of its
product's lots: in the top or bottom tenth of that test among the distinct lots of the product. For each test
(importers.import_pharma LOTS):

   failed    the share of batches failing on quality (dissolution minimum under DISSOLUTION, or yield under YIELD)
             among those made from a tail lot against the rest, within each product, weighted by the tail batches;
             against the same with the lots' values shuffled among the product's lots, PLACEBOS times (the share of
             shuffles as far from zero, p)
   spread    the rank correlation, over every batch, of the test with the dissolution minimum, each taken less its
             product's median, so a product's level is not read as the lot's

   py -m testing.sources.pharma.certificate pharma     writes data/pharma/prospectingclaude/certificate.txt"""

import csv
import random
import statistics as st
import sys
from collections import defaultdict

from importers.common import number
from importers.import_pharma import LOTS, SOURCE
from simulation import results
from simulation.scoring import spearman

DATASET = "pharma"
DISSOLUTION, YIELD = 80, 95                              # the floors the ideas file counts against
TAIL = 0.1
PLACEBOS = 200


def read():
    """Every batch's product, its lots and their tests, its dissolution minimum and whether it failed on quality."""
    with open(SOURCE / "Laboratory.csv", encoding="utf-8") as f:
        rows = list(csv.DictReader(f, delimiter=";"))
    num = number                                         # some cells hold only spaces
    out = []
    for r in rows:
        dmin, yld = num(r["dissolution_min"]), num(r["batch_yield"])
        if dmin is None or yld is None:
            continue
        lots = {(node, d): (r[col_lot], num(r[col])) for node, _, col_lot, ds in LOTS for d, col in ds}
        out.append({"code": r["code"], "dmin": dmin, "failed": dmin < DISSOLUTION or yld < YIELD, "lots": lots})
    return out


def tails(batches, test, values=None):
    """{batch index: at a tail}: the lot's value, or the shuffled one in values, among the product's distinct lots."""
    by = defaultdict(dict)
    for b in batches:
        lot, v = b["lots"][test]
        if v is not None:
            by[b["code"]][lot] = v if values is None else values[(b["code"], lot)]
    out = {}
    for k, b in enumerate(batches):
        lot, v = b["lots"][test]
        own = by[b["code"]]
        if v is None or len(own) < 10:
            continue
        ranked = sorted(own.values())
        low, high = ranked[int(TAIL * (len(ranked) - 1))], ranked[int((1 - TAIL) * (len(ranked) - 1))]
        x = own[lot]
        out[k] = x <= low or x >= high
    return out


def difference(batches, at):
    """Tail less rest, failure share, within products, weighted by the tail batches."""
    cells = defaultdict(lambda: ([], []))
    for k, tail in at.items():
        cells[batches[k]["code"]][tail].append(batches[k]["failed"])
    used = [(a, b) for a, b in cells.values() if a and b]
    w = sum(len(b) for _, b in used)
    return (sum(len(b) * (st.mean(b) - st.mean(a)) for a, b in used) / w, w) if w else (None, 0)


def main():
    batches = read()
    lines = []
    say = lambda s="": (print(s, flush=True), lines.append(s))
    say(f"pharma: {len(batches)} batches, {sum(b['failed'] for b in batches)} failing on quality (dissolution minimum "
        f"under {DISSOLUTION}% or yield under {YIELD}%); a lot at a tail: its product's top or bottom {TAIL:.0%} of lots")
    med = {c: st.median(b["dmin"] for b in batches if b["code"] == c) for c in {b["code"] for b in batches}}
    rng = random.Random(0)
    for n, (node, _, _, ds) in enumerate(LOTS):
        for d, _ in ds:
            test = (node, d)
            print(f"{node} {d} ({n + 1} of {len(LOTS)} lots)", file=sys.stderr, flush=True)
            diff, w = difference(batches, tails(batches, test))
            if diff is None:
                say(f"  {node} {d}: too few")
                continue
            lots = defaultdict(dict)
            for b in batches:
                lot, v = b["lots"][test]
                if v is not None:
                    lots[b["code"]][lot] = v
            far = 0
            for _ in range(PLACEBOS):
                values = {}
                for c, own in lots.items():
                    keys, vals = list(own), list(own.values())
                    rng.shuffle(vals)
                    values.update({(c, k): v for k, v in zip(keys, vals)})
                p, _ = difference(batches, tails(batches, test, values))
                far += p is not None and abs(p) >= abs(diff)
            xs, ys = [], []
            by_code = defaultdict(list)
            for b in batches:
                if b["lots"][test][1] is not None:
                    by_code[b["code"]].append(b["lots"][test][1])
            cm = {c: st.median(v) for c, v in by_code.items()}
            for b in batches:
                v = b["lots"][test][1]
                if v is not None:
                    xs.append(v - cm[b["code"]])
                    ys.append(b["dmin"] - med[b["code"]])
            rho = spearman(xs, ys)
            say(f"  {node} {d}: failed, tail less rest {diff:+.3f} ({w} tail batches; p {far / PLACEBOS:.2f}); "
                f"spread, with the dissolution minimum {'-' if rho is None else f'{rho:+.2f}'}")
    (results(DATASET) / "certificate.txt").write_text("\n".join(lines) + "\n", encoding="utf-8")


if __name__ == "__main__":
    main()
