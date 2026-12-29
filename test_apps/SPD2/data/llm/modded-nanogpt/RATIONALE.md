# NanoGPT speedrun: the master

The short track of the NanoGPT speedrun: its README's records and run logs (data/llm-training/source/modded-nanogpt) and the repository's pull requests and their comments (modded-nanogpt-prs). Imported by importers/import_modded_nanogpt.py.

## Projects

A project is the production of a record: an attempt to train a GPT-2 small model to 3.28 validation loss on FineWeb, on 8 H100s, faster than the record it builds on. 143 projects:

- 92 accepted, the README's records (r<n>);
- 16 not accepted, closed requests claiming a record that no README record matches (pr<n>);
- 35 still open, with no outcome.

A README record is matched to its request by the words its description and folder share with the request's title, within a fortnight. 70 are matched, eight of them set by hand (MATCH in the importer, for review). The records before the requests, pushed by the maintainer, have none. Folds in time by week.

## Specification

The model is the root, the product, with two descriptors:

- change: the README's kind of change, reasoned, for review (below), out of the readings;
- steps: the steps Train runs for. Left out of what the forecasts read, as many techniques pay by reaching the target in fewer steps, and reading the steps would credit them with the gain.

The model's components are its nodes, read from every record's first log, which holds the code. Each alternative of a component is a categorical descriptor of it, as none needs a step of its own (MODELLING.md):

- token embedding, in every model: smear, which shifts it a position forward; whether it is tied to the head is not read, as later records untie and retie it partway through training;
- attention: its kind (dense or sliding window), QK-norm, the gate, paired heads, XSA;
- MLP: its activation (GELU or ReLU²);
- output head: the logit softcap, multi-token prediction, backout, which takes an early layer's output away before it;
- position encoding: rotary, or rotary with YaRN;
- value embeddings, bigram hash embedding, each from the record that adds it;
- skip connections: their form, U-net or MUDD.

Record built on, a node: its id, and its runs' mean minutes and final loss (132 of the 142 attempts that build on a record; the rest build on one with no timed run here). A material's recorded results, read by the work done with it, as llm-training's bases' scores are (2026-12-29; before, carried by hand in the tests).

Train's minutes and final loss read the components' presence and their descriptors, and the record built on's own; the days read the option the attempt necessitates. The README's change is kept for SNN.md's first prediction alone, out of the readings.

What the attempt brings selects one of three options, each necessitating its own step:

- New technique: a component, or an alternative of one, or an optimiser: Devise;
- Systems change: a kernel, a precision or a communication scheme: Optimise;
- Tuning: settings set again: Tune.

The three describe the change, not a component of the model, so they depart from SPD's nodes. They stay because the mapping reads what a model has, not what an attempt changed: every model has attention, so a component could not necessitate Devise alone. Noted in papers/spd/ALIGNMENT.md.

The option is read from the components, alternatives and tools its code has that the record before's had not. Where the code shows none, it is read from the README's change and the description's words. For an attempt with no runs here, it is read from its title, which is a floor.

## Process

Devise, Optimise and Tune run side by side from the record built on, and converge on Train. Train goes to Review.

- Devise, Optimise, Tune: days from the record built on's date to the attempt's (its request's opening, or the README's date where it has none). The span mixes waiting and work, as several attempts race on one record, so it is kept as the hub's take-up of a base is. 3 spans are left out, opened before the record they build on was accepted.
- Train: each seed a run of the step. Minutes is the training time at the run's last step and final loss the validation loss there; compile, warm-up and validation are untimed by the track's rule. A record's runs are read as their mean (business.analysis.trace run).
- Review: days from the request's opening to its merge or close, and accepted, yes or no. A record with no request has accepted only.

Lanes:

- Research: Devise, Tune and Train;
- Systems engineering: Optimise;
- Review: Review.

The data shows the Review split, as commenters other than the author review. The split between Research and Systems engineering is reasoned from the work, as the author does both.

## Resources

- Agents: the README's contributors for a record, or the request's author, at Devise, Optimise, Tune and Train; at Review, those commenting on the request other than its author. 113 in the trace, numbered. A GitHub login the README credits under another handle is read as that handle (SAME in the importer, 14, read from the records whose request the login opened); one not met there would still count twice.
- Tools: the optimisers (Muon, NorMuon, Polar Express, cautious weight decay), the kernels and precisions (flex attention, FlashAttention 3, Triton kernels, low precision) and the PyTorch release, at Train.
- Materials: the record built on, named by its project's id. Its code is copied into the attempt's and changed, so it is embodied, a material, with no product arc from outside (2026-12-29).

## Quality

- 14 of the matched requests were merged on one day, 2025-10-15, so their Review days would measure the batch, not the review: left out, as are any day's merges from 5 on (BULK). Their acceptance is kept.
- From record 68 the logs' times run 4% to 10% above the README's record times, which were timed on other machines. The logs' times are kept.
- An attempt's techniques are known only where its runs' code is here, so only for the accepted records.

## Kept and left out

828 runs, 92 records with 85 of them run. Left out:

- 2 re-timings;
- 22 runs on other than 8 GPUs (records 88 and 91 were validated on one);
- 11 merged requests matching no record;
- the medium and other tracks' requests.

Records 1, 2, 3, 66, 86, 88 and 91 are kept with no Train.

## The change, for review

A new method where the record brings a technique the code did not have; tuning where it only sets again what was there; software where it only upgrades PyTorch.

- Tuning: 4, 13, 18, 21, 42, 45, 46, 64, 70, 72, 78.
- Software: 7, 25, 66.
- New method: every other record.
