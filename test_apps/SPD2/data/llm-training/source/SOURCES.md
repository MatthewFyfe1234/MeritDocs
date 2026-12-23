# Sources for the LLM production dataset

Downloaded 2026-12-22 from MLCommons' GitHub repositories (training_results_v3.0 to v5.1), the language-model benchmarks only.

- mlperf-training/training_results_v<round>/<organisation>/results/<system>/<benchmark>/result_<n>.txt: each run's log, MLLOG events timed in milliseconds (init, run start and stop, each block of training and its evaluation, the hyperparameters).
- mlperf-training/training_results_v<round>/<organisation>/systems/<system>.json: the system's description (nodes, accelerators per node, accelerator, framework).
- training_results_v4.0: its files were missing from the first download (the checkout failed) and were filled in later on 2026-12-22.
- open-llm-leaderboard-contents.jsonl (and .parquet, the same): the Open LLM Leaderboard's contents, one row per evaluation, with the model's type, size, precision, base model, generation, submission date, CO2 cost and scores. Imported from 2026-12-23.
- hub/<owner>__<model>.json, .commits.json and .md: each model's Hugging Face hub description (its creation among it), its commits (dated, with their authors; at most 50, the newest) and its card. Downloaded to 2026-12-23 10:54; the cards the download lacked, base models' and leaderboard models' still on the hub, fetched from the hub's public API on 2026-12-23 (py -m importers.import_llm_training fetch); those it does not serve are listed in hub/unserved.txt. Imported from 2026-12-23.
- leaderboard-requests/<owner>/<model>_eval_request_<private>_<precision>_<weight type>.json: the Open LLM Leaderboard's submission requests (Hugging Face dataset open-llm-leaderboard/requests, downloaded 2026-12-23), one per submission: the model, its revision, precision, size and architecture, the status (FINISHED, FAILED, PENDING or DELETED), the submission time, the evaluation job's start and who sent it. No end time. Imported from 2026-12-23 (the sender, the queue's wait, the failed requests of models on the leaderboard); its git metadata was removed by mistake, so a refresh needs a new download.
- Also here, not imported: modded-nanogpt (speed records, each a code change with its run logs).
- To check before publishing: MLCommons' terms for the results' use.
