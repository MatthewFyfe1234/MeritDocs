# modded-nanogpt speedrun: tests for the SNN paper

One question each. The NanoGPT speedrun's records (data/llm-training/source/modded-nanogpt), the short track first:
each record a change to the training code, its runs' logs (several seeds a record) and its contributors, accepted only
where it trains to the target loss faster than the record before. A project is one run; the agents are the
contributors. Results go below, each under its own ### heading.

## Predictions

Written 2026-12-22, before the importer, the masters and any run, so the results cannot have shaped them. Each gives
the direction expected and the pass mark. None is edited once the first run starts: a result that misses is reported as
a miss. A test the masters turn out unable to support is dropped and said so here, not reworded.

1. Where the room is (`room`, read over the records): of the time saved from the first record to the last, more from
   records bringing a new method (an optimiser, an architecture change, a new kernel, as the record describes it)
   than from records tuning settings already there (a schedule, a size, a count). Pass if the new methods' share is
   over half.
2. The trace forecasts the work (`evaluation`, each record's runs forecast from the earlier records): a run's time
   within its record forecast to 5% or better, as a record's seeds differ little. Pass if the typical ratio error is
   5% or under.

Not predicted: whether a record keeps what earlier records showed to pay, as a record is accepted only if faster and
builds on the one before, so it holds by construction; whether records building on the largest gains gain most, as
gains shrink as the time falls, which would read the wrong way by that alone.
