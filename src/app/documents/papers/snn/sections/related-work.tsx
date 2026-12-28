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
      <p className="paper-todo"><strong>Structure.</strong></p>
      <p>
        <strong>Structure can be declared from the domain</strong>, each unit standing for something in it, rather
        than set as a generic shape whose units learn what they represent. Knowledge-based networks <Cite id="towell1994" /> map a
        domain theory into a network&rsquo;s topology and initial weights, then refine it with data. Bayesian
        networks <Cite id="heckerman1999" /> take their structure from experts and learn their parameters from data<span className="paper-todo">,
        each node updated on its own as cases arrive where the data is complete</span>,
        and influence diagrams <Cite id="howard2005" /> add decisions and value, with their specification divided
        among people. Sum-product networks <Cite id="poon2011" /> carry distributions through a structure in which
        exact inference is tractable, a structure that can be learned from
        data <Cite id="gens2013" />. Their units are rules, variables or sums and products. In the model the
        structure is declared as the process itself, named steps connected by the products they pass.
      </p>
      <p>
        <strong>Networks can grow</strong>, keeping what they have learned, as unfamiliar
        inputs arrive: adaptive resonance theory <Cite id="carpenter1987" /> starts a new category for an input too
        unlike those it holds, a resource-allocating network <Cite id="platt1991" /> adds a unit for an unusual
        input, growing neural gas <Cite id="fritzke1995" /> inserts units where error accumulates and learning
        classifier systems <Cite id="wilson1995" /> create a readable condition and action rule when none matches the
        input. Like the model, these grow with their input space and learn locally in use. In the model new units are
        declared to match new potential requirements of the input, and since they compete with nothing the fits of
        the others are untouched.
      </p>
      <p>
        <strong>Neuroevolution</strong> searches over networks with a genetic algorithm, and can evolve their
        topology along with their weights, growing from a minimal structure <Cite id="stanley2002" />. Its
        topology changes by search, weaker networks replaced by stronger. In the model units are declared during
        use by agents guided by the trace, as innovations to the process, and none
        replaces another.
      </p>
      <p className="paper-todo"><strong>Network.</strong></p>
      <p>
        <strong>Conditional computation</strong> activates parts of a network per example. In a mixture of
        experts <Cite id="shazeer2017" />, a trained gate selects a few experts for each input, and gate and experts
        are trained together. In the model each input derives the subgraph it calls for, by a stated mapping
        from input to units rather than through a learned gate, and the subgraph grows if the input is extended
        during use.
      </p>
      <p>
        <strong>Algorithms have been built into networks as layers</strong>, made differentiable so that the network
        trains through them end to end: dynamic programming by smoothing the maximum <Cite id="mensch2018" />,
        belief propagation as a learned operator <Cite id="kuck2020" /> and optimisation problems as the layers of
        deep declarative networks <Cite id="gould2022" />. The model also runs an algorithm, the accumulation of
        forecasts along paths, but across its layers rather than inside one, and no error is passed back through
        it.
      </p>
      <p className="paper-todo"><strong>Learning.</strong></p>
      <p>
        <strong>Networks can learn throughout use</strong>, updated from each example as it arrives by online learning,
        which adapts to concept drift, where what is learned from changes over time{' '}
        <Cite id="gama2014" />. Continual learning adds tasks in sequence, and its central problem is catastrophic
        forgetting, where new training overwrites the old in shared weights <Cite id="mccloskey1989" />. Remedies
        include protecting the weights important to earlier tasks <Cite id="kirkpatrick2017" />, among others
        reviewed by Parisi et al. <Cite id="parisi2019" />. The model learns throughout use, each unit fitted on its
        own records, so new learning leaves the others untouched, and drift can be tracked within each
        context&rsquo;s effect.
      </p>
      <p>
        <strong>Weights can be split by context</strong>, as in multilevel (mixed-effects)
        models <Cite id="gelman2007" />, which break an effect into parts for each grouping of the data, such as pupil,
        class and school, estimating each with partial pooling across the groups. Each fits one quantity, over
        groupings a modeller has fixed. In the model each unit&rsquo;s weights for each metric are compositions by
        the contexts of its records, so a forecast can be read whole or broken down into their effects.
      </p>
      <p>
        <strong>Units that fall out of use can be kept as memory</strong>, as adaptive resonance
        theory <Cite id="carpenter1987" /> keeps every category it has formed. Methods for recurring concepts in data
        streams <Cite id="gama2014recurrent" /> keep a pool of past models and reuse one when an earlier regime
        returns, and clonal selection algorithms <Cite id="decastro2002" />, modelled on the immune system, keep a set
        of memory cells for the patterns they have met. In the model a unit that falls out of use keeps its records
        and fit, so the network does not regress when a method, condition or trend it once met returns.
      </p>
      <p>
        <strong>Stigmergy in neural networks</strong> has been used to add time to a neuron&rsquo;s dynamics, with
        connections strengthened as they are stimulated <Cite id="galatolo2018" />, and as the memory of a recurrent
        network, where deposits and removals reinforce or weaken each other <Cite id="galatolo2019" />. In the model the traces are left from
        outside, by the records of agents&rsquo; work, which train its weights, and its architecture evolves the
        same way, by the innovations they introduce to the process.
      </p>
      <p className="paper-todo"><strong>Use.</strong></p>
      <p className="paper-todo">
        <strong>Covering many trade-offs with one network</strong>, conditioned on the weighting chosen at use, is
        the aim of loss-conditional training <Cite id="dosovitskiy2020" />, which fits a single network on a
        distribution of weighted losses, taking the weights as an input, and of Pareto
        hypernetworks <Cite id="navon2021" />, which map a preference to the weights of a network on the Pareto
        front. In both the trade-off enters the network as an input it was trained on. In the model the priorities
        weigh each metric&rsquo;s forecast per query, outside training.
      </p>
      <p className="paper-todo">
        <strong>Algebraic path problems</strong> <Cite id={['mohri2002', 'baras2010']} /> generalise shortest paths
        to any semiring, so that one algorithm computes totals, longest paths or reliabilities on a weighted directed
        acyclic graph. The critical path method <Cite id="kelley1959" /> is its (max,+) instance for project
        duration. Accumulation in the model is this computation, applied per metric to distributions.
      </p>
      <p className="paper-todo">
        <strong>Forecasting a declared process stochastically</strong> is done with generalised stochastic Petri
        nets <Cite id="marsan1984" />, which model a process with timed and immediate transitions, queueing
        networks <Cite id="baskett1975" />, which give throughput, queue lengths and response times for networks of
        service centres, and discrete-event simulation <Cite id="law2015" />. Together they forecast several metrics
        of a declared process, with a distribution at each step. Their parameters are set by a modeller, and the
        model is rebuilt when the process changes. In the model each step learns from its own
        records, and the process grows as options and methods are added.
      </p>
      <p className="paper-todo">
        Table 1 compares these approaches with SNN. The neural approaches have the features of a network but few of
        structure, and the process methods the reverse.
      </p>
      <div>
        <Figure table caption={<>Prior approaches against features of structure, network, learning and use. {has} has the feature, {part} a partial form of it, or a family where only some members have it, blank absent. Marks record what each approach provides by design, not what has been shown to work. Columns not self-explanatory are defined below.</>}>
          <MarkTable
            rowHead="Approach"
            groups={[
              { title: 'Structure', columns: [
                { head: <>Structure mirrors<br />a real system</> },
                { head: <>Grows with<br />its input space</> },
                { head: <>Units added<br />post-deployment</> },
                { head: <>Units have<br />a meaning</> },
              ] },
              { title: 'Network', columns: [
                { head: <>Conditional<br />computation</> },
                { head: <>Values passed<br />forward</> },
                { head: <>Weights learned<br />from data</> },
                { head: <>Discovers its<br />own features</> },
                { head: <>Trained<br />end to end</> },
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
              { name: 'Knowledge or algorithms built into networks', marks: 'p.pp .hhph ..... ....' },
              { name: 'Learning classifier systems', marks: '.hhh h.h.. hp.p. ....' },
              { name: 'Networks that grow with their inputs (ART, RAN, growing neural gas)', marks: '.hpp hhh.. hp.pp ....' },
              { name: 'Neuroevolution', marks: '.pp. .hphp ....p ....' },
              { name: 'Mixture of experts', marks: '.pp. hhhhh .p.pp ....' },
              { name: 'Continual learning', marks: '.pp. .hhhh h..pp ....' },
              { name: 'Preference-conditioned networks', marks: '.... .hhhh ..... h..h' },
              { name: 'Sum-product networks', marks: '..pp .hhp. p.... .h..' },
              { name: 'Bayesian networks, incl. influence diagrams', marks: 'h.ph .ph.. hhppp ph.p' },
              { name: 'Critical path and algebraic path methods', marks: 'h.ph .h... ..... pphp' },
              { name: 'Stochastic Petri nets and queueing networks', marks: 'h.ph php.. .p... hph.' },
              { name: 'Discrete-event simulation', marks: 'h.ph php.. pp... hph.' },
              // { name: 'SPD', marks: 'hp.h hhh.. hhhhh hh.h' },
              { name: <strong>SNN</strong>, marks: 'hhhh hhh.. hhhhh hhhh' },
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
      <p className="paper-todo">
        No prior approach has a structure that mirrors a real system and also grows with its input space. Bayesian
        networks come closest, declared from the domain and learning each node from its own records, but their
        structure is fixed in use and their weights are split by context only in part.
      </p>

      <h3>Stigmergy</h3>
      <p>
        The paper follows Heylighen&rsquo;s definition of stigmergy <Cite id="heylighen2016a" />, in which agents act on a shared
        medium and are guided by the traces others leave in it, with coordination emergent.
        Heylighen&rsquo;s illustration is Wikipedia, whose contributors choose what to improve from its
        pages <Cite id="heylighen2016b" />. In construction, <Cite id="christensen2013" narrative /> observes
        builders on structured projects with interdependent skillsets coordinating in part by acting on the evidence
        of work others have completed, alongside direct communication, a stimulus that tells a builder when to act
        only at short range.
      </p>
      <p className="paper-todo"><strong>Operations.</strong></p>
      <p>
        <strong>Deriving the process from a requirement</strong> is established in several fields.
        Computer-aided process planning <Cite id="alting1989" /> derives the operations that make a part from its
        design, their times from standard data, and generic bills of materials and
        operations <Cite id="jiao2000" /> derive both for each variant of a product family.
        Product-based workflow design <Cite id={['vanderaalst1999', 'reijers2003']} /> derives a process from the
        structure of its product, each rule with a single cost, time and probability set by its designer, and without
        repeated components. Build systems <Cite id="feldman1979" /> derive the steps that build a program from the
        dependencies of what is asked for, rebuilding only what is out of date, but their steps are deterministic.
        Computer-interpretable guidelines <Cite id="peleg2013" /> derive a patient&rsquo;s pathway from their condition
        by rules experts author, its outcomes not returned to them. In the model the mapping
        runs from a feature tree <Cite id="kang1990" /> to an activity-on-node network <Cite id="fondahl1961" /> whose arcs carry the products,
        and is the network&rsquo;s architecture, so the executable derived for a
        need is also the network that forecasts it, each step carrying a fit trained on its own records.
      </p>
      <p>
        <strong>Extending a need during execution</strong> is supported in part by adaptive
        workflow <Cite id="adams2006" />, which lets a case take on a sub-process chosen by rules from a repertoire,
        and by case handling <Cite id="vanderaalst2005" />, which lets work proceed in any order its data allows.
        Product-based workflow support <Cite id="vanderfeesten2011" /> steers each case at runtime from the structure
        of its product, though over a fixed specification, and artifact-centric and object-aware
        approaches <Cite id={['hull2011', 'kunzle2011']} /> drive process from data objects whose lifecycles are
        authored with them. In the
        model a running project changes by extension, its need growing and its executable derived from it again
        through the mapping, the steps complete kept with their records, and the network re-run on the larger need.
      </p>
      <p>
        <strong>Recording execution as it happens</strong> is done by systems such as manufacturing execution systems, which record
        each operation with the people, equipment and material involved, to a standard model of the
        enterprise <Cite id="iec62264" />, for the control of one plant, and digital twins <Cite id="tao2019" />,
        which keep a live model of an asset or process from its sensors and forecast from it, each twin for one
        asset. In the
        model each step&rsquo;s records, with their context, are pooled across organisations and train
        that step&rsquo;s forecasts.
      </p>
      <p>
        <strong>Forecasting and controlling projects from data</strong> is done within earned
        value <Cite id="vanhoucke2014" />, which tracks progress against a baseline and projects the outcome, and
        within reference class forecasting <Cite id="flyvbjerg2006" />, which corrects an estimate of the whole project by
        the outcomes of like projects. The baseline is planned from estimates, by scheduling methods from the
        critical path method <Cite id="kelley1959" /><span className="paper-todo"> and
        PERT <Cite id="malcolm1959" /></span> to resource-constrained project
        scheduling <Cite id="artigues2026" /><span className="paper-todo"> and advanced planning
        systems <Cite id="stadtler2005" /></span>. Collaborative planning, forecasting and
        replenishment <Cite id="fliedner2003" /> shares forecasts between the firms of a supply chain, and sales and
        operations planning <Cite id="thome2012" /> between a firm&rsquo;s functions, forecasts of demand rather than
        of the work. In the
        model each step is forecast from the records of its past executions, by how they relate to the numerical and
        categorical descriptors of the need. The whole is accumulated from the steps, and progress is read against
        those forecasts rather than a baseline.
      </p>
      <p className="paper-todo"><strong>Coordination.</strong></p>
      <p>
        <strong>Choosing between alternatives by priorities</strong> is the subject of multi-criteria decision
        analysis <Cite id="keeney1976" />, which ranks alternatives by weighted objectives, their consequences assessed
        for the decision, and of group decision analysis <Cite id="keeney2013" />, which combines the weights of
        several parties. Multicriteria path methods <Cite id="martins1984" /> find the routes no other betters on
        every metric, leaving the choice among them for later. In the model the consequences are forecasts from the
        trace, read at the query&rsquo;s risk level, and its priorities, one party&rsquo;s or several combined, weigh
        them, so the same network yields a different process for each set of priorities.
      </p>
      <p>
        <strong>Allocating work to agents</strong> is done in the contract net <Cite id="smith1980" /> by bids on the
        tasks a manager announces, each the agent&rsquo;s own estimate, in market-based
        systems <Cite id="confessore2007" /> by price and in holonic manufacturing
        control <Cite id="valckenaers2007" /> through short-lived traces of agents&rsquo; intentions. Business process management <Cite id="pufahl2025" /> allocates work by resource
        profiles and history, skills-based routing <Cite id="gans2003" /> sends each call to
        an agent with the skills it needs, and algorithmic management <Cite id="kellogg2020" /> allocates and
        rates work, as on labour platforms. In the model each job is offered as a contract to every agent whose qualifications and record meet its
        eligibility criteria.
      </p>
      <p>
        <strong>Selecting one&rsquo;s own work</strong> is practised in agile teams<span className="paper-todo">, working by
        Scrum <Cite id="schwaber2020" /> or the Kanban method <Cite id="anderson2010" />,</span> whose members take
        tasks from a shared board <Cite id="masood2021" />, in the Last Planner System <Cite id="ballard2000" />, where those doing
        the work commit to the tasks that are ready, and in open-source development <Cite id="bolici2016" />, where
        developers choose what to work on from the code and its issues, coordinating stigmergically. Each chooses by judgement and
        by what the medium shows. In the model the trace also shows each eligible agent&rsquo;s forecasts on the
        contract, so the choice is informed by records.
      </p>
      <p className="paper-todo"><strong>Improvement.</strong></p>
      <p>
        <strong>Learning from a process&rsquo;s records</strong> is the aim of process
        mining <Cite id="vanderaalst2016" />, which discovers a process from its event logs, checks cases against it
        and improves it. Predictive monitoring <Cite id="teinemaa2019" /> forecasts a case&rsquo;s outcome from the
        traces of earlier cases, and prescriptive monitoring <Cite id="kubrak2022" /> recommends interventions against
        performance indicators. In the
        model the process is declared rather than discovered, each step learns from its records across the extent of the
        trace, for every context, and a deviation
        is read against the step&rsquo;s forecast rather than a model of the flow.
      </p>
      <p>
        <strong>Improving production continuously</strong> is the aim of statistical process
        control <Cite id="shewhart1931" />, which separates the common causes of variation from the special, of Six
        Sigma <Cite id="schroeder2008" />, which reduces variation project by project, of the theory of
        constraints <Cite id="goldratt1984" />, which directs improvement to the step that limits the whole, and of
        lean and kaizen <Cite id="ohno1988" />, which improve by small changes made by those doing the work. In the
        model the evidence for optimisation and innovation is a by-product of the process&rsquo;s normal running,
        each execution recorded with its context, and each party can read from it where optimisation is possible.
      </p>
      <p>
        <strong>Spreading better methods</strong> is studied in organisational
        learning <Cite id={['szulanski1996', 'argote2000']} />, which finds that transfer between units falters most
        for want of the recipient&rsquo;s capacity to absorb it and of clarity about what causes the gain, and in
        diffusion research <Cite id="rogers2003" />, which finds that innovations are taken up as their advantage is
        seen. Process repositories <Cite id="malone1999" /> collect processes for reuse, without their performance,
        and evolutionary economics <Cite id="nelson1982" /> treats routines as what markets select, through the firms
        that hold them. In the model a better method is evidenced in the trace, by the records of its normal execution, so
        it is selected on its own record rather than with the firm that holds it, and its originator is credited as
        others adopt it <Cite id="fyfe2027tbp" />.
      </p>
      <p>
        Table 2 compares these approaches with SNN.<span className="paper-todo"> Read down, the marks move from
        operations to coordination to improvement, and each approach has most of its marks in one or two
        groups.</span>
      </p>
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
              { name: 'Computer-interpretable guidelines', marks: 'h.p.p. ....... .p.p.p' },
              { name: 'Workflow and adaptive process management', marks: 'pph.hp ......p .....p' },
              { name: 'Execution systems (MES, ISA-95)', marks: '.hh.h. ....... .p....' },
              { name: 'Earned value and reference class forecasting', marks: '...ph. p..p... pp....' },
              { name: 'Digital twins', marks: '.phhh. h.ppp.. hp....' },
              { name: 'Process mining', marks: '..hph. p.pp... php..p' },
              { name: 'Collaborative planning and forecasting (CPFR, S&OP)', marks: '...hhh p...p.. pp....' },
              { name: 'Project and production scheduling (CPM, PERT, RCPSP, APS)', marks: '.p.p.. pphph.. ......' },
              { name: 'Contract net, holonic and market-based allocation', marks: '.....h pph..ph ......' },
              { name: 'Skills-based routing', marks: '..hhp. pph..h. p.....' },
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
        None derives the process from the need and also forecasts each step from records of its past executions.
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
