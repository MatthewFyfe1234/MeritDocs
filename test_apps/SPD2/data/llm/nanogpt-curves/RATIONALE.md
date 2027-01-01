# NanoGPT speedrun, the training runs: rationale

The speedrun's short track (modded-nanogpt) read as training runs, for the work as it runs (data/llm/llm-training/SNN.md 70, 71). The production of records is the modded-nanogpt dataset; this one is its Train step opened up.

- **Project:** one run (a seed) of an accepted record, `r<n>-<k>`. 811 runs of 84 records.
- **Specification:** the model, the root; its planned steps (the schedule's length, numerical) and its record (categorical, read by no metric). The techniques, tools and record built on are the modded-nanogpt dataset's.
- **Process:** one step, Train (Research), repeated: each block of training between two validation evaluations a record of it. 125 or 250 training steps a block, 5 in the earliest logs, the last block shorter where the schedule does not divide. 9,077 blocks.
- **Metrics:** minutes, the block's training time, summing to the run's; loss, the validation loss of the checkpoint the block delivers (the product Checkpoint).
- **Records dated** by the record's day and the run's elapsed training time at the block's end, a system time, which orders the blocks.
- **Left out, counted:** the evaluation at step 0 (811); a run on other than 8 GPUs (22); a log with no last step (3); a log evaluating only at its ends (17).
- **No agents:** the contributors are the record's, not the run's.
