import { Cite, Eq, Figure, M } from '@/components/paper';
import { DiffusionFigure, QueryFigure, StepForecastFigure } from '../figures';
import { Learning } from './learning';
import { Kind } from '../../components/kind';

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
        learning rule and the stream of needs is the environment.</span>
      </p>
      <p className="paper-todo">
        Agents act on the network from outside. At each step the agent is an input to the fit, is chosen by its
        forecasts under the priorities, and carries out the step, so the unit&rsquo;s true output is recorded and no
        error has to be passed back to it. Agents also find what matters in the work and add it as a new option or
        descriptor. What a conventional network does internally, by back propagation, is done here by the agents,
        through the records their work leaves. The process space, with its trace, is the medium through which the
        agents coordinate. [The definition of Agent compares it to an expert in a mixture of
        experts, which covers only the choosing.]
      </p>

      <h3>Definitions</h3>
      <p>
        Each definition is marked as <Kind k="given" /> objects, part of the domain before any project;{' '}
        <Kind k="recorded" /> data, written as projects are executed; or <Kind k="derived" /> from these by
        functions.
      </p>
      <p>
        Throughout, the given objects and the need are taken finite, and the trace is finite at any point.
      </p>
      <p>
        <strong>Option space<span className="paper-todo"> <M>{"(T)"}</M></span></strong> <Kind k="given" /> (the input space)<strong>.</strong> A rooted tree that breaks down all that can be delivered into its possible
        options, each a part, a feature or a condition of what lies above it. Its root is the deliverable as a whole,
        and lower levels break it down as far as needed. <span className="paper-todo">Write it <M>{"T = (N, A)"}</M>:{' '}
        <M>{"N"}</M> the options, a single one written <M>{"x"}</M>, and <M>{"A"}</M> the parent-child
        relations.</span> Descriptors are specified for each option.
      </p>

      <div className="paper-todo">
        <Eq gloss="The option space is a tree of options (parts, features and conditions) joined by parent-child relations.">{"T = (N,\\ A)"}</Eq>
      </div>

      <p>
        An option is also a product where a step makes it and passes it on<span className="paper-todo">, so every
        product is delivered by one job&rsquo;s skillset, though it may also complete a team&rsquo;s work or the
        project&rsquo;s</span>. An option that only routes the work (a body region or a structural material) decides
        which <span className="paper-todo">teams and</span> steps follow, and the options below a product describe it.
      </p>
      <p>
        <strong>Need.</strong> What a project is to deliver, stated as options from the option space with values for
        their descriptors, some of which may be left open (the input).
      </p>
      <p>
        <strong>Metric.</strong> A quantity recorded at a step, such as the time taken or the material wasted.
      </p>
      <p>
        <strong>Priorities.</strong> The importance a party gives each metric, as shares of a total (the objective, set
        per query). Each metric is read relative to what is typical, so all share a scale, and the sum of the metrics in
        those shares ranks the options, lower better. They include the risk level at which forecasts are read, the
        middle value unless set.
      </p>
      <p>
        <strong>Query.</strong> A need plus a set of priorities (compare preference-conditioned inference). The
        response is forecasts, the project process and the agents assigned.
      </p>
      <p>
        <strong>Process space.</strong> Every step that can deliver those options, linked by the products passed between
        them (the architecture).
      </p>
      <p>
        <strong>Mapping.</strong> The association of each option in the option space with the steps it necessitates,
        the same steps each time.
      </p>
      <p>
        <strong>Project process.</strong> The part of the process space that a need calls for, obtained through the
        mapping (the active network). Where an option is left open, the steps of each alternative are included.
      </p>
      <p>
        <strong>Agent.</strong> Any qualified entity that can select itself for work (compare an expert in a mixture of
        experts).
      </p>
      <p>
        <strong>Tool.</strong> A generic input to a step, not made for the need, that the step does not consume.
      </p>
      <p>
        <strong>Material.</strong> A generic input to a step, not made for the need, that the step consumes.
      </p>
      <p>
        <strong>Record.</strong> One execution of a step, with its context and metrics (a training example; in stigmergy,
        an action on the medium).
      </p>
      <p>
        <strong>Trace.</strong> The records of every execution, across all deliveries (the training data).
      </p>
      <p>
        <strong>Context.</strong> Anything, beyond the descriptors the need specifies, that a fit can be conditioned
        on (the conditioning variables). Primary context is what a record names: the agent, tool and material
        involved, and when and where it was recorded. Secondary context is any data associated with what a record
        names, whether on the trace or held elsewhere, such as an agent&rsquo;s training, certification or experience,
        the version of an autonomous agent, a tool&rsquo;s age or maintenance, a material&rsquo;s supplier or batch, a
        team&rsquo;s size, the conditions where the work was done, such as the weather, or the output of a preceding
        step and who delivered it. Either may be used alone, in combination, as a crew working together, or as a set,
        such as the agents eligible for a step, a record matching a set where it names any member. Not all context
        need be recorded each time, but the richer it is, the better the forecast.
      </p>
      <p>
        <strong>Fit.</strong> Each step&rsquo;s model from its inputs to a distribution of each metric, trained on its
        records (a unit&rsquo;s learned function). Its inputs are the descriptors, the context and the properties of the
        products the step receives, so a sponge that has domed in the oven takes longer to ice.
      </p>
      <p>
        <strong>Weight.</strong> The effect on a metric at a step of a descriptor, or of a property of a product
        received, learned from the trace (a unit&rsquo;s learned parameter). Weights of the second kind join one step to
        another, which makes the steps one network rather than a set of separate fits.
      </p>
      <p>
        <strong>Forecast.</strong> The distribution expected of a metric, at a step from its fit, and for the whole by
        accumulation (the output). At a step <M>{"s"}</M>, the value <M>{"y_m(s)"}</M> of a metric <M>{"m"}</M> is
        distributed as <M>{"\\mathcal{F}_m"}</M>, with <M>{"D"}</M> the descriptors and properties
        received, <M>{"\\theta"}</M> their weights and <M>{"c"}</M> the context.
      </p>
      <Eq gloss="A metric's value at a step follows a distribution shaped by the weighted inputs and conditioned on the context.">{"y_m(s) \\,\\sim\\, \\mathcal{F}_m\\bigl(\\theta(D),\\ s,\\ c\\bigr)"}</Eq>
      <p>
        <strong>Accumulation.</strong> The carrying of forecasts through the network (forward propagation). Along its
        paths, the values reaching a step <M>{"v"}</M> from the steps <M>{"u"}</M> before it are
        merged, <M>{"\\oplus_m"}</M>, and extended by the step&rsquo;s own, <M>{"\\otimes_m"}</M>. For elapsed time,
        merging takes the maximum and extending adds.
      </p>
      <Eq gloss="The value accumulated through a step merges those of the steps before it and extends them by the step's own.">{"X_m(v) = \\Bigl(\\, \\bigoplus\\nolimits_{m}\\ \\bigl\\{\\, X_m(u) : u \\to v \\,\\bigr\\} \\Bigr) \\otimes_m y_m(v)"}</Eq>
      <p>
        A metric that only adds up, such as waste, is instead totalled over the active steps <M>{"S"}</M>.
      </p>
      <Eq gloss="A total sums a metric's values over the active steps.">{"X_m(S) = \\sum\\nolimits_{s \\in S} y_m(s)"}</Eq>
      <p>
        <strong>Innovation.</strong> A new option available to the network: a variant of a step, a tool, a material,
        or a skill newly acquired by an agent, whose recorded effect, net of the rest of the trace, improves a metric
        against its forecast (a change to the architecture, as a mutation in neuroevolution).
      </p>

      <h3>Query creation</h3>
      <p>
        A single project begins with a query (Figure 1). Its need is defined directly by the client, or by the
        organisation that produces or commissions the work. Its priorities may be set by the same party, though other
        parties will often have priorities of their own. How competing sets are reconciled is left to implementation
        (Section 6).
      </p>
      <Figure caption="Query creation, drawn schematically. The need is defined within the option space and the priorities are shared between metrics, left. The need activates the steps it calls for, right, grouped by skillset. Filled parts are chosen. Outlined parts are alternatives left open, so the steps of both are active. Faded parts are not called for. Numbers are illustrative.">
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
