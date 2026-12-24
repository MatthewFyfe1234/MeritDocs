# DataDecide: the master

Ai2's DataDecide: language models pretrained on 25 data recipes at 14 sizes, 4M to 1B parameters, each over 3 seeds, scored on ten benchmarks. From the evaluations' per-benchmark file (data/llm-training/source/datadecide). Imported by importers/import_datadecide.py.

## Projects

A project is one model, a recipe at a size, at the end of its training or at a checkpoint part way: 1,250.

- 350 at the end;
- 900 at a checkpoint, each a partly trained model: the one nearest 10%, 25% and 50% of the run's tokens, where within a fifth of that share. None is near 10% at 4M, 6M, 10M and 14M, nor near 25% or 50% at 6M.

Its 3 seeds are runs of each step, read as their mean (business.analysis.trace run): 3,750 runs. The records carry no dates. The folds go by size: each size is held out whole, its checkpoints with it, and forecast from the sizes below it alone, the smallest history only, as a recipe is chosen from the small runs.

## Specification

The model is the root. Its size and its data are how it is made (MODELLING.md), so they are its descriptors:

- recipe, as the source names it;
- read from the recipe's name: source, the corpus; removed, a subset Dolma1.7 was ablated of (code, math and code, Reddit, Flan); filter, the quality classifier; kept share, the top share it kept; dclm share, DCLM-Baseline's share in a mix with Dolma1.7;
- parameters, the size as named (4M to 1B);
- trained share, the share of training done, 1 at the end, the checkpoint's nominal share.

A score reads the recipe's parts, the size and the trained share, not the recipe's name, so a recipe is forecast from those sharing its corpus or its filter. No option node: every model takes the same path.

## Process

- Pretrain, in Training: the tokens trained on to there; its material the recipe's corpus. Compute is fixed by the size, so left out.
- Evaluate, in Evaluation: the ten benchmarks' scores (ARC Challenge and Easy, BoolQ, CommonsenseQA, HellaSwag, MMLU, OpenBookQA, PIQA, Social IQa, Winogrande), OLMES's primary metric. The source's mean of the ten is left out.

Both are Ai2's work, so the two lanes are reasoned from the work, and no agent is recorded.

## Quality

- The 750M models' last checkpoints are at 31B tokens, 41% of the 75B their size plans, so they are scored part-trained, below the 530M ones in tokens. The 530M models stop at 47B, 89% of theirs; every other size reaches its 100 tokens a parameter, within 10%. Pretrain's tokens show it.

## Kept and left out

Every model and seed is kept, scored on all ten benchmarks, at its end and at the checkpoints above; the other checkpoints are left out.
