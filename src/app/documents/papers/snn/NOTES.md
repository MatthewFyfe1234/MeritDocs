# SPD as a neural network (working folder name): ideas so far

SPD expressed as a neural network, extended where the network form suggests. Separate from the production
network paper, which is broader (production with or without agents, condensed learning through that lens).

## Title

- Live title is "Stigmergic Neural Networks: Running and Continuously Improving Product Delivery": "Product Delivery" where the text says production, and "sustained" missing. Update the options below or drop them.
- Not settled. Options so far: "Trained by the Work"; "Stigmergic Project Delivery as a Neural Network"; "Delivery as Inference"; "The Process Is the Network".
- Subtitle so far: "A Declarative, Incidentally Trained Neural Network", to grow with the properties below.
- ENNP (evolutionary neural network for production): "evolutionary neural network" (ENN) is an established family where an algorithm evolves the network, so the name would place it there and hide what differs: people make the changes, the work trains it. Variants keeping that: evolving process network; human-evolved neural network; "a neural network that production evolves".

- Collaborative or cooperative neural network: both name what is new, a network built and trained by many  people. Cooperation is usually dividing the work, each doing a part; collaboration is working jointly on one thing. Steps split the work, so "cooperative" fits the delivery; "collaborative" fits how the network itself is built and changed. "Collaborative" also recalls collaborative filtering.
- Stigmergic neural network: ties to SPD's name and says how the many coordinate, through the trace. The network is the trace's structure; people read it and write into it.
- Social neural network: more baggage.

- Further names (unchecked): participatory neural network (people take part in building and training it); holonic neural network (see below); trace network (ties to TBP).

### Availability (checked 2026-12-12)

- Stigmergic neural network: taken, small niche. Galatolo, Cimino and Vaglini (2018, 2019) put stigmergy inside the neuron as memory for time series (stigmergic perceptron, MNIST). Different meaning; usable with positioning against it. https://arxiv.org/abs/1811.10574
- Cooperative neural network: taken twice. CoNN (Shrivastava et al. 2019, classification); Cooperative Network Architecture (Sager et al. 2024, vision). https://arxiv.org/abs/1906.00291
- Collaborative neural network: no fixed term. "Collaborative learning" is used for parts or heads of one network trained together (Song and Chai 2018). Free as a name, near a busy phrase.
- Social neural network: a neuroscience term, the brain networks of social cognition. Confirms the baggage.
- Evolving process network: free. Nearest is "evolving activity network" for process execution over time (IEEE Transactions on Engineering Management 2019).

## Self-contained

