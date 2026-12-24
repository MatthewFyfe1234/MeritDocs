import { Cite, Figure } from '@/components/paper';
import { MarkTable, has, part } from '../../components/marks';

export function RelatedWork() {
  return (
    <>
      <h2>Related work</h2>
      <p>
        Related work follows the title&rsquo;s two concepts, neural networks (Section 2.1, Table 1) and stigmergy in
        production (Section 2.2, Table 2). Each table sets the model beside the approaches nearest to it, to show
        how it compares rather than to place it within either field as a whole.
      </p>

      <h3>Neural networks</h3>
      <p>
        The paper grounds its network in Rumelhart, Hinton and McClelland&rsquo;s general framework for parallel
        distributed processing <Cite id="rumelhart1986" />, in which a network is a set of units, their pattern of
        connectivity, rules for propagating and activating values, a learning rule and an environment, each matched
        to the model&rsquo;s terms in Section 3. On that ground the model is a neural network whose connectivity is
        declared and grows with what can be delivered, whose learning rule fits each unit on its own records
        throughout use, and whose environment, a stream of queries, sets the priorities each output is read under.
      </p>
      <p className="paper-todo"><strong>Network.</strong></p>
      <p>
        <strong>Algorithms have been built into networks as layers</strong>, made differentiable so that the network
        trains through them end to end: dynamic programming by smoothing the maximum <Cite id="mensch2018" />,
        belief propagation as a learned operator <Cite id="kuck2020" />, and optimisation problems as the layers of
        deep declarative networks <Cite id="gould2022" />. The model also runs an algorithm, the accumulation of
        forecasts along paths, but across its layers rather than inside one, and no error is passed back through
        it.
      </p>
      <p className="paper-todo"><strong>Structure.</strong></p>
      <p>
        <strong>Structure can be declared from the domain</strong>, each unit standing for something in it, rather
        than set as a generic shape whose units learn what they represent. Knowledge-based networks map a domain theory
        into a network&rsquo;s topology and initial weights, then refine it with data <Cite id="towell1994" />.
        Bayesian networks take their structure from experts and learn their parameters from
        data <Cite id="heckerman1999" />, and influence diagrams add decisions and value, with their specification
        divided among people <Cite id="howard2005" />. Sum-product networks carry distributions through a structure
        in which exact inference is tractable <Cite id="poon2011" />, a structure that can be learned from
        data <Cite id="gens2013" />, and their units are not steps. As in a Bayesian network, the model&rsquo;s structure is declared: it is the
        process itself, named steps connected by the typed products they pass. In deep declarative
        networks <Cite id="gould2022" />, by contrast, what is declared is a problem whose solution is a
        layer&rsquo;s output.
      </p>
      <p>
        <strong>Conditional computation</strong> activates parts of a network per example. In a mixture of experts, a
        trained gate selects a few experts for each input, and gate and experts are trained together{' '}
        <Cite id="shazeer2017" />. In the model each input derives the subgraph it calls for, by a stated mapping
        from input to units rather than through a learned gate.
      </p>
      <p>
        <strong>Neuroevolution</strong> searches over networks with a genetic algorithm, and can evolve their
        topology along with their weights, growing from a minimal structure <Cite id="stanley2002" />. Its
        topology changes by search, weaker networks replaced by stronger. In the model units are declared, during
        use, and none replaces another.
      </p>
      <p className="paper-todo"><strong>Learning.</strong></p>
      <p className="paper-todo">
        <strong>Networks can learn throughout use.</strong> Online learning updates a model from each example as it
        arrives, and adapts to concept drift, where what is learned from changes over time{' '}
        <Cite id="gama2014" />. Continual learning adds tasks in sequence, and its central problem is catastrophic
        forgetting, where new training overwrites the old in shared weights <Cite id="mccloskey1989" />. Remedies
        include protecting the weights important to earlier tasks <Cite id="kirkpatrick2017" />, among others
        reviewed by Parisi et al. <Cite id="parisi2019" />. The model learns throughout use, each unit fitted on its
        own records, with drift followed by weighting recent records more heavily.
      </p>
      <p className="paper-todo">
        <strong>Learning can be local and sequential.</strong> Under complete data each node of a Bayesian network can
        be updated independently, and sequentially as cases arrive <Cite id="heckerman1999" />. The model shares this
        local, sequential learning, each unit fitted on its own records as they are made.
      </p>
      <p className="paper-todo">
        <strong>Weights can be split by context.</strong> Multilevel (mixed-effects) models break an effect into
        parts for each grouping of the data, such as pupil, class and school, estimating each with partial pooling
        across the groups <Cite id="gelman2007" />. In the model each unit&rsquo;s weights are likewise
        compositions by context, so a forecast can be read whole or broken down into the effects of the contexts of
        the records that formed it.
      </p>
      <p className="paper-todo">
        <strong>Networks can grow by task.</strong> Cascade-correlation adds units one at a time and freezes each
        unit&rsquo;s input weights <Cite id="fahlman1990" />, progressive networks add a column for each new task and
        freeze the earlier ones <Cite id="rusu2016" />, and dynamically expandable networks decide their capacity as
        each task arrives <Cite id="yoon2018" />. Each grows when it needs capacity or meets a new task. In the model a
        new kind of input brings its own units, and the fits of the others are untouched, since each unit learns only
        from its own records and the trace keeps every record.
      </p>
      <p className="paper-todo">
        <strong>Networks can grow with their inputs.</strong> Some networks add units as unfamiliar inputs arrive. Adaptive
        resonance theory starts a new category for an input too unlike those it holds <Cite id="carpenter1987" />, a
        resource-allocating network adds a unit for an unusual input <Cite id="platt1991" />, and growing neural gas
        inserts units where error accumulates <Cite id="fritzke1995" />. Learning classifier systems hold readable
        condition and action rules, create a rule when none matches the input, and update the rules that fire{' '}
        <Cite id="wilson1995" />. Each grows with its input space and learns locally in use, the nearest precedent for
        the model&rsquo;s learning. Their units are learned prototypes or rules, not the steps of a declared process,
        and they forecast one quantity rather than several.
      </p>
      <p className="paper-todo">
        <strong>Units that fall out of use can be kept as memory.</strong> Growing neural gas removes edges that age
        without use, and units left without edges <Cite id="fritzke1995" />, where adaptive resonance theory keeps every category it has
        formed <Cite id="carpenter1987" />. Methods for recurring concepts in data streams keep a pool of past models
        and reuse one when an earlier regime returns <Cite id="gama2014recurrent" />, and clonal selection algorithms, modelled on
        the immune system, keep a set of memory cells for the patterns they have met <Cite id="decastro2002" />. In the model no unit is pruned.
        A unit that falls out of use keeps its records and fit, so the network does not regress when a method,
        condition or trend it once met returns.
      </p>
      <p className="paper-todo">
        <strong>Stigmergy in neural networks</strong> has been used to add time to a neuron&rsquo;s dynamics, with
        connections strengthened as they are stimulated <Cite id="galatolo2018" />, and as the memory of a recurrent
        network, where deposits and removals reinforce or weaken each other <Cite id="galatolo2019" />. Here stigmergy is coordination
        among agents through the trace their work leaves.
      </p>
      <p className="paper-todo"><strong>Use.</strong></p>
      <p className="paper-todo">
        <strong>One network can cover many trade-offs</strong> between objectives, conditioned on the weighting
        chosen at use. Loss-conditional training fits a single network on a distribution of weighted losses,
        taking the weights as an input <Cite id="dosovitskiy2020" />, and Pareto hypernetworks map a preference
        to the weights of a network on the Pareto front <Cite id="navon2021" />. In both the trade-off enters the
        network as an input it was trained on. In the model each metric is forecast and combined its own way, and
        the priorities weigh those forecasts per query, outside training.
      </p>
      <p className="paper-todo">
        <strong>Algebraic path problems</strong> generalise shortest paths to any semiring, so that one algorithm
        computes totals, longest paths or reliabilities on a weighted directed acyclic graph{' '}
        <Cite id={['mohri2002', 'baras2010']} />. The critical path method is its (max,+) instance for project
        duration <Cite id="kelley1959" />. Accumulation in the model is this computation, applied per metric.{' '}
        <span className="paper-todo">With several metrics, multicriteria path methods return the paths no other
        betters on every metric, leaving the trade-off to be chosen afterwards <Cite id="martins1984" />.</span>
      </p>
      <p className="paper-todo">
        <strong>Stochastic process models.</strong> Generalised stochastic Petri nets model a process with timed and
        immediate transitions <Cite id="marsan1984" />, and queueing networks give throughput, queue lengths and
        response times for networks of service centres <Cite id="baskett1975" />. With discrete-event simulation they
        forecast several metrics of a declared process, with a distribution at each step. Their parameters are set by
        a modeller, and the model is rebuilt when the process changes. In the model each step learns from its own
        records, and the process grows as options and methods are added.
      </p>
      <p className="paper-todo">Table 1 sets these approaches beside the network.</p>
      <div>
        <Figure table caption={<>Prior approaches against features of a neural network, and of structure, learning and use. {has} has the feature, {part} a partial form of it, or a family where only some members have it, blank absent. Marks record what each approach provides by design, not what has been shown to work. Columns not self-explanatory are defined below.</>}>
          <MarkTable
            rowHead="Approach"
            groups={[
              { title: 'Network', columns: [
                { head: <>Values passed<br />forward</> },
                { head: <>Weights learned<br />from data</> },
                { head: <>Discovers its<br />own features</> },
                { head: <>Trained<br />end to end</> },
              ] },
              { title: 'Structure', columns: [
                { head: <>Structure mirrors<br />a real system</> },
                { head: <>Conditional<br />computation</> },
                { head: <>Grows with<br />its input space</> },
                { head: <>Units added<br />post-deployment</> },
                { head: <>Units have<br />a meaning</> },
              ] },
              { title: 'Learning', columns: [
                { head: <>Learns<br />in use</> },
                { head: <>Each unit from<br />its own records</> },
                { head: <>Weights split<br />by context</> },
                { head: <>New learning leaves<br />the old untouched</> },
                { head: <>Unused units<br />kept</> },
              ] },
              { title: 'Use', columns: [
                { head: <>Forecasts<br />several metrics</> },
                { head: <>Distributions<br />carried forward</> },
                { head: <>Each metric combined<br />its own way</> },
                { head: <>Priorities set<br />per query</> },
              ] },
            ]}
            rows={[
              { name: 'Knowledge or algorithms built into networks', marks: 'hhph p..pp ..... ....' },
              { name: 'Mixture of experts', marks: 'hhhh .hpp. .p.pp ....' },
              { name: 'Preference-conditioned networks', marks: 'hhhh ..... ..... h..h' },
              { name: 'Neuroevolution', marks: 'hphp ..pp. ....p ....' },
              { name: 'Networks that grow by task', marks: 'hhhp ..pp. ...pp ....' },
              { name: 'Continual learning', marks: 'hhhh ..pp. h..pp ....' },
              { name: 'Networks that grow with their inputs (ART, RAN, growing neural gas)', marks: 'hh.. .hhpp hp.pp ....' },
              { name: 'Learning classifier systems', marks: '.h.. .hhhh hp.p. ....' },
              { name: 'Sum-product networks', marks: 'hhp. ...pp p.... .h..' },
              { name: 'Bayesian networks, incl. influence diagrams', marks: 'ph.. h..ph hhppp ph.p' },
              { name: 'Critical path and algebraic path methods', marks: 'h... h..ph ..... pphp' },
              { name: 'Stochastic Petri nets and queueing networks', marks: 'hp.. hp.ph .p... hph.' },
              { name: 'Discrete-event simulation', marks: 'hp.. hp.ph pp... hph.' },
              // { name: 'SPD', marks: 'hh.. hhp.h hhhhh hh.h' },
              { name: <strong>SNN</strong>, marks: 'hh.. hhhhh hhhhh hhhh' },
            ]}
          />
        </Figure>
      </div>
      <p className="paper-todo">
        Columns of Table 1 that need a definition. <em>Structure mirrors a real system</em>: units and connections
        correspond to the parts or variables of a real system and how they act on one another; partial where the
        structure encodes rules about the system. <em>Grows with its input space</em>: new inputs add structure,
        leaving the rest unchanged; partial where it grows for other reasons, such as capacity. <em>Units added
        post-deployment</em>: units are added in use for the same inputs, such as a new method for an existing step,
        keeping what was learned; partial where a modeller edits and rebuilds the structure, or units are added only
        in training. <em>Units have a meaning</em>: each unit names a thing in the domain. <em>Each unit from its own
        records</em>: a unit&rsquo;s parameters are fitted only on data recorded at that unit. <em>Weights split by
        context</em>: a parameter can be broken down into the effects of the contexts of the records that formed
        it. <em>New learning leaves the old untouched</em>: partial where forgetting is reduced, not
        prevented. <em>Unused units kept</em>: a unit no longer used is kept with what it learned, as a memory ready
        if what it learned recurs; partial where only some members keep them, or units are disabled rather than kept
        whole. <em>Distributions carried forward</em>: partial
        where only at one level or approximated. <em>Each metric combined its own way</em>: cost sums, for example,
        and time takes the longest path.
      </p>

      <h3>Stigmergy</h3>
      <p className="paper-todo">
        The paper follows Heylighen&rsquo;s definition of stigmergy <Cite id="heylighen2016a" />, in which agents act on a shared
        medium and are guided by the traces others leave in it, with coordination emergent. Operations, coordination and improvement are taken in
        turn, as production learning from its own work.
      </p>
      <p className="paper-todo"><strong>Operations.</strong></p>
      <p className="paper-todo">
        <strong>Deriving the process from a requirement</strong> is established in manufacturing, software and care.
        Computer-aided process planning derives the operations that make a part from its design{' '}
        <Cite id="alting1989" />, generic bills of materials and operations derive both for each variant of a product
        family <Cite id={['hegge1991', 'jiao2000']} />, and product-based workflow design derives a process from the
        structure of its product <Cite id={['vanderaalst1999', 'reijers2003']} />. Build systems derive the steps that
        build a program from the dependencies of what is asked for <Cite id="feldman1979" />, and
        computer-interpretable guidelines derive a patient&rsquo;s pathway from their condition{' '}
        <Cite id="peleg2013" />. In these the derived process is a plan to be carried out. In the model the mapping
        from option space to process space is the network&rsquo;s architecture, so the executable derived for a
        need is also the network that forecasts it, each step carrying a fit trained on its own records, and the
        option space extends as new options are added.
      </p>
      <p className="paper-todo">
        <strong>Changing a running process</strong> is supported by adaptive workflow, which lets a case take on a
        sub-process chosen by rules on its context, the sub-process joining the process model for all current and
        future cases <Cite id="adams2006" />, and by case handling, which lets work proceed in any order its data
        allow <Cite id="vanderaalst2005" />. A change is kept by rule and chosen when its context recurs. In the model
        a change is an innovation, added to the process space beside the steps already there, which keep their
        records, and it is kept or dropped on its recorded effect against the forecast.
      </p>
      <p className="paper-todo">
        <strong>Execution can be recorded as it happens.</strong> Manufacturing execution systems record each
        operation with the people, equipment and material involved, to a standard model of the enterprise{' '}
        <Cite id="iec62264" />, and digital twins keep a live model of an asset or process from its sensors and
        forecast from it <Cite id="tao2019" />. Their records serve one plant or asset. In the model they are pooled
        across organisations, and train each step&rsquo;s forecasts.
      </p>
      <p className="paper-todo">
        <strong>Projects can be forecast and controlled from data.</strong> Earned value tracks progress against a
        baseline and projects the outcome <Cite id="vanhoucke2014" />, reference class forecasting corrects an
        estimate by the outcomes of like projects <Cite id="flyvbjerg2006" />, and collaborative planning shares demand
        forecasts along a supply chain [Cite CPFR, S&amp;OP]. Scheduling, from the critical path method{' '}
        <Cite id="kelley1959" /> to resource-constrained project scheduling <Cite id="artigues2026" />, plans the
        baseline these are read against, from estimates. In the model each step is forecast from its own records,
        and progress is read against those forecasts rather than a plan.
      </p>
      <p className="paper-todo">
        <strong>Process mining</strong> learns from the event logs of business processes. Predictive monitoring
        forecasts a case&rsquo;s outcome from historical traces <Cite id="teinemaa2019" />, prescriptive monitoring
        recommends interventions against one or more performance indicators <Cite id="kubrak2022" />, and resource
        allocation assigns work to resources <Cite id="pufahl2025" />. Its records are one organisation&rsquo;s logs
        of a discovered or modelled process. In the model the trace is shared across organisations, the process is
        selected from a process space, and innovation changes the process itself.
      </p>
      <p className="paper-todo"><strong>Coordination.</strong></p>
      <p className="paper-todo">
        <strong>Several aims can be weighed in a decision.</strong> Multi-criteria decision analysis ranks options by
        weighted aims, and group decision methods combine the weights of several parties [Cite MCDA, group
        decisions]. Multicriteria path problems find the routes that no other beats on every aim{' '}
        <Cite id="martins1984" />. In the model a query&rsquo;s priorities weigh each metric&rsquo;s forecast, so the
        same network returns a different process and agents for each set of priorities.
      </p>
      <p className="paper-todo">
        <strong>Work can be allocated by mechanism or on records.</strong> In the contract net, agents bid for the
        tasks a manager announces <Cite id="smith1980" />, market-based systems price resources across projects{' '}
        <Cite id="confessore2007" />, and holonic manufacturing control coordinates agents through traces left in their
        environment <Cite id="valckenaers2007" />. Business process management allocates work by resource profiles and
        history <Cite id="arias2018" />, skills-based routing sends each call to an agent with the skills it needs [Cite
        skills-based routing], and platforms allocate and rate work by algorithm <Cite id="kellogg2020" />. Each
        allocates within one system, by price, skill or rating. In the model agents are compared by their forecasts at
        the step, under the query&rsquo;s priorities, from records pooled across organisations.
      </p>
      <p className="paper-todo">
        <strong>Agents can choose their own work.</strong> Agile teams assign themselves tasks from a shared board{' '}
        <Cite id="masood2021" />, the Last Planner System has those doing the work commit to tasks that are ready{' '}
        <Cite id="ballard2000" />, and open-source developers choose what to work on from the code and its issues,
        coordinating stigmergically <Cite id="bolici2016" />. Builders coordinate by acting on the evidence of work
        others have completed <Cite id="christensen2013" />, as Wikipedia&rsquo;s contributors do on its pages{' '}
        <Cite id="heylighen2016b" />. They choose by judgement and by what the medium shows. In the model the trace also
        shows each agent&rsquo;s forecasts at the step, so the choice is informed by records.
      </p>
      <p className="paper-todo"><strong>Improvement.</strong></p>
      <p className="paper-todo">
        <strong>Production can be improved continuously.</strong> Statistical process control separates the common
        causes of variation from the special [Cite Shewhart], Six Sigma reduces variation project by project [Cite Six
        Sigma], the theory of constraints directs improvement to the step that limits the whole [Cite Goldratt], and
        lean and kaizen improve by small changes made by those doing the work <Cite id="ohno1988" />. Each improves
        within one organisation, on that organisation&rsquo;s own evidence. In the model a deviation is located at the
        step, against a forecast from shared records, and where improvement is most needed is read from the steps&rsquo;
        unexplained spread under the priorities.
      </p>
      <p className="paper-todo">
        <strong>Better methods can spread.</strong> Organisational learning studies how practice transfers within and
        between firms, and why it often does not [Cite Szulanski 1996; Argote], diffusion research how innovations are
        taken up [Cite Rogers], and process repositories collect processes for reuse <Cite id="malone1999" />.
        Evolutionary economics treats routines as what markets select, through the firms that hold them [Cite Nelson
        and Winter 1982]. In the model a better method is an innovation in the process space, kept or dropped on its
        records, and reaches every need that calls for it, its originator credited as others adopt it [Cite TBP].
      </p>
      <p className="paper-todo">Table 2 sets these approaches beside the network.</p>
      <div>
        <Figure table caption={<>Approaches to production against features of operations, coordination and improvement. {has} has the feature, {part} a partial form of it, or a family where only some members have it, blank absent. Marks record what each approach provides by design, not what has been shown to work. Columns not self-explanatory are defined below.</>}>
          <MarkTable
            rowHead="Approach"
            groups={[
              { title: 'Operations', columns: [
                { head: <>Process derived<br />from the need</> },
                { head: <>Products passed<br />between steps</> },
                { head: <>Steps recorded with<br />who and what</> },
                { head: <>Forecasts from<br />records, per step</> },
                { head: <>Progress tracked<br />against forecast</> },
                { head: <>Works across<br />organisations</> },
              ] },
              { title: 'Coordination', columns: [
                { head: <>Several metrics<br />weighed</> },
                { head: <>Priorities set<br />per query</> },
                { head: <>Agents and methods<br />compared by forecast</> },
                { head: <>Risk read<br />from spread</> },
                { head: <>Whole process<br />considered</> },
                { head: <>Eligibility<br />by criteria</> },
                { head: <>Work<br />self-selected</> },
              ] },
              { title: 'Improvement', columns: [
                { head: <>Learns<br />in use</> },
                { head: <>Deviations located<br />at the step</> },
                { head: <>Effects<br />attributed</> },
                { head: <>Better methods<br />spread</> },
                { head: <>Improvement<br />credited</> },
                { head: <>Process changed<br />in use</> },
              ] },
            ]}
            rows={[
              { name: 'Process planning, routings and generic BOMs', marks: 'hh.p.. p.p.p.. .....p' },
              { name: 'Computer-interpretable guidelines and clinical pathways', marks: 'h.p.p. ....... .p.p.p' },
              { name: 'Workflow and adaptive process management', marks: 'pph.hp ......p .....p' },
              { name: 'Execution systems (MES, ISA-95)', marks: '.hh.h. ....... .p....' },
              { name: 'Earned value and reference class forecasting', marks: '...ph. p..p... pp....' },
              { name: 'Digital twins', marks: '.phhh. h.ppp.. hp....' },
              { name: 'Process mining', marks: '..hph. p.pp... php..p' },
              { name: 'Collaborative planning and forecasting (CPFR, S&OP)', marks: '...hhh p...p.. pp....' },
              { name: 'Project and production scheduling (CPM, PERT, RCPSP, APS)', marks: '.p.p.. pphph.. ......' },
              { name: 'Contract net, holonic and market-based allocation', marks: '.....h pph..ph ......' },
              { name: 'Skills-based and predictive routing', marks: '..hhp. pph..h. p.....' },
              { name: 'Algorithmic management and platform work', marks: '..hhhh pph..hh p.....' },
              { name: 'Agile methods (Scrum, Kanban method)', marks: 'pppph. .p....h pp.p.h' },
              { name: 'Open-source development', marks: '..h..h .....ph ppphhp' },
              { name: 'Statistical process control and Six Sigma', marks: '..pph. p..h... phpp.p' },
              { name: 'Theory of constraints', marks: '...pp. p..ph.. php..p' },
              { name: 'Last Planner', marks: '..p.hh ....p.h phpp.p' },
              { name: 'Lean and kaizen', marks: 'ph..pp p...h.p phphpp' },
              // { name: 'SPD', marks: 'hhhhhh p.hhhhh hhh..p' },
              { name: <strong>SNN</strong>, marks: 'hhhhhh hhhhhhh hhhhhh' },
            ]}
          />
        </Figure>
      </div>
      <p className="paper-todo">
        Columns of Table 2 that need a definition. <em>Process derived from the need</em>: the steps follow from what
        is asked for, by a stated mapping. <em>Products passed between steps</em>: each step&rsquo;s output is
        recorded as the next step&rsquo;s input. <em>Forecasts from records, per step</em>: each step&rsquo;s
        expected outcome is estimated from records of its past executions, not set by estimate or standard.{' '}
        <em>Eligibility by criteria</em>: who may take work is set by stated criteria on their record.{' '}
        <em>Deviations located at the step</em>: a departure
        from what was expected is traced to the step where it arose. <em>Effects attributed</em>: the effects of agent,
        tool, material and method on an outcome are told apart; partial where causes are classed, as common or
        special, rather than attributed to the resources involved. <em>Improvement credited</em>: whoever introduced a better method is
        credited as others gain from it. <em>Process changed in use</em>: the process can change while in use,
        keeping what was learned. Process repositories and evolutionary economics are discussed in the text, not compared in the table.
      </p>
      <p className="paper-todo">
        <strong>Stigmergic Project Delivery</strong> (SPD) is closely related. It derives a project&rsquo;s process from a
        specification and forecasts from an attributed trace. Many implementation choices at the project level, such
        as contracts, eligibility and control during execution, are best deferred to it.{' '}
        <span className="paper-todo">[Cite SPD: no reference entry yet.]</span>
      </p>
      <p className="paper-todo">
        Each property of the network has precedent in one of these fields. None combines them in a network whose
        input space and architecture extend together, trained by the records of its own use, nor applies such a
        network to production.
      </p>
    </>
  );
}
