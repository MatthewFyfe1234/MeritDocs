# Open LLM Leaderboard: tests for the SNN paper

One question each. Hugging Face's Open LLM Leaderboard (its second version, June 2024 to its retirement in March 2025),
4,576 models, each with its six benchmark scores, its uploader, its base model (571 removed), whether it is a merge,
its submission and upload dates, and its hub model card (data/llm-training/source). A project is one model's
evaluation; the agents are the uploaders; the base model a model is fine-tuned or merged from ties one uploader to
another, as a contractor ties Taipei's designers (EVIDENCE-SNN.md, a practice spreads). Results go below, each under
its own ### heading.

## Predictions

Written 2026-12-22, before the importer, the masters and any run, so the results cannot have shaped them. Each gives
the direction expected and the pass mark. None is edited once the first run starts: a result that misses is reported as
a miss. A test the masters turn out unable to support is dropped and said so here, not reworded.

1. A practice spreads along the lineage (as `prospecting taipei-incentives`): an uploader not yet using a technique
   (a merge method, a preference tuning method, an adapter, as the model card or the record names it) takes it up more
   where a model it built on already used it, within the month and the uploader's count of models so far, each beyond
   base models shuffled among the month's models. Pass if p is 0.05 or below for at least two techniques.
2. The placebo for 1 (as `taipei-incentives-placebo`): an uploader counted as exposed where a model it builds on only
   later used the technique, the uploader's future models held as a stratum, as busier uploaders have more future
   bases. Pass where 1 passed: the placebo's lift under half the real, or its p above 0.05.
3. Outliers cluster (gaming shows in the trace): a model whose score on one benchmark sits more than three standard
   deviations above what its base model and its other five benchmarks forecast. Such models cluster by uploader beyond
   uploaders shuffled among the month's models, and fall more in the leaderboard's last three months than its share of
   submissions there. Pass if both. The record flags one model only, so there is no known answer: a pass shows
   clustering, not gaming.

Not predicted: the forecast of a model's scores, as a model's evaluation is one step, so the model reads no process.
