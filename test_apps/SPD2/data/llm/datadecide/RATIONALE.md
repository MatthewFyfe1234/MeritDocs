# DataDecide: the master

Ai2's DataDecide: language models pretrained on 25 data recipes at 14 sizes, 4M to 1B parameters, each over 3 seeds, scored on ten benchmarks. From the evaluations' per-benchmark file (data/llm-training/source/datadecide). Imported by importers/import_datadecide.py.

## Projects

A project is one model, a recipe at a size: 350. Its checkpoints part way are steps of it (2026-12-29; before, each a project of its own).

Its 3 seeds are runs of each step, read as their mean (business.analysis.trace run): 1,050 runs. The records carry no dates. The folds go by size: each size is held out whole, its checkpoints with it, and forecast from the sizes below it alone, the smallest history only, as a recipe is chosen from the small runs.

## Specification

The model is the root. Its size and its data are how it is made (MODELLING.md), so they are its descriptors:

- recipe, as the source names it;
- read from the recipe's name: source, the corpus; removed, a subset Dolma1.7 was ablated of (code, math and code, Reddit, Flan); filter, the quality classifier; kept share, the top share it kept; dclm share, DCLM-Baseline's share in a mix with Dolma1.7;
- parameters, the size as named (4M to 1B).

A score reads the recipe's parts and the size, not the recipe's name, so a recipe is forecast from those sharing its corpus or its filter. No option node: every model takes the same path.

## Process

- Training as repeated steps, in Training: Pretrain to 10%, to 25%, to 50% and to the end, each delivering the checkpoint to the next, the last the trained model to Evaluate. A checkpoint is the one nearest that share of the run's tokens, where within a fifth of it; none is near 10% at 4M, 6M, 10M and 14M, nor near 25% or 50% at 6M, so those steps are unrecorded there.
- At each: the tokens trained on to there; and the ten benchmarks' scores (ARC Challenge and Easy, BoolQ, CommonsenseQA, HellaSwag, MMLU, OpenBookQA, PIQA, Social IQa, Winogrande), OLMES's primary metric, metrics of the model the step makes, with no agent. Each checkpoint, and the trained model, carries the ten scores; each score draws on the checkpoint's own, P(s), so continued training reads where the model stood. The tokens draw on none (dataset.json drawn): the training plan sets them, not the checkpoint's scores. The source's mean of the ten is left out. Compute is fixed by the size, so left out.
- Its material the recipe's corpus, embodied in the model, with no product arc from outside.
- Evaluate, in Evaluation, records nothing: the scores are the model's, at the step that made it.

Both are Ai2's work, so the two lanes are reasoned from the work, and no agent is recorded.

## Quality

- The 750M models' last checkpoints are at 31B tokens, 41% of the 75B their size plans, so they are scored part-trained, below the 530M ones in tokens. The 530M models stop at 47B, 89% of theirs; every other size reaches its 100 tokens a parameter, within 10%. Pretrain's tokens show it.

## Kept and left out

Every model and seed is kept, scored on all ten benchmarks, at its end and at the checkpoints above; the other checkpoints are left out.
