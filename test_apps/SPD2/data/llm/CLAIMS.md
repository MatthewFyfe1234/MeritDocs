# SNN's claims against the LLM sources' fields

Each claim or function of SNN, the tests that have read it (results in each dataset's SNN.md; numbers
llm-training's unless named) and what in the downloads, unread, bears on it. LT llm-training, LB the Open LLM
Leaderboard, UGI, DD DataDecide, NG the speedrun, MP MLPerf. Merged with a reviewer's survey, 2026-12-29.

## Checked facts the tests rest on

- LB's CO2 is its evaluation time times a fixed rate (3.02 kg an hour, or half): the step's time is already in LT as
  CO2 kg. What is new at that step is the harness version, the hour, the GPUs and the failures.
- LB's repeated result files are not repeat measurements of the scores: at the same precision and revision 98% of
  7,573 pairs score identically (fixed seeds). They are repeat measurements of the evaluation's time.
- Noise floors for scores: DD's seeds, MP's about ten seeds a submission, NG's runs of a record, UGI's rescorings
  (which may also reflect changes to UGI's tests).
- NG's review is already a step (Review days, accepted), and its rejected attempts are projects (NG 7).

## Forecasting

- From the need's descriptors: throughout (LT 1, 37 to 62; DD 3, 5; NG 2).
- From what a step receives (P(s)): bases' scores (LT 13, 37, 40 to 44), the record built on (NG 8, 10), the size
  below (DD 5, 8), the evaluations in turn (LT 67). Unread: merge recipes' weights (cards: 1,101 with a method, 412
  with weights, 266 with density); fine-tuning settings (about 190 cards, 105 with loss tables); LB's 37 subtask
  scores with standard errors, so a merge can take one parent's maths and another's puzzles; DD's continuous
  checkpoint measures (the correct answer's probability among about 40), and tokens per parameter.
- Accumulation along paths: LB's request, queue and run as one pipeline, queue plus run against the whole.
- Risk and calibration: LT 2, 47; DD 13, 14. Unread: every score result against the noise floors above.
- A categorical metric: LT 26. Unread: LB's 1,401 failed requests (82 later finished, 1,215 never).

## Context, exposure and agents

- A tool's version: unread. LB's harness (transformers 4.43 to 4.48) and GPUs on the evaluation's time; MP's framework
  release, CUDA and NCCL (systems' software stack), shared across organisations.
- Conditions: LB's hour and queue load; MP's interconnect, host and cooling as the system's secondary context.
- Exposure, in the trace and credited (n plus ñ): hub-stats' 3.37 million models, each owner's whole history.
- Agents repeating one step (strengths that hold, practice, floors, self-selection, first movers): LT 4, 6, 10 to 12
  on MP; NG 6. Unread: hub-stats' quantisers (234,629 quantized children), adapter makers (351,935), fine-tuners
  (404,626) and mergers (15,994), take-up days and downloads as metrics.
- Who did the step before: the fine-tuner with the base's owner, on hub-stats' tree.
- Further context, unread:
  - conditions: competitive pressure (LB's best score at submission; NG's time since the last record); shocks, a
    strong base's release dated by hub-stats, against LT 51's one event; UGI's method version;
  - an agent's kind and record: LB's official providers (470), NG's author association, an owner's earlier models
    and scores, its habits (share merged or abliterated), co-authors and a sender other than the owner;
  - tools at the method's step: training libraries in tags and cards (unsloth, axolotl, trl, peft, mergekit); NG's
    PyTorch and CUDA, printed in the logs that ran it (a few; most hold only the code);
  - materials: the base's age and popularity when used, its owner's kind, licence and gating; datasets' creator,
    size and age (hub-stats' datasets table, 490 MB, not downloaded);
  - DD's kind of seed (default, small aux, large aux).
- Comparability across agent types: unreadable, as nothing marks an automated account.

## Delivery and control

- Choosing by priorities: LT 27, 32; DD 11. Unread: UGI's developer and public measures (NatInt and Writing against
  Hazardous, W/10 and size); which LB subtasks to run, by questions and time, to forecast the rest.
- Control: LT 67, 70, 71, 73; DD 4, 9, 12. Unread: LB's job forecast again once it starts.
- Deviation: LT 68, 72 (the hub prunes by outcome).
- Rework: unread. LB's 82 models failed and evaluated later.
- Extension: unread. Commits after submission; LB's re-evaluations at a new revision.

## Change

- Innovation and its risk: LT 29, 36; NG 3 to 5, 7. Unread: MP's systems in preview or research, with no records.
- Credit and diffusion: NG 3, 4; LT 20, 22. Unread: hub-stats' monthly adoption of tags and libraries (dpo, orpo,
  trl, unsloth, mergekit) and merge methods, the first adopters, and whether a technique's LB record forecasts it.
- Stigmergy, the record guiding others: unread. LB's bot commit ("Adding Evaluation Results") dates when a score
  reached the card: children sooner after it, more so above the forecast.
- Regression immunity: NG's rejected attempts. Unread: new revisions against the old; UGI across a change of method.
- Artificial immunity: LT 68, 72 show the hub taking failures down.

## The LLM example's claim and the Discussion

- Tuning sets, pretraining lasts (where an outcome is set): LT 30, 33 to 36, 43 to 45. Unread: the same for each of
  UGI's other measures (Hazardous, Sensitive Info, Textbook, Pop Culture, World Model, Writing, political lean,
  NSFW, dark, thinking length); and where along the hub's tree willingness rose.
- Rare outcomes across firms: UGI's top decile of Hazardous; LB's failures.
- Forecasts as targets: the 260 models on LB and UGI, LB's gain over the base against NatInt's.
- Integrity of records: UGI 57. Unread: owners' own scores on cards against LB's (the bot's commits tell its copies
  apart); system-timed against inferred steps.
- Unreadable: energy beyond MP's 86 metered runs; contracts; teams beyond commit co-authors.

## The tests, in order

Each one question; struck off here once written into a dataset's SNN.md with its number.

Noise floors
1 to 5 done: LT 74 to 76, DD 15, NG 11.

The leaderboard's evaluation, its own process (data/llm/lb-evaluation)
6 to 14 written: lb-evaluation SNN.md 1 to 9.
15 read by lb-evaluation 1 and 9: once the job starts, 95% falls to the run's 30%. 16 read at the benchmarks by LT 67.

What a step receives and the work recorded
17 to 22 written: LT 77 to 82.
23 written: DD 16. 24 not testable: every model is trained to 5x Chinchilla.

Where an outcome is set (the LLM example)
25 to 37 written: LT 83 to 86 (36 screened, not by owner: UGI names no agents).

Agents (hub-stats)
38 to 40, 43, 45 and 46 written: LT 87 to 92, NG 13.
41 read by the floors test (llm-training RESULTS.md: the experience floor nothing).
42 left: it needs a forecast for every base an agent could have taken, which no test builds yet.
44 read by LT 31 (the base's owner on the child).

Tools, conditions, materials
47, 52 (NG), 54 and 55 written: LT 93 and 94, NG 12, DD 17. 53 read by LT's shock test.
48 to 50 written: LT 101 to 103.
51 not testable: 21 of 102 records print a PyTorch version, six versions in all.
52 (LB) not testable apart from time: the board's best rises with the months, and so does everything else.

Change and the record guiding others
56, 57 and 62 written: LT 95 to 97.
58 written: LT 104, on the leaderboard's merges (the hub's statistics name no method).
59 not readable: 104 found too few quarters to watch a method spread, and 29 found methods spread within owners.
60 written: LT 99.
61 read in part by LT 76: a rescoring carries UGI's method changes, the forecast missing by little more.

Discussion
63 not testable: of 13,628 cards downloaded, 1,013 carry results, nearly all the leaderboard's own copies.
64. System-timed against inferred records: forecasting where the record is independent.
65 written: LT 100.
