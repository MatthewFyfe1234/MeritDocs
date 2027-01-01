# Open LLM Leaderboard, its evaluation: rationale

The leaderboard's evaluation opened up as a process of its own (importers/import_lb_evaluation.py), for SNN's claims on a step's time, tools, conditions, failure and rework (data/llm/CLAIMS.md 6 to 15). In llm-training the same evaluation is one step whose CO2 is its time at a fixed rate.

- **Project:** one request to evaluate a model, finished or failed, `q<n>`, numbered as a model's name carries its owner's. 5,942 requests, June 2024 to March 2025 with a few later. Left out: 20 pending, 12 deleted.
- **Specification:** the model submitted, the root, as the request describes it: parameters, precision, weight type, architecture, the leaderboard's type (pretrained, continued, fine-tuned, chat, merge, multimodal, other), whether evaluated with its chat template, whether its sender is its owner, and its requests failed before (rework, known at submission).
- **Process:** Queue, from the submission to the job's start, the evaluator's backlog, a resource's queue (MODELLING.md); then Evaluation, the job's run. Both in one lane, Evaluation, the leaderboard's work.
- **Metrics:** minutes at both (the run's from the harness's total evaluation time); failed, yes or no, at Evaluation (1,401 yes).
- **Re-runs:** 3,634 of the 4,425 timed requests have more than one result file of their model at their precision and revision from the job's start on, scoring identically: kept as replicates of the run's time, their mean its value. 138 finished requests have no timed result file.
- **Dated** at each step's start: the submission, the job's start (a failed job with no start, at its submission). 85 requests have no queue record: no job start, or a start before the request.
- **Agent:** the leaderboard alone. **Tools** at Evaluation, on its time: the harness's transformers version and the GPUs the result file names (half name none).
