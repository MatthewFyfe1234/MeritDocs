# DataDecide: tests for the SNN paper

One question each. Ai2's DataDecide: language models pretrained on many data recipes at several sizes and seeds,
scored on the same benchmarks. Not yet downloaded. A project is one model's pretraining; the choice is the recipe,
made from the small runs. Results go below, each under its own ### heading.

## Predictions

Written 2026-12-22, before the download, the importer, the masters and any run, so the results cannot have shaped
them. Each gives the direction expected and the pass mark. None is edited once the first run starts: a result that
misses is reported as a miss. A test the masters turn out unable to support is dropped and said so here, not reworded.

1. Choosing from small runs: the recipes' order at the smallest size forecasts their order at the largest, the share
   of pairs of recipes ordered alike 75% or more. Pass if so.
2. What the choice costs: the recipe best at the smallest size, taken to the largest, within 1 point of the largest's
   best on the benchmarks' mean. Pass if so.