- Not reliant on SPD's definitions or the reader having read SPD. SPD cited as the origin, not a prerequisite.
- For a CS/data science audience, SPD's concepts condense considerably into a short vocabulary of its own.
- Innovation, split with TBP: TBP defines innovation and incentivises it (the crediting rule, including the gain to originators from adoption, so teaching pays). SNN directs and spreads it: where innovation and optimisation are needed (unexplained spread, the constraint, demand's weighting), how variants are selected and diffuse, who bears the cost of trying them, how diversity is kept. Take the crediting rule as given and cite TBP.

## The mapping

- Architecture: the master process network, declared by people. A selection switches on the part a project needs.
- Input: an extensible specification, as a selection. Output: an extensible, fully orchestrated delivery  (which steps, by whom, when, on what contracts).
- Hidden layer: forecasting, carried through the process by accumulation.
- Neuron: accumulation at a step. Merge (⊕) the incoming products' values, like the weighted sum; extend (⊗) by the step's own value, like the transform.
- Layers: steps at the same depth of the process, by longest path from the input (mix, bake, cool, then spread and drape). Sparse and irregular: units connect only where a product passes, products can skip layers, and depth depends on the need. A layer's width is the parallelism the structure allows, set by the product dependencies, not concurrency at runtime. For the model's translation (Section 3) and Related work, Algorithms as network layers.
- Weights: the descriptors' effect θ, fitted from the trace.
- (⊕, ⊗) = (+, ×) gives the weighted sum; (max, +) gives elapsed time along the longest path, as in  morphological neural networks (Ritter and Sussner 1996). Message passing in graph networks (Xu et al. 2020).
- Extension: findings extend the specification; the network re-runs on the extended input with what is  delivered held fixed.

## Properties

- Declarative: the structure is written down by people.
- Incidentally trained: people train it, but never act in order to; each record exists for the work's own sake, and outcomes are the labels. Includes machine-recorded steps (the combine), so "incidental" rather than "manual".
- Continual: each delivery's trace updates the fits, which shape the next orchestration. The loop people mean by recursive; strictly continual learning, not recursive self-improvement.
- Adaptive: the process can change, a change to the network's architecture, its originator credited (TBP 4.7). SPD does not handle innovation; this may be the difference that makes it more than a re-expression.
- Queryable: each metric is a query, a pass over the same network with its own operators (time along the longest path, cost summed, risk combined otherwise). One structure, many outputs.
- Composed weights (candidate): each weight is the pooled effect plus each agent's, tool's and material's deviation (TBP's decomposition), read whole for a sparse forecast or apart to select and credit. A conventional weight blends every example opaquely (data attribution recovers it after the fact); here provenance is by construction, so who taught the network is on record and an agent's records can be withdrawn and the weight refitted.
- Waits on arcs (candidate): a wait is derived, the gap from one step's end to the next's start, so it needs no step or record of its own (the leaderboard's Await: no work, no agent, derivable from the last commit and the submission). The candidate is to forecast it on the arc and attribute it to whoever holds the queue; Washington's waits were 10% of its overruns (SPD2 `interactions`). A model change from SPD: note in spd/ALIGNMENT.md if adopted.
- Local learning suffices: each step fits on its own records, because each handover records the product's  properties, so a step's effect shows in its own records. End-to-end networks need back-propagation because nothing is recorded between units. Local learning does not negate the neural network claim (Hebbian learning); a layer on top (pooling across steps for sparse or new steps) would not either.

## What kind of thing it is

- DITNN (declarative, incidentally trained neural network) is itself an AI. The network is the intelligence.
- An agent is any entity capable of self-selection and qualified for the job: human or AI alike.
- "Just statistics" is no objection: everything learned is statistics. The fit at each step is open; conventional neural networks are likely at the step level where records are rich, simpler fits where sparse. A neural network whose units may themselves be neural networks.
- The AI orchestrates rather than performs: its intelligence is in valuing, routing and composing; the agents do the work. Common pictures of AI put it in the worker's place; this one sits where management does, the bands of TBP's Figure 1 between client and work.

- Hive: stigmergy is the hive's mechanism (termites building by traces), so the coordination fits. But "hive mind" suggests individuals dissolved into the whole, whereas here agents keep their choice (contracts).
- Complex adaptive system (Holland): the agents together with the trace form one; agents adapt locally, order emerges. The network is what makes that system legible and steerable: the CAS writes into it and reads from it. Possible line: a neural network that a CAS trains.
- Scope: production, meaning pursued outcomes delivered through process. Broad already (building, healthcare, harvest, tea); wider still is the production network paper.

## The learning manifold

Continual learning is several mechanisms, on different timescales, all answering to client demand.

- The value of a job or step: learned from availability against demand, like a price. Continuously adaptive.
- Improvement and innovation: proposed by agents from feedback and their own adaptation, reinforced through application. Evolutionary.
- The best resource to deliver a step: learned from records of who and what delivered it, against which
  metrics. Continuously adaptive (the routing).
- The forecasts themselves: each step's fit, updated with every record. Continuously adaptive.
- The specification: findings and new client wants add nodes. Evolutionary, on the demand side.
- Adaptive mechanisms tune parameters (value, routing, forecasts), the weights; evolutionary ones change
  structure (process variants, specification), the architecture.
- Demand is the objective throughout. Clients' queries (what they want delivered, which metrics they optimise for) set the selection pressure, so what counts as an improvement depends on demand: a faster method is better only where clients value time. As demand trends, the landscape moves, and every mechanism tracks it.
- Demand has two parts: what is wanted (the specification, nodes and descriptors) and how it is valued (a
  weighting of metrics, with risk tolerance). Client A minimises time, B favours cost, C carbon.
- Per query, routing uses that client's weighting: the same specification goes to different agents and methods for A, B and C.
- Not only the resources but the process graph itself reflects the weighting. Where the master holds alternative ways to deliver a node (process variants), the weighting picks among them: A's delivery may run a different subgraph from C's. Inference chooses graph and resources together, the best under the client's weights.
- So the architecture is selected at query time by preference: conditional computation, one network whose active structure depends on the objective. Compare preference-conditioned models in multi-objective learning, where one model serves every weighting.
- In aggregate, the spread of weightings across clients is the market's objective. It sets the value of steps and agents (a fast agent is worth most where time-weighted demand is), and decides which innovations spread: a carbon-saving method gains adoption as C-type demand grows.
- Diverse preferences sustain diverse agents and methods, each fitting a niche on the front (fast, cheap, low carbon). Niche partitioning: varied demand is what keeps variety, the answer to premature convergence.
- Weightings as general priorities: record each query's weighting with its selection, so aggregate weighting is a reading of the trace like any other. The same calculation (shares over metrics read relative to typical) then serves three levels: the project (system chosen on pooled forecasts for the quote, plan on individual resources); optimisation (steps with most unexplained spread on the most weighted metrics); innovation (gain on each metric valued at the weighting of the work that adopts it, so a carbon saving is worth what adopters' clients put on carbon). TBP credits the gain; the recorded weightings value it.
- Quote and plan: the quote rests on pooled forecasts, so the client is neither punished nor rewarded by which resources take the work; the project is planned against individual resources after approval. Quote at a percentile, pooled over agents likely to be available, with the residual risk on the quoting party. No suitable resource at all means the system choice was wrong: renegotiation or extension.
- Implementation option, not for the paper beyond one sentence (how far a priority reaches into the pool is set in deployment): thresholds on a metric's share of 10 points decide how deep it reaches at quotation. Below 3, systems only; 3 to 4, processes too; 4 to 6, individual resources, the pool weighted toward aligned ones; 6 and above, the pool cut to a top percentile. Only one metric can reach 6; with 7 or more on one, no other reaches the resource bands. Pooled forecasts condition on availability, and the pool widens if a cut leaves it empty. After agreement, the full weighting ranks the actual eligible resources, as the sandpit does.
- Aggregate priorities as the trends innovation drives are born of. Summed across clients, priorities are the selection pressure, and as they trend so do the directions innovation takes. Points to develop:
  - Each selection is at once a purchase and a vote: the client's priorities for a product class count toward the class's shared priorities, so choosing for oneself and for the whole are one act. Open: votes weighted by spending, and those outside the exchange (future generations, the ecosystem) have none, so floors cannot come from the votes alone.
  - The trace records both, so the gap between revealed priorities (what selections weighed) and agreed ones (the bounds) is measurable, and can be followed as a trend.
  - Priorities direct innovation as well as choice (a carbon saving is worth what selections put on carbon), so underweighting a shared metric starves its innovation too; bounds protect the direction of innovation, not only the choice.
  - Relation to pricing externalities (a carbon tax enters the cost metric) against weighting them directly: both fit; say which the model assumes, or that it carries either.
- The tragedy of the commons, the bounds set collectively (Ostrom), the client read and governed, and enforcement: in TBP (TBP NOTES, the tragedy of the commons); cite it here.
- Timescales differ: forecasts with each record, routing with each query, value with the market, innovation over adoptions, the specification over trends.

## Evolutionary

