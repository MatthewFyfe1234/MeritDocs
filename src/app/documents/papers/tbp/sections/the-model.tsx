import { Cite, Figure, M, Eq, Proposition } from '@/components/paper';
import { AttributedStepFigure, AttributionScatterFigure } from '../figures';

export function TheModel() {
  return (
    <>
      <h2>The model</h2>
      <p>
        The model records production against a shared definition of the work. A product has elements, such as a
        wall of a building, each with <em>descriptors</em>, such as its area, and each necessitates <em>steps</em> of the <em>process</em> that
        deliver it. Each execution
        of a step is recorded, with its <em>context</em>, such as who was involved, which <em>tools</em> were used and the time of
        day, and what was measured, such as the time taken. Those <em>records</em> form the <em>trace</em>. The descriptors and what is measured are related through the trace.
        Looking forward, it can be used to <em>forecast</em> the delivery of products not yet made
        for the given context of their production. Looking back, it can be used to measure the contribution of each
        part of the context, such as a worker or a tool.
      </p>
      <p>
        <em>Eligible</em> <em>agents</em> select their own work, so
        coordination arises from the trace rather than from instruction. The process, with its trace, is the medium
        of that coordination. Each execution adds to it, and the output it delivers makes the next step ready. A change to how a step is executed is
        recorded as a variant, and credited to its originator by its effect on the executions of those who adopt it.
      </p>

      <h3>Definitions</h3>
      <p>
        <strong>Specification.</strong> The desired state of a product, for a client or a production batch, as a set
        of nodes <M>{"N"}</M>, the elements of the product. A deviation of the product from that state calls for the
        steps that close it. Delivery closes the deviation from nothing, and maintenance closes deviations that arise
        over the product&rsquo;s life, so a single specification serves the whole lifecycle of a product, whether a
        building, a patient&rsquo;s health or a forest.
      </p>

      <p>
        <strong>Descriptor.</strong> An attribute of a node of the specification, either numerical, such as its area, or categorical, such
        as a grade of material. A node carries descriptors <M>{"D = (d_1, \\dots, d_k)"}</M>. Numerical descriptors
        scale the distribution of the metrics at the steps the node necessitates. Categorical descriptors select among
        distributions, each category having its own, without changing the steps.
      </p>
      <p>
        <strong>Process.</strong> The steps that deliver a product, written <M>{"N_s"}</M>, with a single step
        written <M>{"s"}</M>.
      </p>

      <p>
        <strong>Step.</strong> A unit of the process, defined by its output rather than its method, performed by an
        agent with tools and materials.
      </p>
      <p>
        <strong>Mapping.</strong> The association of each node of the specification with the steps it necessitates.
        A given node always necessitates the same steps. Write it as a map from nodes to sets of steps.
      </p>

      <Eq>{"\\mu : N \\to 2^{N_s}"}</Eq>

      <p>
        <strong>Metric.</strong> A quantity recorded at a step, such as the time taken. A step
        records <M>{"M = (m_1, \\dots, m_n)"}</M>, and the descriptors of the node that necessitates it scale those
        metrics.
      </p>
      <p>
        <strong>Output.</strong> The state of the product a step delivers, such as water at a target temperature in a
        required volume. Measures taken of it, such as the volume and temperature of water delivered, are metrics. The
        output of one step is received as an input by the steps that follow.
      </p>
      <p>
        <strong>Resource.</strong> An agent, tool or material drawn on by a step. Each carries metrics of its own,
        such as an agent&rsquo;s hours worked.
      </p>
      <p>
        <strong>Agent.</strong> A resource that performs steps, written <M>{"a"}</M>, whether a functional group, an
        individual or an autonomous system such as a generative AI. In this
        paper an agent is typically a worker. Where the agent is a functional group, attribution within it requires
        records at a finer grain.
      </p>
      <p>
        <strong>Tool.</strong> A resource that a step uses without consuming it, such as a kettle, written{' '}
        <M>{"g"}</M>.
      </p>
      <p>
        <strong>Material.</strong> A resource that a step consumes, such as water, written <M>{"w"}</M>.
      </p>
      <p>
        <strong>Record.</strong> One execution of a step, logged against time <M>{"t"}</M>. It ties the
        metrics <M>{"M"}</M> recorded at step <M>{"s"}</M>, under descriptor values <M>{"D"}</M>, to the
        materials <M>{"w"}</M>, tools <M>{"g"}</M> and agent <M>{"a"}</M> involved, in delivery instance <M>{"i"}</M>.
        Records carry, or link to, further attributes of the instance and of the resources, such as where and when
        the work was done or how an agent was trained. Where an input is the output of an earlier step, the record
        identifies it, linking the two records. A record captures what was delivered, independent of any
        agent&rsquo;s own account of it. Where capture is instrumented, a record holds the events within an execution as
        well as its totals.
      </p>
      <p>
        <strong>Trace.</strong> The accumulated set of records.
      </p>

      <Eq>{"\\tau = \\bigl\\{\\,(i,\\ s,\\ t,\\ D,\\ w,\\ g,\\ a,\\ M)\\,\\bigr\\}"}</Eq>

      <p>
        <strong>Forecast.</strong> The metrics to expect at a step, given the descriptor values of the next instance.
        It is initialised from heuristic rules and reconciled against records as they accumulate, becoming a learned
        distribution drawn from the trace, with <M>{"\\theta"}</M> the dependence of the metrics on the descriptors.
      </p>

      <Eq>{"M(s) \\,\\sim\\, \\mathcal{F}\\bigl(\\theta(D),\\ s\\bigr)"}</Eq>

      <p>
        An execution is evaluated against its forecast. The forecast is estimated jointly with the effects of the
        resources involved, so that each is read net of the others and the forecast is not confounded by who took
        which work, provided the descriptors capture what the choice of work depends on (Section 6). In its simplest, additive form, the deviation of an
        execution from its forecast decomposes into an agent effect, a tool effect, a material effect and noise.
      </p>

      <Eq>{"M - \\hat{M}(s, D) = \\alpha_a + \\beta_g + \\gamma_w + \\varepsilon"}</Eq>

      <p>
        <strong>Context.</strong> Anything the trace records that a forecast can be conditioned on, such as an agent,
        a tool, a material or the time of day, or an attribute of what a record names, such as how an agent was
        trained or a tool&rsquo;s age, alone or in combination, as a crew working together. A context enters the
        decomposition above as a further term <M>{"\\delta_h"}</M>, estimated jointly with the effects of the
        resources, so that each value <M>{"h"}</M> is compared net of the others and conditioned on the descriptor
        values.
      </p>

      <p>
        <strong>Score.</strong> A combination of items from an agent&rsquo;s records at a step, with explicit weights,
        used to evaluate and compare agents. It may be a single count, such as the number of executions of the step,
        or combine effects on several metrics and their spread. The score used for eligibility is held in the commons,
        and each party making a selection may apply its own.
      </p>
      <p>
        <strong>Weighting.</strong> The importance a selecting party gives each metric, as weights summing to one,
        written <M>{"\\omega"}</M>. It is applied to the forecast metrics, each read relative to what is typical so that
        all share a scale, to compare the resources or methods that could deliver a step.
      </p>
      <p>
        <strong>Eligibility.</strong> The agents permitted to select a step, those whose score at the step meets its
        threshold <M>{"\\lambda_s"}</M>.
      </p>

      <Eq>{"\\mathrm{Elig}(s) = \\{\\, a : \\mathrm{score}_a(s) \\geq \\lambda_s \\,\\}"}</Eq>

      <p>
        <strong>Innovation.</strong> A contribution that improves how steps are executed rather than executing
        them, such as revising the process or its terminology, improving documentation, introducing a method, tool or
        material, or improving another agent&rsquo;s execution. It is evaluated by its effect on subsequent executions
        and credited to whoever made it.
      </p>

      <h3>Attribution</h3>
      <p>
        The following generic example demonstrates the core dynamics of the method, for a specification with a
        single node that necessitates a single step, which delivers an output. A typical implementation would deliver many nodes of a specification
        over many steps. How specifications and processes are structured lies outside this paper and is addressed in
        the companion paper.
      </p>

      <Figure caption="One node of a specification, A, with its descriptors, and one step it necessitates, p1, with the context and metrics an execution records. The dashed line is the mapping, and the arrow the step's output.">
        <AttributedStepFigure resources={['worker', 'material']} />
      </Figure>

      <p>
        The time taken is understood as the time between the specification being conveyed and the output being
        delivered, and the material used as the difference between the quantity of material before the step is
        executed and the quantity after, and the quality rating is given to the output by whoever receives it.
      </p>

      <p>
        Over many executions by different workers, the records show how the distribution of each metric depends on the descriptors, scaling with
        the numerical ones and differing between the categories of the categorical ones. Figure 3 shows the
        relationship between a descriptor and a metric, for both numerical and categorical descriptors. That
        relationship, <M>{"\\theta"}</M>, provides
        the basis for the step&rsquo;s forecast <M>{"\\hat{M}(s, D)"}</M>.
      </p>
      <Figure caption="Executions of step p1, each a point of the quantity of A and the time taken. Left, 24 executions of grade 1, coloured by worker. The solid line is the fit to all of them, the forecast. Each worker's executions tend to lie above or below it, and the dashed line in their colour is the forecast offset by their mean difference from it, the worker's contribution. Right, the same executions with the same workers' executions of grade 2 added, as squares. Each grade has its own fit.">
        <AttributionScatterFigure />
      </Figure>
      <p>
        Each record is attributed to both a worker and the specified material, enabling both forecasting for, and
        evaluation of, each individual resource. Their contributions, <M>{"\\alpha_a"}</M> and{' '}
        <M>{"\\gamma_w"}</M>, can be separated provided each material is used by several workers, some of whom also
        use other materials. In an immature trace, with few records and few links, contributions cannot be reliably
        separated and forecasts rest on heuristic rules. In a mature trace, a new context joins records whose other contributions are
        already well estimated, so its own contribution can be established from few observations.
      </p>
      <p>
        A worker&rsquo;s score at the step combines their contribution to each metric, time, material and quality,
        with explicit weights, so that evaluation does not rest on a single metric. Rewarding a single metric draws
        effort away from what it omits <Cite id={['campbell1979', 'holmstrom1991', 'baker2002']} />, so combining
        metrics limits gaming and reflects a reality where one metric does not typically describe the desired
        outcome.
      </p>

      <h3>Separability</h3>
      <p className="paper-todo">
        State separability as a result with its assumptions: assignment not driven by unrecorded difficulty, additive
        (or log-additive) separability, records connecting workers and resources, stationarity. Name TBP's specific
        violations and their observable signatures: self-selection of work on unrecorded difficulty; choice of tools
        (better workers take the faster kettle or the better combine); eligibility thresholds supplying connectivity
        but also sorting by ability. The remedy is the allocated share, comparing chosen with allocated work.
      </p>
      <Proposition name="Separability">
        <p>
          The effects of agent, tool and material are separable where assignments connect them, which eligibility
          thresholds and movement across the commons supply (Section 4). It would be disconfirmed by effect estimates that
          do not converge as connectedness rises.
        </p>
      </Proposition>
      <p className="paper-todo">
        Telemetry: instrumented capture records events within an execution, not only a flat set of who and what was
        involved. A sequence such as overheating followed by tool failure tells a story that attributes the failure to
        the tool, or to how it was used, giving far stronger signals for separation, from few executions, than the
        flat record alone.
      </p>
      <h3>Selection</h3>
      <p>
        A party choosing a resource for a step reads the records for that resource, the client choosing an organisation, the worker choosing an employer and the work they take on, and
        the organisation choosing a worker, tool or material. A selecting party reads not only the expected
        metric but its spread, including the risk of delay or abandonment. At a fixed price for the work, it is a
        record that narrows this distribution that makes one agent preferable to another.
      </p>
      <p>
        Work at the step is offered against its forecast to the agents eligible for it. Eligibility rests on a
        worker&rsquo;s execution history at the step, meaning how often they have executed it and their past
        performance, combined in its score. Movement between organisations and
        teams with different equipment, which the commons encourages, connects agents with tools and materials. Eligible workers self-select. The work is not allocated, except that
        a share may be, which reveals any bias from choice (Section 6).
      </p>
      <p>
        The judgements that remain, such as certifying a worker, overriding a forecast or revising a mapping, are
        themselves recorded in the trace as attributable events, and are evaluated by their outcomes like any other
        contribution.
      </p>

      <h3>Process as a commons</h3>
      <p>
        The process, held in common by the parties recording against it, is the process commons. Its scope may be a
        team, an organisation, a group of organisations or an industry. Its natural limit is the operational domain, the
        operations afforded by the materials worked and bounded by the tools and agents that work them, since beyond
        it parties no longer execute the same steps.
      </p>
      <p>
        Within that scope, the trace for each step is pooled across every party executing it, and access to the
        pooled trace is conditional on contributing to it. Forecasting and the
        separation of effects improve with the number and variety of records, so both improve with scope. Below a
        sufficient scope, forecasts remain close to their heuristic starting point. The value of the
        commons increases with the number of parties, the network effect set out in Section 3.
      </p>
      <p>
        The commons fixes what each step must output and how it is measured, not the method by which it is
        performed, so no party within it can redefine what counts as good work. Methods are recorded as optional
        attributes of an execution, so a variant can be compared without being mandated.
      </p>
      <p>
        Ownership is not a property of the model, which applies whoever holds the trace, and the process belongs to
        no party, being held in common.
      </p>

      <h3>Innovation</h3>
      <p>
        A change to the process is recorded in the commons as a variant of the step, proposed by the worker who made
        it and credited to them. Executions that use
        the changed process are identified in the trace, so its gain is measured across every worker who adopts it,
        against the forecast that held before the change. The originator is credited with that gain over subsequent
        executions, diminishing as executions accumulate. A practice shared through the process therefore earns its
        originator credit measured across all its adopters, while one kept private improves only the originator&rsquo;s own executions and appears
        only as their own effect. Meanwhile the forecast tightens to the new level, so the improvement becomes part of
        what every execution is evaluated against, and selection reads an accurate forecast throughout. Other forms,
        such as introducing a method, tool or material, or training that improves another agent&rsquo;s execution, are
        credited in the same way, by their effect on subsequent executions.
      </p>
      <p>
        An adopter who does not declare a variant keeps its gain as their own effect, but that effect shows a break,
        coinciding with the recording of the variant, toward the profile of declared adopters. The record does not
        settle whether the practice was adopted or arrived at independently, but it raises the question, and the
        judgement that resolves it is recorded like any other. The undeclared gain also erodes, since the forecast
        tightens as declared adoption spreads. Between independent originators, priority goes to whichever variant
        was recorded first, which rewards declaring early.
      </p>
      <p className="paper-todo">
        Innovation figure (to be drawn, after which the later figure numbers in the text shift by one): an innovation event, subsequent executions better than the forecast that held before
        it, the shaded gain across adopters credited to the innovator, tapering over executions, while the forecast adjusts to the new level. In the style
        of Figure 2.
      </p>

      <h3>Applying the model</h3>
      <p>
        <strong>The estimator.</strong> Parallel equations for several metrics <Cite id="zellner1962" />, hierarchical
        models that place a new agent at the population level and update it as records accumulate, distributional
        models of spread, and neural networks for the dependence on descriptors all fit the decomposition, though
        attribution requires that the effects of agents, tools and materials remain explicit and interpretable.
      </p>
      <p>
        <strong>Reconciliation.</strong> The metrics carried by each resource must reconcile with the trace. Hours
        logged against steps must account for hours worked, and materials consumed across steps must balance against
        materials drawn. A discrepancy shows that the trace is incomplete or wrong, though not where. Whether capture
        is manual or instrumented, reconciliation detects inconsistent data and creates pressure to improve it. It
        does not detect data that is wrong but consistent. The same additional metrics also give further constraints
        for separating the effects of worker, tool and material.
      </p>
      <p>
        <strong>Selection.</strong> How competing selections are resolved, whether first come first served or by
        auction, is set in deployment, as are the allocated share, the thresholds and the weights of the score. Thresholds for harder work may be
        reached on easier work, such as a number of executions or a sum of descriptor values, and may require
        supervision. Every worker eligible for hard work then has records on easier work, which helps separate the
        effect of the worker from the difficulty of the instance. The
        supervisor who certifies a worker past a threshold may be compensated in part from the subsequent outcomes of
        those they certify.
      </p>
      <p>
        <strong>Pay.</strong> Under piece rates the record prices each execution directly, while under time rates it
        sets the rate itself, through grading, progression or bonus. The record also allows risk to be allocated
        between the parties. Work whose forecast is narrow can be taken at a fixed price, with the agent keeping the
        gain from executing faster, while work whose forecast is wide can remain on time rates, with the risk held by
        the organisation. Crediting innovation allows compensation in two streams, one for executing steps and one
        for innovation, and the rate at which the innovation stream diminishes is set in deployment.
      </p>

    </>
  );
}
