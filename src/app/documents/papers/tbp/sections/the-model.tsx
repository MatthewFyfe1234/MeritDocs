import { Example, Figure, M, Eq } from '@/components/paper';
import { AttributedStepFigure, InnovationFigure, KettleAttributionFigure, KettleForecastFigure, PartyPrioritiesFigure, PooledPrioritiesFigure, RequestFigure } from '../figures';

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
        The definitions follow the model&rsquo;s stages, each drawing only on those before it: the domain, given
        before any production; the request; the derivation of its process; the records; forecasting and attribution; delivery; and change.
      </p>

      <h4>Domain</h4>
      <p>
        <strong>Step <M>{"(s)"}</M>.</strong> The smallest unit of work the model forecasts. It has a name indicative of
        the activity undertaken, draws on products from other steps or from outside the process, and may pass a product on. It requires
        qualifications <M>{"\\mathrm{Qual}_c(s)"}</M> of its context <M>{"c"}</M> to be eligible to execute it, such as
        an agent&rsquo;s licence, a tool&rsquo;s function, a material&rsquo;s certificate or a time within working
        hours. Some are requirements of the process, such as a registered gas engineer to fit a boiler, and others are
        set by a party using it, such as an organisation&rsquo;s working hours.
      </p>
      <p>
        <strong>Process space <M>{"(G)"}</M>.</strong> An acyclic directed graph that breaks delivery down into its
        possible steps. Each arc carries the product of one step to another, determining their precedence.
        Write it <M>{"G = (N_s, A_p)"}</M>: <M>{"N_s"}</M> the steps and <M>{"A_p"}</M> the products.
      </p>
      <p>
        <strong>Metric <M>{"(m)"}</M>.</strong> A recorded property applicable across the process space&rsquo;s steps
        and products, and the agents, materials and tools they use, written <M>{"m"}</M>, its value
        written <M>{"y"}</M>, and the metrics written <M>{"N_m"}</M>. It is either numerical or categorical, such as
        time, the energy or material used, or a clinical outcome.
      </p>
      <p>
        <strong>Product.</strong> Something made or worked on for the need, either delivered by a unit of work,
        or supplied to it from outside the process. Products that leave the
        process fulfil the need. Each product is carried
        by an arc <M>{"e \\in A_p"}</M> from the step that delivers it to each step that requires it. A product may
        have metrics, such as the time concrete takes to set before the step it reaches can begin.
      </p>
      <p>
        <strong>Option space <M>{"(T)"}</M>.</strong> A rooted tree that breaks down all that can be delivered into
        its possible options, each a part, a feature or a condition of what lies above it. Its root is the deliverable
        as a whole. The root and the options are its nodes. Write
        it <M>{"T"}</M>, with <M>{"N"}</M> its nodes, a single one written <M>{"x"}</M>. Descriptors are specified for
        each node.
      </p>
      <p>
        A node is also a product where a step makes it and passes it on. An option that only routes the work (a body
        region or a structural material) decides which teams and steps follow.
      </p>
      <p>
        <strong>Descriptor <M>{"(d)"}</M>.</strong> An attribute attached to a node of the option space, either
        numerical or categorical. A node <M>{"x"}</M>&rsquo;s descriptors are
        written <M>{"D_x = (d_1, \\dots, d_k)"}</M>; on an instance each may take a value. A descriptor may be derived
        from others.
      </p>
      <p>
        <strong>Mapping <M>{"(\\mu)"}</M>.</strong> A deterministic association of each node of the option space with
        the steps in the process space it necessitates, so a given node always necessitates the same steps. A step may
        be necessitated by more than one node, so the steps of different nodes may overlap. Write it as a
        map <M>{"\\mu : N \\to 2^{N_s}"}</M>, from the nodes to the sets of steps they necessitate.
      </p>

      <Eq>{"\\mu : N \\to 2^{N_s}"}</Eq>

      <p>
        <strong>Agent <M>{"(a)"}</M>.</strong> Any entity, such as a person, a crew or an autonomous system, that can
        select itself for work and performs steps using tools and materials, written <M>{"a"}</M>.
      </p>
      <p>
        <strong>Tool <M>{"(g)"}</M>.</strong> A generic input, not made for the need, that provides a function a step
        requires, such as equipment, software, a vehicle, or a consumable like sandpaper or a face mask,
        written <M>{"g"}</M>.
      </p>
      <p>
        <strong>Material <M>{"(w)"}</M>.</strong> A generic input, not made for the need, that its steps apply to or
        embody in the product, such as timber, a fastener, paint or a dose of a drug, written <M>{"w"}</M>. Its type is
        recorded as context, and its quantity is a metric, with a minimum derivable from the descriptors and waste
        typically expected in the steps that require it.
      </p>

      <h4>Request</h4>
      <p>
        <strong>Need <M>{"(\\hat{T})"}</M>.</strong> What a project is to deliver: a forest <M>{"\\hat{T}"}</M> of
        instances of the option space. Each tree is one unit of the product, to be made or remedied, each node below its
        root instanced any number of times (none included), but only under an instance of its parent. Each instance <M>{"\\hat{x}"}</M> of a node <M>{"x"}</M> has its own descriptor values.
      </p>
      <p>
        <strong>Risk level <M>{"(r)"}</M>.</strong> The level at which a party&rsquo;s forecasts are read,
        written <M>{"r"}</M>, <M>{"1 - r"}</M> being the tolerated risk of a worse outcome.
      </p>
      <p>
        <strong>Priorities <M>{"(\\pi)"}</M>.</strong> The importance a party gives each metric, as shares of a total.
        Write <M>{"\\pi_m"}</M> for the share given to metric <M>{"m"}</M>.
      </p>
      <p>
        <strong>Request.</strong> A need with a risk level and a set of priorities. The response is the forecasts, the
        executable and its contracts, offered to the eligible agents.
      </p>

      <h4>Derivation</h4>
      <p>
        <strong>Executable <M>{"(G_{\\hat{T}})"}</M>.</strong> The project&rsquo;s process, its steps and their order,
        derived from the need through the mapping. Each distinct node instanced in <M>{"\\hat{T}"}</M> necessitates its
        steps through the mapping, and together these are the project&rsquo;s steps <M>{"N_{\\hat{T}}"}</M>. Each step
        appears once and is executed as many times as the instances of its nodes, or their descriptor values, require,
        such as a dose at each interval a course sets.
      </p>

      <h4>Records</h4>
      <p>
        <strong>Trace <M>{"(\\tau)"}</M>.</strong> An accumulating set of records, written <M>{"\\tau"}</M>, committed as
        agents execute the steps of projects. Each record is one metric&rsquo;s value at one execution of a step. It ties
        a project <M>{"i"}</M>, the step <M>{"s"}</M> executed in it at <M>{"t"}</M> and place <M>{"\\ell"}</M>, the
        materials <M>{"w"}</M> and tools <M>{"g"}</M> drawn on and the agents <M>{"a"}</M> that executed it, to one
        metric <M>{"m"}</M> and its value <M>{"y"}</M>. Beyond the project, step, metric and value, any field may go
        unrecorded. A partial record is useful in proportion to what it holds.
      </p>

      <Eq>{"\\tau = \\bigl\\{\\,(i,\\ s,\\ t,\\ \\ell,\\ w,\\ g,\\ a,\\ m,\\ y)\\,\\bigr\\}"}</Eq>

      <p>
        <strong>Context <M>{"(c)"}</M>.</strong> Anything, beyond the descriptors the need specifies, that a fit can be
        conditioned on, such as an agent, a test result or the weather, written <M>{"c"}</M>. A context naming a single agent, tool or material is
        written by its symbol in place of <M>{"c"}</M>, such as <M>{"a"}</M>, <M>{"g"}</M> or <M>{"w"}</M>.
      </p>

      <h4>Forecasting</h4>
      <p>
        <strong>Fit.</strong> For each metric of a step or of a product it delivers, a function from the
        descriptors stated to bear on the metric and the metrics of the products the step draws on to the metric&rsquo;s
        distribution. It is initialised from a heuristic and refined on the step&rsquo;s records matching a context.
      </p>
      <p>
        <strong>Forecast <M>{"(\\hat{y}_m(s, D))"}</M>.</strong> A metric&rsquo;s predicted value at a step, its fit read at the risk
        level <M>{"r"}</M>, written <M>{"\\hat{y}_m(s, D)"}</M>. The fit is read at its <M>{"r"}</M>-percentile <M>{"Q_r"}</M>,
        with <M>{"Q_{1-r}"}</M> read instead for a metric where more is better. A categorical metric is forecast as its
        distribution over its categories, read as the probability of each, and has no percentile.
      </p>

      <h4>Delivery</h4>
      <p className="paper-todo">
        <strong>Eligibility <M>{"(\\mathrm{Elig})"}</M>.</strong> Whether a context may take part in a step&rsquo;s
        work, resting first on the qualifications the step requires of it and then on its experience or performance, set through
        criteria. A criterion admits a context where its experience or its performance lies in a set of admissible
        values. It is set on a node and applies at each step the node necessitates in a project whose need instances it.
        In the simplest case, an agent is eligible for a step if it meets the qualifications and its executions of the
        step, <M>{"n_a(s)"}</M>, reach a floor <M>{"\\lambda_s"}</M>. A criterion on performance may instead combine the
        agent&rsquo;s effects on several metrics by priorities.
      </p>

      <Eq>{"\\mathrm{Elig}(s) = \\{\\, a : a \\text{ meets } \\mathrm{Qual}_a(s),\\ n_a(s) \\geq \\lambda_s \\,\\}"}</Eq>

      <p className="paper-todo">
        <strong>Contract.</strong> The work at a step, offered to every eligible agent and binding on whichever
        self-selects it. It comprises the products the step draws on and delivers, its qualifications and its forecasts,
        read at <M>{"r"}</M> over the eligible agents, which stand as agreed.
      </p>
      <p>
        <strong>Project.</strong> Agents applying the process derived from a given need, using tools and materials, to
        bring a product from an initial state to a desired state. That process and context, bundled into contracts,
        produce records in execution, which drive the forecasts of contracts on future projects.
      </p>

      <h4>Change</h4>
      <p className="paper-todo">
        <strong>Innovation.</strong> A change to how work is done that affects metrics recorded in the trace, such as
        revising the process, introducing a technique, tool or material, or training another agent. It is credited to
        whoever made it, by its effect on subsequent executions.
      </p>

      <h3>Request creation</h3>
      <p>
        Production begins with a request (Figure 3). Its need is defined directly by the client, or by the
        organisation that produces or commissions the work, and calls for the steps that deliver it<span className="paper-todo">, drawn here for illustration only</span>. Its priorities may
        be set by the same party, though other parties will often have priorities of their own (Section 4.6).
      </p>
      <Example>
      <Figure caption="A request for a round of tea: the need for four cups of black tea, two of them whitened with dairy milk, with its priorities (left), and the steps the need calls for (right), each mapped from its node along the dashed line. Arrows pass each step's output to the next. Faded parts are in the option space but not asked for. Values are illustrative.">
        <RequestFigure />
      </Figure>
      </Example>

      <h3>Recording</h3>
      <p>
        The rest of this section follows a single step of the process (Figure 4). Each execution of the step leaves a record, which ties its metrics to its context and to
        the descriptors of the node that necessitates it. It links to the records of the steps whose outputs it
        drew on. Together the records form the trace, which can be read forward, to
        forecast work to come, and back, to measure what each part of the context contributed.
      </p>
      <Figure caption="One step of the round in Figure 3. The node cup, instanced four times, with its descriptor, necessitates the step Fill and Boil Kettle along the dashed line. The step's record names the worker, kettle and water involved and when, beside the step's metrics. Its output, hot water, has metrics of its own and passes to Brew.">
        <AttributedStepFigure
          node="Cup"
          step="Fill and Boil Kettle"
          descriptors={['kind of tea']}
          resources={['worker', 'kettle', 'water']}
          context={['timestamp']}
          metrics={['time taken', 'energy used', 'water drawn']}
          output="Hot Water"
          outputMetrics={['volume', 'temperature']}
        />
      </Figure>

      <h3>Forecasting</h3>
      <p>
        Over many executions, the records show how each metric varies with the need, scaling with the number of
        instances and the numerical descriptors and differing between the categories of the categorical ones (Figure 5). That
        relationship, the fit, gives the step&rsquo;s
        forecast <M>{"\\hat{y}_m(s, D)"}</M> for a new need, as a range as well as an expected value, so risk is learned
        along with rates. With few records, forecasts rest on heuristic rules, and they sharpen as records
        accumulate.
      </p>
      <Figure caption="Rounds of tea, each a point of the number of cups and the time taken to fill and boil the kettle (left). Time scales with the number of cups, the instances of the cup. The kettle has two settings, 80°C for green tea and 100°C for black, so the kind of tea is a categorical descriptor, and each setting has its own fit, the line the expected time and the scatter about it the spread. The forecast for a request of four cups at 100°C (right) is that spread, read at its expected time and at the risk level r = 0.8. Values are illustrative.">
        <KettleForecastFigure />
      </Figure>

      <h3>Attribution</h3>
      <p>
        An execution&rsquo;s metrics are evaluated against the forecast for the empty context, estimated jointly
        with the effects of each context involved, to avoid confounding, provided the descriptors capture what the choice of work depends on. In its simplest, additive form, the deviation of an
        execution from its forecast on each metric <M>{"m"}</M> decomposes into an agent effect, a tool effect, a
        material effect and noise. Beyond the additive form, how a joint effect is divided is a stated convention.
      </p>

      <Eq>{"y_m - \\hat{y}_m(s, D) = \\alpha_{a,m} + \\beta_{g,m} + \\gamma_{w,m} + \\varepsilon_m"}</Eq>

      <p>
        Part of the spread about a forecast is due to context. The key to separating it is sufficient mixing of
        contexts, each sharing executions with the others, directly or through a chain of others. This is
        achievable in a mature trace, with many records, though in some cases it may need intervention. Where
        contexts are well mixed, a new context joins records whose other contributions are already well estimated,
        so its own can be estimated from few observations.{' '}
        Criteria help too, as an agent admitted to more demanding work brings records from
        the work it did before, which help separate its effect from the demands of the work.
      </p>
      <p>
        Where capture is instrumented, a record also holds signals over the course of an execution, which can point to
        a cause. A tool that overheats before it fails points to the tool, or to how it was used, from far
        fewer executions than totals alone would need.
      </p>
      <p>
        Take an office kitchen with two workers and two kettles, one of 3 kW and one of 2 kW. Figure 6 reads the same
        rounds by worker and by kettle. The worker&rsquo;s effect is in how much water they draw. An overfill takes
        longer to boil and wastes energy, while an underfill leaves the volume short and calls for a second boil,
        recorded against the same round. A worker who reliably draws close to the volume required is credited with the
        energy and time they save. The kettle&rsquo;s effect is in the
        time it takes to heat a given volume.
      </p>
      <Figure caption="Sixteen rounds of tea, each a point, all to the same target temperature. Each worker makes rounds of two to five cups, once with each kettle. The same points are coloured by worker (left) and by kettle (right), with time taken above and water drawn below. The solid line is the forecast from the number of cups, and each dashed line is the forecast scaled by the effect of that worker or kettle. Values are illustrative.">
        <KettleAttributionFigure />
      </Figure>
      <p>
        Where staff use whichever kettle is free, every worker has records with every kettle, so the effect of each can
        be separated. Where each person keeps their own kettle, the two cannot be told apart. Once the kettles&rsquo;
        effects are well estimated, a new member of staff is placed within ten or so rounds. Tap water is colder in
        winter, so the same round takes longer and uses more energy in January. Read by month, from the timestamp,
        the season is estimated net of worker and kettle, so no worker is penalised for it.
      </p>

      <h3>Alignment</h3>
      <p className="paper-todo">
        Each party weighs the forecast metrics of the options open to it by its own priorities. In the simplest form,
        party <M>{"p"}</M> values option <M>{"o"}</M> at step <M>{"s"}</M> by the sum of its forecast
        metrics, each scaled by its priority <M>{"\\pi_{p,m}"}</M> and read relative to what is
        typical, <M>{"\\bar{y}_m"}</M>, lower being better. For a metric where more is better, such as the temperature
        of the tea, the ratio is inverted.
      </p>
      <Eq>{"V_p(o) = \\sum_m \\pi_{p,m}\\, \\frac{\\hat{y}_m(s, D, o)}{\\bar{y}_m}"}</Eq>
      <p className="paper-todo">
        Where cost is among the metrics, the ratio of two priorities is the price of one metric in the other, so a
        party that weighs time at <M>{"\\pi_{p,t}"}</M> and cost at <M>{"\\pi_{p,c}"}</M> would pay
        up to <M>{"(\\pi_{p,t} / \\pi_{p,c})(\\bar{y}_c / \\bar{y}_t)"}</M> for each unit of time saved. If cost
        carries twice the priority of time, saving a tenth of the typical time is worth a twentieth of the typical cost.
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
        priorities may be resolved into one set, each party&rsquo;s value scaled by its
        say <M>{"\\lambda_p"}</M>, the says summing to one and following, for instance, each party&rsquo;s exposure
        to the outcome, and the option of lowest resolved value chosen (Figure 8).
      </p>
      <Eq>{"V(o) = \\sum_p \\lambda_p V_p(o)"}</Eq>
      <p className="paper-todo">
        The options may be narrowed to those no party would exchange for
        another, leaving the parties to choose among them, or the parties may bargain. The model records the
        priorities and the outcomes, so what each party gave up can be read whichever is used. Summed across clients, priorities set which agents
        and methods are in demand, as developed in the companion paper.
      </p>
      <p className="paper-todo">
        In the kitchen, the drinker wants tea soon, hot and of the right strength, and prioritises time and temperature,
        as in Figure 3. The maker wants little effort and few interruptions, and would rather make one large round
        than several small ones, and fill the kettle to the top than measure it. Whoever pays for the electricity
        prioritises energy. An overfill suits the maker, costs the payer and slows the drinker&rsquo;s tea. In an office
        the difference is settled informally, by a rota or by taking turns. In a caf&eacute; it is settled by price,
        as the customer pays more for faster service. The same records serve both.
      </p>
      <Figure caption="The priorities of the three parties to a round of tea, over the same metrics. Each party&rsquo;s shares sum to one. Values are illustrative.">
        <PartyPrioritiesFigure />
      </Figure>
      <Figure caption="The priorities of Figure 7 resolved into one set, each party given an equal say: each party&rsquo;s shares are scaled by a third and summed, and each bar shows what each party contributes. The resolved shares sum to one.">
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
        Within the commons, any party can see where improvement can be made, in its own work or beyond it. In turn,
        changes that are made are visible, so parties can see their benefits, and every innovation can be credited to
        its originator&rsquo;s record, shown in a toolmaker&rsquo;s sales, a worker&rsquo;s pay or a
        regulator&rsquo;s track record.
      </p>
      <p>
        Executions that use an innovation are identified in the trace, so its gain is measured across every adopter.
        The gain is shared among the originator, the adopter and the adopter&rsquo;s organisation, the
        originator&rsquo;s share diminishing as executions accumulate, while the forecast moves to the new level, so the gain becomes part of what every
        execution is evaluated against.
      </p>
      <p className="paper-todo">
        In the kitchen, a worker who starts filling the kettle by the cup markings boils only the water the round
        needs, and their rounds come in under the forecast for time. Recorded in the commons, the change is
        visible to every kitchen that shares the process. Each that adopts it saves on every round, and its
        originator shares in those savings, in every kitchen that takes it up.      </p>
      <Figure caption="Time per round in the kitchens that adopt filling by the cup markings. After the innovation, rounds fall below the forecast that held before, and the forecast moves down to the new level. The gain between the two is shared. The adopter gains while the forecast lags, the originator's part tapers as rounds accumulate, and the organisation keeps the rest, which passes to the client through price where steps are priced. Values are illustrative.">
        <InnovationFigure />
      </Figure>

      <h3>Applying the model</h3>
      <p>
        <strong>The fit</strong> of the forecast and the effects can use any method that sufficiently separates the
        effect of each context, a neural network among them. A new agent&rsquo;s effect can start at the average and
        move as its records accumulate, and the spread can be fitted as well as the expected value.
      </p>
      <p>
        <strong>Reconciliation</strong> checks the trace against the metrics each context carries of its own. An
        agent&rsquo;s hours worked should approximate the hours of the executions it is recorded at, and the materials
        consumed across steps should approximate the fall in each material&rsquo;s stock. A discrepancy shows that the
        trace is incomplete or wrong, though not necessarily where. The use of a material at a step often has a
        minimum derivable from the descriptors, as the water boiled for a round of tea is at least what fills its
        cups, and use below it suggests a record is wrong. The totals also help the fit, since what is recorded at each
        step should add up to what each context recorded overall.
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
        is settled when several eligible agents self-select it, the allocated share, the criteria for eligibility, how the parties&rsquo; priorities are combined, and the rate at which an innovation&rsquo;s
        credit diminishes. How records are captured and the system implemented are left open, as is the choice of
        fit.
      </p>

    </>
  );
}
