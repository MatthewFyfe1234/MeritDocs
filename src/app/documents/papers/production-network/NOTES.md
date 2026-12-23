# Production network (working title): ideas so far

A separate paper from SPD. SPD is a special case of production, oriented towards project management. This one generalises it to the production of anything, including production not delivered by agents.

## The core

- SPD redefined and generalised to all production, expressed as a neural network.
- Input: an extensible requirement. Output: orchestrated delivery. Each actual delivery's trace feeds back into
  the weights.
- Forecasting is a hidden layer, a step towards orchestration, not the output.
- "Extensible" departs from an ordinary network: the input grows while the output is in use (findings extend the
  requirement), so it re-runs on the extended input with what is already delivered held fixed.
- Novelty has to come from what SPD adds to "outcomes delivered through process" (old on its own: systems theory,
  IDEF0, process ontologies): an explicit specification of variation, its mapping to process, and a trace of
  actors against steps that recur across domains.

## SPD already in network form

- Input layer: the requirement as a selection, descriptor values switching on nodes of the master specification.
- First layer: the mapping propagates them to the steps they necessitate.
- Forward pass: products carry values along arcs, extended and merged where paths meet (the operators of
  accumulation).
- Weights: the descriptors' effect, fitted from the trace.
- The accumulation operators are the algebraic path problem; graph neural networks' message passing aligns with
  that kind of computation (Xu et al. 2020, "What can neural networks reason about?").

## Actors

- Actors can be agents or incidental actors (a catalyst, a reagent).
- Orchestration differs by kind: agents are offered contracts and choose; incidental actors are placed and react.
- Incidental actors keep exposure and the trace, and lose eligibility and contracts. The agentic parts become
  one special case.
- Example: a molecule as the requirement, the chemical actors that would deliver it as the output.

## Static nodes and impositions (possibly the paper's subject)

- Two types of node. Static: settled, a bearer of others, whose descriptors condition what happens on it. Imposition: a change under way on something settled, to which steps are mapped. The cancer in the organ, the fire in the forest, the rot on the cill, a foundation being built.
- The lifecycle version of SNN. SNN runs from a need to its delivery; here delivery is only a promotion, and the thing made goes on being acted upon. The lead example: a window cill, not painted in 10 years, rots in a given climate. Everything in the model is something done, never something omitted: exposure to moisture is a step in the shadow process, done by the weather over time, and it is what rots the cill. The bearer's descriptors (timber, detailing, orientation, the state of its paint) and the climate set how fast it goes.
- The feedback between agentic and non-agentic processes. Non-agentic steps (exposure) change a node's descriptors. Past some degree an imposition is added as a node, which calls for an agent's step. Done, that step changes the descriptors back and the node is checked off. Until then exposure goes on accumulating, and the next, worse imposition is added: on the cill, soiling calls for cleaning, worn paint for maintenance, rot for replacement. So the state raises its own needs, with nobody having to ask.
- To settle: whether the node added is the condition (soiling, worn paint, rot) with the work mapped from it, or the work itself (clean, maintain, replace). Leaning to the condition, as nodes map to steps. Also what sets the degree at which a node is added: a fixed limit, or the forecast of what comes next weighed by the owner's priorities.
- Priorities then cover the whole life: painting every few years weighed against the rot it prevents, and a dearer cill against both.
- An imposition ends by being promoted to a static node (a foundation on completion), removed (the rot cut out, the fire put out), or by consuming what bears it (the cill lost). A static node never turns back: a further change is a new imposition on it.
- Shadow processes: degradation mapped as a process like any other, with steps, forecasts and descriptors that speed or slow it, though nobody commissions it. Production, degradation and remediation are then changes to one state, a tree of settled nodes with impositions live on it.
- What follows: prevention is breaking a link in a shadow process, and can be weighed against repair. Maintenance is due where its forecast crosses a limit. Later damage traces back to the work that let it in, as production sets the shadow's pace.
- Difficulty: shadow processes leave no records of their own, only what inspection finds, so what happens between inspections has to be inferred.
- Promotion may simplify the model: a product received is a settled node, so its properties are descriptors like any others, and a fit has one kind of input in place of two. Each step's output becomes the ground the next one stands on. The state then guides work as a termite mound does, and the trace is its history.
- Without agents or intentions (atoms in a box, a gas let in): the process is what unfolds. A possible ladder: settling, with no trace (a gas mixing); trace, where the past shapes what comes next (a crystal, a river's channel); selection, where traces are copied (life); foresight, where the outcome is forecast and the priorities chosen (production).
- Neural networks have roots in the same physics (Hopfield networks, Boltzmann machines). Sources to find and check.
- Examples: timber and damp, disease and treatment, and the New York trees, where failures rise with the years since pruning (EVIDENCE-SNN.md, "The best interval between maintenance").

## Education

- Learn all education as pursued outcomes delivered through process: then learning cooking and learning
  chemistry share one form (a dish and a molecule are outcomes, a recipe and a synthesis are processes, a cook and
  a catalyst are actors), as does everything else.
- A compressed way to learn anything: the master stores a domain's variation once, so learning it covers every
  delivery it can derive. Learn the structure once; each new domain fills in a known form.
- Showing the compression: a master of n nodes derives far more distinct processes than it has steps; or a
  learner given the master answers questions about processes they have not seen.
- Precedents for the uniform form: Newell and Simon's General Problem Solver (means-ends analysis), hierarchical
  task analysis.
- Transfer research to position against: Barnett and Ceci (2002), Sala and Gobet on far transfer. The claim is
  one structure learnt once, not that one domain teaches another.

## Alignment engine

- Express a problem (a mathematical one, say) and work as a team to solve it.
- Any new problem stands against the trace of thousands of others, so it is broken down from how similar
  problems were broken down, and approached collaboratively.
- Alignment by construction: everyone works to the same derived structure, so a contribution fits because it
  delivers a named piece with known inputs and outputs.
- Eligibility from the record, not membership: anyone, human or AI, who has delivered similar pieces may take
  part, opening work beyond a small club of isolated experts.
- Dissemination is the trace: each solved piece is recorded where the next problem's breakdown will find it.
- Learning, coordinating and disseminating become one act: adding to the trace.
- The Riemann hypothesis, proved in November 2026 (Alpöge, with Claude, checked in Lean), as an example of
  decomposition against a large trace.
- Precedents: Polymath projects (Gowers, from 2009); Lean blueprints (Tao's PFR formalisation 2023, Equational
  Theories Project 2024), a dependency graph of lemmas with contributors claiming nodes.

## Related work to position against

- Retrosynthesis and computer-aided synthesis planning: target molecule to route, learnt from recorded reactions
  (Segler, Preuss and Waller 2018; ASKCOS; AiZynthFinder).
- The SPD paper itself, as the agentic special case.

## Open questions

- Does the network replace the master (requirement in, process out), or learn the mapping with the master
  explicit? An explicit master keeps "the same steps by construction" and correction in one place.
- One core or two: the generalisation (shown formally, SPD as a special case) and education (needs learners).
  Leaning: generalisation as the core, education as the motivating application.
