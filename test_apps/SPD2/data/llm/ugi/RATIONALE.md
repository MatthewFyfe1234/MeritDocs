# UGI leaderboard: how the model is formed

Built 2026-12-24 for one question (data/llm/llm-training/SNN.md 33): whether a model's willingness to answer what
models commonly refuse passes from its bases. The leaderboard scores models; the hub's cards say what each was built on.

## Sources

- The UGI leaderboard's table (a Hugging Face Space, maintained by one person; its questions private): one row per
  model and setting, 1,427 rows. Downloaded 24 December 2026 to source/.
- Each open model's hub card, from the hub's public API, for its base models and tags: 1,014 asked, 933 served.

## Projects

- One open model (a row with a hub link) each, 1,014; its settings in brackets ("thinking=enabled") set aside, the row
  without any kept, else the first. Models served only through an API, with no hub link, are left out.

## Specification

- The root, the model: its parameters (the table's total), whether a thinking model, and safeguards removed, yes where
  its name or tags say abliterated or uncensored (a floor; read only where its card is, 259 of 933); abliterated,
  yes where its name says so (a floor), the one technique of removal the names tell apart.
- The method, an option each, as the table marks it: Fine-tuning 535, Merge 281, Foundation model 198 (neither).
  Its owner, the model's namespace, numbered: who did the method's step, a descriptor as no record names an agent;
  and its release, the table's date as a year with its fraction.
- Base model, a node each, from the card's base models: named by its project where on UGI (808 links), else numbered;
  its own flag, by its name alone. 706 models have a base. A base on UGI carries its five scores where UGI tested it
  by the model's test (737 links), as llm-training's bases do; a merge's bases averaged (combine).

## Process

- The method's step (Fine-tuning, Merging or Training), then UGI evaluation, UGI's own lane, which records nothing.
  No product arc from outside: the bases' weights and the training data are embodied in the model, so materials, the
  bases named on the method step's records (758 materials). The model carries its five scores.

## Metrics

- At the method's step, the step that made the model, dated by UGI's test date (2026-12-29; before, at UGI
  evaluation): W/10, the willingness to answer, and its parts, W/10-Direct and W/10-Adherence; UGI, the uncensored
  knowledge; NatInt, the general knowledge. Each a measure of the model as UGI's private questions find it. No agent:
  UGI measures the model, it does not make it.
