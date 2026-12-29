import { Figure, M, Eq, Rev } from '@/components/paper';
import { ScalingFigure, ForecastFigure, MasterInstanceFigure } from '../figures';

export function TheModel() {
  return (
    <>
      <h2>The model</h2>

      <p>
        SPD concerns the execution of projects, which run on a given master specification, master{' '}
        process and mapping, together the master. The model formalises the derivation of
        each project&rsquo;s process from its selection, its extension during execution, risk- and context-aware forecasting, eligibility and contracts
        read from the trace. <Rev>[To elaborate.]</Rev>
      </p>

      <h3>Definitions</h3>

      <Rev block>
        <p>
          The definitions follow the model&rsquo;s stages, each drawing only on those before it: the domain, given
          before any project; the selection; the derivation of its process; the records; learning and forecasting;
          and delivery.
        </p>
      </Rev>

      <p>
        Throughout, <Rev minor>the given objects and the selection</Rev> are taken finite, and the
        trace is finite at any point.
      </p>

      <Rev block><h4>Domain</h4></Rev>
        <p>
          <strong>Step <M>{"(s)"}</M></strong><strong>.</strong> The smallest unit of work
          the model forecasts, written <M>{"s"}</M>. <Rev>It has a name indicative of the activity undertaken, draws on products from other steps or from outside the
          process, and may deliver products. It requires qualifications <M>{"\\mathrm{Qual}_c(s)"}</M> of its
          context <M>{"c"}</M> to be eligible to execute it, such as an agent&rsquo;s skillset, a tool&rsquo;s function,
          a material&rsquo;s certificate or a time within working hours. Some are requirements of the process, such as a
          registered gas engineer to fit a boiler, and others are set by a party using it, such as an
          organisation&rsquo;s working hours.</Rev>
        </p>

      <p>
        <strong>Master process <M>{"(G)"}</M></strong><strong>.</strong> An acyclic directed graph that breaks delivery down into its
        possible steps. Each arc carries the product of one step to another, determining
        their precedence. Write
        it <M>{"G = (N_s, A_p)"}</M>: <M>{"N_s"}</M> the steps and <Rev><M>{"A_p"}</M> the products</Rev>.
      </p>

      <Eq parts={[
        { tex: "G = (N_s,\\ A_p)", gloss: "The master process is a graph of steps and the products passed between them." },
      ]} />

      <p>
        Each arc <M>{"e"}</M> runs from <M>{"\\mathrm{src}(e)"}</M> to <M>{"\\mathrm{tgt}(e)"}</M>,
        with <M>{"\\star"}</M>, the terminal, as the source or target of a product supplied from outside the process or leaving
        it. A product required by several steps has an arc to each.
      </p>

        <Eq gloss="Each arc has a source and a target, either possibly outside the process.">{"\\mathrm{src},\\ \\mathrm{tgt} : A_p \\to N_s \\cup \\{\\star\\}"}</Eq>

        <p>
          <strong>Metric <M>{"(m)"}</M></strong><strong>.</strong> A recorded <Rev>or derived </Rev>property applicable across the master process&rsquo;s steps and products, and
          the <Rev>agents,</Rev> materials and tools they use, written <M>{"m"}</M>, its value
          written <M>{"y"}</M><Rev>, and the metrics written <M>{"N_m"}</M>.</Rev> <Rev minor>It is</Rev> either numerical or
          categorical, such as time, the energy or material used, or a clinical outcome.
        </p>

      <p>
        <strong>Job <M>{"(j)"}</M></strong><strong>.</strong> A group of steps that define one skillset, such as a trade&rsquo;s or a role&rsquo;s. Write{' '}
        <M>{"N_j"}</M> for the jobs, a single one written <M>{"j"}</M>. Steps are assigned to jobs by a grouping <M>{"J : N_s \\to N_j"}</M>.
      </p>

      <Eq parts={[
        { tex: "J : N_s \\to N_j", gloss: "Every step belongs to exactly one job." },
      ]} />

      <p>
        <strong>Product</strong><strong>.</strong> <Rev>Something made or worked on for the selection, either delivered by</Rev> a unit of work, whether a step, a job or the whole process, <Rev>or supplied to it from outside the process</Rev><Rev minor>, where it may stand only for the wait before work can begin</Rev>. Many
        products serve only the next step within the same job, and others cross a job boundary to serve steps in other
        jobs. Products that leave the process fulfil the <Rev minor>selection</Rev>, each at once the output of its step, its job
        and the whole process. <Rev minor>Each product is carried by an</Rev>{' '}
        arc <M>{"e \\in A_p"}</M> <Rev minor>from the step that delivers it</Rev> to each step that requires it. A product may have metrics, such as the time
        concrete takes to set before the step it reaches can begin. <Rev>Write <M>{"P(s)"}</M> for the metrics of the
        products a step <M>{"s"}</M> draws on.</Rev>
      </p>

      <p>
        <strong>Master specification <M>{"(T)"}</M></strong><strong>.</strong> A rooted tree that breaks down all that can be delivered into its possible{' '}
        nodes, each a part, a feature or a condition of what lies above it. Its root is the deliverable as a whole. Write it <M>{"T = (N, A)"}</M>: <M>{"N"}</M> the nodes, a
        single one written <M>{"x"}</M>, and <M>{"A"}</M> the parent-child relations. Descriptors are specified for each node.
      </p>

      <Eq gloss="The master specification is a tree of nodes (parts, features and conditions) joined by parent-child relations.">{"T = (N,\\ A)"}</Eq>

      <p>
        A node is also a product where a step makes it and passes it on, so every product <Rev>made in the process</Rev> is delivered by one
        job&rsquo;s skillset, though it may also complete a team&rsquo;s work or the project&rsquo;s. A node that only
        routes the work (a body region or a structural material) decides which teams and steps follow.
      </p>

      <p>
        <strong>Descriptor <M>{"(d)"}</M></strong><strong>.</strong> An attribute attached to a node of the master specification,{' '}
        either numerical or categorical. A node <M>{"x"}</M>&rsquo;s descriptors are written <M>{"D_x = (d_1, \\dots, d_k)"}</M>; on an instance
        each may take a value. A descriptor may be derived from others.
      </p>

      <p>
        <strong>Mapping <M>{"(\\mu)"}</M></strong><strong>.</strong> A deterministic association of each node of the master specification with the
        steps in the master process it necessitates: a given node always necessitates the
        same steps. A step may be necessitated by more than one node, so the steps of different nodes may overlap.
        Write it as a map <M>{"\\mu : N \\to 2^{N_s}"}</M>,
        from nodes to the sets of steps they necessitate.
      </p>

      <Eq gloss="Each node of the specification necessitates a set of steps.">{"\\mu : N \\to 2^{N_s}"}</Eq>

      <p>
        <strong>Agent <M>{"(a)"}</M></strong><strong>.</strong> <Rev>Any entity, such as a person, a crew or an autonomous system, that can select
        itself for work and</Rev> performs steps using tools and materials, written <M>{"a"}</M>.
      </p>

      <p>
        <strong>Tool <M>{"(g)"}</M></strong><strong>.</strong> <Rev>A generic input, not made for the selection, that provides</Rev> a function a step requires, such as equipment,
        software, a vehicle, or a consumable like sandpaper or a face mask, written <M>{"g"}</M>.
      </p>

      <p>
        <strong>Material <M>{"(w)"}</M></strong><strong>.</strong> <Rev>A generic input, not made for the selection, that a node may require,</Rev> applied or embodied by its steps, such as timber, a fastener,
        paint or a dose of a drug, written <M>{"w"}</M>. <Rev>Its type is specified with the product and recorded as
        context, and its quantity is a metric, with a minimum derivable from the node&rsquo;s descriptors and waste
        typically expected in the steps that require it.</Rev>
      </p>

      <Rev block><h4>Selection</h4></Rev>
      <p>
        <strong>Selection <M>{"(\\hat{T})"}</M></strong><strong>.</strong> A forest <M>{"\\hat{T}"}</M> of instances of the master specification. <Rev>Each tree is
        one unit of the product, to be made or remedied, each node below its root instanced any number of times (none
        included), but only under an instance of its parent. Each instance <M>{"\\hat{x}"}</M> of a
        node <M>{"x"}</M> has its own descriptor values.</Rev>
      </p>

      <Rev block>
        <p>
          <strong>Risk level <M>{"(r)"}</M></strong><strong>.</strong> The level at which a
          party&rsquo;s forecasts are read, written <M>{"r"}</M>, <M>{"1 - r"}</M> being the tolerated risk of a worse
          outcome, 0.5, the middle value, unless set.
        </p>
      </Rev>

      <Rev block><h4>Derivation</h4></Rev>
      <p>
        <strong>Derivation <M>{"(G_{\\hat{T}})"}</M></strong><strong>.</strong> The project&rsquo;s process, its steps and their order, derived from the selection
        through the mapping and the master process. Each distinct node instanced in <M>{"\\hat{T}"}</M> necessitates its
        steps through the mapping, and together these are the project&rsquo;s steps <M>{"N_{\\hat{T}}"}</M>. <Rev>Each
        step appears once and is executed as many times as the instances of its nodes, or their descriptor values,
        require, such as a dose at each interval a course sets.</Rev>
      </p>

        <Eq gloss="A project's steps are those its node instances necessitate, each appearing once.">{"N_{\\hat{T}} = \\bigcup\\nolimits_{\\hat{x} \\in \\hat{T}} \\mu(x)"}</Eq>

      <p>
        Write <M>{"u \\rightsquigarrow v"}</M> where a path of the master process leads from <M>{"u"}</M> to <M>{"v"}</M>, a
        step or <M>{"\\star"}</M>, and any steps between them lie outside the project and in <M>{"v"}</M>&rsquo;s job. A
        product thus leaves a job only from the step that makes it, and a path through another job&rsquo;s skipped
        step, such as a route the project does not take, orders nothing. A step that follows one its
        job skips receives what the skipped step would have received, in place of what it would have made. Write <M>{"e \\rightsquigarrow v"}</M> where such a
        path begins with product <M>{"e"}</M>. The project&rsquo;s process <M>{"G_{\\hat{T}}"}</M> orders its
        steps by these paths, and its products, <M>{"A_{\\hat{T}}"}</M>, are those its steps make and those from
        outside the process that reach them.
      </p>

        <Eq gloss="A project's process orders its steps wherever such a path leads from one to the other.">{"G_{\\hat{T}} = \\bigl(N_{\\hat{T}},\\ \\bigl\\{\\, (u, v) \\in N_{\\hat{T}}^2 : u \\rightsquigarrow v \\,\\bigr\\}\\bigr)"}</Eq>
        <Eq gloss="A project's products are those its steps make and those from outside the process that reach its steps.">{"A_{\\hat{T}} = \\bigl\\{\\, e \\in A_p : \\mathrm{src}(e) \\in N_{\\hat{T}} \\ \\lor\\ \\bigl(\\mathrm{src}(e) = \\star \\land \\exists\\, v \\in N_{\\hat{T}} : e \\rightsquigarrow v\\bigr) \\,\\bigr\\}"}</Eq>


      <p>
        <strong>Extension <M>{"(\\hat{T}')"}</M></strong><strong>.</strong> <Rev minor>The selection can grow during
        execution, to</Rev> some <M>{"\\hat{T}' \\supseteq \\hat{T}"}</M>, still a selection, and the
        project&rsquo;s steps to <M>{"N_{\\hat{T}'} \\supseteq N_{\\hat{T}}"}</M>, derived from it as before, while a further instance of a node already selected
        adds its descriptor values at that node&rsquo;s steps. An extension reaching a step already complete is
        discussed in Section 6. <Rev>Write <M>{"\\hat{T}_t"}</M> for the selection as it stands at a point
        in time <M>{"t"}</M>.</Rev>
      </p>

      <Rev block><h4>Records</h4></Rev>
      <p>
        <strong>Trace <M>{"(\\tau)"}</M></strong><strong>.</strong> An accumulating set of records, written <M>{"\\tau"}</M>, committed as agents execute the steps of
        projects. <Rev>Each record is a value of one metric at a step. A product&rsquo;s delivery is recorded likewise, naming
        the product, at the time it was claimed. A record</Rev> ties a
        project <M>{"i"}</M>, a step <M>{"s"}</M> executed in it <Rev>at place <M>{"\\ell"}</M>, the time <M>{"t"}</M> it
        was recorded</Rev>, the materials <M>{"w"}</M> and
        tools <M>{"g"}</M> drawn on and the agents <M>{"a"}</M> that executed it, to one metric <M>{"m"}</M> and its
        value <M>{"y"}</M>. Beyond the project, step, metric and value, any field may go
        unrecorded, written <M>{"\\bot"}</M>, as distinct from an empty set of tools or materials, which records that
        none were used. A partial record is useful in proportion to what it holds.
      </p>

        <Rev block><Eq gloss="Each record holds one metric's value at a step in a project, and whichever of the time, place, materials, tools and agents were recorded.">{"\\tau = \\bigl\\{\\,(i,\\ s,\\ t,\\ \\ell,\\ w,\\ g,\\ a,\\ m,\\ y)\\,\\bigr\\}"}</Eq></Rev>

        <p>
          <strong>Context <M>{"(c)"}</M></strong><strong>.</strong> <Rev>Anything, beyond the descriptors the selection specifies, that a fit
          can be conditioned on, written <M>{"c"}</M>. Primary context is anything the trace records, and in a live
          project, the part recorded at steps already executed is its control context. Secondary context is any data
          associated with what a record names, whether on the trace or held elsewhere, such as an agent&rsquo;s training,
          certification or experience, the version of an autonomous agent, a tool&rsquo;s age or maintenance, a
          material&rsquo;s supplier or batch, a team&rsquo;s size, the conditions where the work was done, such as the
          weather, or who delivered a product <Rev minor>drawn on</Rev>. A context typically combines parts, such as an agent holding a
          certificate at a given time of day. It may also be a set, such as the agents eligible for a job, which a
          record matches where it names any member. The empty context, written <M>{"c_0"}</M>, conditions on nothing, so every record counts. A context
          naming a single agent, tool or material is written by its symbol in place of <M>{"c"}</M>, such
          as <M>{"a"}</M>, <M>{"g"}</M> or <M>{"w"}</M>.</Rev>
        </p>

      <p>
        <strong>Exposure <M>{"(n_c)"}</M></strong><strong>.</strong> The extent of the trace&rsquo;s records that name a
        context <M>{"c"}</M>, as an agent&rsquo;s experience or a tool&rsquo;s wear, over a set of steps, such as all
        those a tool is used in, or a single step <M>{"s"}</M>. It is measured in a metric&rsquo;s recorded values
        or in a descriptor&rsquo;s values<Rev minor>,</Rev> as appropriate. Exposure gained outside the trace, such as a hired tool&rsquo;s prior wear or an agent&rsquo;s
        <Rev minor>experience in a </Rev>previous role, may be credited by hand. At a step <M>{"s"}</M>, its extent in the trace is
        written <M>{"n_c^{\\tau}(s)"}</M>, what is credited <M>{"\\tilde{n}_c(s)"}</M>, and the two
        together <M>{"n_c(s)"}</M>, and <M>{"n_{c,d}(s)"}</M> where it is measured in a descriptor <M>{"d"}</M>.
      </p>

        <Eq gloss="Exposure to a step is its extent in the trace plus any credited by hand.">{"n_c(s) = n_c^{\\tau}(s) + \\tilde{n}_c(s)"}</Eq>

        <p>
          Measured in a descriptor <M>{"d"}</M>, the extent in the trace sums the descriptor&rsquo;s values on the
          instances that necessitate the step, over the projects whose records at the step name <M>{"c"}</M>, written{' '}
          <Rev minor><M>{"I_c(s)"}</M></Rev>, each instance counted once.
        </p>
        <Rev block><Eq gloss="Exposure measured in a descriptor sums its values on the instances that necessitated the step, over the projects whose records there name the context.">{"n_{c,d}^{\\tau}(s) = \\sum\\nolimits_{i \\in I_c(s)} \\ \\sum\\nolimits_{\\hat{x} \\in \\hat{T}_i : s \\in \\mu(x),\\, d \\in D_x} d(\\hat{x})"}</Eq></Rev>

      <Rev block><h4>Learning and forecasting</h4></Rev>
      <Rev block>
        <p>
          <strong>Fit <M>{"(\\mathrm{fit}(R))"}</M>.</strong> For each metric of a step or of a product it delivers, a
          function from the descriptors stated to bear on the metric and the metrics of the products the step draws on to
          the metric&rsquo;s distribution. It is initialised from a heuristic and refined on the step&rsquo;s records
          matching a context, those of the projects <M>{"I_c(s, m)"}</M>, each giving a
          point <M>{"(D(s, i'),\\ P(s, i'),\\ y_m(s, i'))"}</M>, the values in project <M>{"i'"}</M> of the descriptors,
          the metrics drawn on and the metric itself. Together these points are <M>{"R"}</M>,
          and <M>{"\\mathrm{fit}(R)"}</M> is a fit over them of <M>{"\\mathcal{F}_m"}</M> and the
          weights <M>{"\\theta"}</M> within it. Circumstances may call for the empty context, or for any part or
          combination of parts of <M>{"c"}</M>, weighted by what its records tell.
        </p>
        <Eq gloss="A step's fit for a metric is trained on the points its matching records give.">{"R = \\bigl\\{\\, \\bigl(D(s, i'),\\ P(s, i'),\\ y_m(s, i')\\bigr) : i' \\in I_c(s, m) \\,\\bigr\\}"}</Eq>
      </Rev>

      <Rev block>
        <p>
          <strong>Weight <M>{"(\\theta)"}</M>.</strong> The effect on a metric at a step of a descriptor bearing on
          it, or a metric of a product it draws on, learned in its fit. A weight on a numerical value scales the metric,
          and on a categorical one separates it. Weights on a product&rsquo;s metrics join one step to another.
        </p>
      </Rev>

      <p>
        <strong>Forecast <Rev minor><M>{"(\\mathrm{forecast}(s, m, r, c))"}</M></Rev></strong><strong>.</strong> <Rev minor>A metric&rsquo;s predicted value at a step</Rev><Rev> or of a product</Rev><Rev minor>, its fit read at the risk
        level <M>{"r"}</M>,</Rev> <Rev>and for the whole by accumulation.</Rev> <Rev minor>The value <M>{"y_m(s)"}</M> of a
        metric <M>{"m"}</M> at a step <M>{"s"}</M> is distributed as its fit gives it</Rev><Rev>, and so is the
        value <M>{"y_m(e)"}</M> of a metric of a product carried on an arc <M>{"e"}</M></Rev>.
      </p>

      <Rev block>
        <Eq gloss="A metric's value at a step follows a distribution shaped by the descriptors and the metrics of the products it draws on, and conditioned on a context.">{"y_m(s) \\,\\sim\\, \\mathcal{F}_m\\bigl(\\theta(D, P),\\ s,\\ c\\bigr)"}</Eq>
        <Eq gloss="A product's metric follows a distribution of its own.">{"y_m(e) \\,\\sim\\, \\mathcal{F}_m\\bigl(\\theta(D, P),\\ e,\\ c\\bigr)"}</Eq>
      </Rev>

      <p>
        <Rev>For a step <M>{"s"}</M>, and likewise for a product <M>{"e"}</M>, the</Rev><Rev minor> fit is evaluated at the values <M>{"D(s, i)"}</M> of the descriptors bearing on the metric, from
        any node instance of the selection of project <M>{"i"}</M></Rev><Rev>, and at the values <M>{"P(s, i)"}</M>,
        forecast in planning and recorded once the steps delivering them are complete, a product taking those of the
        step that delivers it</Rev><Rev minor>. It is read</Rev> at
        its <M>{"r"}</M>-percentile <M>{"Q_r"}</M>, with <M>{"Q_{1-r}"}</M> read instead for a metric where more is better.
      </p>

        <Rev block><Eq gloss={<>The forecast for a metric is the <M>{"r"}</M>-percentile of the step&rsquo;s fit, evaluated at the project&rsquo;s values.</>}>{"\\mathrm{forecast}(s, m, r, c) = Q_r\\bigl(\\, \\mathrm{fit}(R)(D(s, i),\\ P(s, i)) \\,\\bigr)"}</Eq></Rev>

      <p>
        A step necessitated by several instances <Rev minor>has one forecast</Rev> in a project, drawing on all their
        values, their count included, and its value <M>{"y_m(s, i)"}</M> combining its records there. A categorical metric is forecast as its
        distribution over its categories, read as the probability of each, and has no percentile.
      </p>

        <p>
          <strong>Accumulation <M>{"(X_m)"}</M></strong><strong>.</strong> A numerical metric&rsquo;s <Rev minor>values</Rev> accumulate across the
          project&rsquo;s process in two ways. <Rev>In both, each step&rsquo;s value is distributed given the values of
          the products it draws on, so the whole is carried through the process as a distribution, as by sampling
          forward, and read at the risk level on the whole.</Rev> Both are written <M>{"X_m"}</M>, the first taking sets of steps and products, the second a
          step or product, with the set it runs within as a superscript.
        </p>
        <p>
          The first is a total, written <M>{"X_m(S, E)"}</M>, summing the values over any set <M>{"S"}</M> of the
          project&rsquo;s steps and <M>{"E"}</M> of its products, such as a job&rsquo;s or the project&rsquo;s<Rev>, each product
          by one of its arcs, so one carried to several steps counts once</Rev>.
        </p>
        <Eq gloss="A total sums the values of any set of steps and products.">{"X_m(S, E) = \\sum\\nolimits_{s \\in S} y_m(s) + \\sum\\nolimits_{e \\in E} y_m(e)"}</Eq>
        <p>
          The second runs along the paths within any set <M>{"S"}</M> of the project&rsquo;s steps (all of them by
          default), such as those between two <Rev minor>steps, each with or without its own value, the products a step passes on counting either way</Rev>.
          It uses a pair of operators chosen <Rev minor>to suit the purpose</Rev>: <M>{"\\otimes_m"}</M> extends a value along a path, and <M>{"\\oplus_m"}</M> merges the values
          that converge at the step. Each has an identity<Rev minor>,</Rev> for where there is nothing to extend by or merge<Rev minor>, such as a product with no value for the metric</Rev>. <Rev minor>The model takes a job&rsquo;s
          steps to be performed one at a time, which bears on metrics such as elapsed time</Rev>, ordering any two the process leaves unordered by any one ordering of
          all the project&rsquo;s steps consistent with the process, the values accumulated differing with the
          choice. The steps of <M>{"v"}</M>&rsquo;s job ordered before it are written <M>{"\\mathrm{ord}(v)"}</M>.
          A product leaving <Rev minor>the process</Rev> extends its source&rsquo;s value
          into the terminal <M>{"\\star"}</M>, where the project&rsquo;s value, <M>{"X_m(\\star)"}</M>, accumulates. A step that passes nothing on, such as tidying a workstation, <Rev minor>also</Rev> extends its value into <M>{"\\star"}</M>. A product&rsquo;s accumulated value is <Rev minor>that accumulated through</Rev> its source step, or the
          identity where its source lies outside <M>{"S"}</M>, extended by its own.
        </p>
        <Eq gloss="A product's accumulated value is that accumulated through its source step, or the identity where its source lies outside the set, extended by the product's own.">{"X_m^S(e) = \\begin{cases} X_m^S(\\mathrm{src}(e)) \\otimes_m y_m(e) & \\mathrm{src}(e) \\in S \\\\ y_m(e) & \\text{otherwise} \\end{cases}"}</Eq>
        <p>
          The value accumulated through step <M>{"v"}</M>, written <M>{"X_m^S(v)"}</M>, or <M>{"X_m(v)"}</M> where <M>{"S"}</M> is
          all the project&rsquo;s steps, merges the accumulated values of the products that reach it, and
          includes <M>{"v"}</M>&rsquo;s own.<Rev> Up to <M>{"v"}</M>&rsquo;s start, the value is the merge alone,
          without <M>{"v"}</M>&rsquo;s own.</Rev>
        </p>
        <Eq gloss="A metric's value accumulated through a step merges the values of the products reaching it, and extends them by the step's own value.">{"X_m^S(v) = \\Bigl(\\, \\bigoplus\\nolimits_{m}\\ \\bigl\\{\\, X_m^S(e) : e \\rightsquigarrow v \\,\\bigr\\} \\Bigr) \\otimes_m y_m(v)"}</Eq>
        <p>
          For elapsed time, <M>{"\\otimes_m"}</M> is addition and <M>{"\\oplus_m"}</M> the maximum, <Rev minor>since a step can start
          only once its last input arrives, with the project&rsquo;s start, 0, as their identity. The merge also takes in
          the values accumulated through the steps in</Rev> <M>{"\\mathrm{ord}(v) \\cap S"}</M>,
          <Rev minor>which <M>{"v"}</M>&rsquo;s agent must finish first</Rev>, so <M>{"X_{\\mathrm{time}}(v)"}</M> is the earliest <M>{"v"}</M> can
          finish, and <M>{"X_{\\mathrm{time}}(\\star)"}</M> the length of the critical path. <Rev>Carried as a distribution, values
          that converge from a shared upstream step stay correlated, as they are.</Rev>
        </p>

      <Rev block><h4>Delivery</h4></Rev>
      <p>
        <strong>Eligibility <M>{"(\\mathrm{Elig})"}</M></strong><strong>.</strong> Whether a context may take part in a job&rsquo;s
        work, <Rev>resting first on the qualifications the job&rsquo;s steps require of it and then on its exposure
        or performance, set through criteria.</Rev> A criterion admits a context
        where its exposure or its performance lies in a set of admissible values. It is set on a node and applies at
        each step the node necessitates in a project <Rev minor>whose selection instances it</Rev>. <Rev>This paper
        takes up one example, the use of a floor on the exposure or performance of agents, together with
        qualifications.</Rev>
      </p>

      <p>
        <Rev minor>In this example, an</Rev> agent is eligible for a job <Rev>if it meets the qualifications set
        for agents, and the floors, at each of the job&rsquo;s steps.</Rev> A floor <Rev minor>on exposure</Rev>,
        written <M>{"\\lambda_{x,d}"}</M>, is set on a
        descriptor <M>{"d"}</M> of a node <M>{"x"}</M>: the agent&rsquo;s exposure in that descriptor,{' '}
        <M>{"n_{a,d}(s)"}</M>, must reach it at each step <M>{"x"}</M> necessitates, a descriptor with no floor set
        having <M>{"\\lambda_{x,d} = 0"}</M>. The eligible agents are written <M>{"\\mathrm{Elig}(j, \\hat{T})"}</M>, or <M>{"\\mathrm{Elig}(j)"}</M> where the
        selection is clear.
      </p>

        <Rev block><Eq gloss="An agent is eligible for a job when it meets the qualifications for agents at every step of the job in the project and its exposure reaches the floor at each.">{"\\mathrm{Elig}(j, \\hat{T}) = \\{\\, a : a \\text{ meets } \\mathrm{Qual}_a(s),\\ n_{a,d}(s) \\geq \\lambda_{x,d}\\ \\forall \\hat{x} \\in \\hat{T},\\ s \\in \\mu(x),\\ J(s) = j,\\ d \\in D_x \\,\\}"}</Eq></Rev>

      <p>
        A floor may instead be set on performance, <Rev minor>the forecast taking the place
        of <M>{"n_{a,d}(s)"}</M></Rev>, with the inequality reversed for a metric where more is
        worse.
      </p>

      <p>
        <strong>Contract <M>{"(C)"}</M></strong><strong>.</strong> The unit offered for self-selection <Rev minor>by agents</Rev>, a job within the project&rsquo;s process.{' '}
        Writing <M>{"S_j"}</M> for the job&rsquo;s steps in the project, its inputs <M>{"\\mathrm{in}(j)"}</M> are
        the products it requires from outside <M>{"S_j"}</M>, and its outputs <M>{"\\mathrm{out}(j)"}</M> those it
        produces for outside it. <Rev>The qualifications it requires, <M>{"\\mathrm{Qual}(j)"}</M>, are those its steps require.</Rev>
      </p>

        <Eq gloss="A job's steps in the project are those the grouping assigns to it.">{"S_j = \\{\\, s \\in N_{\\hat{T}} : J(s) = j \\,\\}"}</Eq>
        <Eq gloss="A job's inputs are the products another job in the project, or the outside of the process, passes on along a path into its steps.">{"\\mathrm{in}(j) = \\{\\, e \\in A_p : \\mathrm{src}(e) \\in (N_{\\hat{T}} \\cup \\{\\star\\}) \\setminus S_j,\\ \\exists\\, v \\in S_j : e \\rightsquigarrow v \\,\\}"}</Eq>
        <Eq gloss="Its outputs are the products its steps pass on along a path to another job in the project or out of the process.">{"\\mathrm{out}(j) = \\{\\, e \\in A_p : \\mathrm{src}(e) \\in S_j,\\ \\exists\\, v \\in (N_{\\hat{T}} \\cup \\{\\star\\}) \\setminus S_j : e \\rightsquigarrow v \\,\\}"}</Eq>
        <Rev block><Eq gloss="The qualifications a job requires are those its steps require.">{"\\mathrm{Qual}(j) = \\bigcup\\nolimits_{s \\in S_j,\\ c} \\mathrm{Qual}_c(s)"}</Eq></Rev>

      <p>
        <Rev minor>A job&rsquo;s</Rev> contract, written <M>{"C(j)"}</M>, comprises <M>{"\\mathrm{in}(j)"}</M>, <M>{"\\mathrm{out}(j)"}</M>, <Rev><M>{"\\mathrm{Qual}(j)"}</M></Rev> and{' '}
        <Rev minor>its</Rev> forecasts <M>{"\\varphi(j)"}</M>. For each numerical metric, the forecast is its total over the job&rsquo;s steps<Rev> and the products they make</Rev>, read
        at <M>{"r"}</M>. Its context is the agents
        in <M>{"\\mathrm{Elig}(j)"}</M>, since one of them will do the work.
      </p>

        <Rev block><Eq gloss="A contract is a job's inputs, outputs, required qualifications and aggregated forecasts.">{"C(j) = \\bigl(\\,\\mathrm{in}(j),\\ \\mathrm{out}(j),\\ \\mathrm{Qual}(j),\\ \\varphi(j)\\,\\bigr)"}</Eq></Rev>

      <p>
        A contract <M>{"C(j)"}</M> is offered to every agent in <M>{"\\mathrm{Elig}(j)"}</M> and becomes binding on
        whichever self-selects it, its forecasts standing as agreed. An extension may add steps to a job
        already taken, or an instance of a node that maps to them, or change its inputs or outputs. The contract is
        then re-issued, with <M>{"\\varphi(j)"}</M> recomputed, to the same agent if they are
        in <M>{"\\mathrm{Elig}(j, \\hat{T}')"}</M>, and offered again to <M>{"\\mathrm{Elig}(j, \\hat{T}')"}</M> otherwise.
        Offered again, it covers only the job&rsquo;s steps not yet complete, those complete staying with the agent that
        executed them. Unless offered again, it stays binding on its
        holder until every step of the job is complete, and until then the job&rsquo;s progress is read against its
        forecasts.
      </p>

        <p>
          <strong>Execution</strong><strong>.</strong> The running of a project or contract,
          until its outputs are delivered. <Rev minor>A step is understood to be complete once its outputs, or the
          soonest outputs that depend on them, are recorded, or, for a step with none, once its records are
          committed.</Rev> Write <M>{"K_t \\subseteq N_{\\hat{T}_t}"}</M> for the steps complete by <M>{"t"}</M>.{' '}
          <Rev>A project is complete when every step of its selection is, with no further extension
          expected, <M>{"K_t = N_{\\hat{T}_t}"}</M>.</Rev>
        </p>
        <p>
          <Rev><strong>Control <M>{"(y_m^{t})"}</M>.</strong> Using a project&rsquo;s control context to measure its
          progress and deviation, revise its forecasts and inform corrective action.</Rev> Each step&rsquo;s value
          at <M>{"t"}</M> is its recorded value if the step is complete and the metric recorded there, and its
          distributed value otherwise, conditioned on the context then known:
        </p>
        <Eq gloss="At time t, a complete step contributes its recorded value for a metric recorded there, and otherwise its distributed value.">{"y_m^{t}(s) = \\begin{cases} y_m(s, i) & s \\in K_t \\wedge y_m(s, i) \\neq \\bot \\\\ y_m(s) & \\text{otherwise} \\end{cases}"}</Eq>
        <p>
          <Rev>A product&rsquo;s value at <M>{"t"}</M> is defined likewise, its record standing in once the step
          delivering it is complete.</Rev> Accumulating these in place of <M>{"y_m(s)"}</M> gives <M>{"X_m^{t}(\\star)"}</M>{' '}
          and <M>{"X_m^{t}(N_{\\hat{T}_t}, A_{\\hat{T}_t})"}</M>, the project&rsquo;s forecasts at <M>{"t"}</M>, so the mechanism that
          forecasts the project also controls it. <Rev>A step deviates</Rev> on a numerical metric where its recorded value
          falls beyond its forecast at the tolerated risk, <Rev>in the context known when its inputs were recorded</Rev>, above
          it, or below it for a metric where more is better,
        </p>
        <Eq gloss="A step deviates on a metric where its recorded value falls beyond its forecast at the tolerated risk: above it, or below it where more is better.">{"y_m(s, i) > \\mathrm{forecast}(s, m, r, c) \\quad \\text{or, where more is better,} \\quad y_m(s, i) < \\mathrm{forecast}(s, m, r, c)"}</Eq>
        <p>
          so about a share <M>{"1 - r"}</M> of well-forecast steps deviate by design, and deviation is
          better read at the job or project level.
        </p>

      <p>
        <strong>Project</strong><strong>.</strong> Agents applying the process <Rev minor>derived from</Rev> a given selection, using tools and materials, to bring a product from an initial state to a desired state.{' '}
        That process and context, bundled into contracts, produce records in execution, which drive the
        forecasts of contracts on future projects. <Rev minor>Formally,</Rev> a project <M>{"i"}</M> at <Rev minor><M>{"t"}</M></Rev> is its selection <M>{"\\hat{T}_t"}</M>, the contracts of its jobs, each
        with the agent <M>{"a_j"}</M> it binds, <M>{"\\bot"}</M> until one takes it, and
        the records <M>{"\\tau_i"}</M> it accumulates in the trace as <Rev minor>its contracts</Rev> are fulfilled:
      </p>

        <Eq gloss="A project is its selection, the contracts of its jobs with the agents they bind, and its records in the trace.">{"\\mathrm{Project}_i = \\bigl(\\, \\hat{T}_t,\\ \\{ (C(j),\\ a_j) \\},\\ \\tau_i \\,\\bigr)"}</Eq>
        <p>
          Each part grows during execution: the selection extends, contracts are taken and re-issued, and records
          accumulate. The holder is the agent bound by a contract, and the records name who did the work, which may
          include others, such as a crew or the agent who executed steps before a handover.
        </p>


        <h3>Applying the model</h3>
        <p>
          <strong>The master specification.</strong> A node sits beneath what it affects, as an opening beneath the wall it
          is cut into, or a tumour beneath the organ it grows in. Descriptors are the attributes by which the domain
          describes what is delivered, such as a wall&rsquo;s length and height. A descriptor neither brings steps nor
          nests, so a variant that changes which steps run, or that has detail of its own, must be a node. A
          selection implies a change requirement, as read through the mapping to its master process. A node may name what is
          wanted, as a panel, or what is found, as an ailment.
        </p>
        <p>
          <strong>Interacting nodes</strong> may make work harder together than individually, as a roof with both a turret
          and a bay window. Where the combination is too rare to learn from, the nearest node above both can carry a
          complexity descriptor, to which each detail adds a value or which the specifier sets.
        </p>
        <p>
          <strong>Material quantities</strong> often have a minimum derivable from the descriptors, as a
          wall&rsquo;s dimensions give its timber. The quantity used is recorded and forecast whole, conditioned on
          that minimum, and is expected to exceed it with waste; a quantity below it is a tell. Where none is
          derivable, as for a drug titrated to response, the minimum is zero.
        </p>
        <p>
          <strong>The master process.</strong> Every step receives its inputs from another step, in its own job or
          another, or from outside the process, and passes any product to the steps that require it or out of the
          process, so every chain of products ends in what the project delivers. A step may pass nothing on, such as
          tidying a workstation, its value still counting towards the project&rsquo;s. When an
          optional step is skipped, its input passes on to the next step of its job that runs, which must be able to
          work from it, and in practice a job&rsquo;s work seldom ends on an optional step. A master authored this way
          is well formed: every step a selection derives receives each input it needs, from a step of the project or
          from outside the process, which an implementation can check for the selections it allows.
        </p>
        <Eq gloss="Every step a selection derives is reached, along a path of the process, from a step of the project or from outside the process.">{"\\forall\\, v \\in N_{\\hat{T}}\\ \\ \\exists\\, u \\in N_{\\hat{T}} \\cup \\{\\star\\} : u \\rightsquigarrow v"}</Eq>
        <p>
          <strong>How finely a job is broken into steps</strong> is a balance. A step marks a stage of the work that those doing it
          recognise (since agents coordinate by reading the process), not a handover, so its product can stay
          within its job. It is worth separating where its work scales with different descriptors from its
          neighbours&rsquo;, or where projects take or skip it independently. The finer
          the steps, the more boundaries there are to track, by hand or by telemetry, and where one goes untracked,
          the steps either side share its time, as Mark Out and Lay Out share the time before the first nail in
          Section 4. A skillset&rsquo;s work typically resolves into a few such steps.
        </p>
        <p>
          <strong>Repeated work</strong> enters a master in one of three ways. <Rev minor>First, work</Rev> repeated a number of times the
          selection determines, such as the panels a wall needs, is carried by node instances. <Rev minor>Second, work</Rev> repeated until a condition is met, such as reassessing a patient until stable, folds
          into the step&rsquo;s value in a project, so forecasts reflect its typical extent. <Rev minor>Rework, a step
          repeated because its output failed, folds in likewise, and may be measured by a metric of its own, such as
          rework time.</Rev> <Rev minor>Third, work</Rev> arriving from outside in any
          number, such as defects reported against software, each passing through several steps, enters as
          selections of its own, each arrival a project run through the same master.
        </p>
        <p>
          <strong>The fit.</strong> Any method that maps recorded <Rev minor>(descriptor, metric drawn on, metric)</Rev> tuples to a predicted
          distribution serves, from multivariate and non-linear regression to nearest-neighbour matching or a
          lightweight neural network at each step, each fit small and open to inspection because it sees only its
          step&rsquo;s records. What the model contributes is the structured, attributed history those methods need.
        </p>
        <p>
          <strong>Descriptors against the trace.</strong> The form of a descriptor&rsquo;s effect on a step&rsquo;s
          forecast is checked against the trace. Once context is accounted for, a spread that still varies with a
          descriptor&rsquo;s values shows its effect misrepresented, and one that stays wide shows something
          unexplained. How many records a fit needs depends on how much of the variation its descriptors and context
          explain, which varies by domain. The two can be confounded, as where the agents with most exposure take the
          largest jobs, and a missing descriptor and a missing context look alike until one is found.        </p>

      <h3>Illustration</h3>
      <p>
        Figure 1 draws a master specification and master process in miniature, with a project&rsquo;s
        selection (S, A and B but not C) and the process <M>{"G_{\\hat{T}}"}</M> derived from it drawn solid against the faded
        rest of the master.
      </p>

      <Figure caption={<>A master specification (left) and master process (right), the process laid out in skillset lanes. Grey dashed lines are the mapping from specification nodes to the steps they necessitate. Brown arrows carry products between a skillset&rsquo;s steps, teal dashed arrows carry products between skillsets and into and out of the process, and a step follows the one whose output it receives. A project&rsquo;s selected nodes and the steps they necessitate are drawn solid, and the rest of the master faded; squiggles within a faded step mark a product passing on through it.</>}>
        <MasterInstanceFigure />
      </Figure>

      <p>
        Figure 2 focuses on a single node (A) of Figure 1&rsquo;s selection, and two of the steps it
        necessitates (p2 and q2). A descriptor on A, d, scales the distribution of a metric y
        recorded at each of those steps.
      </p>

      <Figure caption={<>Node A and two of the steps it necessitates, isolated from Figure 1 in the same positions and lanes and raised into three dimensions, the mapping drawn as grey dashed lines on the floor. Height reads a value, descriptor d on A and metric y on each step, as the brackets mark.</>}>
        <ScalingFigure />
      </Figure>

      <p>
        On a new project d is known from the selection but y is not,
        so y is forecast from a fit to other projects&rsquo; (d, y) at the step, read at the tolerated
        risk (Figure 3).
      </p>

      <Figure caption={<>Grey points are <M>{"R"}</M>, other projects&rsquo; (d, y) at the step, and the dashed line <M>{"\\mathrm{fit}(R)"}</M>. At the new project&rsquo;s d, the teal bar is the distribution the fit gives for y, from its 10th to its 90th percentile, and the forecast its value at <M>{"r"}</M>, <M>{"Q_r"}</M>.</>}>
        <ForecastFigure />
      </Figure>

      <p>
        The figures reduce the forecast to a single descriptor, a single metric, and a linear regression, for
        clarity. In practice a metric at a step depends on several descriptors at once and on its context, so the
        fit is multivariate and conditioned on that context. A categorical descriptor cannot be read along an
        axis, and instead shifts or reshapes the fit, or separates the records it is drawn from. Each step&rsquo;s forecast, read this way, accumulates
        along the derived process of Figure 1 into the project&rsquo;s.
      </p>

      {/* Optional addition, parked in NOTES.md: the selection-instance figure and the process passage.
        <p>
          A selection is an instance of the master specification, a node appearing once for each time it is
          selected (Figure 4). Were Figure 1&rsquo;s B selected twice, two panels of different widths, say, each
          instance would carry its own value of d, and both would project onto the one node B, while the unselected
          C has no instance at all.
        </p>
        <Figure caption="The master specification of Figure 1 laid flat, with a selection raised above it as a tree of node instances. B is instanced twice, each instance with its own descriptor value, and both project onto the one node B. The unselected C has no instance.">
          <SelectionInstanceFigure />
        </Figure>
        <p>
          The process has a corresponding structure. Each step instance in <M>{"G_{\\hat{T}}"}</M> projects onto its
          step in <M>{"G"}</M>, as <M>{"\\hat{T}"}</M> projects onto <M>{"T"}</M>, though as a graph rather than a
          tree. Analysis after delivery could in principle recover that structure from the trace, assigning each
          execution to the node instances it served. The mapping does not always allow this. A step necessitated by
          several nodes serves them all at once, and which node instance an execution served cannot always be
          determined from its records, so the model derives the process from the selection rather than
          reconstructing it from the trace.
        </p>
      */}

      <h3>Scope</h3>
        <p>
          A project may bring any product from an initial state to a desired one, whatever its domain or scale, a
          patient as much as a house, and any metric the trace records may be forecast, its outcomes as well as its
          time and cost.
        </p>
      <p>
        The model forecasts what a contract requires, in time, materials and tools, and leaves the provision
        and scheduling of materials, tools and agents to an implementation. A contract states the <Rev minor>qualifications</Rev> its
        job requires, not whether its agent brings the tools or the project provides them. Any scheduling under finite resources,
        from self-selection to priority rules or a resource-constrained scheduler, can draw on what it gives. <Rev>The model knows which agents may take each job, but not when they are free,
        so its forecasts of elapsed time take each job&rsquo;s agent to be free when its inputs arrive.</Rev> Steps
        of different jobs run concurrently wherever the process allows, and work that spans another job&rsquo;s
        steps, as an anaesthetist keeps a patient under while the surgeon operates, is forecast at its own step, its
        overlap with the other job&rsquo;s steps left to that scheduling.
      </p>
      <Rev block>
        <p>
          A node may stand for a choice, its children the options, so that a selection instancing it must instance one
          of them. Enforcing this rule is left to an implementation.
        </p>
      </Rev>
      <p>
        The form of exposure, <Rev minor>the weights</Rev> <M>{"\\theta"}</M>, the fit, how the
        descriptor values combine where several instances necessitate one step, how a step&rsquo;s records combine
        into its value, how the parts of a context are weighted, the operators by which a metric accumulates along paths and the
        order assumed for a job&rsquo;s steps where the process leaves it open{' '}
        are left open as modelling choices.{' '}
                  Other purposes may call for operators other than the sum and the maximum, multiplication for a yield along a path, say,
          or the minimum for a capacity. The order may be the one performed, or, before then, taken from any
          ordering of all the project&rsquo;s steps consistent with the process, or one chosen to shorten the
          project, itself a resource-constrained scheduling problem with each resource a unit of capacity.
        
      </p>
    </>
  );
}