- The Darwinian triad is all there. Variation: process variants and innovations. Selection: work goes to what delivers against forecast (eligibility from the record, contracts). Retention: the trace and the master, inherited by every later project.
- Lamarckian rather than Darwinian: what one worker learns (filling by the cup markings) passes directly to adopters, within a generation. Cultural evolution's speed, with a record.
- Nelson and Winter (1982): routines are the firm's genes, selected by the market. Here routines are explicit, recorded and selected step by step. Markets select whole firms, so a good routine dies with a bad firm; the trace keeps it. Strong positioning line.
- Neuroevolution (NEAT, Stanley and Miikkulainen 2002) evolves a network's architecture. Here people make the mutations and the trace does the selecting: human-mutated, trace-selected architecture.
- Fitness is multi-objective and chosen per query: each metric a fitness dimension, the client's risk tolerance (the percentile r) choosing among them.
- Exploration against exploitation: a new variant has no forecast yet, so trying it carries risk. Who pays for exploration? Possibly contracts that price it, a bandit problem in the orchestration.
- Premature convergence: as forecasts tighten, the network favours what it knows. Diversity needs keeping, or the innovator's credit is what keeps it.
- The innovator's credit as the reward for a mutation that spreads, paid by adoption, not by patent.

## How it evolves

- Artificial immune system: drafted as Section 3.10, titled "Regression immunity" (the model's term), with "Artificial immunity" as the broader term in the introduction, Related work and Discussion's Implications (dormant units and records as memory cells). The title goes against the earlier rule to say "deteriorating", not "regression" (read as the statistical method); kept for now (2026-12-28), "Immunity to deterioration" the alternative.
- A skilled individual proposes a new process and tests it in their own work; its advantage on some metric is demonstrated in their use of it. That is the mutation and the first selection.
- The proposer carries the exploration, inside work they were doing anyway, so the system needs no separate exploration budget. Evidence exists before anyone else adopts.
- The variant is recorded as context, so once others adopt it the trace separates the method from the person: the gain shows across adopters, not just in its skilled originator's records.
- Spread is adoption by peers who see the evidence; credit follows the spread (TBP 4.7).

## The query

- A query: "this is what I want to deliver, and this is the combination of metrics I want to optimise for." The specification is the input; the metric combination (and risk tolerance) is the objective.
- The response: forecasts, and the resources that will best deliver it (which steps, agents, tools). Inference is orchestration.
- With several metrics the best answers form a front (faster or cheaper or surer); the response could offer the front and let the client choose, rather than one answer.
- The response chooses whose work generates the next records, so the network picks its own training data. New agents need a way in, the agents' counterpart of the innovator's demonstration.

## Further comparisons

- Mixture of experts: orchestration routes each step to the agent best placed for it, as a gating network  routes each input to an expert. The network routes; the people compute. Agents are the experts, chosen by their record.
- Routing is two-level. A job (SPD: a group of steps that define one skillset) is the expertise, declared in the master; the agents able to take the job are the candidate experts, and the router chooses among them by record. In a mixture of experts specialisation emerges in training and the experts are fixed; here specialisation is declared and the experts change (agents join, improve, leave).
- Per query it is an aggregation of experts, not one selected expert: an expert is chosen per job, and the query needs many jobs. Unlike a mixture, where chosen experts' outputs are blended in parallel, here they are composed: each does its part and passes its product on, and accumulation combines their values along the process. A composition (or assembly) of experts. Selection within a job, composition across the query.
- Holons (Koestler; holonic manufacturing, Van Brussel et al. 1998, PROSA): each unit is whole and part. A step at one granularity is a network of steps at a finer one (products granularity-relative in SPD), so the network nests: a network of networks.
- Interpretable by construction: every unit is a named step, every weight a descriptor's effect. What  mechanistic interpretability tries to recover from a trained network is here written down first. A selling point to AI readers.
- Federated learning trains locally and shares only updates. Here training is local too, but the trace is shared: the opposite choice about what is held in common.

## Related work, Stigmergy (Section 2.2)

- Write a paragraph under each bold leader, with citations. Table 2's marks are provisional until each is checked against its sources there.
- Keep clear of TBP's ground (attribution, pay, the firm).
- Clusters not yet in Table 2 or the leaders, to weigh:
  - product configurators, PLM and ontologies;
  - learning and experience curves;
  - business process re-engineering, design of experiments and A/B tests in operations, open innovation;
  - reputation systems;
  - complex adaptive systems;
  - practice-based evidence (healthcare).

## Hard problems in neural networks that ease

Choosing a real process as the architecture eases several at once. To place, likely the introduction or Discussion:

- Opacity: the units are named steps, so where a forecast comes from can be seen.
- Forgetting: each step learns from its own records, so new learning doesn't overwrite old. SPD2's `forgetting`: separate steps leave untouched work exactly as it was; where new work shares steps, only the kept trace prevents it.
- Training data: the work leaves it anyway.
- Fixed architecture: it grows when someone finds a better way of working.
- Retention (candidate): no unit is pruned, so what was learned is kept when a condition returns.
- The reversal of roles: most AI is pitched as doing the work in people's place. Here people do the work and improve the network, and it helps coordinate them and shows who contributed what. A message for allies beyond computer science.

## The problem (candidates)

- Production does not learn from itself. What each delivery teaches stays with the people and firms involved, and is lost when they move on or fail; good routines die with bad firms. The network form shows how production can learn from every delivery, as a model learns from data. (Leaning: the core.)
- Composing human expertise is managed, not learned. Mixture of experts routes within one model; nothing composes people's expertise for a composite delivery and improves the composition from results. Today management does it, at the cost Figure 1 of TBP shows.
- AI learns from what is written about work, not from the work. Here the learning comes from the doing,  incidentally.
- Learned systems are opaque where production needs accountability. This one is readable by construction.

## Framing

- Lead with the ambition: whole industries run as one evolving model, making a scrap heap of today's alignment mechanisms (management, appraisal, contracting by claim). The introduction now opens modestly ("Running production involves estimating…") and leaves this implicit. State it in the opening lines, the technical contributions as the means, SPD's evaluation and the MIMIC example as the evidence. Reaches anyone who runs, funds or studies large organisations, not only ML readers.
- Not led by sustainability: that goes in the introduction, among other societal challenges.
- Production improves by optimisation, innovation and diffusion, and all three are problems. Likely gains: optimisation largest, innovation not far behind, diffusion a bottleneck throughout.
- Optimisation: drawing staff's best effort, cutting waste in construction. Extremely valuable, decided by judgement rather than measured contribution.
- Innovation: who measures it, against what goals? Counted by inputs (R&D, patents, venture investment) or by firms reporting something new (does a strawberry and bacon sandwich count as one?), not by value achieved. Does the investment, and the ventures lost, justify itself?
- Diffusion: proven methods spread slowly (OECD energy productivity gap).
- Abstract's opening needs the contrast: what makes production worsen. Production worsens as what is learned is lost, stays local as work grows complex, and stiffens as firms scale and age. Keep both knowledge loss and complexity. "Firms fail" is not useful; the reasons they fail are.

- Diffusion and integration: two halves of one transfer. Diffusion is outward, a practice leaving where it was made and reaching others; integration is inward, what arrives taken in and made to fit with what is there. A practice takes hold only where both happen. Diffusion fails when the adopter cannot see the gain (no comparable evidence; Volden 2006, success copied when seen). Integration fails for want of capacity to absorb (Szulanski 1996, stickiness mostly at the receiving end) or because the one who must change is not the one who gains (harvest and drying). At larger scale, integration is a whole taking in its parts along the process (Lawrence and Lorsch 1967, differentiation and integration). The trace serves both: comparison across adopters, and downstream effects attributed back along the products.

- Abstract bridge, from problem to SNN (agreed): "Gains in productivity have widened the space between parties rather than reaching those they serve. Production is measured by its parts, but its outcomes arise from their interactions, which no shared record shows." Then SNN as the record of the interactions. Answers the retort that SNN only raises productivity too: it records across boundaries, so a gain that only shifts cost shows as a shift. The CAS point: a system's behaviour arises from the interactions between its parts (Anderson 1972, "More is different"; Holland 1995, Hidden Order; Meadows, cited in TBP). The first sentence is not in the current abstract: restore it, or note that it was dropped.
- Local efficiency, wider gaps (sources unchecked): technology adopted inside a contest becomes an arms race, each party more productive and the space between growing. High-frequency trading's race for speed (Budish, Cramton and Shim 2015, QJE); the unit cost of financial intermediation about 2% for over a century despite computing (Philippon 2015, AER); healthcare billing software on both sides, US administration about a third of health spending (Himmelstein et al. 2020); positional arms races (Frank 2011; Hirsch 1976); rent-seeking (Tullock 1967; Krueger 1974; Baumol 1990, cited in TBP); the 1971 US broadcast cigarette advertising ban ending an arms race (Hamilton 1972). Generative AI cases in TBP (Galdin 2025, Chen 2026). Kranzberg: technology is neither good nor bad, nor neutral; the structure it enters decides. TBP's Motivation keeps the boundary half; SNN takes the societal half.
- Escalation (introduction, not abstract): the gap creates demand for tools to bridge it, each side's tools widen it, and that creates demand for more. Senge's escalation archetype (The Fifth Discipline, 1990; Kim, "Systems Archetypes at a Glance"); Meadows, Thinking in Systems. Evidence (abstracts, releases and press only; check originals):
  - Hiring: applicants use AI to apply, employers AI to screen; reports of about three times as many applications per job (Fast Company, source unnamed); AI-written cover letters on Freelancer.com reduce employers' ability to select (Dartmouth and Princeton study; Galdin 2025 in TBP). Vendor surveys (Greenhouse, SAP) directional only.
  - Healthcare billing: BCBSA estimates hospitals' AI-assisted coding added about $942m in excess costs over two years (2023 to 2025), coding stays as more complex without a change in care delivered; denials rose 12 to 14% in 2025 (MDaudit) as insurers automate review. Aetna's CMO called early AI effects "largely inflationary". Check the BCBSA release.
  - Tax: a Chilean transfer-pricing reform did not raise tax paid, while transfer-pricing experts at leading consultancies grew twelve-fold in three years (NBER w30114, "The race between tax enforcement and tax planning"). Better audit technology can increase tax planning (Dyck 2025, arqus DP 290).
  - Trading: the median window for arbitrage between linked securities fell from 97 ms (2005) to 7 ms (2011), a socially wasteful race borne by investors (Budish, Cramton and Shim 2015, QJE 130(4)); latency races about 20% of volume, top six firms over 80% of wins (Aquilina, Budish and O'Neill 2022, QJE).
- The general form (brainstorm, 2026-12-30): as machines take what can be proved or tested quickly, the open problems become statistical: in a system that can be represented digitally, how to raise or lower the chance or use of X, from records rather than proof. Most challenges may translate to this. SNN's answer adds that X is never alone: it is pursued against several other variables, weighted by stated priorities. Yes, we want paper clips, but these concerns must also be respected (the paperclip maximiser, Bostrom 2003 and Superintelligence 2014, as the failure of single-objective optimisation). The method: represent the system, record against it, forecast each metric from the choices, choose by the priorities. The hard part moves from proof to cause (choices are not random, so selection must be told from effect; trials where the system can run them, records of normal running where it cannot). Rare harm is the hardest X, needing the most records, so it is where pooling pays (`rare_harm`). Possible framing for the introduction or for safety audiences (Tegmark, OUTREACH.md).
- Safe AI, both ways (brainstorm, 2026-12-30): SNN is a safe AI in itself (structure declared, each weight meaningful, forecasting rather than acting, checked against the records as they arrive) and the harness for other AI (an artificial agent's proposed change kept only on its record, attributed, reversible). The narrative shifts from plugging an LLM in to make paper clips to having it improve the paper clip process. So SNN largely invalidates the LLM use case in economic activity as marketed, AI running the business: LLMs belong in the work (agents at steps, compared with people), in improving it (authors of new methods) and as the interface (need to specification, forecasts explained), not in running it. A guarantee is only as good as its model: guaranteed safe AI proves safety against a formal model (Dalrymple et al. 2024, now cited in the Discussion), SNN is open to inspection and checked against the world. The outreach point (OUTREACH.md, Moloch and tool AI) still frames SNN only as the harness; reword when settled.
- Outcomes, not output: production has grown but the outcomes it serves have not followed; GDP as the proxy whose omitted dimensions are carbon, health, ecosystems (Stiglitz, Sen and Fitoussi 2009). Hold to what is evidenced: emissions at record highs, biodiversity (Living Planet Index), rising cost per new drug (Eroom's law); poverty fell 1990 to 2019 and stalled since, so do not claim it is no less.

## What degrades production (sources unchecked)

- Knowledge loss: production knowledge depreciates (Argote, Beckman and Epple 1990, Liberty ship yards; Benkard 2000, organisational forgetting in aircraft production).
- Fragmentation with complexity: as work divides, what each part learns stays local.
- Rigidity with scale and age: structural inertia (Hannan and Freeman); core capabilities become core rigidities (Leonard-Barton); older firms innovate more but further from the field (Sørensen and Stuart 2000); growth comes from young firms, not small ones (Haltiwanger, Jarmin and Miranda 2013); zombie firms hold back diffusion (OECD).
- Sublinear scaling: companies' output grows slower than their size, cities' faster (West); firms die at a rate independent of age (Daepp et al. 2015). Use in SNN only.
- Culture with scale: organisational silence deepens with hierarchy (Morrison and Milliken 2000); front-line improvements don't travel up (Detert and Burris, voice); founders' assumptions become embedded and later constrain (Schein).
- National scale: frontier firms pull away while the rest stall, a failure of diffusion not invention (Andrews, Criscuolo and Gal 2016, OECD, "The best versus the rest"); a long tail of badly managed firms in every country, explaining much of cross-country gaps (Bloom and Van Reenen 2007, 2010); the UK's long tail (Haldane 2017); the slowdown since about 2005, not explained by mismeasurement (Syverson 2017).
- Industries: construction productivity flat or falling (McKinsey Global Institute 2017, about 1% a year against 2.8%; Goolsbee and Syverson 2023, US decline since 1970); healthcare research to practice about 17 years (Morris, Wooding and Grant 2011), unexplained variation (Wennberg, Dartmouth Atlas), Baumol; yield gaps between farms in like conditions (Mueller et al. 2012); the energy efficiency gap (Jaffe and Stavins 1994).
- Where learning is pooled, industries improve along a curve: solar (Way et al. 2022), learning spilling over between semiconductor firms and countries (Irwin and Klenow 1994). Contrast with construction: the trace pools learning where industries currently don't.
- Duplication without competition: public bodies that don't compete (councils, water services, municipalities' recycling rules) still each build their own, so the binding constraint is visibility, not only incentive. Evidence (abstracts and secondary only; check originals):
  - Governments copy what they can see working: states with successful policies are emulated more than those whose policies failed (Volden 2006, AJPS 50(2), CHIP). Diffusion runs by learning, competition, imitation and coercion; imitation is short-lived, and larger cities learn more and imitate less (Shipan and Volden 2008, AJPS 52(4), US cities' antismoking policies).
  - Without evidence, organisations imitate under uncertainty rather than learn (DiMaggio and Powell 1983, mimetic isomorphism).
  - Councils face the same technology problems, solve them separately and buy many of the same products separately from a small pool of suppliers (GDS and Local Digital blogs 2025, 2026; Local Digital Declaration 2018). No measure found of duplication avoided since.
  - Shared IT in local government: take-up low, strong preference for local solutions (Scannell and Bannister 2012, Ireland); Sweden's 290 municipalities each investing in national projects, fragmenting and duplicating effort, under unclear mandates (Persson, ISPJ); shared services seen as a loss of autonomy (UK thesis).
  - England's recycling "postcode lottery" of different materials collected by each council, now being standardised (Simpler Recycling, Defra).
- SNN's answer to each: the trace keeps what is learned beyond those who learned it, improvements travel through the process, better routines spread without waiting for firms to fail.

## Maturity and immaturity (sources unchecked)

- Maturity, positives: routines refined by repetition; a track record clients can judge; its own past to quote and plan from; trust and ties with clients, suppliers and regulators; reserves to absorb a bad job; knowledge held by the firm, not one person; survival itself selects the stronger.
- Maturity, negatives: rigidity with scale and age (see above); habits settle, as in the courts, where older attorneys are slower with size held (SPD2 `firm_size`, +11.4%).
- Immaturity, positives: cheaper, hungrier, open to new methods, not tied to old habits; growth comes from young firms (Haltiwanger, Jarmin and Miranda 2013).
- Immaturity, negatives: the liability of newness (Stinchcombe 1965), young firms failing more for lacking a track record, routines, a past to estimate from, trust and ties, and reserves.
- Alignment: within the firm greater when young (small, the founder present, the whole work in view); it falls with layers, silos and internal careers (see culture with scale, above). With the client the reverse: survival pushes young firms to overpromise and cut corners, while a mature firm's reputation ties it to the client. SNN can claim both: the trace aligns a firm with its client by visible performance, without the scale reputation needs.
- Discipline: young firms explore too much and repeat too little, mature firms the reverse (March 1991, exploration and exploitation). Inertia is the price of reliability: clients select firms that deliver dependably, which needs fixed routines that then resist change (Hannan and Freeman 1984). SNN answers with reliability without inertia: the master process gives the discipline, process variants the exploration, each innovation measured against the routine rather than replacing it.
- SNN supplies what immaturity lacks: the trace is a record from the first job, the master process gives routines, the pooled records a past (SPD2 `commons`: firms with few projects gain most), measured performance stands in for trust. Neither size nor age is then needed to improve production.

## Societal challenges for the introduction (to research)

- Construction: productivity flat for decades against the wider economy; housing shortages. Waste.
- Healthcare: research reaching practice slowly (the often-cited 17 years); unexplained variation in care
  between providers; costs rising faster than the economy (Baumol's cost disease).
- Skills: shortages in trades and care, ageing workforces, knowledge leaving with retirees.
- Retrofit and the energy build-out: the work exists, the trained workforce does not.
- Agriculture: yield gaps between farms with the same conditions, diffusion of practice between farmers.
- Megaprojects: overruns as the norm (Flyvbjerg).

## Incentives to cite (to verify)

- Training: firms underfund general training because trained workers leave (Becker 1964); why firms train anyway, and the poaching externality (Acemoglu and Pischke 1998).
- Sharing best practice: transfer within firms is "sticky" (Szulanski 1996, Strategic Management Journal); appropriability limits the incentive to share what one has found (Arrow 1962).
- Alignment: rewarding what is measured rather than what is wanted (Kerr 1975, "On the folly of rewarding A, while hoping for B"); multitask agency (Holmström and Milgrom 1991, cited in TBP).

- Diffusion: "not in my contract". Teaching, sharing and adopting others' methods lie outside the formal role and go unrewarded: organisational citizenship behaviour, discretionary and unrecognised by the reward system (Organ 1988); contracts cannot specify everything (incomplete contracts, Hart). In the network the originator is credited by adoption, so teaching pays, and adopters gain through their own records.
- So incentive runs through all three drivers: optimisation (effort), innovation (appropriability), diffusion (sharing, training, adopting).

## Where innovation is needed (choosing the problem)

- The network can answer it as a query: under aggregate demand's weighting, which steps contribute most to the objective, and which have most unexplained spread. That ties the three drivers together: optimisation shows where innovation pays, and diffusion follows.
- Sources to look at (unchecked):
  - Rosenberg (1969), "The direction of technological change: inducement mechanisms and focusing devices": bottlenecks and imbalances direct innovation.
  - Goldratt, theory of constraints (The Goal, 1984): improvement matters only at the constraint. Accumulation's longest path identifies it.
  - Induced and directed technical change (Hicks 1932; Acemoglu 2002): relative prices direct innovation, as demand weighting does here.
  - Outcome-driven innovation (Ulwick): opportunity from importance against current satisfaction.
  - Lead users (von Hippel 1986): users at the front of demand innovate first.
  - Mission-oriented innovation (Mazzucato 2018): choosing societal missions.

## Running example: hemp

Hemp is a proven low-carbon building material, but it stalls in diffusion, not invention. Two loops hold it back. Insurers cannot price a risk without a performance record, and without insurance few hemp buildings are built, so no record accumulates. Without trained builders there are few projects, and without projects no one is trained. In the network, every hemp build records its performance over time (moisture, fire, defects, durability), attributed to method, material and builder, so the evidence grows from the first project and risk becomes a metric insurers can query. New builders work alongside experienced ones and earn records of their own, so each project trains the next workforce. Clients weighting carbon choose hemp early, and diverse demand sustains it while it is small and costlier. The three drivers in one case: innovation (hemp, trialled inside work already going ahead), optimisation (carbon-weighted queries) and diffusion (insurance and skills, the bottleneck).

- The formal example is CLT against masonry, not hemp (hempcrete is not structural). Hemp stays as background for the diffusion loops. See the Worked example todos.
- Lagged outcomes are not a limitation. Later findings (mould, defects) are recorded against the original delivery and attributed like any other: location as a root-node descriptor, the defect related to the steps and agents that bear on it. Across many houses, mould that follows Appalachia is climate; mould that follows Dave is his plastering. The condition is connectedness (Dave not only in Appalachia), the model's general one.

## Second example: healthcare (MIMIC-IV)

CLT shows innovation and diffusion; the second example covers what it leaves: process-level optimisation, knowledge kept beyond those who learned it, interactions across parties, lagged outcomes. Written as illustration, with SPD2's MIMIC-IV results behind it (test_apps/SPD2/data/mimic-iv-hospital/RESULTS.md) and a candidate empirical evaluation. Councils and duplicated public systems stay in the introduction as evidence, not a model example (one-off projects, no repeated steps).

- Optimisation, at the process level (not the individual: performance floors and the decider show nothing in MIMIC). Under a hospital's priorities (time, bed-days) the network ranks steps by unexplained spread; Release bed (discharge order to leaving, 482 records) is the target, depending on other parties (pharmacy, transport, care at home). Two levers in the data: the hour (neurologist's discharge 74% against placebo 93%, cardiac operation 58% against 85%) and continuity of caregiver (0.36 times as long after one's own step; small, but the same in five datasets).
- Knowledge beyond those who learned it: pooled records across case types forecast each type's steps more often and calibrated; forward between anchor year groups costs little and gains as the past fills.
- Innovation and diffusion, with an external answer: balanced crystalloids against saline (SMART trial, 2018). Outcomes from routine records given the patient's descriptors, checked against the trial (robust to the date shift); adoption across ICU caregivers by anchor year group, and whether sharing stays with adopters predicts adoption by the next group (coarse: dates are banded in three-year groups, unordered within).
- Interactions: continuity above; co-selected nodes run over together (machine shop, mines), which the additive forecast misses.
- Limits to state: dates banded; records not publishable, only results; readmission barely beats the base rate; who the client is (patient, payer, public) needs care for priorities.
- Tests are SPD2 work (fluids outcome and diffusion, unexplained-spread ranking under priorities, the discharge levers); none run yet.

### Worked example: building an LLM, for safety

A frontier problem the field knows from inside. Its point is safety on behalf of the public: the public (through a regulator) is the party whose priorities weigh safety against capability and cost. Range: CLT an old industry slow to change, LLMs a new one moving too fast, the same model serving the public in both.
- Lead with alignment, safety and energy following (4.2's opening, grey). Two levels: the model's alignment (SNN: the public's priority in the need, the trace showing which production choices yield aligned behaviour) and the producers' (TBP: developers racing on capability while the public bears the risk, misalignment between the exchange and the public, which attribution exposes). The example is where the two papers meet. Evidence gap: no source here measures alignment (the leaderboard's nearest is IFEval, instruction following), so the mechanism is claimed, not tested, unless a source of safety or alignment evaluations by model is found.
- Data (checked 2026-12-22): the Open LLM Leaderboard (4,576 models, hundreds of uploaders, base model and lineage, method type, six benchmarks; no training time or cost, data named in under half the cards); MLPerf Training (about 20 submitters a round, timed steps within runs, disclosed options, 5 to 10 repeat runs; few agents); the modded-nanoGPT speedrun (92 records, 57 contributors, each change and its gain). OLMo and LLM360 not yet checked.
- Derivatives inherit: the hub records fine-tunes that strip safeguards ("uncensored", "abliterated") and what is built on them, so lineage shows how far a weakened model spreads and through whose work.
- Safety work credited: red-teamers and evaluators as agents with records, a failure found counting as a contribution.
- Stigmergic in the open: on the hub uploaders build on each other's models uncoordinated, lineage a chain of traces, the leaderboard the signal steering what is built next; the speedrun's records are marks the next contributor picks up. MLPerf weaker (rounds, methods spreading through published code). The failure mode too: merging toward the top inflated scores by overfitting the benchmarks until the leaderboard was retired, a trace rewarding one metric gamed (for priorities set by the parties and outcomes checked after release). Verify the retirement's stated reasons before citing.
- Scaling laws as a step's fit: a training run's loss forecast from parameters and tokens, numerical descriptors scaling the metric.
- Lagged outcomes credited back: a benchmark drop or post-release failure traced along the products to the data mix, deduplication or fine-tuning set.
- Rare harm: serious safety failures too rare in one lab's records, a trace shared across labs gathers enough.
- Autonomous agents: AI agents running evaluations or writing code beside annotators and researchers, their version as context. Strongest candidate to add to the example: preferences and grading done by human annotators or by AI models (RLAIF), compared at the same step (Discussion's Comparability across agent types).
- To add, candidate: Controlling projects. Pretraining runs deviate (loss spikes, stalls), and the steps after are forecast again from the run as produced rather than as planned.
- To add, candidate: Regression immunity. A new data mix or tuning recipe trialled beside the incumbent and dropped when alignment or capability falls behind; labs already compare runs this way, so it reads as familiar practice put on a record.
- Leave eligibility, contracts and extension to the bakery; check what the CLT example already shows before choosing between the three above.
- Innovation and the commons: a new optimiser or data filter as a new option kept on its recorded gain; labs keep records apart, so methods spread by papers and staff moving, not evidence.
- Alignment into value and pay (to develop, likely the closing paragraph). Model value: alignment that lasts down the lineage makes a released model worth more to those who build on it (less safety work of their own, a record insurers and buyers can price), so part of the public's priority enters the developer's own score and the two ends of Figure 11's frontier draw together. Pay: a step's and an agent's value is learnt from availability against demand (the learning manifold), so demand weighting alignment raises the value of Filter and of the agents whose records show lasting alignment; their credit from adoption (TBP) pays for others learning the process. What stays unpriced, risk to those outside the exchange, is why the public's set stays separate.
- Other frontier candidate: drug discovery (stronger lagged outcomes, a trial failure credited back to an assay or target; real rare harm; less familiar to ML readers).

## Abstract, to polish later

The substance is settled (2026-12-20): production run (estimation, planning, forecasting and control are inherent to the network; coordination is the weakest claim, as scheduling is not), improved and sustained (against rigidity and loss of alignment, more than loss of knowledge); the process as the architecture, trained by the work's own records; what the records show and what follows. Wording only from here:

- "and the three are usually kept apart": drop the counting, "usually by separate means"?
- "who performs well" does little: "who contributed what"? It sets up "contribution rewarded".
- "the process of a domain": "of an operational domain"?
- The comparison with other work, at the end.
- Keywords line under the abstract (arXiv has no keywords field; its search reads the abstract): stigmergy; neural networks; interpretability; continual learning; project forecasting; process mining; artificial immune systems; recursive self-improvement. arXiv categories: cs.LG or cs.AI primary, cross-listed to cs.MA and cs.NE.

## Open questions

- Cost derived from rates (an agent's rate times its time, say): where it sits in the model, as a metric of its own or computed from others.
- SNN extends SPD (agreed 2026-12-19). SPD is scoped as the minimal framework to support data-driven project management, so what SNN adds (choice by priorities, innovation, learning across projects) was left out of it by design, not missed. To carry into Related work's SPD paragraph.
- How priorities act on each choice (process, tools, materials, agents and so on) is ill-defined and probably needs simulation before the calculations are fixed. The paper now drafts the candidate below as the simplest form, with agents offered contracts in order of preference (first refusal). Candidate to test: the forecasts at the chosen risk level, each relative to what is typical, summed by the shares, lowest best. Also to test: whether each choice can be made on its own or only together, since the best tool may depend on the agent, and time on the longest path. The ranking rule was taken out of the Priorities definition until settled (it read: each metric relative to what is typical, summed in the shares, lower better). It fails for metrics where higher is better and for categorical metrics, and "typical" is undefined. The definition leaves shares unsigned; a negative share could carry direction (higher better), for the rule to decide.
- Choosing by priorities (drafted with the simplest form): it must show what Related work's priorities paragraph claims: one party's set or several combined, and a different process for each set (the draft shows a different agent, not yet a different process).
- Where this paper departs from SPD is listed in spd/ALIGNMENT.md.
- Carried from SPD as drafts (2026-12-28): Scope's opener (now Implications' Breadth); the modelling-choices paragraph (in Scope); in Discussion, Reduced overhead, Forecasts as targets, Integrity of records, spanning work (end of Scope's coordination text) and The granularity of the contract (now "A job is contracted whole"); Repeated work (in Applying the model). Any edit to these goes into spd/ALIGNMENT.md.
- Team: SPD's and SNN's text has a product "complete a team's work" and an option decide "which teams and steps follow", but neither paper defines a team. Define it (a group of jobs?) or cut it.
- Job, not skillset: "skillset" stays free for an organisation's skillsets (out of scope here). Cost: in job-shop scheduling a job is an item's route through machines, nearly the reverse; the definition's "define one skillset" carries the meaning. Figures 1, 7 and 10 title their lanes "Process space, by skillset" (and Figure 1's caption "by skillset"), while Figure 12's caption now says "within the same job": make them agree.
- Cross-references by number: Creating queries' "taken up in Choosing by priorities" to "Section 3.5", as Implementation has it.
- Fit paragraph: "weighted by what its records tell" reads as the weights θ just before their definition; "relied on as far as its records allow"?
- Innovation's keep-test (its recorded effect, net of the rest of the trace, improves a metric against its forecast) is out of the definition, which now only bounds scope; it belongs in the Innovating and diffusing subsection.
- An extension reaching a step already complete: SPD discusses it in its Section 6; SNN has no passage for it yet. Place one, likely in Controlling projects.
- Recursive self-improvement: drafted (2026-12-28) as an Implications paragraph and a closing sentence of the LLM example; to review. Framing: SNN as a blueprint for governed RSI. Improving the process is part of the work (Innovating and diffusing); AI agents execute steps, compared with people at the same step; in the LLM example the models produced become agents in the process that produces them (filtering, grading, tuning, evaluating), so the network improves the agents that improve it. Unlike RSI as usually pictured, each improvement is attributed and kept only on its record against the incumbent (Regression immunity), selection answers to priorities the public can set (alignment, energy), and what falls out of use is kept, so a turn can be reversed.
- Drift (Applying the model, todo): each context's effect drifts on its own (an agent's as it learns or ages, a tool's as it wears, a month's as the climate changes), so track it per context rather than by one recency weighting over all records. Trend detection is the likely approach; recency weighting is one option. Related work 2.1 and Discussion leave the mechanism open.
- Step materials (brainstorm, 2026-12-31): each step carries its own reference material (instructions, training, data, relevant legislation), the "guide to how work is done" made concrete. Versioned, each version is a context in the step's fit, so a revised instruction set is measured like a new tool. For an LLM agent the instructions are its prompt, the part that evolves though the model does not learn. For LLM agents a detailed set per step is expected (prompt, tools, data access, rules), so the process space is a ready-made agent harness: each step a scoped task with its inputs, outputs and metrics, people and models working to the same instructions and compared fairly, and prompt revisions kept only on their record. Where it goes in the model: to decide; possibly also an outreach point.
- Material qualification: a material qualifies where its certificates attest the descriptor values the option requires (the concrete's grade), a certificate required by default on the option or as the need sets. Add if Eligibility comes to cover materials; nothing new in Step.

## Review findings (2026-12-20)

### Argument
- Doming sponge: Fit and Learning from records say doming is recorded and traced to the baker, yet Innovating and diffusing needs a shift swap to find it. Pick one story (likely: doming not recorded, the swap separates the effects); fix Learning from records' "unseen context" sentence to match.
- The cake's innovation (wrapping the tin) adds no option or steps, so it doesn't show the architecture growing (contribution 1, Innovation definition). Proposed: the damp cloth is a tool of Bake (not consumed), recorded as context, so the network separates its effect without the shift swap; leave architecture growth to CLT, where Masonry and CLT are a real option with steps of their own.
- Weighted sum: with merge + and extend ×, accumulation gives (Σ inputs) × y, a common scaling, not a per-input weighted sum. Message passing (aggregate, then update by the fit) is the closer analogy.
- The model's overview now says the network outputs forecasts and the model orchestrates from them, but the introduction still calls "Estimation, planning, forecasting and control" outputs of the network.
- When an open option is settled: the executable keeps both alternatives, contribution 3 says priorities choose the process.
- Trace shared across organisations: claimed in Related work (process mining), absent from the Trace definition and the model.

### Definitions and notation
- Descriptor, Step and Product used throughout but undefined; Descriptor italicised in the intro.
- Innovation is defined by its outcome ("against its forecast", which a new option lacks); "a skill newly acquired by an agent" isn't an option.
- X_m undeclared in prose; a step is s in Forecast and v in Accumulation.
- Process space sits after Metric, Priorities and Query, so "those options" reaches too far back.
- No italics for defined terms in the model's opening narrative; option space appears only as "template" in the intro and abstract.
- "back propagation" against "backpropagation"; "whoever selects" (abstract) is SPD's term; "The network is white box" should read "a white box".

### Figures
- Figure 5's caption "A is quicker": Figure 6 shows most of it was the sponge, so "appears quicker".

### Citations
- Source checks, Related work "Spreading better methods": that Malone's process repository holds processes "without their performance" (unchecked negative claim); that Argote and Ingram 2000 back the stickiness finding, which is Szulanski's (cite Szulanski alone, or give Argote and Ingram their own clause); argote2000 has no DOI.
- Missing entries: Ritter and Sussner 1996, SPD, a primary source for stigmergy (Grassé).
- papers/sources/jacobs1991.pdf has no reference entry in any paper.
