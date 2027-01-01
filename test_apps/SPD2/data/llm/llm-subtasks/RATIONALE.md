# LLM production, by subtask

llm-training's Open LLM Leaderboard models, built by the same importer (`py -m importers.import_llm_training subtasks`),
with each benchmark's subtasks as metrics of their own: BBH's 24, GPQA's 3, MATH Lvl 5's 7 and MUSR's 3, each model's
earliest result file. Each base's subtask scores are its descriptors, as the benchmarks' are.

Split from llm-training on 2026-12-30. The subtasks were 165,157 of its 221,643 trace records, read only by the
subtask tests (SNN.md 81, 82, 107, 110), and slowed every other test. llm-training keeps the six benchmarks and
MLPerf's runs; this dataset leaves MLPerf out.

4,485 models, 210,024 trace records, 37 subtasks on 4,484 models. The master is llm-training's, less MLPerf's steps.
