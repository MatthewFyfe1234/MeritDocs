import { Figure, M, Eq, Rev } from '@/components/paper';
import { ScalingFigure, ForecastFigure, MasterInstanceFigure } from '../figures';

/** A definition's kind, beside its symbol: given (the domain's, before any project), recorded (a project's own) or
    derived (computed from these). Small caps in grey, so it reads apart from the maths. Marked as a revision,
    except inside a definition already in a revision block (inBlock), as marks never nest. */
const Kind = ({ k, inBlock }: { k: 'given' | 'recorded' | 'derived'; inBlock?: true }) => {
  const mark = <span style={{ fontVariant: 'small-caps', color: '#888', fontWeight: 400 }}>{k}</span>;
  return inBlock ? mark : <Rev>{mark}</Rev>;
};

export function TheModel() {
  return (
    <>
      <h2>The model</h2>

      <p>
        SPD concerns the execution of projects, which run on a given master specification, <Rev minor>master</Rev>{' '}
        process and mapping<Rev minor>, together the master</Rev>. The model formalises <Rev minor>the derivation of
        each project&rsquo;s process from its selection, its extension during execution, risk- and context-aware forecasting, eligibility and contracts
        read from the trace</Rev>.
      </p>

      <h3>Definitions</h3>

      <p>
        <Rev>Each definition is marked as <Kind k="given" inBlock /> objects, part of the domain before any project;{' '}
        <Kind k="recorded" inBlock /> data, a project&rsquo;s own; or <Kind k="derived" inBlock /> from these by
        functions.</Rev>
      </p>

      <p>
        <Rev minor>Throughout, the specification, the process, the selection and the agents are taken finite, and the
        trace is finite at any point.</Rev>
      </p>

      <Rev block>
        <p>
          <strong>Step <M>{"(s)"}</M></strong> <Kind k="given" inBlock /><strong>.</strong> The smallest unit of work
          the model forecasts, written <M>{"s"}</M>. It requires a set of tool functions <M>{"F(s)"}</M>, the operations it needs performed.
        </p>
      </Rev>

      <p>
        <strong>Master process <Rev minor><M>{"(G)"}</M></Rev></strong> <Kind k="given" /><strong>.</strong> <Rev minor>An acyclic directed graph that breaks delivery down into its
        possible steps. Each arc carries the product of one step to another, determining
        their precedence</Rev>. Write
        it <M>{"G = (N_s, A_{sp})"}</M>: <M>{"N_s"}</M> the steps<Rev minor> and</Rev> <M>{"A_{sp}"}</M> the step products.
      </p>

      <Eq parts={[
        { tex: "G = (N_s,\\ A_{sp})", gloss: "The master process is a graph of steps and the products passed between them." },
      ]} />

      <p>
        <Rev>Each arc <M>{"e"}</M> runs from <M>{"\\mathrm{src}(e)"}</M> to <M>{"\\mathrm{tgt}(e)"}</M>,
        with <M>{"\\star"}</M>, the terminal, as the source or target of a product supplied from outside the process or leaving
        it. A product required by several steps has an arc to each.</Rev>
      </p>

      <Rev block>
        <Eq gloss="Each arc has a source and a target, either possibly outside the process.">{"\\mathrm{src},\\ \\mathrm{tgt} : A_{sp} \\to N_s \\cup \\{\\star\\}"}</Eq>
      </Rev>

      <Rev block>
        <p>
          <strong>Metric <M>{"(m)"}</M></strong> <Kind k="given" inBlock /><strong>.</strong> A recorded property applicable across the master process&rsquo;s steps and products, and the
          materials and tools they use, either numerical or
          categorical, such as time, the energy or material used, or a clinical outcome, written <M>{"m"}</M>,
          its value written <M>{"y"}</M>.
        </p>
      </Rev>

      <p>
        <strong><Rev minor>Job <M>{"(j)"}</M></Rev></strong> <Kind k="given" /><strong>.</strong> <Rev minor>A group of steps that define one skillset, such as a trade&rsquo;s or a role&rsquo;s. Write</Rev>{' '}
        <M>{"N_j"}</M> <Rev minor>for the jobs, a single one written <M>{"j"}</M>.</Rev> Steps are assigned to jobs by a grouping <M>{"J : N_s \\to N_j"}</M>.
      </p>

      <Eq parts={[
        { tex: "J : N_s \\to N_j", gloss: "Every step belongs to exactly one job." },
      ]} />

      <p>
        <strong>Product <Rev minor><M>{"(e)"}</M></Rev></strong> <Kind k="given" /><strong>.</strong> <Rev minor>What a unit of work delivers, whether a step, a job or the whole process. Many
        products serve only the next step within the same job, and others cross a job boundary to serve steps in other
        jobs.</Rev> <Rev>Products that leave the process fulfil the specification, each at once the output of its step, its job
        and the whole process. The formal model deals only in step products, each carried by an
        arc <M>{"e \\in A_{sp}"}</M> to each step that requires it in the master process.</Rev> <Rev>A product may have metrics, such as the time
        concrete takes to set before the step it reaches can begin.</Rev>
      </p>

      <p>
        <strong>Master specification <Rev minor><M>{"(T)"}</M></Rev></strong> <Kind k="given" /><strong>.</strong> A rooted tree that breaks <Rev minor>down all that can be delivered into its</Rev> possible{' '}
        <Rev minor>nodes</Rev><Rev>, each a part, a feature or a condition of what lies above it</Rev>. <Rev>Its root is the deliverable as a whole, and lower levels break it down as far as needed.</Rev> Write it <M>{"T = (N, A)"}</M>: <M>{"N"}</M> the <Rev minor>nodes</Rev><Rev minor>, a
        single one written <M>{"x"}</M>,</Rev> and <M>{"A"}</M> the parent-child relations. <Rev minor>Descriptors are specified for each node.</Rev>
      </p>

      <Eq gloss={<Rev minor>The master specification is a tree of nodes (parts, features and conditions) joined by parent-child relations.</Rev>}>{"T = (N,\\ A)"}</Eq>

      <p>
        <Rev>A node is also a product where a step makes it and passes it on, so every product is delivered by one
        job&rsquo;s skillset, though it may also complete a team&rsquo;s work or the project&rsquo;s. A node that only
        routes the work (a body region or a structural material) decides which teams and steps follow, and
        the nodes below a product describe it.</Rev>
      </p>

      <p>
        <strong>Descriptor <Rev minor><M>{"(d)"}</M></Rev></strong> <Kind k="given" /><strong>.</strong> An attribute attached to a node of the master specification,{' '}
        <Rev minor>either</Rev> numerical or categorical. <Rev minor>A node <M>{"x"}</M>&rsquo;s descriptors are written</Rev> <M>{"D_x = (d_1, \\dots, d_k)"}</M>; on an instance
        each <Rev minor>may take</Rev> a value. <Rev>A descriptor may be derived from others.</Rev>
      </p>

      <p>
        <Rev minor><strong>Selection <M>{"(\\hat{T})"}</M></strong></Rev> <Kind k="recorded" /><strong>.</strong> <Rev>A forest <M>{"\\hat{T}"}</M> of instances of the master specification, each tree an
        instance of a subtree of <M>{"T"}</M> containing its root, describing one unit of the product, its parts,
        features and conditions, whether to be made or remedied, so a project may bring several units to their
        desired state. A node may be
        instanced any number of times, each instance <M>{"\\hat{x}"}</M> of a node <M>{"x"}</M> with its own
        descriptor values.</Rev>
      </p>

      <p>
        <strong>Mapping <Rev minor><M>{"(\\mu)"}</M></Rev></strong> <Kind k="given" /><strong>.</strong> A deterministic association of each node of the master specification with the
        steps in the master process it necessitates: a given <Rev minor>node</Rev> always necessitates the
        same steps. A step may be necessitated by more than one node, so the steps of different nodes may overlap.
        Write it as a map <M>{"\\mu : N \\to 2^{N_s}"}</M>,
        from <Rev minor>nodes</Rev> to the sets of steps they necessitate.
      </p>

      <Eq gloss="Each node of the specification necessitates a set of steps.">{"\\mu : N \\to 2^{N_s}"}</Eq>

      <p>
        <strong>Derivation <Rev minor><M>{"(G_{\\hat{T}})"}</M></Rev></strong> <Kind k="derived" /><strong>.</strong> <Rev>The project&rsquo;s process, its steps and their order, derived from the selection
        through the mapping and the master process. Each distinct node instanced in <M>{"\\hat{T}"}</M> necessitates its
        steps through the mapping, and together these are the project&rsquo;s steps <M>{"N_{\\hat{T}}"}</M>.</Rev>
      </p>

      <Rev block>
        <Eq gloss="A project's steps are those its node instances necessitate, each appearing once.">{"N_{\\hat{T}} = \\bigcup\\nolimits_{\\hat{x} \\in \\hat{T}} \\mu(x)"}</Eq>
      </Rev>

      <p>
        <Rev>Write <M>{"u \\rightsquigarrow v"}</M> where a path of the master process leads from <M>{"u"}</M> to <M>{"v"}</M>, a
        step or <M>{"\\star"}</M>, and any steps between them lie outside the project and in <M>{"v"}</M>&rsquo;s job. A
        product thus leaves a job only from the step that makes it, and a path through another job&rsquo;s skipped
        step, such as a route the project does not take, orders nothing. A step that follows one its
        job skips receives what the skipped step would have received, in place of what it would have made. Write <M>{"e \\rightsquigarrow v"}</M> where such a
        path begins with product <M>{"e"}</M>. The project&rsquo;s process <M>{"G_{\\hat{T}}"}</M> orders its
        steps by these paths, and its products, <M>{"A_{\\hat{T}}"}</M>, are those its steps make and those from
        outside the process that reach them.</Rev>
      </p>

      <Rev block>
        <Eq gloss="A project's process orders its steps wherever such a path leads from one to the other.">{"G_{\\hat{T}} = \\bigl(N_{\\hat{T}},\\ \\bigl\\{\\, (u, v) \\in N_{\\hat{T}}^2 : u \\rightsquigarrow v \\,\\bigr\\}\\bigr)"}</Eq>
        <Eq gloss="A project's products are those its steps make and those from outside the process that reach its steps.">{"A_{\\hat{T}} = \\bigl\\{\\, e \\in A_{sp} : \\mathrm{src}(e) \\in N_{\\hat{T}} \\ \\lor\\ \\bigl(\\mathrm{src}(e) = \\star \\land \\exists\\, v \\in N_{\\hat{T}} : e \\rightsquigarrow v\\bigr) \\,\\bigr\\}"}</Eq>
      </Rev>


      <p>
        <Rev minor><strong>Extension <M>{"(\\hat{T}')"}</M></strong></Rev> <Kind k="recorded" /><strong>.</strong> <Rev>Selection and derivation can continue during
        execution. The selection grows to some <M>{"\\hat{T}' \\supseteq \\hat{T}"}</M>, still a selection, and the
        project&rsquo;s steps to <M>{"N_{\\hat{T}'} \\supseteq N_{\\hat{T}}"}</M>, derived from it as before, while a further instance of a node already selected
        adds its descriptor values at that node&rsquo;s steps. An extension reaching a step already complete is
        discussed in Section 6.</Rev>
      </p>

      <p>
        <strong>Material <Rev minor><M>{"(w)"}</M></Rev></strong> <Kind k="given" /><strong>.</strong> <Rev>What a node may require, applied or embodied by its steps, such as timber, a fastener,
        paint or a dose of a drug</Rev>, written <M>{"w"}</M>. <Rev>Its quantity may have a minimum derivable from the
        node&rsquo;s descriptors, and is forecast from the trace conditioned on it.</Rev>
      </p>

      <p>
        <strong>Tool <Rev minor><M>{"(g)"}</M></Rev></strong> <Kind k="given" /><strong>.</strong> <Rev>What provides a function a step requires</Rev>, such as equipment,
        software, a vehicle, or a consumable like sandpaper or a face mask, written <M>{"g"}</M><Rev>; it provides a
        set of functions <M>{"\\mathrm{Qual}(g)"}</M>, its qualifications, and is qualified for a
        step <M>{"s"}</M> where <M>{"\\mathrm{Qual}(g) \\cap F(s) \\neq \\varnothing"}</M>.</Rev>
      </p>

      <p>
        <strong>Agent <Rev minor><M>{"(a)"}</M></Rev></strong> <Kind k="given" /><strong>.</strong> <Rev minor>An autonomous actor</Rev><Rev>, such as a person or a crew,</Rev> that performs steps<Rev> using tools and materials</Rev><Rev minor>, written <M>{"a"}</M></Rev>; it holds a set of skillsets <Rev minor><M>{"\\mathrm{Qual}(a)"}</M></Rev><Rev> <M>{"\\subseteq N_j"}</M></Rev>, its qualifications.
      </p>

      <p>
        <strong>Trace <Rev minor><M>{"(\\tau)"}</M></Rev></strong> <Kind k="recorded" /><strong>.</strong> An accumulating set of records<Rev>, written <M>{"\\tau"}</M>, committed as agents execute the steps of
        projects</Rev>. <Rev>Each ties a project <M>{"i"}</M>, a
        step <M>{"s"}</M> executed in it at time <M>{"t"}</M>, the materials <M>{"w"}</M> and
        tools <M>{"g"}</M> drawn on and the agents <M>{"a"}</M> that executed it, to one metric <M>{"m"}</M> and its
        value <M>{"y"}</M>.</Rev> Beyond the project, step, metric and value, any field may go
        unrecorded, written <M>{"\\bot"}</M>, as distinct from an empty set of tools or materials, which records that
        none were used. <Rev minor>A partial record is useful in proportion to what it holds.</Rev>
      </p>

      <Rev block>
        <Eq gloss="Each record holds one metric's value at a step in a project, and whichever of the time, materials, tools and agents were recorded.">{"\\tau = \\bigl\\{\\,(i,\\ s,\\ t,\\ w,\\ g,\\ a,\\ m,\\ y)\\,\\bigr\\}"}</Eq>
      </Rev>

      <Rev block>
        <p>
          <strong>Context <M>{"(c)"}</M></strong> <Kind k="recorded" inBlock /><strong>.</strong> Anything the trace records that a forecast can be conditioned on,
          or exposure counted in, such as an agent, a tool, a material, a team&rsquo;s size or the time of day, or an attribute of what a
          record names, such as an agent&rsquo;s certification or a tool&rsquo;s age, alone, in combination, as a crew working
          together, or as a set, such as the agents eligible for a job or those of similar exposure, a record matching a set where it names any
          member,
          written <M>{"c"}</M>. It may include the records of earlier steps in the same project, such as who designed
          what is being fabricated. The empty context, written <M>{"\\varnothing"}</M>, conditions on nothing, so
          every record counts.
        </p>
      </Rev>

      <p>
        <strong>Exposure <Rev minor><M>{"(n_c)"}</M></Rev></strong> <Kind k="derived" /><strong>.</strong> <Rev>The extent of the trace&rsquo;s records that name a
        context <M>{"c"}</M>, as an agent&rsquo;s experience or a tool&rsquo;s wear, over a set of steps, such as all
        those a tool is used in, or a single step <M>{"s"}</M>. It is measured in a metric&rsquo;s recorded values
        or in a descriptor&rsquo;s values on the node instances that necessitate the step, as appropriate. Exposure gained outside the trace, such as a hired tool&rsquo;s prior wear or an agent&rsquo;s
        previous role, may be credited by hand, as it must be at a step no agent has yet executed. At a step <M>{"s"}</M>, its extent in the trace is
        written <M>{"n_c^{\\tau}(s)"}</M>, what is credited <M>{"\\tilde{n}_c(s)"}</M>, and the two
        together <M>{"n_c(s)"}</M>, written <M>{"n_a(s)"}</M> for an agent&rsquo;s experience,
        and <M>{"n_{c,d}(s)"}</M> where it is measured in a descriptor <M>{"d"}</M>.</Rev>
      </p>

      <Rev block>
        <Eq gloss="Exposure to a step is its extent in the trace plus any credited by hand.">{"n_c(s) = n_c^{\\tau}(s) + \\tilde{n}_c(s)"}</Eq>
      </Rev>

      <Rev block>
        <p>
          Measured in a descriptor <M>{"d"}</M>, the extent in the trace sums the descriptor&rsquo;s values on the
          instances that necessitate the step, over the projects whose records at the step name <M>{"c"}</M>, written{' '}
          <M>{"P_c(s)"}</M>, each instance counted once, whichever nodes carry <M>{"d"}</M>.
        </p>
        <Eq gloss="Exposure measured in a descriptor sums its values on the instances that necessitated the step, over the projects whose records there name the context.">{"n_{c,d}^{\\tau}(s) = \\sum\\nolimits_{i \\in P_c(s)} \\ \\sum\\nolimits_{\\hat{x} \\in \\hat{T}_i : s \\in \\mu(x)} d(\\hat{x})"}</Eq>
      </Rev>

      <p>
        <strong>Eligibility <Rev minor><M>{"(\\mathrm{Elig})"}</M></Rev></strong> <Kind k="derived" /><strong>.</strong> <Rev>Whether a context may take part in a job&rsquo;s
        work. It rests partly on what a context holds before the trace bears on it, such as an agent&rsquo;s
        qualifications, a tool&rsquo;s inspection or a material&rsquo;s certificate of conformity, and partly on what
        the trace records of it. The second is set by criteria. A criterion applies to any
        context, admitting it where its exposure or its performance, as the trace
        records them, lies in a set of admissible values. It is set on a node and applies at each step the node
        necessitates in a project that selects it.</Rev>
      </p>

      <p>
        <Rev>This paper explores eligibility as it bears on offering a contract: an agent&rsquo;s qualifications, and
        one kind of criterion, a floor on the agent&rsquo;s exposure or performance, through which a growing record
        admits an agent to work it could not take before.</Rev> An agent is eligible for a job it is qualified{' '}
        <Rev>for and meets every floor applying at the job&rsquo;s steps. A floor</Rev><Rev>,
        written <M>{"\\lambda_{x,d}"}</M>, is set on a
        descriptor <M>{"d"}</M> of a node <M>{"x"}</M>: the agent&rsquo;s exposure in that descriptor,{' '}
        <M>{"n_{a,d}(s)"}</M>, must reach it at each step <M>{"x"}</M> necessitates, a descriptor with no floor set
        having <M>{"\\lambda_{x,d} = 0"}</M>. A floor may instead be set on performance, the agent&rsquo;s forecast at the step taking the place
        of <M>{"n_{a,d}(s)"}</M> below, with the inequality reversed for a metric where more is worse, since forecasts can be conditioned on a named agent. The eligible agents are written <M>{"\\mathrm{Elig}(j, \\hat{T})"}</M>, or <M>{"\\mathrm{Elig}(j)"}</M> where the
        selection is clear</Rev>.
      </p>

      <Rev block>
        <Eq gloss="An agent is eligible for a job when qualified for it and its exposure reaches the floor at every step of the job in the project.">{"\\mathrm{Elig}(j, \\hat{T}) = \\{\\, a : j \\in \\mathrm{Qual}(a),\\ n_{a,d}(s) \\geq \\lambda_{x,d}\\ \\forall \\hat{x} \\in \\hat{T},\\ s \\in \\mu(x),\\ J(s) = j,\\ d \\in D_x \\,\\}"}</Eq>
      </Rev>

      <p>
        <strong>Forecast</strong> <Kind k="derived" /><strong>.</strong> A predicted value for <Rev minor>a metric</Rev>, based on <Rev>the descriptors and</Rev> the trace. <Rev>For each step, a
        metric&rsquo;s value <M>{"y_m(s)"}</M> is distributed, as <M>{"\\mathcal{F}_m"}</M>, according to its
        context <M>{"c"}</M>. It scales with numerical descriptors and is separated by categorical
        ones, their effect written <M>{"\\theta(D)"}</M>. Here <M>{"D"}</M> stands for the values of the descriptors
        chosen as bearing on the step, from any node instance of the selection, written <M>{"D(s, i)"}</M> in project <M>{"i"}</M>. A step necessitated by{' '}
        several instances runs once in a project, its forecast drawing on all their values, their count included,
        and its value <M>{"y_m(s, i)"}</M> combining its records there. A product&rsquo;s
        value <M>{"y_m(e)"}</M> is forecast by the function of descriptors that gives it, <M>{"\\psi_{m,e}"}</M>, using
        the values of the descriptors chosen as bearing on the product, <M>{"D(e, i)"}</M>. A metric of a material or tool used at a step is forecast in the same way.</Rev>
      </p>

      <Eq gloss="A metric's value at a step follows a distribution shaped by the descriptors and conditioned on a context.">{"y_m(s) \\,\\sim\\, \\mathcal{F}_m\\bigl(\\theta(D),\\ s,\\ c\\bigr)"}</Eq>

      <Rev block>
        <Eq gloss="A product's value is distributed by a function of the descriptors bearing on it.">{"y_m(e) \\,\\sim\\, \\psi_{m,e}\\bigl(D(e, i)\\bigr)"}</Eq>
      </Rev>

      <p>
        <Rev>A step&rsquo;s forecast draws on <M>{"I_c(s, m)"}</M>, the projects <M>{"i'"}</M> with records of the metric
        at the step matching <M>{"c"}</M>, each giving a
        point <M>{"(D(s, i'),\\ y_m(s, i'))"}</M> from those records alone.
        Together these points are <M>{"R"}</M>, and <M>{"\\mathrm{fit}(R)"}</M> is a fit over them of <M>{"\\mathcal{F}_m"}</M> and the
        descriptors&rsquo; effect <M>{"\\theta"}</M> within it. Circumstances may call for the empty context, or for any part or
        combination of parts of <M>{"c"}</M>, weighted by what its records tell. Where a metric
        depends on the value of another, set during execution, that value enters the fit alongside the
        descriptors, and the forecast is read at the value proposed.</Rev> The forecast<Rev>, written{' '}
        <M>{"\\mathrm{forecast}(s, m, r, c)"}</M>, with <M>{"i"}</M> the project being forecast,</Rev> reads off the fit at <Rev>a quantile level</Rev> <M>{"r"}</M>, its <M>{"r"}</M>-percentile <M>{"Q_r"}</M><Rev>, so
        that <M>{"1 - r"}</M> is the tolerated risk of overrun, with <M>{"Q_{1-r}"}</M> read instead for a metric where more is better</Rev>. <Rev minor>A lower tolerance for overrun takes
        a higher percentile, a more conservative value.</Rev> <Rev>Where the trace gives no fit, it takes a
        given forecast, from a heuristic or an expert&rsquo;s judgement that
        may itself scale with the descriptors.</Rev> <Rev>A categorical metric is forecast as its distribution
        over its categories, read as the probability of each, and has no percentile.</Rev>
      </p>

      <Rev block>
        <Eq gloss={<>The forecast for a metric is the <M>{"r"}</M>-percentile of a fit over past projects&rsquo; descriptor values and recorded values, evaluated at the step&rsquo;s descriptor values.</>}>{"\\mathrm{forecast}(s, m, r, c) = Q_r\\bigl(\\, \\mathrm{fit}(R)(D(s, i)) \\,\\bigr), \\quad R = \\bigl\\{\\, \\bigl(D(s, i'),\\ y_m(s, i')\\bigr) : i' \\in I_c(s, m) \\,\\bigr\\}"}</Eq>
      </Rev>

      <Rev block>
        <p>
          <strong>Accumulation <M>{"(X_m)"}</M></strong> <Kind k="derived" inBlock /><strong>.</strong> A numerical metric&rsquo;s forecast distributions accumulate across the
          project&rsquo;s process in two ways, both taking each step&rsquo;s value as independent of the others, given the descriptors and context its forecast
          conditions on. Both are written <M>{"X_m"}</M>, the first taking sets of steps and products, the second a
          step or product, with the set it runs within as a superscript.
        </p>
        <p>
          The first is a total, written <M>{"X_m(S, E)"}</M>, summing the values over any set <M>{"S"}</M> of the
          project&rsquo;s steps and <M>{"E"}</M> of its products, such as a job&rsquo;s or the project&rsquo;s. For a job&rsquo;s time, the total is its
          working time.
        </p>
        <Eq gloss="A total sums the values of any set of steps and products.">{"X_m(S, E) = \\sum\\nolimits_{s \\in S} y_m(s) + \\sum\\nolimits_{e \\in E} y_m(e)"}</Eq>
        <p>
          The second runs along the paths within any set <M>{"S"}</M> of the project&rsquo;s steps (all of them by
          default), such as those between two points of the process, each the start or end of a step. From a step&rsquo;s end, its own value is left out, the products it passes on still counting.
          It uses a pair of operators chosen for what the accumulation is needed for: <M>{"\\otimes_m"}</M> extends a value along a path, and <M>{"\\oplus_m"}</M> merges the values
          that converge at the step. Each has an identity for where there is nothing to extend by or merge. Where the
          order of an agent&rsquo;s steps bears on the metric, as for elapsed time, the model takes a job&rsquo;s
          steps to be performed one at a time, ordering any two the process leaves unordered by any one ordering of
          all the project&rsquo;s steps consistent with the process, the values accumulated differing with the
          choice. The steps of <M>{"v"}</M>&rsquo;s job ordered before it are written <M>{"\\mathrm{ord}(v)"}</M>.
          A product from outside the process, real or standing only for the wait before work can begin, carries its
          value from the identity, and a product leaving it extends its source&rsquo;s value
          into the terminal <M>{"\\star"}</M>, where the project&rsquo;s value, <M>{"X_m(\\star)"}</M>, accumulates. Either may
          carry no value, the identity. A step that passes nothing on, to another of the project&rsquo;s steps or out of
          the process, such as tidying a workstation, extends its value into <M>{"\\star"}</M> likewise. A product&rsquo;s accumulated value is its source step&rsquo;s, or the
          identity where its source lies outside <M>{"S"}</M>, extended by its own.
        </p>
        <Eq gloss="A product's accumulated value is its source step's, or the identity where its source lies outside the set, extended by the product's own.">{"X_m^S(e) = \\begin{cases} X_m^S(\\mathrm{src}(e)) \\otimes_m y_m(e) & \\mathrm{src}(e) \\in S \\\\ y_m(e) & \\text{otherwise} \\end{cases}"}</Eq>
        <p>
          The value accumulated through step <M>{"v"}</M>, written <M>{"X_m^S(v)"}</M>, or <M>{"X_m(v)"}</M> where <M>{"S"}</M> is
          all the project&rsquo;s steps, merges the accumulated values of the products that reach it, and
          includes <M>{"v"}</M>&rsquo;s own.
        </p>
        <Eq gloss="A metric's value accumulated through a step merges the values of the products reaching it, and extends them by the step's own value.">{"X_m^S(v) = \\Bigl(\\, \\bigoplus\\nolimits_{m}\\ \\bigl\\{\\, X_m^S(e) : e \\rightsquigarrow v \\,\\bigr\\} \\Bigr) \\otimes_m y_m(v)"}</Eq>
        <p>
          For elapsed time, <M>{"\\otimes_m"}</M> is addition and <M>{"\\oplus_m"}</M> the maximum, with the
          project&rsquo;s start, 0, as its identity, since a step can start
          only once its last input arrives, and the merge also takes in the steps in <M>{"\\mathrm{ord}(v) \\cap S"}</M>,
          whose agent must finish them first, so <M>{"X_{\\mathrm{time}}(v)"}</M> is the earliest <M>{"v"}</M> can
          finish, and <M>{"X_{\\mathrm{time}}(\\star)"}</M> the length of the critical path. Where converging paths
          share an upstream step, their values are correlated even when the steps are independent, so the maximum
          approximates the merge rather than giving it exactly. As in the critical path method, it is not
          resource-constrained, taking each job&rsquo;s agent to be free when its inputs arrive, so it leaves out any
          wait for agents shared with other work.
        </p>
      </Rev>

      <p>
        <strong>Contract <Rev minor><M>{"(C)"}</M></Rev></strong> <Kind k="derived" /><strong>.</strong> The unit offered for self-selection, a job within the <Rev minor>project&rsquo;s process</Rev>.{' '}
        <Rev>Writing <M>{"S_j"}</M> for the job&rsquo;s steps in the project, its inputs <M>{"\\mathrm{in}(j)"}</M> are
        the products it requires from outside <M>{"S_j"}</M>, and its outputs <M>{"\\mathrm{out}(j)"}</M> those it
        produces for outside it. The tool functions it requires, <M>{"F(j)"}</M>, are those its steps require.</Rev>
      </p>

      <Rev block>
        <Eq gloss="A job's steps in the project are those the grouping assigns to it.">{"S_j = \\{\\, s \\in N_{\\hat{T}} : J(s) = j \\,\\}"}</Eq>
        <Eq gloss="A job's inputs are the products another job in the project, or the outside of the process, passes on along a path into its steps.">{"\\mathrm{in}(j) = \\{\\, e \\in A_{sp} : \\mathrm{src}(e) \\in (N_{\\hat{T}} \\cup \\{\\star\\}) \\setminus S_j,\\ \\exists\\, v \\in S_j : e \\rightsquigarrow v \\,\\}"}</Eq>
        <Eq gloss="Its outputs are the products its steps pass on along a path to another job in the project or out of the process.">{"\\mathrm{out}(j) = \\{\\, e \\in A_{sp} : \\mathrm{src}(e) \\in S_j,\\ \\exists\\, v \\in (N_{\\hat{T}} \\cup \\{\\star\\}) \\setminus S_j : e \\rightsquigarrow v \\,\\}"}</Eq>
        <Eq gloss="The tool functions a job requires are those its steps require.">{"F(j) = \\bigcup\\nolimits_{s \\in S_j} F(s)"}</Eq>
      </Rev>

      <p>
        <Rev minor>The contract, written <M>{"C(j)"}</M>, comprises</Rev> <M>{"\\mathrm{in}(j)"}</M>, <M>{"\\mathrm{out}(j)"}</M>, <Rev><M>{"F(j)"}</M></Rev> and
        the forecasts <M>{"\\varphi(j)"}</M>. <Rev minor>For each</Rev><Rev> numerical</Rev><Rev minor> metric, the baseline forecast is its total over the job&rsquo;s steps, read
        at <M>{"r"}</M></Rev><Rev>, a percentile of the sum rather than a sum of the steps&rsquo; percentiles. Its context is the agents
        in <M>{"\\mathrm{Elig}(j)"}</M>, since one of them will do the work.</Rev>
      </p>

      <Rev block>
        <Eq gloss="A contract is a job's inputs, outputs, required tool functions and aggregated forecasts.">{"C(j) = \\bigl(\\,\\mathrm{in}(j),\\ \\mathrm{out}(j),\\ F(j),\\ \\varphi(j)\\,\\bigr)"}</Eq>
      </Rev>

      <p>
        A contract <M>{"C(j)"}</M> is offered to every agent in <M>{"\\mathrm{Elig}(j)"}</M> and becomes binding on
        whichever self-selects it<Rev>, its forecasts standing as agreed. An extension may add steps to a job
        already taken, or an instance of a node that maps to them, or change its inputs or outputs. The contract is
        then re-issued, with <M>{"\\varphi(j)"}</M> recomputed, to the same agent if they are
        in <M>{"\\mathrm{Elig}(j, \\hat{T}')"}</M>, and offered again to <M>{"\\mathrm{Elig}(j, \\hat{T}')"}</M> otherwise.
        Offered again, it covers only the job&rsquo;s steps not yet complete, those complete staying with the agent that
        executed them. Unless offered again, it stays binding on its
        holder until every step of the job is complete, and until then the job&rsquo;s progress is read against its
        forecasts.</Rev>
      </p>

      <Rev block>
        <p>
          <strong>Execution</strong> <Kind k="derived" inBlock /><strong>.</strong> The running of a project or contract,
          until its outputs are delivered. A step is complete once its outputs are delivered, or, where
          those are not recorded, once a later step&rsquo;s are, or, for a step with none, once its records are
          committed. Any metric not recorded by then stays unrecorded. Write <M>{"\\hat{T}_t"}</M> for the selection at time <M>{"t"}</M>,
          and <M>{"K_t \\subseteq N_{\\hat{T}_t}"}</M> for the steps complete by <M>{"t"}</M>. Each step&rsquo;s value at <M>{"t"}</M> is
          its recorded value if the step is complete and the metric recorded there, and its distributed value
          otherwise, conditioned on the context then known:
        </p>
        <Eq gloss="At time t, a complete step contributes its recorded value for a metric recorded there, and otherwise its distributed value.">{"y_m^{t}(s) = \\begin{cases} y_m(s, i) & s \\in K_t \\wedge y_m(s, i) \\neq \\bot \\\\ y_m(s) & \\text{otherwise} \\end{cases}"}</Eq>
        <p>
          Accumulating these in place of <M>{"y_m(s)"}</M> gives <M>{"X_m^{t}(\\star)"}</M>{' '}
          and <M>{"X_m^{t}(N_{\\hat{T}_t}, A_{\\hat{T}_t})"}</M>, the project&rsquo;s forecasts at <M>{"t"}</M>, so the mechanism that
          forecasts the project also controls it. A completed step deviates on a numerical metric where its recorded value
          falls beyond its forecast at the tolerated risk, in the context known when the step became ready, above
          it, or below it for a metric where more is better,
        </p>
        <Eq gloss="A completed step deviates on a metric where its recorded value falls beyond its forecast at the tolerated risk: above it, or below it where more is better.">{"y_m(s, i) > \\mathrm{forecast}(s, m, r, c) \\quad \\text{or, where more is better,} \\quad y_m(s, i) < \\mathrm{forecast}(s, m, r, c)"}</Eq>
        <p>
          so about a share <M>{"1 - r"}</M> of well-forecast steps deviate by design, and deviation is
          better read at the job or project level. A project is complete when every step of its selection is, with no
          further extension expected, <M>{"K_t = N_{\\hat{T}_t}"}</M>.
        </p>
      </Rev>

      <p>
        <Rev minor><strong>Project</strong> <Kind k="recorded" inBlock /><strong>.</strong> Agents applying the process a given selection derives, using tools and materials, to bring a product from an initial state to a desired state.</Rev>{' '}
        <Rev>That process and context, bundled into contracts, produce records in execution, which drive the
        forecasts of contracts on future projects. In the
        model&rsquo;s terms, then, a project <M>{"i"}</M> at time <M>{"t"}</M> is its selection <M>{"\\hat{T}_t"}</M>, the contracts of its jobs, each
        with the agent <M>{"a_j"}</M> it binds, <M>{"\\bot"}</M> until one takes it, and
        the records <M>{"\\tau_i"}</M> it accumulates in the trace as they are fulfilled:</Rev>
      </p>

      <Rev block>
        <Eq gloss="A project is its selection, the contracts of its jobs with the agents they bind, and its records in the trace.">{"\\mathrm{Project}_i = \\bigl(\\, \\hat{T}_t,\\ \\{ (C(j),\\ a_j) \\},\\ \\tau_i \\,\\bigr)"}</Eq>
        <p>
          Each part grows during execution: the selection extends, contracts are taken and re-issued, and records
          accumulate. The holder is the agent bound by a contract, and the records name who did the work, which may
          include others, such as a crew or the agent who executed steps before a handover.
        </p>
      </Rev>


      <Rev block>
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
          <strong>Repeated work</strong> enters a master in one of three ways. Work repeated a number of times the
          selection determines, such as the panels a wall needs, is carried by node instances. Work repeated until a condition is met, such as reassessing a patient until stable, folds
          into the step&rsquo;s value in a project, so forecasts reflect its typical extent. So does rework, a step
          repeated because its output failed, which is recorded like any other execution and can be measured by a
          metric of its own, rework time, say, within the step&rsquo;s total time. Work arriving from outside in any
          number, such as defects reported against software, each passing through several steps, enters as
          selections of its own, each arrival a project run through the same master.
        </p>
        <p>
          <strong>The fit.</strong> Any method that maps recorded (descriptor, metric) tuples to a predicted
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
      </Rev>

      <h3>Illustration</h3>
      <p>
        <Rev minor>Figure 1 draws a master specification and master process in miniature, with a project&rsquo;s
        selection (S, A and B but not C) and the process <M>{"G_{\\hat{T}}"}</M> derived from it drawn solid against the faded
        rest of the master.</Rev>
      </p>

      <Figure caption={<>A master specification (left) and master process (right), the process laid out in skillset lanes. Grey dashed lines are the mapping from specification nodes to the steps they necessitate. Brown arrows carry <Rev minor>products</Rev> between a skillset&rsquo;s steps, teal dashed arrows carry products between skillsets<Rev> and into and out of the process</Rev>, and a step follows the one whose output it receives. A project&rsquo;s selected nodes and the steps they <Rev minor>necessitate</Rev> are drawn solid, and the rest of the master faded<Rev>; squiggles within a faded step mark a product passing on through it</Rev>.</>}>
        <MasterInstanceFigure />
      </Figure>

      <p>
        <Rev minor>Figure 2 focuses on a single node (A) of Figure 1&rsquo;s selection, and two of the steps it
        necessitates (p2 and q2).</Rev> A descriptor on A, <Rev minor>d</Rev>, scales the distribution of a metric y
        recorded at each of those steps.
      </p>

      <Figure caption={<><Rev minor>Node A and two of the steps it necessitates, isolated from Figure 1 in the same positions and lanes and raised into three dimensions, the mapping drawn as grey dashed lines on the floor.</Rev> Height reads a value, descriptor <Rev minor>d</Rev> on A and metric y on each step, as the brackets mark.</>}>
        <ScalingFigure />
      </Figure>

      <p>
        On a new project <Rev minor>d</Rev> is known from the <Rev minor>selection</Rev> but y is not,
        so <Rev minor>y is forecast from a fit to other projects&rsquo; (d, y) at the step, read at the tolerated
        risk</Rev> (Figure 3).
      </p>

      <Figure caption={<Rev>Grey points are <M>{"R"}</M>, other projects&rsquo; (d, y) at the step, and the dashed line <M>{"\\mathrm{fit}(R)"}</M>. At the new project&rsquo;s d, the teal bar is the distribution the fit gives for y, from its 10th to its 90th percentile, and the forecast its value at <M>{"r"}</M>, <M>{"Q_r"}</M>.</Rev>}>
        <ForecastFigure />
      </Figure>

      <p>
        The figures reduce the forecast to a single descriptor, a single metric, and a <Rev minor>linear regression</Rev>, for
        clarity. In practice <Rev minor>a metric at a step depends on several descriptors at once and on its context, so the
        fit is multivariate and conditioned on that context</Rev>. <Rev>A categorical descriptor cannot be read along an
        axis, and instead shifts or reshapes the fit, or separates the records it is drawn from.</Rev> <Rev>Each step&rsquo;s forecast, read this way, accumulates
        along the derived process of Figure 1 into the project&rsquo;s.</Rev>
      </p>

      {/* Optional addition, parked in NOTES.md: the selection-instance figure and the process passage.
      <Rev block>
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
      </Rev>
      */}

      <h3>Scope</h3>
      <Rev block>
        <p>
          A project may bring any product from an initial state to a desired one, whatever its domain or scale, a
          patient as much as a house, and any metric the trace records may be forecast, its outcomes as well as its
          time and cost.
        </p>
      </Rev>
      <p>
        <Rev>The model forecasts what a contract requires, in time, materials and tools, and leaves the provision
        and scheduling of materials, tools and agents to an implementation. A contract states the tool functions its
        job requires, not whether its agent brings the tools or the project provides them. Any scheduling under finite resources,
        from self-selection to priority rules or a resource-constrained scheduler, can draw on what it gives. Steps
        of different jobs run concurrently wherever the process allows, and work that spans another job&rsquo;s
        steps, as an anaesthetist keeps a patient under while the surgeon operates, is forecast at its own step, its
        overlap with the other job&rsquo;s steps left to that scheduling.</Rev>
      </p>
      <p>
        The form of exposure, the descriptors&rsquo; effect <M>{"\\theta"}</M>, <Rev minor>the fit</Rev><Rev>, how the
        descriptor values combine where several instances necessitate one step, how a step&rsquo;s records combine
        into its value, how the parts of a context are weighted, the operators by which a metric accumulates along paths and the
        order assumed for a job&rsquo;s steps where the process leaves it open</Rev>{' '}
        are left open as modelling choices.{' '}
        <Rev>
          Other purposes may call for operators other than the sum and the maximum, multiplication for a yield along a path, say,
          or the minimum for a capacity. The order may be the one performed, or, before then, taken from any
          ordering of all the project&rsquo;s steps consistent with the process, or one chosen to shorten the
          project, itself a resource-constrained scheduling problem with each resource a unit of capacity.
        </Rev>
      </p>
    </>
  );
}
