# UGI leaderboard: how the model is formed

Built 2026-12-24 for one question (data/llm/llm-training/SNN.md 33): whether a model's willingness to answer what
models commonly refuse passes from its bases. The leaderboard scores models; the hub's cards say what each was built on.

## Sources

- The UGI leaderboard's table (a Hugging Face Space, maintained by one person; its questions private): one row per
  model and setting, 1,427 rows. Downloaded 24 December 2026 to source/; and the Space's history, every version of
  the table, from the first in its present form (January 2025).
- Each open model's hub card, from the hub's public API, for its base models and tags: 1,677 asked, 1,506 served.

## Projects

- One open model (a row with a hub link) each, 1,677, every one the table has shown, those since taken off kept; its
  settings in brackets ("thinking=enabled") set aside, the row without any kept, else the first. Each as the table
  first showed it, dated then. Models served only through an API, with no hub link, are left out.

## Specification

- The root, the model: its parameters (the table's total), whether a thinking model, and safeguards removed, yes where
  its name or tags say abliterated or uncensored (a floor; read only where its card is, 366 of 1,506); abliterated,
  yes where its name says so (a floor), the one technique of removal the names tell apart; and safeguards removed by
  test, the flag as UGI's test could know it: the name, else the tags where the card has not changed since the test.
- The method, an option each, as the table marks it: Fine-tuning 807, Merge 625, Foundation model 245 (neither);
  its release, the table's date as a year with its fraction.
- Base model, a node each, from the card's base models: named by its project where on UGI (1,766 links), else numbered;
  its own flag, by its name alone. 1,147 models have a base. A base on UGI carries its five scores as the table
  showed them when the model first appeared (1,650 links), and its Open LLM Leaderboard scores where submitted by
  then (722), as llm-training's bases do; a merge's bases averaged (combine).

## Process

- The method's step (Fine-tuning, Merging or Training) alone: the model leaves the process from it, the product that
  fulfils the need. UGI's evaluation is not a step: with the scores at the method's step it would record no time,
  agent or metric, so nothing to forecast (llm-training keeps its leaderboard step, which records the queue days).
  No product arc from outside: the bases' weights and the training data are embodied in the model, so materials, the
  bases named on the method step's records (1,194 materials).

## Metrics

- At the method's step, the step that made the model, dated by the model's first appearance (2026-12-29; before,
  at UGI evaluation): W/10, the willingness to answer, and its parts, W/10-Direct and W/10-Adherence; UGI, the uncensored
  knowledge; NatInt, the general knowledge. Each a measure of the model as UGI's private questions find it.
- The table's other measures, from its versions of October 2025 on, each dated where a version first shows it for the
  model: Hazardous, Sensitive Info, Textbook, Pop Culture, World Model, Writing, Political Lean, avg_nsfw_score,
  avg_dark_score and Avg Thinking Chars (about 1,000 models each; Political Lean 1,628).
- The model's own Open LLM Leaderboard scores (IFEval, BBH, MATH Lvl 5, GPQA, MUSR, MMLU-PRO), another party's
  evaluation, dated by their submission: 260 models. Measures of the model, read by no forecast.
- The agent at the method's step: the model's owner, its namespace, numbered, 366 owners. UGI measures the model, it
  does not make it, so is no agent.
