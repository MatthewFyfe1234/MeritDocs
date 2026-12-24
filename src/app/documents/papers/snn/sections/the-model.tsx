import { Cite, Eq, Figure, M } from '@/components/paper';
import { DiffusionFigure, QueryFigure, StepForecastFigure } from '../figures';
import { Learning } from './learning';

export function TheModel() {
  return (
    <>
      <h2>The model</h2>
      <p>
        At the core of the model is a neural network that takes as input a need, defined within an option space of
        what can be delivered, and outputs the orchestration of its delivery. Its weights are compositions by context,
        read whole or apart.
      </p>
      <p>
        The network is white box. Its structure represents a real process of named steps, so every unit is a step and
        every weight is the effect of a descriptor. It is trained
        incidentally, by the records that work leaves for its own purposes, and throughout its use, from a start seeded
        by hand. It learns locally, each unit from its own records, because each step&rsquo;s metrics are
        recorded against it. It is adaptive, since an innovation adds to its architecture. It is
        queryable: one network answers any set of priorities, choosing the process and agents to suit.
      </p>
      <p>
        As a neural network, the process space is the architecture. A
        need is the input, and activates the part of the architecture it necessitates, so the active structure
        depends on the input, as in conditional computation. Each step is a unit, and its fit, trained on the
        step&rsquo;s own records, holds the unit&rsquo;s weights. The fit may itself be any learned function, from a
        regression to a conventional neural network. Values flow forward along the products. Where products meet they
        are merged, as a neuron sums its inputs, and each step extends them by its own value, as a neuron transforms
        the sum. With merging and extending as addition and multiplication this is the weighted sum, and with maximum
        and addition it gives elapsed time along the longest path, as in morphological neural networks.{' '}
        <span className="paper-todo">[Cite Ritter and Sussner 1996.] In the terms of the general framework of
        parallel distributed processing <Cite id="rumelhart1986" />, the process space is the pattern of
        connectivity, merging and extending are the propagation and activation rules, each step&rsquo;s fit is the
        learning rule and the stream of queries is the environment.</span>
      </p>
      <p className="paper-todo">
        Agents act on the network from outside. At each step the agent is an input to the fit, is chosen by its
        forecasts under the priorities, and carries out the step, so the unit&rsquo;s true output is recorded and no
        error has to be passed back to it. Agents also find what matters in the work and add it as a new option or
        descriptor. What a conventional network does internally, by back propagation, is done here by the agents,
        through the records their work leaves. The process space, with its trace, is the medium through which the
        agents coordinate.
      </p>

      <h3>Definitions</h3>
      <p>
        <span className="paper-todo">The definitions follow the model&rsquo;s stages, each drawing only on those
        before it: the domain, given before any project; the query; the derivation of its executable; learning from
        the trace; delivery; and change.</span>
      </p>
      <p>
        Throughout, the given objects and the need are taken finite, and the trace is finite at any point.
      </p>

      <h4>Domain</h4>
      <p>
        <strong>Step <M>{"(s)"}</M></strong> (a unit)<strong>.</strong> The
        smallest unit of work the model forecasts, written <M>{"s"}</M>. It
        receives products from other steps or from outside the process, and may pass a product on. It requires a set
        of tool functions<span className="paper-todo"> <M>{"F(s)"}</M></span>, the operations it needs performed.
      </p>
      <p>
        <strong>Process space<span className="paper-todo"> <M>{"(G)"}</M></span></strong> (the pattern
        of connectivity)<strong>.</strong> An acyclic directed graph that breaks delivery down into its possible steps.
        Each arc carries the product of one step to another, determining their precedence.{' '}
        Write it <span className="paper-todo"><M>{"G = (N_s, A_{sp})"}</M></span>: <span className="paper-todo"><M>{"N_s"}</M></span> the
        steps and <span className="paper-todo"><M>{"A_{sp}"}</M></span> the step products.
      </p>
      <div className="paper-todo">
        <Eq gloss="The process space is a graph of steps and the products passed between them.">{"G = (N_s,\\ A_{sp})"}</Eq>
      </div>
      <p>
        Each arc<span className="paper-todo"> <M>{"e"}</M></span> runs from its
        source<span className="paper-todo"> <M>{"\\mathrm{src}(e)"}</M></span> to its
        target<span className="paper-todo"> <M>{"\\mathrm{tgt}(e)"}</M></span>, with the
        terminal<span className="paper-todo"> <M>{"\\star"}</M></span> as the source or target of a product supplied
        from outside the process or leaving it. A product required by several steps has an arc to each.
      </p>
      <div className="paper-todo">
        <Eq gloss="Each arc has a source and a target, either possibly outside the process.">{"\\mathrm{src},\\ \\mathrm{tgt} : A_{sp} \\to N_s \\cup \\{\\star\\}"}</Eq>
      </div>
      <p>
        <strong>Metric <M>{"(m)"}</M>.</strong> A recorded property applicable
        across the process space&rsquo;s steps and products, and the agents, materials and tools they use,
        written <M>{"m"}</M>, its value written <M>{"y"}</M>, and the metrics
        written<span className="paper-todo"> <M>{"N_m"}</M></span>. It is either numerical or categorical, such as time, the
        energy or material used, or a clinical outcome.
      </p>
      <p>
        <strong>Job<span className="paper-todo"> <M>{"(j)"}</M></span>.</strong> A
        group of steps that define one skillset, such as a trade&rsquo;s or a role&rsquo;s.{' '}
        Write <span className="paper-todo"><M>{"N_j"}</M></span> for the jobs, a single one
        written <span className="paper-todo"><M>{"j"}</M></span>. Steps are assigned to jobs by a
        grouping <span className="paper-todo"><M>{"J : N_s \\to N_j"}</M></span>.
      </p>
      <div className="paper-todo">
        <Eq gloss="Every step belongs to exactly one job.">{"J : N_s \\to N_j"}</Eq>
      </div>
      <p>
        <strong>Product.</strong> Something made for the need, either delivered by
        a unit of work, whether a step, a job or the whole process, or supplied to it from outside the process. Many
        products serve only the next step within the same job, and others cross a job boundary to serve steps in other
        jobs. Products that leave the process fulfil the need, each at once the output of its step, its job and the
        whole process. The formal model deals only in step products, each carried by an
        arc<span className="paper-todo"> <M>{"e \\in A_{sp}"}</M></span> to each step that requires it in the process
        space. A product may have metrics, such as the time concrete takes to set before the step it reaches can begin.
      </p>
      <p>
        <strong>Option space<span className="paper-todo"> <M>{"(T)"}</M></span></strong> (the input space)<strong>.</strong> A rooted tree that breaks down all that can be delivered into its possible
        options, each a part, a feature or a condition of what lies above it. Its root is the deliverable as a whole,
        and lower levels break it down as far as needed. Write it <span className="paper-todo"><M>{"T = (N, A)"}</M></span>:{' '}
        <span className="paper-todo"><M>{"N"}</M></span> the root and its options, a single one
        written <span className="paper-todo"><M>{"x"}</M></span>, and <span className="paper-todo"><M>{"A"}</M></span> the
        parent-child relations. Descriptors are specified for the root and each option.
      </p>

      <div className="paper-todo">
        <Eq gloss="The option space is a tree of options (parts, features and conditions) joined by parent-child relations.">{"T = (N,\\ A)"}</Eq>
      </div>

      <p>
        An option is also a product where a step makes it and passes it on, so every product made in the process is
        delivered by one job&rsquo;s skillset, though it may also complete a team&rsquo;s work or the project&rsquo;s.
        An option that only routes the work (a body region or a structural material) decides which teams and steps
        follow, and the options below a product describe it.
      </p>
      <p>
        <strong>Descriptor<span className="paper-todo"> <M>{"(d)"}</M></span>.</strong> An
        attribute attached to the root or an option of the option space, either numerical or categorical. An
        option<span className="paper-todo"> <M>{"x"}</M></span>&rsquo;s descriptors are
        written <span className="paper-todo"><M>{"D_x = (d_1, \\dots, d_k)"}</M></span>; on an instance each may take a
        value. A descriptor may be derived from others.
      </p>
      <p>
        <strong>Mapping<span className="paper-todo"> <M>{"(\\mu)"}</M></span>.</strong> A deterministic association of
        the root and each option of the option space with the steps in the process space it necessitates, so a given
        option always necessitates the same steps. A step may be necessitated by more than one option, so the steps of
        different options may overlap. Write it as a
        map<span className="paper-todo"> <M>{"\\mu : N \\to 2^{N_s}"}</M></span>, from the root and options to the sets
        of steps they necessitate.
      </p>
      <div className="paper-todo">
        <Eq gloss="The root and each option of the option space necessitate a set of steps.">{"\\mu : N \\to 2^{N_s}"}</Eq>
      </div>
      <p>
        <strong>Agent<span className="paper-todo"> <M>{"(a)"}</M></span>.</strong> Any entity, such as a person, a crew
        or an autonomous system, that can select itself for work and performs steps using tools and materials,
        written<span className="paper-todo"> <M>{"a"}</M></span>. It holds a set of
        skillsets<span className="paper-todo"> <M>{"\\mathrm{Qual}(a) \\subseteq N_j"}</M></span>, its qualifications.
      </p>
      <p>
        <strong>Tool<span className="paper-todo"> <M>{"(g)"}</M></span>.</strong> A generic input, not made for the
        need, that provides a function a step requires, such as equipment, software, a vehicle, or a consumable like
        sandpaper or a face mask, written<span className="paper-todo"> <M>{"g"}</M></span>. It provides a set of
        functions<span className="paper-todo"> <M>{"\\mathrm{Qual}(g)"}</M></span>, its qualifications, and is qualified
        for a step <M>{"s"}</M> where<span className="paper-todo"> <M>{"\\mathrm{Qual}(g) \\cap F(s) \\neq \\varnothing"}</M></span>.
      </p>
      <p>
        <strong>Material<span className="paper-todo"> <M>{"(w)"}</M></span>.</strong> A generic input, not made for the
        need, that its steps apply to or embody in the product, such as timber, a fastener, paint or a dose of a drug,
        written<span className="paper-todo"> <M>{"w"}</M></span>. Its type is recorded as context, and its quantity is a
        metric, with a minimum derivable from the descriptors and waste typically expected in the steps that require it.
      </p>

      <h4>Query</h4>
      <p>
        <strong>Need<span className="paper-todo"> <M>{"(\\hat{T})"}</M></span></strong> (an input
        pattern)<strong>.</strong> What a project is to deliver: a forest<span className="paper-todo"> <M>{"\\hat{T}"}</M></span> of
        instances of the option space, each tree an instance of a subtree
        of<span className="paper-todo"> <M>{"T"}</M></span> containing its root, describing one unit of the product,
        its parts, features and conditions, whether to be made or remedied, so a project may bring several units to
        their desired state. An option may be instanced any number of times, each
        instance<span className="paper-todo"> <M>{"\\hat{x}"}</M></span> of an
        option<span className="paper-todo"> <M>{"x"}</M></span> with its own descriptor values. An option may be left
        open between alternatives, and the steps of each are then included.
      </p>
      <p>
        <strong>Priorities<span className="paper-todo"> <M>{"(\\pi, r)"}</M></span></strong> (a preference vector)<strong>.</strong> The importance a party gives each metric, as shares of a total, with the risk
        level at which forecasts are read. Write<span className="paper-todo"> <M>{"\\pi_m"}</M></span> for the share
        given to metric <M>{"m"}</M>, and<span className="paper-todo"> <M>{"r"}</M></span> for the risk level,
        0.5, the middle value, unless set.
      </p>
      <div className="paper-todo">
        <Eq gloss="Each metric is given a share, and the shares sum to one.">{"\\pi = \\bigl\\{\\, (m,\\ \\pi_m) : m \\in N_m \\,\\bigr\\}, \\quad \\sum\\nolimits_{m \\in N_m} \\pi_m = 1"}</Eq>
      </div>
      <p>
        <strong>Query<span className="paper-todo"> <M>{"(q)"}</M></span>.</strong> A
        need with a set of priorities, written<span className="paper-todo"> <M>{"q = (\\hat{T}, \\pi, r)"}</M></span>.
        The response is the forecasts, the executable and its contracts, offered to the eligible agents.
      </p>

      <h4>Derivation</h4>
      <p>
        <strong>Executable<span className="paper-todo"> <M>{"(G_{\\hat{T}})"}</M></span></strong> (the activated
        subnetwork)<strong>.</strong> The project&rsquo;s process, its steps and their order, derived from the need through
        the mapping. Each distinct option instanced
        in<span className="paper-todo"> <M>{"\\hat{T}"}</M></span> necessitates its steps through the mapping, and
        together these are the project&rsquo;s steps<span className="paper-todo"> <M>{"N_{\\hat{T}}"}</M></span>.
      </p>
      <div className="paper-todo">
        <Eq gloss="A project's steps are those its option instances necessitate, each appearing once.">{"N_{\\hat{T}} = \\bigcup\\nolimits_{\\hat{x} \\in \\hat{T}} \\mu(x)"}</Eq>
      </div>
      <p>
        Write<span className="paper-todo"> <M>{"u \\rightsquigarrow v"}</M></span> where a path of the process space
        leads from<span className="paper-todo"> <M>{"u"}</M></span> to<span className="paper-todo"> <M>{"v"}</M></span>,
        a step or the terminal, and any steps between them lie outside the project and in the job
        of<span className="paper-todo"> <M>{"v"}</M></span>. A product thus leaves a job only from the step that makes
        it, and a path through another job&rsquo;s skipped step, such as a route the project does not take, orders
        nothing. A step that follows one its job skips receives what the skipped step would have received, in place of
        what it would have made. Write<span className="paper-todo"> <M>{"e \\rightsquigarrow v"}</M></span> where such a
        path begins with product<span className="paper-todo"> <M>{"e"}</M></span>. The
        executable<span className="paper-todo"> <M>{"G_{\\hat{T}}"}</M></span> orders the project&rsquo;s steps by these
        paths, and its products,<span className="paper-todo"> <M>{"A_{\\hat{T}}"}</M></span>, are those its steps make
        and those from outside the process that reach them.
      </p>
      <div className="paper-todo">
        <Eq gloss="The executable orders the project's steps wherever such a path leads from one to the other.">{"G_{\\hat{T}} = \\bigl(N_{\\hat{T}},\\ \\bigl\\{\\, (u, v) \\in N_{\\hat{T}}^2 : u \\rightsquigarrow v \\,\\bigr\\}\\bigr)"}</Eq>
        <Eq gloss="A project's products are those its steps make and those from outside the process that reach its steps.">{"A_{\\hat{T}} = \\bigl\\{\\, e \\in A_{sp} : \\mathrm{src}(e) \\in N_{\\hat{T}} \\ \\lor\\ \\bigl(\\mathrm{src}(e) = \\star \\land \\exists\\, v \\in N_{\\hat{T}} : e \\rightsquigarrow v\\bigr) \\,\\bigr\\}"}</Eq>
      </div>
      <p>
        <strong>Extension<span className="paper-todo"> <M>{"(\\hat{T}')"}</M></span>.</strong> The need can grow
        during execution, to some<span className="paper-todo"> <M>{"\\hat{T}' \\supseteq \\hat{T}"}</M></span>, still
        a need, and the project&rsquo;s steps to<span className="paper-todo"> <M>{"N_{\\hat{T}'} \\supseteq N_{\\hat{T}}"}</M></span>,
        derived from it as before, while a further instance of an option already instanced adds its descriptor values
        at that option&rsquo;s steps.
      </p>

      <h4>Learning</h4>
      <p>
        <strong>Trace<span className="paper-todo"> <M>{"(\\tau)"}</M></span></strong> (the training
        data)<strong>.</strong> An accumulating set of records,
        written<span className="paper-todo"> <M>{"\\tau"}</M></span>, committed as agents execute the steps of
        projects. Each record is one metric&rsquo;s value at one execution of a step. It ties a
        project<span className="paper-todo"> <M>{"i"}</M></span>, the step <M>{"s"}</M> executed in it at
        time<span className="paper-todo"> <M>{"t"}</M></span> and place<span className="paper-todo"> <M>{"\\ell"}</M></span>,
        the materials<span className="paper-todo"> <M>{"w"}</M></span> and tools<span className="paper-todo"> <M>{"g"}</M></span> drawn
        on and the agents<span className="paper-todo"> <M>{"a"}</M></span> that executed it, to one metric <M>{"m"}</M> and
        its value <M>{"y"}</M>. Beyond the project, step, metric and value, any field may go unrecorded,
        written<span className="paper-todo"> <M>{"\\bot"}</M></span>, as distinct from an empty set of tools or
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
        delivered a product received. Either may be used alone, in combination, as a crew working together, or as a
        set, such as the agents eligible for a job, a record matching a set where it names any member. The empty
        context, written<span className="paper-todo"> <M>{"c_0"}</M></span>, conditions on nothing, so every
        record counts.
      </p>
      <p className="paper-todo">
        <strong>Fit<span className="paper-todo"> <M>{"(\\mathrm{fit}(R))"}</M></span>.</strong> A step&rsquo;s
        learned function from the descriptors bearing on it and the metrics of the products it receives to the
        distribution of a metric, trained on the step&rsquo;s records matching a context. Its records are
        those of the projects<span className="paper-todo"> <M>{"I_c(s, m)"}</M></span> with records of the
        metric <M>{"m"}</M> at the step <M>{"s"}</M> matching a context <M>{"c"}</M>, each giving a
        point<span className="paper-todo"> <M>{"(D(s, i'),\\ y_m(s, i'))"}</M></span>. Together these points
        are<span className="paper-todo"> <M>{"R"}</M></span>, and<span className="paper-todo"> <M>{"\\mathrm{fit}(R)"}</M></span> is
        a fit over them of<span className="paper-todo"> <M>{"\\mathcal{F}_m"}</M></span> and the
        weights<span className="paper-todo"> <M>{"\\theta"}</M></span> within it. Circumstances may call for the
        empty context, or for any part or combination of parts of <M>{"c"}</M>, weighted by what its records tell.
        Where a metric depends on the value of another, set during execution, that value enters the fit alongside the
        descriptors, and the forecast is read at the value proposed.
      </p>
      <p className="paper-todo">
        <strong>Weight<span className="paper-todo"> <M>{"(\\theta)"}</M></span></strong> (a connection
        weight)<strong>.</strong> The effect on a metric at a step of a descriptor bearing on it, or of a metric of a
        product it receives, learned in its fit. A numerical descriptor&rsquo;s weight scales the metric, and a
        categorical one&rsquo;s separates it. Weights on a product&rsquo;s metrics join one step to another, which makes the
        steps one network rather than a set of separate fits.
      </p>
      <p>
        <strong>Forecast<span className="paper-todo"> <M>{"(\\mathrm{forecast}(s, m, r, c))"}</M></span></strong> (the
        output)<strong>.</strong>{' '}
        <span className="paper-todo">
          A metric&rsquo;s predicted value at a step, its fit read at the risk level <M>{"r"}</M>, and for the whole by
          accumulation. The fit is evaluated at the values <M>{"D(s, i)"}</M> of the descriptors bearing on the step,
          from any instance of the need of project <M>{"i"}</M>, and of the metrics of the products it receives, and
          read at its <M>{"r"}</M>-percentile <M>{"Q_r"}</M>, so that <M>{"1 - r"}</M> is the tolerated risk of
          overrun, with <M>{"Q_{1-r}"}</M> read instead for a metric where more is better. A lower tolerance for
          overrun takes a higher percentile, a more conservative value. A step necessitated by several instances runs
          once in a project, its forecast drawing on all their values, their count included, and its
          value <M>{"y_m(s, i)"}</M> combining its records there. A metric of a material or tool used at a step is
          forecast in the same way.
          Where the trace gives no fit, the forecast is given, from a heuristic or an expert&rsquo;s judgement that may
          itself scale with the descriptors. A categorical metric is forecast as its distribution over its categories,
          read as the probability of each, and has no percentile. The value <M>{"y_m(s)"}</M> of a
          metric <M>{"m"}</M> at a step <M>{"s"}</M> is distributed as the fit gives it.
        </span>
      </p>
      <div className="paper-todo">
        <Eq gloss="A metric's value at a step follows a distribution shaped by the descriptors and conditioned on a context.">{"y_m(s) \\,\\sim\\, \\mathcal{F}_m\\bigl(\\theta(D),\\ s,\\ c\\bigr)"}</Eq>
        <Eq gloss={<>The forecast for a metric is the <M>{"r"}</M>-percentile of the step&rsquo;s fit, evaluated at the project&rsquo;s values.</>}>{"\\mathrm{forecast}(s, m, r, c) = Q_r\\bigl(\\, \\mathrm{fit}(R)(D(s, i)) \\,\\bigr)"}</Eq>
      </div>
      <p>
        <strong>Accumulation.</strong>{' '}
        <span className="paper-todo">
          The carrying of forecasts through the network (forward propagation). Along its paths, the values reaching a
          step <M>{"v"}</M> from the steps <M>{"u"}</M> before it are merged, <M>{"\\oplus_m"}</M>, and extended by the
          step&rsquo;s own, <M>{"\\otimes_m"}</M>. For elapsed time, merging takes the maximum and extending adds.
        </span>
      </p>
      <div className="paper-todo">
        <Eq gloss="The value accumulated through a step merges those of the steps before it and extends them by the step's own.">{"X_m(v) = \\Bigl(\\, \\bigoplus\\nolimits_{m}\\ \\bigl\\{\\, X_m(u) : u \\to v \\,\\bigr\\} \\Bigr) \\otimes_m y_m(v)"}</Eq>
      </div>
      <p className="paper-todo">
        A metric that only adds up, such as waste, is instead totalled over the active steps <M>{"S"}</M>.
      </p>
      <div className="paper-todo">
        <Eq gloss="A total sums a metric's values over the active steps.">{"X_m(S) = \\sum\\nolimits_{s \\in S} y_m(s)"}</Eq>
      </div>

      <h4>Delivery</h4>
      <p className="paper-todo">
        <strong>Exposure <M>{"(n_c)"}</M>.</strong> The extent of the trace&rsquo;s records that name a
        context <M>{"c"}</M>, as an agent&rsquo;s experience or a tool&rsquo;s wear, over a set of steps, such as all
        those a tool is used in, or a single step <M>{"s"}</M>. It is measured in a metric&rsquo;s recorded values
        or in a descriptor&rsquo;s values on the node instances that necessitate the step, as appropriate. Exposure
        gained outside the trace, such as a hired tool&rsquo;s prior wear or an agent&rsquo;s previous role, may be
        credited by hand, as it must be at a step no agent has yet executed. At a step <M>{"s"}</M>, its extent in the
        trace is written <M>{"n_c^{\\tau}(s)"}</M>, what is credited <M>{"\\tilde{n}_c(s)"}</M>, and the two
        together <M>{"n_c(s)"}</M>, written <M>{"n_a(s)"}</M> for an agent&rsquo;s experience,
        and <M>{"n_{c,d}(s)"}</M> where it is measured in a descriptor <M>{"d"}</M>.
      </p>
      <div className="paper-todo">
        <Eq gloss="Exposure to a step is its extent in the trace plus any credited by hand.">{"n_c(s) = n_c^{\\tau}(s) + \\tilde{n}_c(s)"}</Eq>
      </div>
      <p className="paper-todo">
        Measured in a descriptor <M>{"d"}</M>, the extent in the trace sums the descriptor&rsquo;s values on the
        instances that necessitate the step, over the projects whose records at the step name <M>{"c"}</M>,
        written <M>{"P_c(s)"}</M>, each instance counted once, whichever nodes carry <M>{"d"}</M>.
      </p>
      <div className="paper-todo">
        <Eq gloss="Exposure measured in a descriptor sums its values on the instances that necessitated the step, over the projects whose records there name the context.">{"n_{c,d}^{\\tau}(s) = \\sum\\nolimits_{i \\in P_c(s)} \\ \\sum\\nolimits_{\\hat{x} \\in \\hat{T}_i : s \\in \\mu(x)} d(\\hat{x})"}</Eq>
      </div>
      <p className="paper-todo">
        <strong>Eligibility <M>{"(\\mathrm{Elig})"}</M>.</strong> Whether a context may take part in a job&rsquo;s
        work. It rests partly on what a context holds before the trace bears on it, such as an agent&rsquo;s
        qualifications, a tool&rsquo;s inspection or a material&rsquo;s certificate of conformity, and partly on what
        the trace records of it. The second is set by criteria. A criterion applies to any context, admitting it
        where its exposure or its performance, as the trace records them, lies in a set of admissible values. It is
        set on a node and applies at each step the node necessitates in a project that selects it.
      </p>
      <p className="paper-todo">
        This paper explores eligibility as it bears on offering a contract: an agent&rsquo;s qualifications, and one
        kind of criterion, a floor on the agent&rsquo;s exposure or performance, through which a growing record admits
        an agent to work it could not take before. An agent is eligible for a job it is qualified for and meets every
        floor applying at the job&rsquo;s steps. A floor, written <M>{"\\lambda_{x,d}"}</M>, is set on a
        descriptor <M>{"d"}</M> of a node <M>{"x"}</M>: the agent&rsquo;s exposure in that
        descriptor, <M>{"n_{a,d}(s)"}</M>, must reach it at each step <M>{"x"}</M> necessitates, a descriptor with no
        floor set having <M>{"\\lambda_{x,d} = 0"}</M>. A floor may instead be set on performance, the agent&rsquo;s
        forecast at the step taking the place of <M>{"n_{a,d}(s)"}</M> below, with the inequality reversed for a
        metric where more is worse, since forecasts can be conditioned on a named agent. The eligible agents are
        written <M>{"\\mathrm{Elig}(j, \\hat{T})"}</M>, or <M>{"\\mathrm{Elig}(j)"}</M> where the selection is clear.
      </p>
      <div className="paper-todo">
        <Eq gloss="An agent is eligible for a job when qualified for it and its exposure reaches the floor at every step of the job in the project.">{"\\mathrm{Elig}(j, \\hat{T}) = \\{\\, a : j \\in \\mathrm{Qual}(a),\\ n_{a,d}(s) \\geq \\lambda_{x,d}\\ \\forall \\hat{x} \\in \\hat{T},\\ s \\in \\mu(x),\\ J(s) = j,\\ d \\in D_x \\,\\}"}</Eq>
      </div>
      <p className="paper-todo">
        <strong>Contract <M>{"(C)"}</M>.</strong> The unit offered for self-selection, a job within the
        project&rsquo;s process. Writing <M>{"S_j"}</M> for the job&rsquo;s steps in the project, its
        inputs <M>{"\\mathrm{in}(j)"}</M> are the products it requires from outside <M>{"S_j"}</M>, and its
        outputs <M>{"\\mathrm{out}(j)"}</M> those it produces for outside it. The tool functions it
        requires, <M>{"F(j)"}</M>, are those its steps require.
      </p>
      <div className="paper-todo">
        <Eq gloss="A job's steps in the project are those the grouping assigns to it.">{"S_j = \\{\\, s \\in N_{\\hat{T}} : J(s) = j \\,\\}"}</Eq>
        <Eq gloss="A job's inputs are the products another job in the project, or the outside of the process, passes on along a path into its steps.">{"\\mathrm{in}(j) = \\{\\, e \\in A_{sp} : \\mathrm{src}(e) \\in (N_{\\hat{T}} \\cup \\{\\star\\}) \\setminus S_j,\\ \\exists\\, v \\in S_j : e \\rightsquigarrow v \\,\\}"}</Eq>
        <Eq gloss="Its outputs are the products its steps pass on along a path to another job in the project or out of the process.">{"\\mathrm{out}(j) = \\{\\, e \\in A_{sp} : \\mathrm{src}(e) \\in S_j,\\ \\exists\\, v \\in (N_{\\hat{T}} \\cup \\{\\star\\}) \\setminus S_j : e \\rightsquigarrow v \\,\\}"}</Eq>
        <Eq gloss="The tool functions a job requires are those its steps require.">{"F(j) = \\bigcup\\nolimits_{s \\in S_j} F(s)"}</Eq>
      </div>
      <p className="paper-todo">
        The contract, written <M>{"C(j)"}</M>,
        comprises <M>{"\\mathrm{in}(j)"}</M>, <M>{"\\mathrm{out}(j)"}</M>, <M>{"F(j)"}</M> and the
        forecasts <M>{"\\varphi(j)"}</M>. For each numerical metric, the baseline forecast is its total over the
        job&rsquo;s steps, read at <M>{"r"}</M>, a percentile of the sum rather than a sum of the steps&rsquo;
        percentiles. Its context is the agents in <M>{"\\mathrm{Elig}(j)"}</M>, since one of them will do the work.
      </p>
      <div className="paper-todo">
        <Eq gloss="A contract is a job's inputs, outputs, required tool functions and aggregated forecasts.">{"C(j) = \\bigl(\\,\\mathrm{in}(j),\\ \\mathrm{out}(j),\\ F(j),\\ \\varphi(j)\\,\\bigr)"}</Eq>
      </div>
      <p className="paper-todo">
        A contract <M>{"C(j)"}</M> is offered to every agent in <M>{"\\mathrm{Elig}(j)"}</M> and becomes binding on
        whichever self-selects it, its forecasts standing as agreed. An extension may add steps to a job already
        taken, or an instance of a node that maps to them, or change its inputs or outputs. The contract is then
        re-issued, with <M>{"\\varphi(j)"}</M> recomputed, to the same agent if they are
        in <M>{"\\mathrm{Elig}(j, \\hat{T}')"}</M>, and offered again to <M>{"\\mathrm{Elig}(j, \\hat{T}')"}</M> otherwise.
        Offered again, it covers only the job&rsquo;s steps not yet complete, those complete staying with the agent
        that executed them. Unless offered again, it stays binding on its holder until every step of the job is
        complete, and until then the job&rsquo;s progress is read against its forecasts.
      </p>
      <p className="paper-todo">
        <strong>Execution.</strong> The running of a project or contract, until its outputs are delivered. A step is
        complete once its outputs are delivered, or, where those are not recorded, once a later step&rsquo;s are, or,
        for a step with none, once its records are committed. Any metric not recorded by then stays unrecorded.
        Write <M>{"\\hat{T}_t"}</M> for the selection at time <M>{"t"}</M>,
        and <M>{"K_t \\subseteq N_{\\hat{T}_t}"}</M> for the steps complete by <M>{"t"}</M>. Each step&rsquo;s value
        at <M>{"t"}</M> is its recorded value if the step is complete and the metric recorded there, and its
        distributed value otherwise, conditioned on the context then known:
      </p>
      <div className="paper-todo">
        <Eq gloss="At time t, a complete step contributes its recorded value for a metric recorded there, and otherwise its distributed value.">{"y_m^{t}(s) = \\begin{cases} y_m(s, i) & s \\in K_t \\wedge y_m(s, i) \\neq \\bot \\\\ y_m(s) & \\text{otherwise} \\end{cases}"}</Eq>
      </div>
      <p className="paper-todo">
        Accumulating these in place of <M>{"y_m(s)"}</M> gives <M>{"X_m^{t}(\\star)"}</M>{' '}
        and <M>{"X_m^{t}(N_{\\hat{T}_t}, A_{\\hat{T}_t})"}</M>, the project&rsquo;s forecasts at <M>{"t"}</M>, so the
        mechanism that forecasts the project also controls it. A completed step deviates on a numerical metric where
        its recorded value falls beyond its forecast at the tolerated risk, in the context known when the step became
        ready, above it, or below it for a metric where more is better,
      </p>
      <div className="paper-todo">
        <Eq gloss="A completed step deviates on a metric where its recorded value falls beyond its forecast at the tolerated risk: above it, or below it where more is better.">{"y_m(s, i) > \\mathrm{forecast}(s, m, r, c) \\quad \\text{or, where more is better,} \\quad y_m(s, i) < \\mathrm{forecast}(s, m, r, c)"}</Eq>
      </div>
      <p className="paper-todo">
        so about a share <M>{"1 - r"}</M> of well-forecast steps deviate by design, and deviation is better read at
        the job or project level. A project is complete when every step of its selection is, with no further extension
        expected, <M>{"K_t = N_{\\hat{T}_t}"}</M>.
      </p>
      <p className="paper-todo">
        <strong>Project.</strong> Agents applying the process a given selection derives, using tools and materials, to
        bring a product from an initial state to a desired state. That process and context, bundled into contracts,
        produce records in execution, which drive the forecasts of contracts on future projects. In the model&rsquo;s
        terms, then, a project <M>{"i"}</M> at time <M>{"t"}</M> is its selection <M>{"\\hat{T}_t"}</M>, the
        contracts of its jobs, each with the agent <M>{"a_j"}</M> it binds, <M>{"\\bot"}</M> until one takes it, and
        the records <M>{"\\tau_i"}</M> it accumulates in the trace as they are fulfilled:
      </p>
      <div className="paper-todo">
        <Eq gloss="A project is its selection, the contracts of its jobs with the agents they bind, and its records in the trace.">{"\\mathrm{Project}_i = \\bigl(\\, \\hat{T}_t,\\ \\{ (C(j),\\ a_j) \\},\\ \\tau_i \\,\\bigr)"}</Eq>
      </div>
      <p className="paper-todo">
        Each part grows during execution: the selection extends, contracts are taken and re-issued, and records
        accumulate. The holder is the agent bound by a contract, and the records name who did the work, which may
        include others, such as a crew or the agent who executed steps before a handover.
      </p>

      <h4>Change</h4>
      <p>
        <strong>Innovation.</strong> Anything made new in how work is delivered, in the root sense of the word: a
        variant in the process, a new tool or material, or a skill newly acquired by an agent (a change to the
        architecture, as a mutation in neuroevolution).
      </p>

      <h3>Query creation</h3>
      <p>
        A single project begins with a query (Figure 1). Its need is defined directly by the client, or by the
        organisation that produces or commissions the work. Its priorities may be set by the same party, though other
        parties will often have priorities of their own. How competing sets are reconciled is left to implementation
        (Section 6).
      </p>
      <Figure caption="Query creation, drawn schematically. The need is defined within the option space and the priorities are shared between metrics, left. The need maps to the steps it calls for, right, by skillset. Filled parts are chosen. Outlined parts are alternatives left open, so the steps of both are active. Faded parts are not called for. Numbers are illustrative.">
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

      <h3>Eligibility</h3>
      <p className="paper-todo">[Criteria and floors, and how a growing record admits an agent to work it could not take before.]</p>

      <h3>Contracts</h3>
      <p className="paper-todo">[The offer to the eligible agents, self-selection, and re-issue on extension.]</p>

      <h3>Control</h3>
      <p className="paper-todo">[Forecasts revised as steps complete, deviation read at the job or project level, and extension during execution.]</p>

      <Learning />

      <h3>Innovation and diffusion</h3>
      <p>
        When someone explores a new way of working, the records show whether it is better, and where the gain lies,
        which may be at a later step and in someone else&rsquo;s work (Figure 4). A practice that proves itself joins
        the option space, with steps of its own where it needs them, and is taken up by those whose priorities it
        serves. Whoever introduced it is credited with the gain across all who adopt it, as TBP sets out.
      </p>
      <Figure caption="The time A and B take to ice successive 20 cm sponges. At first A appears much the quicker. When the shifts are swapped most of the difference moves with the baker, so it lay in the sponge. Once both bakers wrap the tin, both confectioners are quick, and the small gap that remains is A's own. Numbers are illustrative.">
        <DiffusionFigure />
      </Figure>
      <p>
        In the kitchen, A&rsquo;s baker had begun wrapping the tin in a damp cloth, so that the edge cooks no faster
        than the middle, and the sponges came out flat. The benefit fell to A, in quicker icing, so it was put down to A
        (Figure 3) until a manager swapped the shifts. B&rsquo;s baker then took it up, and others followed.
      </p>
      <p className="paper-todo">
        Where innovation is most needed: the network shows where operations fall short, read against the priorities.
      </p>

      <h3>Keeping the process sound</h3>
      <p className="paper-todo">
        A process that evolves can also deteriorate. A step&rsquo;s recent records, taken together, are compared with
        its earlier forecast, so a decline shows before it becomes the norm, and at the step where it began. A change is
        kept only if it beats work done without it over the same period. [The artificial immune system of the
        introduction: name it and cite the field.]
      </p>

      <h3>Scope</h3>
      <p className="paper-todo">Production as pursued outcomes delivered through process; what lies outside.</p>
    </>
  );
}
