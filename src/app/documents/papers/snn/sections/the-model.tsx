import { Cite, Eq, Figure, M } from '@/components/paper';
import { ContractFigure, DiffusionFigure, QueryFigure, StepForecastFigure } from '../figures';
import { Learning } from './learning';

export function TheModel() {
  return (
    <>
      <h2>The model</h2>
      <p>
        At the core of the model is a neural network that takes as input a <em>need</em> (what a project is to
        deliver), defined within an <em>option space</em> (a tree of all that the domain can deliver, broken down
        into parts, features and conditions), and outputs <em>forecasts</em> of its delivery, from which the model
        orchestrates it (which steps, by whom, when and on what contracts). Its <em>weights</em> (the effects
        learned at each step) are compositions by <em>context</em> (anything beyond the need that a forecast can be
        conditioned on), so a forecast can be read whole or broken down into the effects of each context.
      </p>
      <p>
        The network is white box. Its structure represents a real process of named steps, so every unit is a <em>step</em> and
        every weight is the effect of a <em>descriptor</em><span className="paper-todo"> or of a product drawn on</span>. It is trained
        incidentally, by the records that work leaves for its own purposes, and throughout its use, from a start seeded
        by hand. It learns locally, each unit from its own records, because each step&rsquo;s metrics are
        recorded against it. It is adaptive, since an <em>innovation</em> adds to its architecture. It is
        queryable: one network answers any set of <em>priorities</em>, choosing the process and <em>agents</em> to
        suit.
      </p>
      <p>
        As a neural network, the <em>process space</em> is the architecture. A
        need is the input, and activates the part of the architecture it necessitates, so the active structure
        depends on the input, as in conditional computation. Each step is a unit, and its <em>fit</em>, trained on the
        step&rsquo;s own records, holds the unit&rsquo;s weights. The fit may itself be any learned function, from a
        regression to a conventional neural network. Values flow forward along the products<span className="paper-todo">, and the weights on a
        product&rsquo;s metrics join the fits of the steps it passes between, so the steps form one network rather
        than a set of separate fits</span>. Where products meet they
        are merged, as a neuron sums its inputs, and each step extends them by its own value, as a neuron transforms
        the sum. With merging and extending as addition and multiplication this is the weighted sum, and with maximum
        and addition it gives elapsed time along the longest path, as in morphological neural networks.{' '}
        <span className="paper-todo">[Cite Ritter and Sussner 1996.] In the terms of the general framework of
        parallel distributed processing <Cite id="rumelhart1986" />, the process space is the pattern of
        connectivity, merging and extending are the propagation and activation rules, each step&rsquo;s fit is the
        learning rule and the stream of queries is the environment.</span>
      </p>
      <p className="paper-todo">
        Agents act on the network from outside. At each step the agent is an input to the fit, is chosen by
        its forecasts under the priorities, and carries out the step, so the unit&rsquo;s true output is recorded and no
        error has to be passed back to it. Agents also find what matters in the work and add it as a new option or
        descriptor. What a conventional network does internally, by back propagation, is done here by the agents,
        through the records their work leaves. The process space, with its <em>trace</em>, is the medium through which the
        agents coordinate.
      </p>

      <h3>Definitions</h3>
      <p>
        The definitions follow the model&rsquo;s stages, each drawing only on those
        before it: the domain, given before any project; the query; the derivation of its executable; the records;
        learning and forecasting; delivery; and change.
      </p>
      <p>
        Throughout, the given objects and the need are taken finite, and the trace is finite at any point.
      </p>

      <h4>Domain</h4>
      <p>
        <strong>Step <M>{"(s)"}</M></strong> (a unit)<strong>.</strong> The
        smallest unit of work the model forecasts, written <M>{"s"}</M>. It has a name indicative of the activity
        undertaken, draws on products from other steps or from outside the process, and may deliver products. It requires
        qualifications <M>{"\\mathrm{Qual}_c(s)"}</M> of its context <M>{"c"}</M> to be eligible to execute it, such as
        an agent&rsquo;s skillset<span className="paper-todo"> or availability</span>, a tool&rsquo;s function, a material&rsquo;s certificate or a time within working
        hours.
      </p>
      <p>
        <strong>Process space <M>{"(G)"}</M></strong> (the pattern
        of connectivity)<strong>.</strong> An acyclic directed graph that breaks delivery down into its possible steps.
        Each arc carries the product of one step to another, determining their precedence.{' '}
        Write it <M>{"G = (N_s, A_p)"}</M>: <M>{"N_s"}</M> the
        steps and <M>{"A_p"}</M> the products.
      </p>
      <div className="paper-todo">
        <Eq gloss="The process space is a graph of steps and the products passed between them.">{"G = (N_s,\\ A_p)"}</Eq>
      </div>
      <p>
        Each arc <M>{"e"}</M> runs from its
        source <M>{"\\mathrm{src}(e)"}</M> to its
        target<span className="paper-todo"> <M>{"\\mathrm{tgt}(e)"}</M></span>, with the
        terminal <M>{"\\star"}</M> as the source or target of a product supplied
        from outside the process or leaving it. A product required by several steps has an arc to each.
      </p>
      <div className="paper-todo">
        <Eq gloss="Each arc has a source and a target, either possibly outside the process.">{"\\mathrm{src},\\ \\mathrm{tgt} : A_p \\to N_s \\cup \\{\\star\\}"}</Eq>
      </div>
      <p>
        <strong>Metric <M>{"(m)"}</M>.</strong> A recorded <span className="paper-todo">or derived </span>property applicable
        across the process space&rsquo;s steps and products, and the agents, materials and tools they use,
        written <M>{"m"}</M>, its value written <M>{"y"}</M>, and the metrics
        written <M>{"N_m"}</M>. It is either numerical or categorical, such as time, the
        energy or material used, or a clinical outcome.
      </p>
      <p>
        <strong>Job <M>{"(j)"}</M>.</strong> A
        group of steps that define one skillset, such as a trade&rsquo;s or a role&rsquo;s.{' '}
        Write <M>{"N_j"}</M> for the jobs, a single one
        written <M>{"j"}</M>. Steps are assigned to jobs by a
        grouping <M>{"J : N_s \\to N_j"}</M>.
      </p>
      <div className="paper-todo">
        <Eq gloss="Every step belongs to exactly one job.">{"J : N_s \\to N_j"}</Eq>
      </div>
      <p>
        <strong>Product.</strong> Something made or worked on for the need, either delivered by
        a unit of work, whether a step, a job or the whole process, or supplied to it from outside the process<span className="paper-todo">, where it
        may stand only for the wait before work can begin</span>. Many
        products serve only the next step within the same job, and others cross a job boundary to serve steps in other
        jobs. Products that leave the process fulfil the need, each at once the output of its step, its job and the
        whole process. Each product is carried by an
        arc <M>{"e \\in A_p"}</M> from the step that delivers it to each step that
        requires it. A product may have metrics, such as the time concrete takes to set before the step it reaches can
        begin. Write <M>{"P(s)"}</M> for the metrics of the products a step <M>{"s"}</M> draws on.
      </p>
      <p>
        <strong>Option space <M>{"(T)"}</M></strong> (the input space)<strong>.</strong> A rooted tree that breaks down all that can be delivered into its possible
        options, each a part, a feature or a condition of what lies above it. Its root is the deliverable as a whole.
        The root and the options are its nodes. Write
        it <M>{"T = (N, A)"}</M>:{' '}
        <M>{"N"}</M> the nodes, a single one
        written <M>{"x"}</M>, and <span className="paper-todo"><M>{"A"}</M></span> the
        parent-child relations. Descriptors are specified for each node.
      </p>

      <div className="paper-todo">
        <Eq gloss="The option space is a tree of nodes (the deliverable, its parts, features and conditions) joined by parent-child relations.">{"T = (N,\\ A)"}</Eq>
      </div>

      <p>
        A node is also a product where a step makes it and passes it on, so every product made in the process is
        delivered by one job&rsquo;s skillset, though it may also complete a team&rsquo;s work or the project&rsquo;s.
        An option that only routes the work (a body region or a structural material) decides which teams and steps
        follow.
      </p>
      <p>
        <strong>Descriptor <M>{"(d)"}</M>.</strong> An
        attribute attached to a node of the option space, either numerical or categorical. A
        node <M>{"x"}</M>&rsquo;s descriptors are
        written <M>{"D_x = (d_1, \\dots, d_k)"}</M>; on an instance each may take a
        value. A descriptor may be derived from others.
      </p>
      <p>
        <strong>Mapping <M>{"(\\mu)"}</M>.</strong> A deterministic association of
        each node of the option space with the steps in the process space it necessitates, so a given
        node always necessitates the same steps. A step may be necessitated by more than one node, so the steps of
        different nodes may overlap. Write it as a
        map <M>{"\\mu : N \\to 2^{N_s}"}</M>, from the nodes to the sets
        of steps they necessitate.
      </p>
      <div className="paper-todo">
        <Eq gloss="Each node of the option space necessitates a set of steps.">{"\\mu : N \\to 2^{N_s}"}</Eq>
      </div>
      <p>
        <strong>Agent <M>{"(a)"}</M>.</strong> Any entity, such as a person, a crew
        or an autonomous system, that can select itself for work and performs steps using tools and materials,
        written <M>{"a"}</M>.
      </p>
      <p>
        <strong>Tool <M>{"(g)"}</M>.</strong> A generic input, not made for the
        need, that provides a function a step requires, such as equipment, software, a vehicle, or a consumable like
        sandpaper or a face mask, written <M>{"g"}</M>.
      </p>
      <p>
        <strong>Material <M>{"(w)"}</M>.</strong> A generic input, not made for the
        need, that a node may require, applied or embodied by its steps, such as timber, a fastener, paint or a dose of
        a drug, written <M>{"w"}</M>. Its type is specified with the product and recorded as context, and its quantity
        is a metric, with a minimum derivable from the node&rsquo;s descriptors and waste typically expected in the steps that require it.
      </p>

      <h4>Query</h4>
      <p>
        <strong>Need <M>{"(\\hat{T})"}</M></strong> (an input
        pattern)<strong>.</strong> What a project is to deliver: a forest <M>{"\\hat{T}"}</M> of
        instances of the option space. Each tree is one unit of the product, to be made or remedied, each node below
        its root instanced any number of times (none included), but only under an instance of its parent. Each
        instance <M>{"\\hat{x}"}</M> of a node <M>{"x"}</M> has its own descriptor values.
      </p>
      <p>
        <strong>Risk level <M>{"(r)"}</M>.</strong> The level at which a party&rsquo;s forecasts are read,
        written <M>{"r"}</M>, <M>{"1 - r"}</M> being the tolerated risk of a worse outcome, 0.5, the middle value, unless set.
      </p>
      <p>
        <strong>Priorities <M>{"(\\pi)"}</M></strong> (a preference vector)<strong>.</strong> The importance a party gives each metric, as shares of a total.
        Write<span className="paper-todo"> <M>{"\\pi_m"}</M></span> for the share given to metric <M>{"m"}</M>.
      </p>
      <div className="paper-todo">
        <Eq gloss="Each metric is given a share, and the shares sum to one.">{"\\pi = \\bigl\\{\\, (m,\\ \\pi_m) : m \\in N_m \\,\\bigr\\}, \\quad \\sum\\nolimits_{m \\in N_m} \\pi_m = 1"}</Eq>
      </div>
      <p>
        <strong>Query<span className="paper-todo"> <M>{"(q)"}</M></span>.</strong> A
        need with a risk level and a set of priorities, written<span className="paper-todo"> <M>{"q = (\\hat{T}, r, \\pi)"}</M></span>.
        The response is the forecasts, the executable and its contracts, offered to the eligible agents.
      </p>

      <h4>Derivation</h4>
      <p>
        <strong>Executable<span className="paper-todo"> <M>{"(G_{\\hat{T}})"}</M></span></strong> (the activated
        subnetwork)<strong>.</strong> The project&rsquo;s process, its steps and their order, derived from the need through
        the mapping. Each distinct node instanced
        in <M>{"\\hat{T}"}</M> necessitates its steps through the mapping, and
        together these are the project&rsquo;s steps <M>{"N_{\\hat{T}}"}</M>. Each step appears once and is executed as
        many times as the instances of its nodes, or their descriptor values, require, such as a dose at each interval a
        course sets.
      </p>
      <div className="paper-todo">
        <Eq gloss="A project's steps are those its node instances necessitate, each appearing once.">{"N_{\\hat{T}} = \\bigcup\\nolimits_{\\hat{x} \\in \\hat{T}} \\mu(x)"}</Eq>
      </div>
      <p>
        Write <M>{"u \\rightsquigarrow v"}</M> where a path of the process space
        leads from <M>{"u"}</M> to <M>{"v"}</M>,
        a step or the terminal, and any steps between them lie outside the project and in the job
        of <M>{"v"}</M>. A product thus leaves a job only from the step that makes
        it, and a path through another job&rsquo;s skipped step, such as a route the project does not take, orders
        nothing. A step that follows one its job skips receives what the skipped step would have received, in place of
        what it would have made. Write <M>{"e \\rightsquigarrow v"}</M> where such a
        path begins with product <M>{"e"}</M>. The
        executable<span className="paper-todo"> <M>{"G_{\\hat{T}}"}</M></span> orders the project&rsquo;s steps by these
        paths, and its products, <M>{"A_{\\hat{T}}"}</M>, are those its steps make
        and those from outside the process that reach them.
      </p>
      <div className="paper-todo">
        <Eq gloss="The executable orders the project's steps wherever such a path leads from one to the other.">{"G_{\\hat{T}} = \\bigl(N_{\\hat{T}},\\ \\bigl\\{\\, (u, v) \\in N_{\\hat{T}}^2 : u \\rightsquigarrow v \\,\\bigr\\}\\bigr)"}</Eq>
        <Eq gloss="A project's products are those its steps make and those from outside the process that reach its steps.">{"A_{\\hat{T}} = \\bigl\\{\\, e \\in A_p : \\mathrm{src}(e) \\in N_{\\hat{T}} \\ \\lor\\ \\bigl(\\mathrm{src}(e) = \\star \\land \\exists\\, v \\in N_{\\hat{T}} : e \\rightsquigarrow v\\bigr) \\,\\bigr\\}"}</Eq>
      </div>
      <p>
        <strong>Extension <M>{"(\\hat{T}')"}</M>.</strong> The need can grow
        during execution, to some <M>{"\\hat{T}' \\supseteq \\hat{T}"}</M>, still
        a need, and the project&rsquo;s steps to <M>{"N_{\\hat{T}'} \\supseteq N_{\\hat{T}}"}</M>,
        derived from it as before, while a further instance of a node already instanced adds its descriptor values
        at that node&rsquo;s steps. Write <M>{"\\hat{T}_t"}</M> for the need as it
        stands at a point in time <M>{"t"}</M>.
      </p>

      <h4>Records</h4>
      <p>
        <strong>Trace <M>{"(\\tau)"}</M></strong> (the training
        data)<strong>.</strong> An accumulating set of records,
        written <M>{"\\tau"}</M>, committed as agents execute the steps of
        projects. Each record is <span className="paper-todo">a value of one metric at a step. A product&rsquo;s delivery
        is recorded likewise, naming the product, at the time it was claimed. A record</span> ties a
        project <M>{"i"}</M>, the step <M>{"s"}</M> executed in it<span className="paper-todo"> at
        place <M>{"\\ell"}</M>, the time <M>{"t"}</M> it was recorded</span>,
        the materials <M>{"w"}</M> and tools <M>{"g"}</M> drawn
        on and the agents <M>{"a"}</M> that executed it, to one metric <M>{"m"}</M> and
        its value <M>{"y"}</M>. Beyond the project, step, metric and value, any field may go unrecorded,
        written <M>{"\\bot"}</M>, as distinct from an empty set of tools or
        materials, which records that none were used. A partial record is useful in proportion to what it holds.
      </p>
      <div className="paper-todo">
        <Eq gloss="Each record holds one metric's value at a step in a project, and whichever of the time, place, materials, tools and agents were recorded.">{"\\tau = \\bigl\\{\\,(i,\\ s,\\ t,\\ \\ell,\\ w,\\ g,\\ a,\\ m,\\ y)\\,\\bigr\\}"}</Eq>
      </div>
      <p>
        <strong>Context <M>{"(c)"}</M>.</strong> Anything, beyond the
        descriptors the need specifies, that a fit can be conditioned on, written <M>{"c"}</M>. Primary context is
        anything the trace records, and in a live project, the part recorded at steps already executed is its control
        context. Secondary context is any data associated with
        what a record names, whether on the trace or held elsewhere, such as an agent&rsquo;s training, certification
        or experience, the version of an autonomous agent, a tool&rsquo;s age or maintenance, a material&rsquo;s
        supplier or batch, a team&rsquo;s size, the conditions where the work was done, such as the weather, or who
        delivered a product drawn on. A context typically combines parts, such as an agent holding a certificate at a
        given time of day. It may also be a set, such as the agents eligible for a job, which a record matches where it
        names any member. The empty
        context, written<span className="paper-todo"> <M>{"c_0"}</M></span>, conditions on nothing, so every
        record counts. A context naming a single agent, tool or material is written by
        its symbol in place of <M>{"c"}</M>, such as <M>{"a"}</M>, <M>{"g"}</M> or <M>{"w"}</M>.
      </p>
      <p>
        <strong>Exposure <M>{"(n_c)"}</M>.</strong> The extent of the trace&rsquo;s records that name a
        context <M>{"c"}</M>, such as an agent&rsquo;s experience or a tool&rsquo;s wear, over a set of steps, such as all
        those a tool is used in, or a single step <M>{"s"}</M>. It is measured in <span className="paper-todo">a count of executions, </span>a metric&rsquo;s recorded values
        or <span className="paper-todo">a </span>descriptor&rsquo;s values, as appropriate. Exposure
        gained outside the trace, such as a hired tool&rsquo;s prior wear or an agent&rsquo;s experience in a previous role, may be
        credited by hand. At a step <M>{"s"}</M>, its extent in the
        trace is written <M>{"n_c^{\\tau}(s)"}</M>, what is credited <M>{"\\tilde{n}_c(s)"}</M>, and the two
        together <M>{"n_c(s)"}</M>, and <M>{"n_{c,d}(s)"}</M> where it is measured in a descriptor <M>{"d"}</M>.
      </p>
      <div>
        <Eq gloss="Exposure to a step is its extent in the trace plus any credited by hand.">{"n_c(s) = n_c^{\\tau}(s) + \\tilde{n}_c(s)"}</Eq>
      </div>
      <p>
        Measured in a descriptor <M>{"d"}</M>, the extent in the trace sums the descriptor&rsquo;s values on the
        instances that necessitate the step, over the projects <M>{"I"}</M> whose records at the step
        name <M>{"c"}</M>, written <M>{"I_c(s)"}</M>, each instance counted once.
      </p>
      <div>
        <Eq gloss="Exposure measured in a descriptor sums its values on the instances that necessitated the step, over the projects whose records there name the context.">{"n_{c,d}^{\\tau}(s) = \\sum\\nolimits_{i \\in I_c(s)} \\ \\sum\\nolimits_{\\hat{x} \\in \\hat{T}_i : s \\in \\mu(x),\\, d \\in D_x} d(\\hat{x})"}</Eq>
      </div>

      <h4>Learning and forecasting</h4>
      <p>
        <strong>Fit <M>{"(\\mathrm{fit}(R))"}</M>.</strong> For each metric
        of a step or of a product it delivers, a function from the descriptors stated to bear on the metric and the
        metrics of the products the step draws on to the metric&rsquo;s distribution. It is initialised from a heuristic
        and refined on the step&rsquo;s records matching a context, those of
        the projects<span className="paper-todo"> <M>{"I_c(s, m)"}</M></span>. Each record gives a
        point<span className="paper-todo"> <M>{"(D(s, i'),\\ P(s, i'),\\ y_m(s, i'))"}</M></span>, the values in project <M>{"i'"}</M> of the descriptors, the
        metrics drawn on and the metric itself. Together these points
        are <M>{"R"}</M>, and <M>{"\\mathrm{fit}(R)"}</M> is
        a fit over them of <M>{"\\mathcal{F}_m"}</M> and the
        weights <M>{"\\theta"}</M> within it.
      </p>
      <div className="paper-todo">
        <Eq gloss="A step's fit for a metric is trained on the points its matching records give.">{"R = \\bigl\\{\\, (D(s, i'),\\ P(s, i'),\\ y_m(s, i')) : i' \\in I_c(s, m) \\,\\bigr\\}"}</Eq>
      </div>
      <p>
        Circumstances may call for the empty context, or for any part or combination of parts of <M>{"c"}</M>,
        weighted by what its records tell.
      </p>
      <p>
        <strong>Weight <M>{"(\\theta)"}</M></strong> (a connection
        weight)<strong>.</strong> The effect on a metric at a step of a descriptor bearing on it, or a metric of a product
        it draws on, learned in its fit. A weight on a numerical value scales the metric, and on a
        categorical one separates it. Weights on a product&rsquo;s metrics join one step to another.
      </p>
      <p>
        <strong>Forecast <M>{"(\\mathrm{forecast}(s, m, r, c))"}</M></strong> (the
        output)<strong>.</strong>{' '}
        A metric&rsquo;s predicted value at a step or of a product, its fit read at the risk level <M>{"r"}</M>, and for the whole by
        accumulation. The value <M>{"y_m(s)"}</M> of a metric <M>{"m"}</M> at a step <M>{"s"}</M> is distributed as
        its fit gives it, and so is the value <M>{"y_m(e)"}</M> of a metric of a product carried on an
        arc <M>{"e"}</M>.
      </p>
      <div className="paper-todo">
        <Eq gloss="A metric's value at a step follows a distribution shaped by the descriptors and the metrics of the products it draws on, and conditioned on a context.">{"y_m(s) \\,\\sim\\, \\mathcal{F}_m\\bigl(\\theta(D, P),\\ s,\\ c\\bigr)"}</Eq>
        <Eq gloss="A product's metric follows a distribution of its own.">{"y_m(e) \\,\\sim\\, \\mathcal{F}_m\\bigl(\\theta(D, P),\\ e,\\ c\\bigr)"}</Eq>
      </div>
      <p className="paper-todo">
        For a step <M>{"s"}</M>, and likewise for a product <M>{"e"}</M>, the fit is evaluated at the
        values <M>{"D(s, i)"}</M> of the descriptors bearing on the metric, from any instance of the need of
        project <M>{"i"}</M>, and at the values <M>{"P(s, i)"}</M>, forecast in planning and recorded once the steps
        delivering them are complete, a product taking those of the step that delivers it. It is read at
        its <M>{"r"}</M>-percentile <M>{"Q_r"}</M>, with <M>{"Q_{1-r}"}</M> read instead for a metric where more is better.
      </p>
      <div className="paper-todo">
        <Eq gloss={<>The forecast for a metric is the <M>{"r"}</M>-percentile of the step&rsquo;s fit, evaluated at the project&rsquo;s values.</>}>{"\\mathrm{forecast}(s, m, r, c) = Q_r\\bigl(\\, \\mathrm{fit}(R)(D(s, i),\\ P(s, i)) \\,\\bigr)"}</Eq>
      </div>
      <p>
        A step necessitated by several instances has one forecast in a project, drawing on all their values, their
        count included, and its value <M>{"y_m(s, i)"}</M> combining its records there. A categorical metric is forecast as its distribution over its categories, read as the
        probability of each, and has no percentile.
      </p>
      <p>
        <strong>Accumulation <M>{"(X_m)"}</M></strong> (forward
        propagation)<strong>.</strong>{' '}
        A numerical metric&rsquo;s values accumulate across the project&rsquo;s process in two ways.
        In both, each step&rsquo;s value is distributed given the values of the products it draws on, so the whole is carried
        through the network as a distribution, as by sampling forward, and read at the risk level on the whole. Both
        are written <M>{"X_m"}</M>, the first taking sets of steps and products, the second a step or product, with the
        set it runs within as a superscript.
      </p>
      <p>
        The first is a total, written <M>{"X_m(S, E)"}</M>, summing the values over any set <M>{"S"}</M> of the
        project&rsquo;s steps and <M>{"E"}</M> of its products, such as a job&rsquo;s or the project&rsquo;s, each product
        by one of its arcs, so one carried to several steps counts once.
      </p>
      <div className="paper-todo">
        <Eq gloss="A total sums the values of any set of steps and products.">{"X_m(S, E) = \\sum\\nolimits_{s \\in S} y_m(s) + \\sum\\nolimits_{e \\in E} y_m(e)"}</Eq>
      </div>
      <p>
        The second runs along the paths within any set <M>{"S"}</M> of the project&rsquo;s steps (all of them by
        default), such as those between two steps, each with or without its own value, the products a step passes on
        counting either way. It uses a pair of operators chosen to
        suit the purpose: <M>{"\\otimes_m"}</M> extends a value along a path,
        and <M>{"\\oplus_m"}</M> merges the values that converge at the step.<span className="paper-todo"> For elapsed
        time, <M>{"\\otimes_m"}</M> is the sum and <M>{"\\oplus_m"}</M> the maximum, while a yield may multiply along
        a path and a capacity take the minimum.</span> Each has an identity, for where there is
        nothing to extend by or merge, such as a product with no value for the metric. The model takes a job&rsquo;s steps to be performed one at a time, which bears
        on metrics such as elapsed time, ordering any two the process leaves
        unordered by any one ordering of all the project&rsquo;s steps consistent with the process<span className="paper-todo">,
        such as the one performed or one chosen to shorten the project</span>, the values
        accumulated differing with the choice. The steps of <M>{"v"}</M>&rsquo;s job ordered before it are
        written <M>{"\\mathrm{ord}(v)"}</M>. A product leaving the process extends its source&rsquo;s value into the terminal <M>{"\\star"}</M>, where the project&rsquo;s value, <M>{"X_m(\\star)"}</M>,
        accumulates. A step that passes nothing on, such as tidying a workstation, also extends
        its value into <M>{"\\star"}</M>. A product&rsquo;s accumulated value is that accumulated through its source step, or the identity
        where its source lies outside <M>{"S"}</M>, extended by its own.
      </p>
      <div className="paper-todo">
        <Eq gloss="A product's accumulated value is that accumulated through its source step, or the identity where its source lies outside the set, extended by the product's own.">{"X_m^S(e) = \\begin{cases} X_m^S(\\mathrm{src}(e)) \\otimes_m y_m(e) & \\mathrm{src}(e) \\in S \\\\ y_m(e) & \\text{otherwise} \\end{cases}"}</Eq>
      </div>
      <p>
        The value accumulated through step <M>{"v"}</M>, written <M>{"X_m^S(v)"}</M>, or <M>{"X_m(v)"}</M> where <M>{"S"}</M> is
        all the project&rsquo;s steps, merges the accumulated values of the products that reach it, and
        includes <M>{"v"}</M>&rsquo;s own. Up to <M>{"v"}</M>&rsquo;s start, the value is the merge alone,
        without <M>{"v"}</M>&rsquo;s own.
      </p>
      <div className="paper-todo">
        <Eq gloss="A metric's value accumulated through a step merges the values of the products reaching it, and extends them by the step's own value.">{"X_m^S(v) = \\Bigl(\\, \\bigoplus\\nolimits_{m}\\ \\bigl\\{\\, X_m^S(e) : e \\rightsquigarrow v \\,\\bigr\\} \\Bigr) \\otimes_m y_m(v)"}</Eq>
      </div>
      <p>
        For elapsed time, <M>{"\\otimes_m"}</M> is addition and <M>{"\\oplus_m"}</M> the maximum, since a step can
        start only once its last input arrives, with the project&rsquo;s start, 0, as their identity. The merge also
        takes in the values accumulated through the steps in <M>{"\\mathrm{ord}(v) \\cap S"}</M>,
        which <M>{"v"}</M>&rsquo;s agent must finish first, so <M>{"X_{\\mathrm{time}}(v)"}</M> is the earliest <M>{"v"}</M> can finish,
        and <M>{"X_{\\mathrm{time}}(\\star)"}</M> the length of the critical path. Carried as a distribution, values
        that converge from a shared upstream step stay correlated, as they are.
      </p>

      <h4>Delivery</h4>
      <p>
        <strong>Eligibility <M>{"(\\mathrm{Elig})"}</M>.</strong> Whether a context may take part in a job&rsquo;s
        work, resting first on the qualifications the job&rsquo;s steps require of it and then on its exposure or performance, set through criteria. A criterion admits a context
        where its exposure or its performance lies in a set of admissible values. It is
        set on a node and applies at each step the node necessitates in a project whose need instances it. The eligible agents are
        written <M>{"\\mathrm{Elig}(j, \\hat{T})"}</M>, or <M>{"\\mathrm{Elig}(j)"}</M> where the need is clear.
      </p>
      <div className="paper-todo">
        <Eq gloss="An agent is eligible for a job when it meets the qualifications and the criteria at every step of the job in the project.">{"\\mathrm{Elig}(j, \\hat{T}) = \\{\\, a : a \\text{ meets } \\mathrm{Qual}_a(s) \\text{ and the criteria at } s\\ \\forall \\hat{x} \\in \\hat{T},\\ s \\in \\mu(x),\\ J(s) = j \\,\\}"}</Eq>
      </div>
      <p>
        <strong>Contract <M>{"(C)"}</M>.</strong> The unit offered for self-selection by agents, a job within the
        project&rsquo;s process. Writing <M>{"S_j"}</M> for the job&rsquo;s steps in the
        project<span className="paper-todo">, its part of the need, <M>{"\\hat{T}_j"}</M>, is the node instances that
        necessitate any of them and their ancestors, with their descriptor values, itself a need, writing
        <M>{"\\hat{x} \\preceq \\hat{y}"}</M> where <M>{"\\hat{x}"}</M> is <M>{"\\hat{y}"}</M> or an ancestor of it,</span> its
        inputs <M>{"\\mathrm{in}(j)"}</M> are the products it requires from outside <M>{"S_j"}</M>, and its
        outputs <M>{"\\mathrm{out}(j)"}</M> those it produces for outside it. The qualifications it
        requires, <M>{"\\mathrm{Qual}(j)"}</M>, are those its steps require.
      </p>
      <div>
        <Eq gloss="A job's steps in the project are those the grouping assigns to it.">{"S_j = \\{\\, s \\in N_{\\hat{T}} : J(s) = j \\,\\}"}</Eq>
        <div className="paper-todo"><Eq gloss="A job's part of the need is the node instances that necessitate any of its steps, and their ancestors.">{"\\hat{T}_j = \\{\\, \\hat{x} \\in \\hat{T} : \\exists\\, \\hat{y} \\in \\hat{T},\\ \\hat{x} \\preceq \\hat{y},\\ \\mu(y) \\cap S_j \\neq \\emptyset \\,\\}"}</Eq></div>
        <Eq gloss="A job's inputs are the products passed on along a path into its steps from another job in the project or from outside the process.">{"\\mathrm{in}(j) = \\{\\, e \\in A_p : \\mathrm{src}(e) \\in (N_{\\hat{T}} \\cup \\{\\star\\}) \\setminus S_j,\\ \\exists\\, v \\in S_j : e \\rightsquigarrow v \\,\\}"}</Eq>
        <Eq gloss="Its outputs are the products its steps pass on along a path to another job in the project or out of the process.">{"\\mathrm{out}(j) = \\{\\, e \\in A_p : \\mathrm{src}(e) \\in S_j,\\ \\exists\\, v \\in (N_{\\hat{T}} \\cup \\{\\star\\}) \\setminus S_j : e \\rightsquigarrow v \\,\\}"}</Eq>
        <Eq gloss="The qualifications a job requires are those its steps require.">{"\\mathrm{Qual}(j) = \\bigcup\\nolimits_{s \\in S_j,\\ c} \\mathrm{Qual}_c(s)"}</Eq>
      </div>
      <p>
        A job&rsquo;s contract, written <M>{"C(j)"}</M>,
        comprises <span className="paper-todo"><M>{"\\hat{T}_j"}</M>, </span><M>{"\\mathrm{in}(j)"}</M>, <M>{"\\mathrm{out}(j)"}</M>, <M>{"\\mathrm{Qual}(j)"}</M> and its
        forecasts <M>{"\\varphi(j)"}</M>. For each numerical metric, the forecast is its total over the
        job&rsquo;s steps<span className="paper-todo"> and the products they make</span>, read at <M>{"r"}</M>. Its context is the agents in <M>{"\\mathrm{Elig}(j)"}</M>, since one of them will do the work.
      </p>
      <div>
        <Eq gloss="A contract is a job's part of the need, inputs, outputs, required qualifications and aggregated forecasts.">{"C(j) = \\bigl(\\,\\hat{T}_j,\\ \\mathrm{in}(j),\\ \\mathrm{out}(j),\\ \\mathrm{Qual}(j),\\ \\varphi(j)\\,\\bigr)"}</Eq>
      </div>
      <p>
        <strong>Execution.</strong> The running of a project until its need is fulfilled, with no further
        extension expected, or of a contract until its outputs are delivered. A step is
        understood to be complete once its outputs, or the soonest outputs that depend on them, are recorded<span className="paper-todo">,
        or, for a step with none, once its records are committed</span>.
        Write <M>{"K_t \\subseteq N_{\\hat{T}_t}"}</M> for the steps complete by <M>{"t"}</M>.
      </p>
      <p className="paper-todo">
        <strong>Control <M>{"(y_m^{t})"}</M>.</strong> Using a project&rsquo;s control context to measure its
        progress and deviation, revise its forecasts and inform corrective action. At <M>{"t"}</M>, a complete step&rsquo;s value for a metric is its record, if it has one,
        and any other step&rsquo;s value is its distribution, given what is known.
      </p>
      <div className="paper-todo">
        <Eq gloss="At t, a complete step contributes its record for a metric recorded by then, and otherwise its distribution.">{"y_m^{t}(s) = \\begin{cases} y_m(s, i) & s \\in K_t \\wedge y_m(s, i) \\neq \\bot \\\\ y_m(s) & \\text{otherwise} \\end{cases}"}</Eq>
      </div>
      <p className="paper-todo">
        A product&rsquo;s value at <M>{"t"}</M> is defined likewise, its record standing in once the step
        delivering it is complete. Accumulating these in place of <M>{"y_m(s)"}</M> gives <M>{"X_m^{t}(\\star)"}</M>{' '}
        and <M>{"X_m^{t}(N_{\\hat{T}_t}, A_{\\hat{T}_t})"}</M>, the project&rsquo;s forecasts at <M>{"t"}</M>. A step deviates on a numerical metric where
        its recorded value falls beyond its forecast at the tolerated risk, in the context known when its inputs were
        recorded, above it, or below it for a metric where more is better:
      </p>
      <div className="paper-todo">
        <Eq gloss="A step deviates on a metric where its recorded value falls beyond its forecast at the tolerated risk: above it, or below it where more is better.">{"y_m(s, i) > \\mathrm{forecast}(s, m, r, c) \\quad \\text{or, where more is better,} \\quad y_m(s, i) < \\mathrm{forecast}(s, m, r, c)"}</Eq>
      </div>
      <p>
        <strong>Project.</strong> Agents applying the process derived from a given need, using tools and materials, to
        bring a product from an initial state to a desired state. That process and context, bundled into contracts,
        produce records in execution, which drive the forecasts of contracts on future projects. Formally, a
        project <M>{"i"}</M> at <M>{"t"}</M> is its need <M>{"\\hat{T}_t"}</M>, the
        contracts of its jobs, each with the agent <M>{"a_j"}</M> it binds, <M>{"\\bot"}</M> until one takes it, and
        the records <M>{"\\tau_i"}</M> it accumulates in the trace as its contracts are fulfilled:
      </p>
      <div>
        <Eq gloss="A project is its need, the contracts of its jobs with the agents they bind, and its records in the trace.">{"\\mathrm{Project}_i = \\bigl(\\, \\hat{T}_t,\\ \\{ (C(j),\\ a_j) \\},\\ \\tau_i \\,\\bigr)"}</Eq>
      </div>
      <p>
        Each part grows during execution: contracts are taken and may be re-issued, records accumulate, and the
        need may extend. The holder is the agent bound by a contract, and the records name who did the work, which may
        include others, such as a crew or the agent who executed steps before a handover.
      </p>

      <h4>Change</h4>
      <p>
        <strong>Innovation.</strong> Anything made new in how work is delivered, in the root sense of the word: a
        process variant, a new tool or material, or a skill newly acquired by an agent. A process variant adds units to
        the network beside those for the same inputs. The others help a context become eligible for work or perform
        better.
      </p>

      <h3>Creating queries</h3>
      <p>
        A single project begins with a query (Figure 1). Its need is defined directly by the client, or by the
        organisation that produces or commissions the work. Its priorities may be set by the same party, though other
        parties will often have priorities of their own. <span className="paper-todo">How competing sets are reconciled
        is taken up in Choosing by priorities.</span>
      </p>
      <Figure caption="Creating a query, drawn schematically. The need is defined within the option space and the client&rsquo;s priorities are shared between metrics (left). The need maps to the steps it calls for (right) by skillset. Filled parts are chosen. Faded parts are not called for. Numbers are illustrative.">
        <QueryFigure />
      </Figure>

      <h3>Forecasting</h3>
      <p>
        Once a query has been created, the network forecasts what its delivery will entail, in each metric pertinent to
        the need (Figure 2). At first, forecasts rest on heuristics. Someone who knows the work states which descriptors
        bear on a step&rsquo;s metrics, and by how much, as an estimating department already does. Icing a cake might be
        put at half a minute per centimetre of its diameter.
      </p>
      <Figure caption="A step's forecasts, the time and waste of spreading buttercream on the 20 cm sponge of Figure 1, with the likely range of each shaded. They are read from heuristics of half a minute and 2 g per centimetre. Numbers are illustrative.">
        <StepForecastFigure />
      </Figure>
      <p>
        The forecasts accumulate along the network to the whole. The waste of each step is added, while time follows the
        longest path, since the buttercream can be whipped while the sponge bakes.
      </p>

      <h3>Assessing eligibility</h3>
      <p>
        Qualifications and criteria may be set by the owner of the process space, for the integrity and comparability
        of its data or to meet regulation, such as a hygiene certificate requirement, by an organisation using it, such as the bakery&rsquo;s hours of 4 am to noon, and by a project,
        such as nut-free tools for a client with an allergy, each adding to those before.
      </p>
      <p>
        For the confectioner&rsquo;s job, the bakery may set a floor on exposure, written <M>{"\\lambda_x"}</M>, on a
        node <M>{"x"}</M>, which the agent&rsquo;s exposure, <M>{"n_a(s)"}</M>, must reach at each step <M>{"x"}</M> necessitates,
        a node with no floor set having <M>{"\\lambda_x = 0"}</M>. A floor of 50 executions for Buttercream
        admits only confectioners who have whipped and spread 50 cakes. A floor may instead be set on performance, admitting only
        confectioners forecast to spread a 20 cm sponge within 10 minutes.
      </p>
      <div className="paper-todo">
        <Eq gloss="An agent is eligible for a job when it meets the qualifications for agents at every step of the job in the project and its exposure reaches the floor at each.">{"\\mathrm{Elig}(j, \\hat{T}) = \\{\\, a : a \\text{ meets } \\mathrm{Qual}_a(s),\\ n_a(s) \\geq \\lambda_x\\ \\forall \\hat{x} \\in \\hat{T},\\ s \\in \\mu(x),\\ J(s) = j \\,\\}"}</Eq>
      </div>
      <p>
        A trainee may work under a confectioner&rsquo;s contract, named in the records beside them, until its exposure
        reaches the floor and its record admits it alone.
      </p>

      <h3>Choosing by priorities</h3>
      <p className="paper-todo">
        Each option open to a project, an alternative the need leaves open, a process variant, an eligible agent for a
        job, or a tool or material at a step, is weighed by its forecasts read at the risk level and by the priorities.
        In the simplest form, an option <M>{"o"}</M> is valued by the sum of its forecast
        metrics <M>{"\\hat{y}_m(o)"}</M>, each scaled by its priority and read relative to what is
        typical, <M>{"\\bar{y}_m"}</M>, and the option of lowest value is preferred. For a metric where more is better,
        the ratio is inverted. The preferred alternatives, variants, tools and materials are taken into the executable,
        and agents, who self-select, are offered their contracts in order of preference.
      </p>
      <div className="paper-todo">
        <Eq gloss="An option is valued by its forecasts, each relative to what is typical and scaled by its priority, lower being better.">{"V(o) = \\sum\\nolimits_m \\pi_m\\, \\frac{\\hat{y}_m(o)}{\\bar{y}_m}"}</Eq>
      </div>
      <p className="paper-todo">
        With the client&rsquo;s priorities of Figure 1, time 0.6 and waste 0.4, and typical values of 12 minutes and 30 g,
        confectioner A of Figure 5, at 10 minutes and 36 g, is valued at 0.98, and B, at 14 minutes and 24 g, at 1.02,
        so A is offered the confectioner&rsquo;s contract first. Another client, giving waste 0.7, would offer it to B
        first, at 0.91 against 1.09. Where several parties hold priorities, their values may be combined, each weighted
        by the party&rsquo;s say, or the options narrowed to those no party would exchange for another (Figure 11).
      </p>

      <h3>Creating contracts</h3>
      <p className="paper-todo">
        A contract <M>{"C(j)"}</M> is offered to the agents in <M>{"\\mathrm{Elig}(j)"}</M> in order of preference
        and becomes binding on the first to take it, its forecasts standing as agreed.
      </p>
      <Figure caption="The confectioner's job of the cake in Figure 1 as its contract, offered to confectioners who have whipped and spread 50 cakes. It states its part of the need, requires the sponge from the baker's job and delivers the topped sponge to the decorator's, carries the qualifications set by the owner of the process space, the bakery and the client, and the job's forecasts read at the risk level. Numbers are illustrative.">
        <ContractFigure />
      </Figure>
      <p>
        An extension may add steps to a job already
        taken, or an instance of a node that maps to them, or change its inputs or outputs. The contract is then
        re-issued, with <M>{"\\varphi(j)"}</M> recomputed, to the same agent if they are
        in <M>{"\\mathrm{Elig}(j, \\hat{T}')"}</M>, and offered again to <M>{"\\mathrm{Elig}(j, \\hat{T}')"}</M> otherwise.
        Offered again, it covers only the job&rsquo;s steps not yet complete, those complete staying with the agent
        that executed them. Unless offered again, it stays binding on its holder until every step of the job is
        complete, and until then the job&rsquo;s progress is read against its forecasts.
      </p>
      <p className="paper-todo">
        If the client adds a second tier once the confectioner has taken the icing, the contract is re-issued with
        its forecasts recomputed for both tiers, to the same confectioner if still eligible.
      </p>

      <h3>Controlling projects</h3>
      <p>
        The mechanism that forecasts a project also controls it. As each step completes, the steps that follow may be
        forecast again from its records, so a deviation shows at the step where it began rather than at those it
        reaches. Where the need is extended during execution, any steps it adds are derived, and the steps it bears on are
        forecast again, as before, while those complete keep their records.
      </p>
      <p>
        If the sponge comes out domed, Spread is forecast again from the sponge as baked rather than the flat one
        planned, and the time to finish the cake changes accordingly. Spreading then takes longer than first forecast without
        deviating, since it is judged against the sponge it received. About a share <M>{"1 - r"}</M> of well-forecast
        steps deviate by design, so one step&rsquo;s deviation says little, and deviation is better read at the job or
        project level.
      </p>
      <Figure caption="The spreading time of Figure 2, with its forecast read at the risk level (dashed) for the flat sponge planned and again for the domed sponge as baked, and the time recorded on execution. The record lies beyond the first forecast but within the second, so Spread does not deviate. Numbers are illustrative.">
        <StepForecastFigure record={[13, 14]} />
      </Figure>

      <Learning />

      <h3>Innovating and diffusing</h3>
      <p>
        When someone explores a new way of working, the records show whether it is better, and where the gain lies,
        which may be at a later step and in someone else&rsquo;s work (Figure 6). A practice that proves itself joins
        the option space, with steps of its own where it needs them, and is taken up by those whose priorities it
        serves. Whoever introduced it is credited with the gain across all who adopt it, as TBP sets out <Cite id="fyfe2027tbp" />.
      </p>
      <Figure caption="The time A and B take to ice successive 20 cm sponges in three periods: while only A's baker wraps the tin, once the shifts are swapped, and once both bakers wrap the tin. Each line is a confectioner's mean in each period. Numbers are illustrative.">
        <DiffusionFigure />
      </Figure>
      <p>
        In the kitchen, A&rsquo;s baker had begun wrapping the tin in a damp cloth, so that the edge cooks no faster
        than the middle, and the sponges came out flat. The benefit fell to A, in quicker icing, so it was put down to A
        (Figure 5) until a manager swapped the shifts. B&rsquo;s baker then took it up, and others followed.
      </p>
      <p className="paper-todo">
        Where innovation is most needed: the network shows where operations fall short, read against the priorities.
      </p>

      <h3>Regression immunity</h3>
      <p className="paper-todo">
        A process that evolves can also deteriorate, as a change that looked better spreads before its cost shows. A
        change can be trialled as a variant beside the work it would replace and kept only if it beats that work over
        the same period, so a gain brought by conditions is not credited to the change. A variant that later declines
        shows in its records against its forecast, and work can return to the incumbent, which keeps its records and
        fit. Used this way, the model works as clonal selection does (Section 2.1), keeping and spreading
        what serves and holding what was set aside ready for return.
      </p>
      <p className="paper-todo">
        If the bakery tries a cheaper butter and waste at Spread rises across confectioners, the records point to the
        butter rather than to any one of them, and the bakery can return to the butter it used before.
      </p>

      <h3>Applying the model</h3>
      <p className="paper-todo">
        <strong>Repeated work</strong> enters the process space in one of three ways. First, work repeated a number of times
        the need determines, such as the panels a wall needs, is carried by node instances. Second, work repeated until a
        condition is met, such as reassessing a patient until stable, folds into the step&rsquo;s value in a project,
        so forecasts reflect its typical extent. The rounds may be told apart by a metric counting them, by the times
        they were recorded, or by pairing each round with its outputs. Rework, a step repeated because its output
        failed, folds in likewise, and may be measured by a metric of its own, such as rework time. Third, work arriving from
        outside in any number, such as defects reported against software, each passing through several steps, enters
        as needs of its own, each arrival a project run through the same process space.
      </p>

      <h3>Scope</h3>
      <p className="paper-todo">
        The model forecasts what a contract requires, in time, materials and tools, and leaves their provision to an
        implementation. A contract states the qualifications its job
        requires, not whether its agent brings the tools or the project provides them.
      </p>
      <p className="paper-todo">
        Coordination across projects is left to scheduling, which can take the network&rsquo;s forecasts as its durations, and may prove a simple
        extension. Steps of different jobs run
        concurrently wherever the process allows, and work that spans another job&rsquo;s steps, as an anaesthetist
        keeps a patient under while the surgeon operates, is forecast at its own step, its overlap with the other
        job&rsquo;s steps left to that scheduling.
      </p>
      <p className="paper-todo">
        A node may stand for a choice, its children the options, so that a need instancing it must instance one of
        them. Enforcing this rule is left to an implementation.
      </p>
      <p className="paper-todo">
        The fit (from regression to conventional neural networks), how the descriptor values combine where several
        instances necessitate one step and how a step&rsquo;s records combine into its value are left open as
        modelling choices.
      </p>
    </>
  );
}
