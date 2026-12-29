"""The main evaluation on every eligible project, no sample (2026-11-30): the evaluation tests an evenly spaced 500, and
two such samples of one build move the model 0 to 3 points and the baseline 0 to 10 (attribution-sample-swing.txt);
on every project the figure is the dataset's own. Contexts off, at the dataset's folds.

   py -m testing.checks.full_sample <dataset> <metric>      writes data/<dataset>/prospectingclaude/evaluation-<metric>-every.json
                                                        and prints the summary"""

import json
import sys

from simulation import evaluation, results
from simulation.scoring import ratio_error


def main(dataset, metric):
    e = evaluation.evaluation(dataset, per_fold=None, metric=metric, contexts=False, cap=None)
    (results(dataset) / f"evaluation-{metric}-every.json").write_text(json.dumps(e, indent=1, default=str),
                                                                       encoding="utf-8")
    both = [p for p in e["projects"] if p["model"].get(0.5) is not None and p["baseline"].get(0.5) is not None]
    med = lambda v: sorted(v)[len(v) // 2] if v else None
    pct = lambda x: "-" if x is None else f"{100 * x:.0f}%"
    c, s = e["forecast"], e["summary"]
    print(f"{dataset} {metric}, every project ({len(e['projects'])} tested; model {c['model']}, baseline "
          f"{c['baseline']}, both {c['both']}):")
    print(f"  typical error: model {pct(e['typical'].get('model'))}, baseline {pct(e['typical'].get('baseline'))}")
    print(f"  ratio error: model {pct(med([ratio_error(p['actual'], p['model'][0.5]) for p in both]))}, baseline "
          f"{pct(med([ratio_error(p['actual'], p['baseline'][0.5]) for p in both]))}")
    print(f"  over at r 0.8: model {s[0.8]['model']:.2f}, baseline {s[0.8]['baseline']:.2f}")


if __name__ == "__main__":
    main(sys.argv[1], sys.argv[2])
