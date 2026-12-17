export function TheModel() {
  return (
    <>
      <h2>The model</h2>
      <p>
        At the core of the model is a neural network whose input space is a specification of what can be delivered,
        and whose output is the orchestration of a product&rsquo;s delivery. Each input is a selection from the
        specification, and the agents who deliver it are drawn from outside the network.
      </p>
      <p>
        The network is white box. Its structure is declared by people, as a master process of named steps, rather
        than learned, so every unit is a step and every weight is the effect of a descriptor. It is trained
        incidentally, by the records that work leaves for its own purposes, and throughout its use, from a start seeded
        by hand. It learns locally, each unit from its own records, because each product&rsquo;s properties are
        recorded when it is handed over. It is adaptive, since an innovation adds to its architecture. It is
        queryable: one network answers any weighting of metrics, choosing the process and agents to suit.
      </p>
      <p>
        As a neural network, the process network is the architecture. A
        selection is the input, and activates the part of the architecture it necessitates, so the active structure
        depends on the input, as in conditional computation. Each step is a unit, and its fit, trained on the
        step&rsquo;s own records, holds the unit&rsquo;s weights. The fit may itself be any learned function, from a
        regression to a conventional neural network. Values flow forward along the products. Where products meet they
        are merged, as a neuron sums its inputs, and each step extends them by its own value, as a neuron transforms
        the sum. With merging and extending as addition and multiplication this is the weighted sum, and with maximum
        and addition it gives elapsed time along the longest path, as in morphological neural networks.{' '}
        <span className="paper-todo">[Cite Ritter and Sussner 1996.]</span>
      </p>

      <h3>Definitions</h3>
      <p>
        <strong>Specification.</strong> The tree of options, each with its descriptors (the input space).
      </p>
      <p>
        <strong>Selection.</strong> The options chosen from the specification, with values for their descriptors (the
        input).
      </p>
      <p>
        <strong>Process network.</strong> Steps linked by the products passed between them (the architecture). A
        selection activates the steps it necessitates.
      </p>
      <p>
        <strong>Agent.</strong> Any qualified entity that can select itself for work (compare an expert in a mixture of
        experts).
      </p>
      <p>
        <strong>Tool.</strong> A generic input to a step, not made for the selection, that the step does not consume.
      </p>
      <p>
        <strong>Material.</strong> A generic input to a step, not made for the selection, that the step consumes.
      </p>
      <p>
        <strong>Context.</strong> Anything a record names that a fit can be conditioned on, such as the agent, tool,
        material or time (the conditioning variables).
      </p>
      <p>
        <strong>Record.</strong> One execution of a step, with its context and metrics (a training example).
      </p>
      <p>
        <strong>Trace.</strong> The records of every execution, across all deliveries (the training data).
      </p>
      <p>
        <strong>Fit.</strong> Each step&rsquo;s model from descriptors and context to a distribution of each metric,
        trained on its records (a unit&rsquo;s learned function).
      </p>
      <p>
        <strong>Accumulation.</strong> Values merged where products meet, and extended by each step along the path
        (forward propagation).
      </p>
      <p>
        <strong>Weighting.</strong> The priority a selecting party gives each metric, as shares of a total. Each metric
        is read relative to what is typical, so all share a scale, and the weighted sum ranks the options, lower better.
      </p>
      <p>
        <strong>Query.</strong> A selection plus a weighting of metrics (compare preference-conditioned inference). The
        response is forecasts, the active subgraph and the agents assigned.
      </p>
      <p>
        <strong>Innovation.</strong> A new option available to the network: a variant of a step, a tool, a material,
        or a skill newly acquired by an agent, whose recorded effect, net of the rest of the trace, improves a metric
        against its forecast (a change to the architecture, as a mutation in neuroevolution).
      </p>

      <h3>The query</h3>
      <p className="paper-todo">
        A specification and a weighting of metrics in; forecasts, process graph and resources out. Selection within
        a job, composition across the query (NOTES, The query; Further comparisons).
      </p>

      <h3>Scope</h3>
      <p className="paper-todo">Production as pursued outcomes delivered through process; what lies outside.</p>
    </>
  );
}
