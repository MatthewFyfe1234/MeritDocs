import { Cite, Example, Figure, M, Eq } from '@/components/paper';
import { AttributedStepFigure, KettleAttributionFigure, KettleForecastFigure, PartyPrioritiesFigure, PooledPrioritiesFigure, RequestFigure } from '../figures';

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
        <em>Eligible</em> <em>agents</em> self-select their work, so
        coordination arises from the trace rather than from instruction. The process, with its trace, is the medium
        of that coordination. Each execution adds to it, and the output it delivers makes the next step ready. A change to how a step is executed is
        recorded as a variant, and credited to its originator by its effect on the executions of those who adopt it.
      </p>

      <h3>Definitions</h3>
      <p className="paper-todo">
        <strong>Option space.</strong> Everything that can be asked for, as a set of nodes <M>{"N"}</M>, the possible
        elements of a product.
      </p>

      <p>
        <strong>Descriptor.</strong> An attribute of a node of the option space, either numerical, such as its area, or categorical, such
        as a grade of material. A node carries descriptors <M>{"D = (d_1, \\dots, d_k)"}</M>. Numerical descriptors
        scale the distribution of the metrics at the steps the node necessitates. Categorical descriptors select among
        distributions, each category having its own, without changing the steps.
      </p>
      <p>
        <strong>Process space.</strong> The steps that can deliver those options, written <M>{"N_s"}</M>, with a single
        step written <M>{"s"}</M>.
      </p>

      <p>
        <strong>Step.</strong> A unit of the process space, defined by its output rather than its method, performed by an
        agent with tools and materials.
      </p>
      <p>
        <strong>Mapping.</strong> The association of each node of the option space with the steps it necessitates.
        A given node always necessitates the same steps. Write it as a map from nodes to sets of steps.
      </p>

      <Eq>{"\\mu : N \\to 2^{N_s}"}</Eq>

      <p>
        <strong>Need.</strong> The desired state of a product, for a client or a production batch, as nodes of the
        option space with values for their descriptors. A deviation of the product from that state calls for the
        steps that close it. Delivery closes the deviation from nothing, and maintenance closes deviations that arise
        over the product&rsquo;s life, so a single need serves the whole lifecycle of a product, whether a
        building, a patient&rsquo;s health or a forest.
      </p>
      <p>
        <strong>Process.</strong> The part of the process space that a need calls for, obtained through the
        mapping.
      </p>

      <p>
        <strong>Metric.</strong> A quantity recorded at a step, such as the time taken. A step
        records <M>{"M = (m_1, \\dots, m_n)"}</M>, and the descriptors of the node that necessitates it scale those
        metrics.
      </p>
      <p>
        <strong>Priorities.</strong> The importance a party gives each metric, as shares of a total,
        written <M>{"\\omega"}</M>. Applied to the forecast metrics, each read relative to what is typical so that
        all share a scale, they compare the resources or methods that could deliver a step.
      </p>
      <p className="paper-todo">
        <strong>Request.</strong> A need plus a set of priorities (a query in SNN).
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
        <strong>Record.</strong> One execution of a step, logged against time <M>{"t"}</M> and
        location <M>{"\\ell"}</M>. It ties the
        metrics <M>{"M"}</M> recorded at step <M>{"s"}</M>, under descriptor values <M>{"D"}</M>, to the
        materials <M>{"w"}</M>, tools <M>{"g"}</M> and agent <M>{"a"}</M> involved, in delivery instance <M>{"i"}</M>.
        Records carry, or link to, further attributes of the instance and of the resources, such as how an agent
        was trained. Where an input is the output of an earlier step, the record
        identifies it, linking the two records. A record captures what was delivered, independent of any
        agent&rsquo;s own account of it. Where capture is instrumented, a record holds the events within an execution as
        well as its totals. <span className="paper-todo">Judgements, such as certifying a worker, overriding a
        forecast or revising a mapping, are recorded as attributable events, and evaluated by their outcomes like any
        other contribution.</span>
      </p>
      <p>
        <strong>Trace.</strong> The accumulated set of records.
      </p>

      <Eq>{"\\tau = \\bigl\\{\\,(i,\\ s,\\ t,\\ \\ell,\\ D,\\ w,\\ g,\\ a,\\ M)\\,\\bigr\\}"}</Eq>

      <p>
        <strong>Forecast.</strong> The metrics to expect at a step, given the descriptor values of the next instance.
        It is initialised from heuristic rules and reconciled against records as they accumulate, becoming a learned
        distribution drawn from the trace, with <M>{"\\theta"}</M> the weights of the descriptors.
      </p>

      <Eq>{"M(s) \\,\\sim\\, \\mathcal{F}\\bigl(\\theta(D),\\ s\\bigr)"}</Eq>

      <p>
        <strong>Weight.</strong> The effect of a descriptor on a metric at a step, learned from the trace,
        written <M>{"\\theta"}</M>.
      </p>

      <p>
        An execution is evaluated against its forecast. The forecast is estimated jointly with the effects of the
        resources involved, so that each is read net of the others and the forecast is not confounded by who took
        which work, provided the descriptors capture what the choice of work depends on <Cite id="dranove2003" />. In its simplest, additive form, the deviation of an
        execution from its forecast on each metric <M>{"k"}</M> decomposes into an agent effect, a tool effect, a
        material effect and noise.
      </p>

      <Eq>{"M_k - \\hat{M}_k(s, D) = \\alpha_{a,k} + \\beta_{g,k} + \\gamma_{w,k} + \\varepsilon_k"}</Eq>

      <p>
        <strong>Context.</strong> Anything, beyond the descriptors the need specifies, that a forecast can be
        conditioned on. Primary context is what a record names: the agent, tool and material involved, and when and
        where it was recorded. Secondary context is any data associated with what a record names, whether on the trace
        or held elsewhere, such as an agent&rsquo;s training, certification or experience, the version of an
        autonomous agent, a tool&rsquo;s age or maintenance, a material&rsquo;s supplier or batch, a team&rsquo;s
        size, the conditions where the work was done, such as the weather, or the output of a preceding step and who
        delivered it. Either may be used alone, in combination, as a crew working together, or as a set, such as the
        agents eligible for a step, a record matching a set where it names any member. Not all context need be
        recorded each time, but the richer it is, the better the forecast. A context enters the
        decomposition above as a further term <M>{"\\delta_h"}</M>, estimated jointly with the effects of the
        resources, so that each value <M>{"h"}</M> is compared net of the others and conditioned on the descriptor
        values.
      </p>

      <p>
        <strong>Score.</strong> A combination of items from an agent&rsquo;s records at a step, with explicit priorities,
        used to evaluate and compare agents. It may be a single count, such as the number of executions of the step,
        or combine effects on several metrics and their spread. The score used for eligibility is held in the commons,
        and each party making a selection may apply its own.
      </p>
      <p>
        <strong>Eligibility.</strong> The agents permitted to self-select a step, those whose score at the step meets its
        threshold <M>{"\\lambda_s"}</M>. <span className="paper-todo">It rests also on what an agent holds before the
        trace bears on it, such as a qualification brought from outside, which the model takes as given: the steps an
        agent&rsquo;s qualifications admit it to are written <M>{"\\mathrm{Qual}(a)"}</M>.</span>{' '}
        <span className="paper-todo">Work at the step is offered to them against its
        forecast, and binds whichever self-selects it.</span>
      </p>

      <Eq>{"\\mathrm{Elig}(s) = \\{\\, a : s \\in \\mathrm{Qual}(a),\\ \\mathrm{score}_a(s) \\geq \\lambda_s \\,\\}"}</Eq>

      <p>
        <strong>Innovation.</strong> A contribution that improves how steps are executed rather than executing
        them, such as revising the process or its terminology, improving documentation, introducing a method, tool or
        material, or improving another agent&rsquo;s execution. It is evaluated by its effect on subsequent executions
        and credited to whoever made it.
      </p>

      <h3>Request creation</h3>
      <p>
        Production begins with a request (Figure 2). Its need is defined directly by the client, or by the
        organisation that produces or commissions the work, and calls for the steps that deliver it<span className="paper-todo">, drawn here for illustration only</span>. Its priorities may
        be set by the same party, though other parties will often have priorities of their own (Section 4.6).
      </p>
      <Example>
      <Figure caption="A request for a round of tea. Someone asks for four cups, two of them with milk, and wants them soon, so puts time above energy, left. The need calls for the steps on the right, each level with the node it is mapped from along the dashed line, and the milk adds a step of its own. Arrows pass each step's output to the next. Faded parts are in the option space but not asked for. Numbers are illustrative.">
        <RequestFigure />
      </Figure>
      </Example>

      <h3>Recording</h3>
      <p>
        The rest of this section follows a single step of the process (Figure 3). Each execution of the step leaves a record, which ties its metrics to its context and to
        the descriptors of the node that necessitates it. It links to the records of the steps whose outputs it
        received. Together the records form the trace, which can be read forward, to
        forecast work to come, and back, to measure what each part of the context contributed.
      </p>
      <Figure caption="One step of the round in Figure 2. The node hot water, with its descriptors, necessitates the step Fill and Boil Kettle along the dashed line. The step's record names the worker, kettle and water involved and when, beside the step's metrics. Its output, hot water, has metrics of its own and passes to Brew.">
        <AttributedStepFigure
          node="Hot Water"
          step="Fill and Boil Kettle"
          descriptors={['number of cups', 'target temperature']}
          resources={['worker', 'kettle', 'water']}
          context={['timestamp']}
          metrics={['time taken', 'energy used', 'water drawn']}
          output="Hot Water"
          outputMetrics={['volume', 'temperature']}
        />
      </Figure>

      <h3>Forecasting</h3>
      <p className="paper-todo">
        Over many executions, the records show how each metric varies with the descriptors, scaling with the numerical
        ones and differing between the categories of the categorical ones (Figure 4). That
        relationship, <M>{"\\theta"}</M>, gives the step&rsquo;s
        forecast <M>{"\\hat{M}(s, D)"}</M> for a new need, as a range as well as an expected value, so risk is learned
        along with rates. With few records, forecasts rest on heuristic rules, and they sharpen as records
        accumulate.
      </p>
      <Figure caption="Rounds of tea, each a point of the number of cups and the time taken to fill and boil the kettle. Time scales with the number of cups, a numerical descriptor. The kettle has two settings, 80°C for green tea and 100°C for black, so target temperature acts as a categorical descriptor, and each setting has its own fit. The line is the expected time and the scatter about it the spread. Values are illustrative.">
        <KettleForecastFigure />
      </Figure>

      <h3>Attribution</h3>
      <p>
        Part of the spread about a forecast is due to context, and can be attributed to it
        where contexts occur in different combinations. In an immature trace, with few records and few links, contributions cannot be reliably
        separated. In a mature trace, a new context joins records whose other contributions are
        already well estimated, so its own contribution can be established from few observations.{' '}
        <span className="paper-todo">Criteria help too: an agent admitted to more demanding work has records from
        the work it did before, which helps separate its effect from the demands of the work.</span>
      </p>
      <p className="paper-todo">
        Where capture is instrumented, a record also holds the order of events within an execution, which can show a
        cause directly. For example, a tool that overheats before it fails points to the tool, or to how it was used, from far
        fewer executions than totals alone would need.
      </p>
      <p>
        Take an office kitchen with two workers and two kettles, one of 3 kW and one of 2 kW. Figure 5 reads the same
        rounds by worker and by kettle. The worker&rsquo;s effect is in how much water they draw. An overfill takes
        longer to boil and wastes energy, while an underfill leaves the volume short and calls for a second boil,
        recorded against the same round. A worker who reliably draws close to the volume required is credited with the
        energy and time they save. The kettle&rsquo;s effect is in the
        time it takes to heat a given volume.
      </p>
      <Figure caption="Sixteen rounds of tea, each a point, all to the same target temperature. Each worker makes rounds of two to five cups, once with each kettle. The same points are coloured by worker, left, and by kettle, right. The solid line is the forecast from the number of cups, and each dashed line is the forecast scaled by the effect of that worker or kettle. Time taken, above, differs by both. Water drawn, below, differs by worker and hardly at all by kettle. Values are illustrative.">
        <KettleAttributionFigure />
      </Figure>
      <p>
        Where staff use whichever kettle is free, every worker has records with every kettle, so the effect of each can
        be separated. Where each person keeps their own kettle, the two cannot be told apart. Once the kettles&rsquo;
        effects are well estimated, a new member of staff is placed within a few rounds. Tap water is colder in
        winter, so the same round takes longer and uses more energy in January. Read by month, from the timestamp,
        the season is estimated net of worker and kettle, so no worker is penalised for it.
      </p>

      <h3>Alignment</h3>
      <p className="paper-todo">
        Each party weighs the forecast metrics of the options open to it by its own priorities. In the simplest form,
        party <M>{"p"}</M> values option <M>{"o"}</M> at step <M>{"s"}</M> by the weighted sum of its forecast
        metrics, each read relative to what is typical, <M>{"\\bar{m}_k"}</M>, lower being better. For a metric
        where more is better, such as the temperature of the tea, the ratio is inverted.
      </p>
      <Eq>{"V_p(o) = \\sum_k \\omega_{p,k}\\, \\frac{\\hat{m}_k(s, D, o)}{\\bar{m}_k}"}</Eq>
      <p className="paper-todo">
        Where cost is among the metrics, the ratio of two weights is the price of one metric in the other, so a party
        that weighs time at <M>{"\\omega_{p,t}"}</M> and cost at <M>{"\\omega_{p,c}"}</M> would pay
        up to <M>{"(\\omega_{p,t} / \\omega_{p,c})(\\bar{m}_c / \\bar{m}_t)"}</M> for each unit of time saved. If cost
        carries twice the share of time, saving a tenth of the typical time is worth a twentieth of the typical cost.
        A price can therefore settle a difference between two parties&rsquo; priorities, and the prices agreed show
        the rates they hold in practice. Other
        forms are possible within a party: weighing spread as well as the expected value, so that a party may be
        averse to risk, or ranking some metrics before any trade among the rest. A metric no party weighs has no
        effect on any choice, even when recorded. Gaming, improving the record without improving what a party values,
        is then possible only where the record departs from what was delivered, or where something a party values is
        not recorded. What falls on others is not priced
        by any party&rsquo;s priorities, and is left to bounds, limits on a metric that no party&rsquo;s priorities can
        trade away, which constrain the options rather than weigh them.
      </p>
      <p className="paper-todo">
        Between parties, the priorities differ, and they may be combined in several ways. Work may go
        ahead where it is acceptable to each party, with price as a transfer between them. The parties&rsquo;
        priorities may be pooled into one weighting, each party&rsquo;s value weighted by its
        say <M>{"\\lambda_p"}</M>, the says summing to one, and the option of lowest pooled value chosen (Figure 7).
      </p>
      <Eq>{"V(o) = \\sum_p \\lambda_p V_p(o)"}</Eq>
      <p className="paper-todo">
        The options may be narrowed to those no party would exchange for
        another, leaving the parties to choose among them, or the parties may bargain. The model records the
        priorities and the outcomes, so what each party gave up can be read whichever is used. Summed across clients, priorities set which agents
        and methods are in demand, as developed in the companion paper.
      </p>
      <p className="paper-todo">
        In the kitchen, the drinker wants tea soon, hot and of the right strength, and weighs time and temperature,
        as in Figure 2. The maker wants little effort and few interruptions, and would rather make one large round
        than several small ones, and fill the kettle to the top than measure it. Whoever pays for the electricity
        weighs energy. An overfill suits the maker, costs the payer and slows the drinker&rsquo;s tea. In an office
        the difference is settled informally, by a rota or by taking turns. In a caf&eacute; it is settled by price,
        as the customer pays more for faster service. The same records serve both.
      </p>
      <Figure caption="The priorities of the three parties to a round of tea, over the same metrics. The drinker weighs how soon the tea comes and how hot it is, the maker their own time, and whoever pays for the electricity mostly energy. Numbers are illustrative.">
        <PartyPrioritiesFigure />
      </Figure>
      <Figure caption="The priorities of Figure 6 pooled into one weighting, each party given an equal say: each party&rsquo;s shares are weighted by a third and summed, and each bar shows what each party contributes. The pooled shares sum to one.">
        <PooledPrioritiesFigure />
      </Figure>

      <h3>Process as a commons</h3>
      <p>
        The process space, held in common by the parties recording against it, is the process commons. Its scope may be a
        team, an organisation, a group of organisations or an industry. Its natural limit is the operational domain, the
        operations afforded by the materials worked and bounded by the tools and agents that work them, since beyond
        it parties no longer execute the same steps.
      </p>
      <p>
        Within that scope, the trace for each step is pooled across every party executing it, and access to the
        pooled trace is conditional on contributing to it<span className="paper-todo">, for every party, the client
        included</span>. Forecasting and the
        separation of effects improve with the number and variety of records, so both improve with scope. Below a
        sufficient scope, forecasts remain close to their heuristic starting point. The value of the
        commons increases with the number of parties, the network effect set out in Section 8.2.
      </p>
      <p>
        The commons fixes what each step must output and how it is measured, not the method by which it is
        performed, so no party within it can redefine what counts as good work. Methods are recorded as optional
        attributes of an execution, so a variant can be compared without being mandated.
      </p>
      <p>
        The process space belongs to no party, being held in common.
      </p>

      <h3>Crediting innovation</h3>
      <p>
        A change to the process is recorded in the commons as a variant of the step, proposed by the worker who made
        it and credited to them. Executions that use
        the changed process are identified in the trace, so its gain is measured across every worker who adopts it,{' '}
        <span className="paper-todo">against executions without it over the same period.</span> The originator is credited with that gain over subsequent
        executions, diminishing as executions accumulate.{' '}<span className="paper-todo">Training is credited in the
        same way: it is recorded as context of the agent, so a trainer is credited with the measured gain in the
        executions of those they train.</span> Meanwhile the forecast tightens to the new level, so the improvement becomes part of
        what every execution is evaluated against, and selection reads an accurate forecast throughout.{' '}
        <span className="paper-todo">The adoption of separate innovations is staggered, in time or across groups of
        workers, sufficiently that the effect of each can be evaluated.</span>
      </p>
      <p className="paper-todo">
        In the kitchen, a worker who starts filling by the cup markings draws less water, and their rounds come in
        better than the forecast. Recorded as a change to the process, filling by the markings is identified in the
        rounds of every worker who adopts it, and its originator is credited with the energy and time it saves
        across those rounds. A kettle maker whose model heats faster sees the same comparison in the records for the
        kettle.
      </p>
      <p className="paper-todo">
        Innovation figure (to be drawn, after which the later figure numbers in the text shift by one): an innovation event, subsequent executions better than the forecast that held before
        it, the shaded gain across adopters credited to the innovator, tapering over executions, while the forecast adjusts to the new level. In the style
        of Figure 3.
      </p>

      <h3>Applying the model</h3>
      <p>
        <strong>The fit</strong> of the forecast and the effects can use any method that sufficiently separates the
        effect of each context, a neural network among them. A new agent&rsquo;s effect can start at the average and
        move as its records accumulate, and the spread can be fitted as well as the expected value.
      </p>
      <p>
        <strong>Reconciliation</strong> checks the trace against the metrics each resource carries of its own. An
        agent&rsquo;s hours worked should approximate the hours of the executions it is recorded at, and the materials
        consumed across steps should approximate the fall in each material&rsquo;s stock. A discrepancy shows that the
        trace is incomplete or wrong, though not necessarily where. The use of a material at a step often has a
        minimum derivable from the descriptors, as the water boiled for a round of tea is at least what fills its
        cups, and use below it suggests a record is wrong. The totals also help the fit, since what is recorded at each
        step should add up to what each resource recorded overall.
      </p>
      <p>
        <strong>Meeting a criterion</strong> an agent does not yet meet can be done through work under supervision or
        in a pair, recorded like any other execution, so the trace shows how agents perform before they are admitted,
        and the criterion can be adjusted to suit. Shadowing, and experience from another job or from before the
        trace, deliver nothing at the step, and enter as experience credited from outside the trace. A new tool or
        material is admitted in the same way, on trial executions under supervision, or on an inspection or
        certificate brought from outside. Acting as a trainer may have criteria of its own, usually stricter than for
        the work itself.
      </p>

      <h3>Scope</h3>
      <p className="paper-todo">
        The model applies to any step that repeats, and to any metric its records carry. It formalises a single step:
        how needs and processes are structured, and how steps combine, are left to the companion paper. Governance is
        outside it too: who holds the commons, who owns the trace, and how the levers are set. The levers are how work
        is settled when several eligible agents self-select it, the allocated share, the thresholds and the priorities
        of the score, how the parties&rsquo; priorities are combined, and the rate at which an innovation&rsquo;s
        credit diminishes. How records are captured and the system implemented are left open, as is the choice of
        fit.
      </p>

    </>
  );
}
