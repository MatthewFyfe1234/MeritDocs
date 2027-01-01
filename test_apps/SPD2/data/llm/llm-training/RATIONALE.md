# LLM production: rationale of the master

How the master is formed and why (importers/import_llm_training.py). A project is the production of a language model, from its training to its publication and evaluation (2026-12-23; before, MLPerf's runs alone). The specification is the need: the model and how it is made. The contributors are the agents, and the sources' timings and scores are the metrics. Each source records the steps it sees: MLPerf the training, timed by its logs in minutes; the Open LLM Leaderboard and the Hugging Face hub the steps from a base model to a scored model. Minutes are the dataset's one elapsed metric, at Upload as well as MLPerf's steps, so a test reads every timed span alike. No model has records from both, and the two share no option node, so they meet only in the model's descriptors.

The root is the model, the product. How it is made (its data, the hardware, the framework and the training's settings) is no part of it and necessitates no step, so each is a descriptor of the model, set by the source that records it (2026-12-23, a review; before, nodes of their own). The options under the root are the real alternatives, each necessitating its own steps. Sources in source/SOURCES.md. Where the records depart from the master, that is a finding, not a reason to change the importer.

## MLPerf runs

Basis M2: the steps are those the run's log times, each between two of its events.

### Projects

- A run: one result file, a submission's run of a benchmark on one system. 2,247 runs in 260 submissions, about ten to a submission, differing by seed. Its id is the submission's, then "--" and the run's number, so random halves keep a submission's runs together.
- Left out: 2 runs whose log does not end in success; 83 whose log does not time their evaluations, every Google TPU run among them. Kept, with Train the whole run, they would be the only runs whose Train includes evaluation, and as every TPU run is Google's, the timing, the accelerator and the organisation could not be told apart. Only runs reaching the target are published, so success is not an outcome.
- Rounds v3.0 to v5.1, May 2023 to October 2025.

### Specification

The run, described by its features rather than its benchmark's name (remade 2026-12-22), so a forecast can carry to a model no run has trained yet. With four benchmarks, the data's and model's features tell apart the same four groups the names did: a forecast for an unseen model extrapolates from four points.

The model's descriptors MLPerf sets:

- Parameters in billions, as MLPerf's rules define each benchmark (the logs do not state it), and the target quality the run trains to, as its log states it (v5.1 alone) or else the rules (log perplexity 2.69, 3.3 and 5.6; LoRA's evaluation loss 0.925), the logs agreeing with the rules wherever both state it.
- The corpus, as MLPerf's rules define each benchmark: C4 for GPT-3 and both Llama 3.1, GovReport for the LoRA task.
- The hardware: the accelerator as the system's description names it, its memory in GB, the accelerators (nodes times accelerators per node) and the nodes. One accelerator spelt more than one way is named by its commonest spelling: HBM3E and HBM3e, Habana Gaudi2, Intel(R) Gaudi(R) 2 AI Accelerator and Intel Gaudi2, H100-SXM-80GB and H100-SXM5-80GB. Memory is as each description states it, so one chip may read 179 or 180 GB.
- The framework's family (NeMo, PyTorch, PyTorch ROCm, LLMBoost, DGL, CUDA), the first the description names. 39 runs name DGL, a graph framework, which is what their systems' descriptions state.
- The optimiser, its name as logged (named by its settings' keys where not, LoRA's AdamW), and the learning rate, warm-up steps (not logged for LoRA), weight decay and gradient clip.
- The global batch size and the gradient accumulation.
- Its method, one of two options: Pretraining, with the sequence length the log sets; or LoRA fine-tuning, with its rank and alpha.
- Every run is in the closed division, so the division tells none apart and is not a descriptor. Interconnect is left out: its descriptions are free text, and the accelerator largely sets it.
- Not recorded in the logs or the systems' descriptions: the numerical precision (FP8, BF16), a main cause of recent speed-ups, so part of what reads as a framework's or an organisation's effect may be precision.

### Steps

Pretraining and LoRA fine-tuning each necessitate the three.

- Initialise: from init_start to init_stop, loading the model and data and compiling. Outside MLPerf's score.
- Train: from run_start to run_stop less the evaluations, training until the evaluation reaches the benchmark's target quality; with it, the evaluation rounds the run took.
- Evaluate: every evaluation in the run, eval_start to eval_stop, summed.
- From run_start to the first block is 0.2 minutes at most, nothing in 97% of runs, so it is no step of its own.
- Training and evaluation alternate, about one evaluation for each block, but the model holds no repeated steps, so each is one step with its time summed. The accuracy handed from each evaluation to the next block is therefore not recorded.
- All are timed by the run's own log, in milliseconds.

### Arcs and jobs

- One chain: the model and data as the benchmark sets them → Initialise → Train → Evaluate → the model at target quality. In the master Evaluate also leads to Upload, as a model so trained goes on to be published like any other, so every method joins at Upload; MLPerf's runs are not published and end at Evaluate.
- Set-up (Initialise) and Development (Train, Evaluate: the developer runs the evaluations inside the run).

### Resources

- Agents: the submitting organisations, 31, as the source names them, a joint submission (Azure+NVIDIA, IBM+CoreWeave+NVIDIA) its own. Two named two ways across rounds are one: krai and Krai, QCT and Quanta_Cloud_Technology.
- Tools at every step: the system, an organisation's own by its name (202), the framework's release (NeMo 25.09 and so on), which many organisations share, and the accelerator (2026-12-30), also a descriptor of the model.
- Each organisation runs only its own systems, so an organisation and its systems cannot be told apart. The accelerator crosses them: at Train, 14 organisations ran two or more chips with two or more submissions on each, and the H100 was run by 19. Many organisations run NVIDIA's reference code, so their differences may be small.

## Leaderboard models

Basis M2: the steps are the spans between the dates the hub and the leaderboard record.

### Projects

- A model on the Open LLM Leaderboard: 4,485 models, submitted June 2024 to March 2025, of 1,451 people and organisations. A model evaluated more than once (at another precision) is one project, its earliest evaluation kept (79 later ones left out).
- Methods: fine-tuning 2,456 (60 of them adapters), merge 1,709, trained from scratch 264, continued pretraining 56. 2,339 models name a base: 3,408 of their links to a base lead to a model on the leaderboard, the rest to 948 bases off it. A base on the leaderboard carries its six scores where it was evaluated by the day the model was submitted (3,191 of 4,985 links), so a model's forecast can read its base's results without its sparse id. 256 are flagged safeguards removed.
- Models and people are numbered, as a model's name carries its owner's.
- Left out: 12 evaluations with no submission date. Kept without a step: 982 models whose hub card is gone (no creation, so no method step or Upload; the hub no longer serves 476 of the cards asked for); a method step where no base is named (1,927) or a base's creation is unknown (232), or a base was created after the model (30).
- Recorded: the six scores at the method's step for every model (Fine-tune 2,456, Merge 1,709, Train from scratch 264, Continue pretraining 56), its days at Fine-tune 1,236, Merge 768, Continue pretraining 28; Upload 3,503 (723 with two or more authors); Leaderboard evaluation 4,485.

### Specification

- The model's descriptors the leaderboard sets: its parameters in billions, architecture, precision, whether a mixture of experts and its generation in its family tree; and how many datasets its card names, where it names any. Safeguards removed: where its name or hub tags say "uncensored" or "abliterated". That is a floor, as a card saying so only in its text is not counted. Which said so, the name or the tags only, is kept beside it, as a model often keeps its base's name. Where a card names datasets, whether any is drawn from each benchmark's source, by the dataset's name (the names themselves not kept); and on the publication, whether the model is still on the hub. Three tags a card carries and a child may copy (en, model-index, license:apache-2.0), yes or no where the card is read, a control for the flag's inheritance. The flag is also recorded at Upload, so the model can forecast it, read by the model's own descriptors less the flag; and on each base on the leaderboard, read as the model's own is.
- Its method, an option under the root, as the leaderboard's type gives it: Trained from scratch; Continued pretraining; Fine-tuning, of kind domain, chat, multimodal, other, or adapter (the leaderboard's adapter weights, a LoRA); or Merge, with its method as the card's merge recipe names it. These are the hub's own nodes: MLPerf's Pretraining and LoRA necessitate the steps its logs time, which the hub does not see.
- Base model: one instance for each model it was made from (a merge's several), as its card and the leaderboard name them, its descriptor the base's id: the base's own project where it is on the leaderboard, else a number of its own. So a metric can read which base a model was built on; the ids are many (about 4,000), most naming one model's base, so a test learns little from any one. A node, as a descriptor holds one value an instance and a merge has several bases; the bases are also materials at the method's step.
- Publication, an option, as MLPerf's runs are not published: its licence and whether it has a chat template.

### Steps

- The method's own: Continue pretraining, Fine-tune or Merge, from the latest of its bases' creation on the hub to the model's creation, in days. This is the time from the base's release, not the work: mostly how soon the base was taken up, with the work inside it, which the data cannot separate, so an agent's effect there reads as the speed of take-up. Kept as it is the only record of the step, its agent and its bases. Not the elapsed metric, as the step's start is not known. Trained from scratch necessitates Train from scratch, undated as the hub does not see its start.
- The six benchmarks' normalised scores, each a metric of the model the method's step makes (IFEval, instruction following, the nearest the data has to an alignment measure; BBH; MATH Lvl 5; GPQA; MUSR; MMLU-PRO), recorded at that step, when the leaderboard measured them, with no agent: the leaderboard measures the model, it does not make it (2026-12-29; before, at Leaderboard evaluation).
- Upload: from the model's creation to its last commit on or before the day it was submitted, in minutes. Its commits are collapsed into this one span.
- No step for the wait from that commit to the submission: no one works on the model then, so it is the product's own time between steps, which the model does not hold. It is also set by the leaderboard's start for the models older than it: its submissions begin in June 2024, 323 on its two launch days.
- Leaderboard evaluation: the CO2 cost in kg. The CO2 is the cost of the leaderboard's evaluation, not of producing the model.

### Metrics and descriptors

Each metric reads the descriptors that bear on it: the method's days the model's, its method's and its bases'; Upload's minutes those and the publication's (with MLPerf's, for its steps); the six scores the model's, its method's, its bases' (with the base's own score on the same benchmark) and the chat template, which bears on instruction following; the CO2 the model's parameters and precision. A score's forecast needs 20 like cases: below that, the categorical value the fewest past models share is let go, one at a time (dataset.json's like cases).

Read by no metric, for the tests: MLPerf's first evaluation (the loss at the first evaluation, at Evaluate, every run) and, on the 86 runs whose power was measured, each step's power (its mean over the step's measured part) and energy (the steps measured whole), the timed readings split by the steps' own times. The measurement mostly starts after Initialise has begun, so its power is read on 40 runs and its energy on none; the queue's wait at Leaderboard evaluation (4,434 models), who sent each model (3,939, 1,135 not its owner) and the evaluations that failed before (119 models); the base's owner; the downloads and likes when the cards were downloaded (3,503); the fine-tuning method an owner tagged (SFT 141, DPO 136, ORPO 15, the other 2,164 untagged); and the datasets a card names, materials at the method's step (623 records).

### Arcs and jobs

- The method's step → Upload → Leaderboard evaluation → the model scored. No product arc from outside: the bases are materials at the method's step (2026-12-29).
- The model's weights carry its six scores, so Upload's metrics draw on them by default (P(s)).
- Development (the method's steps), Publication (Upload) and Evaluation (Leaderboard evaluation).

### The lanes

Four skillsets, in the order of the work: Set-up (systems engineering), Development (training and building models), Publication (release and documentation) and Evaluation (independent scoring). A lane is the kind of work, not who does it today. The data shows a split only for Evaluation, the leaderboard's alone: MLPerf names one organisation at every step, and on the hub the owner is among the commit authors in 1,645 of the 2,032 models with both a method step and an Upload. Set-up and Publication are kept apart from Development as distinct kinds of work, already separate roles in large laboratories, Publication where the card, the licence and the disclosure of data sit; so the trace can show them splitting off.

### Resources

- Agents: the model's owner (its namespace) at the method's step; the commits' authors at Upload (the owner where no author is named); the leaderboard at its evaluation. With one agent there, a test comparing agents has nothing to compare at that step.
- Materials at the method's step: its bases, each by the id it has as a descriptor, so credit and blame can pass along the lineage. A base's weights are copied into the model and changed, so it is embodied in it, a material, though the original stays on the hub.
