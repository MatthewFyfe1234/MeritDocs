"""One metric of llm-subtasks forecast through the model, every descriptor on and contexts off, as
simulation.descriptors runs it (2026-12-30): the runs subtask_model reads (data/llm/llm-training/SNN.md 110), one test
a metric. Its own test, as llm-subtasks is not among simulation.descriptors' RUNS, whose change would leave every
descriptors result out of date.
   py -m testing.forecasting.subtask_on <metric>     writes data/llm/llm-subtasks/prospectingclaude/descriptors-on-<metric>.json
   py -m testing.forecasting.subtask_on <metric> fit=<fit>     the forecast's fit another (2026-12-31, SNN.md 122:
                                    fit=shrunk, the change over the base, each weight shrunk), as simulation.descriptors
                                    fitted_by runs it; writes descriptors-fit-<fit>-<metric>.json
   A name's spaces may be written as underscores (MATH_Lvl_5)."""
import sys
from simulation.descriptors import named
from simulation.prospecting import evaluate
DATASET = "llm-subtasks"
if __name__ == "__main__":
    metric = named(DATASET, sys.argv[1])
    fit = next((a.split("=", 1)[1] for a in sys.argv[2:] if a.startswith("fit=")), None)
    if fit:
        from simulation.hooks import implementation
        with implementation({"fitting": {"fit": fit}}):
            evaluate(DATASET, f"descriptors-fit-{fit}-{metric}", metric, None, contexts=False)
    else:
        evaluate(DATASET, f"descriptors-on-{metric}", metric, None, contexts=False)
