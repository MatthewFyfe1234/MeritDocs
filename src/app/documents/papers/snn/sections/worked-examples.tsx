import { Cite, Figure, M } from '@/components/paper';
import { CltForecastFigure, CltMasterFigure, CltStepFigure, LlmAuthoringFigure, LlmMasterFigure, LlmPrioritiesFigure } from '../figures';

export function WorkedExamples() {
  return (
    <>
      <h2>Worked examples</h2>
      <p>
        Two examples are given to show the model&rsquo;s range. The first, from construction, a mature physical industry in
        which new methods diffuse slowly, is hypothetical, with illustrative numbers. The second, the production of
        large language models, a fast-moving digital frontier in which the public&rsquo;s priority is safety, draws on
        public records that test many of the mechanisms, and carries into the evaluation (Section 5).
      </p>
      <h3>Cross-laminated timber</h3>
      <p>
        In construction new methods diffuse slowly, skilled workers are scarce <Cite id="farmer2016" />, and there
        is pressure to cut waste, carbon and the harm done to those who do the work: construction produces 38% of the
        EU&rsquo;s waste <Cite id="eurostat2026" />, producing the materials buildings are made of
        accounts for about a tenth of global CO<sub>2</sub> emissions <Cite id="unep2022" />, and construction
        accounts for about 30% of fatal injuries at work <Cite id="ilo2015" />. Reducing each of these depends
        on identifying its sources and comparing them across every context of the work. Where records are kept at
        all, each firm keeps them for itself, and the industry&rsquo;s structure hampers learning across projects{' '}
        <Cite id="dubois2002" />.
      </p>
      <p>
        Here we compare two structural systems that compete for the same role, the external walls of a house (Figure 7):
        concrete blockwork, the conventional system, and cross-laminated timber (CLT), an emerging system whose introduction
        is held back by insurers, scarce skills, designers&rsquo; reluctance to specify it and a lack of data on its performance{' '}
        <Cite id="defra2025" />.
      </p>
      <Figure caption="An illustration of how a house is specified (left) and the process of its delivery (right), with the two systems for its external walls outlined, masonry in blue and CLT in rust. Faded parts belong to the larger product.">
        <CltMasterFigure />
      </Figure>
      <p>
        Figure 8 focuses on one step, Lay Blockwork, with its metrics: time, embodied carbon and waste, from which
        cost can be derived. Each unit of material delivered to the step carries its carbon factor, from the
        product&rsquo;s environmental declaration. The step adds carbon of its own through the tools used, the plant&rsquo;s fuel and
        running hours read from its telematics, and its time and waste are recorded as the work is done. Each
        delivery&rsquo;s metrics are recorded against the step and its context.
      </p>
      <Figure caption="One step of the house, Lay Blockwork, with its record overlaid by metric. Each row is a resource of the delivery, with the source of its data; each cell is what it adds to the step's time, embodied carbon or waste. The materials carry their carbon factor from the product's environmental declaration (EPD), and the plant reports its fuel and running hours by telematics as it is used.">
        <CltStepFigure />
      </Figure>
      <p>
        As deliveries accumulate, their records forecast the step from its descriptors, and the forecast is
        reconciled for those involved in a delivery (Figure 9): here a quicker bricklayer who wastes more, with
        lower-carbon blocks. The forecasts of each step combine along the process into a forecast for the house, so
        the choice of crew, materials and tools at each step is weighed against the query&rsquo;s priorities.
      </p>
      <Figure caption="The forecast metrics of Lay Blockwork against the wall's length, each line labelled with its values at either end, with no context (left) and reconciled for one delivery, its bricklayer, blocks and mixer (right), with the left's lines faded behind. Numbers are illustrative.">
        <CltForecastFigure />
      </Figure>
      <p>
        Similarly, across many projects the trace includes both systems, many workers and every season. It shows that CLT
        houses are built faster overall and can be erected in cold weather when mortar cannot be laid, and that CLT costs more but embodies less carbon and leaves less waste on site. The trace also shows which workers and tools perform better at each step.
      </p>
      <p>
        Open to all, the trace can inform the work of many parties. Firms identify their strengths and weaknesses against others
        on like work, benchmarks are set by what the best deliveries achieve, and insurers and designers find the
        record CLT lacked. Innovations that prove themselves diffuse, and workers train in the steps where demand grows,
        CLT&rsquo;s installers among them.
      </p>
      <h3>Large language models</h3>
      <p>
        In the production of large language models, developers and users seek greater capability, while the public presses
        for models that take less energy to produce and stay aligned. Data centres used about 1.5% of the world&rsquo;s
        electricity in 2024, a share set to more than double by 2030 <Cite id="iea2025" />. Model alignment (that a
        model pursues what people intend <Cite id="ngo2024" />) bears on risks the public carries without choosing
        them, from misuse to the loss of control <Cite id="bengio2025" />. Reducing each depends on
        finding its sources in how models are produced and comparing them.
      </p>
      <p>
        For the developer, the model serves as in any domain: the need maps to an evolving
        process, forecast and improved from its records, raising capability while keeping models aligned. This example
        shows how an outcome measured late is traced along the lineage to the step that most
        determines it, how the priorities of the developer and the public can be reconciled,
        and how a model can itself be an agent at a step, compared on the same record with the
        people who do that work. Its model, shown in Figure 10, is tested in part on public
        records in Section 5. The example makes three implementation choices (Section 6.2): resolving
        the parties&rsquo; priorities into one set, offering contracts in ranked order, and keeping steps that fall out of use.
      </p>
      <Figure caption="An illustration of how a large language model is specified (left) and the process of its delivery (right).">
        <LlmMasterFigure />
      </Figure>
      <p>
        We take the developer&rsquo;s main priorities to be capability, cost and time, and the public&rsquo;s to be model
        alignment and the energy used in production. Different combinations of contexts serve different balances
        of priorities, those that score well for the developer scoring less well for the public. They are narrowed to
        those on which neither party&rsquo;s score can rise without the other&rsquo;s falling, and the resolved
        priorities choose between them (Figure 11). Further parties, such as users, add a score each.
      </p>
      <Figure caption="Two sets of priorities over the same model, resolved into one set (left), and the combinations they choose between (right). Each point is a combination of contexts at one step, scored by its forecasts under each set of priorities. Its letter is the agent, one context in the combination among others, such as hardware and data centre. The line joins the combinations on which neither party's score can rise without the other's falling, and the dashed lines join those of equal score under the resolved priorities. Numbers are illustrative.">
        <LlmPrioritiesFigure />
      </Figure>
      <p>
        Energy use can be measured at each step, so its forecast for a combination of contexts is read from that step&rsquo;s
        own records and summed along the process, most of it at Pretrain. There each combination is forecast from the
        runs recorded with the same contexts, and, prioritised alone, energy would favour the one forecast lowest.
      </p>
      <p>
        Model alignment is measured only at Benchmark Testing, but the trace shows how its score depends on the
        contexts at earlier steps, through the products they pass on, such as the annotators&rsquo; preferences, the
        graders and the training data. At release the tuning steps matter most. A model fine-tuned downstream takes
        the released model as its material, so the trace follows model alignment along the lineage, and there Filter
        matters most: safeguards learnt in tuning can be removed by fine-tuning on as few as 10
        examples <Cite id="qi2024" />, while knowledge filtered from the pretraining data stays absent through
        thousands of fine-tuning steps <Cite id="obrien2025" />.
      </p>
      <p>
        For each step, the eligible agents are ranked by their best combination under the resolved priorities, and
        the contract is offered first to the top <M>n</M>. The ranking decides the contexts in demand.
      </p>
      <p className="paper-todo">
        The trace attributes lasting alignment to particular agents&rsquo; work at Filter, and the priorities reward
        it with contracts, so those agents are incentivised to improve the process and train others in it. One sets
        out their process as finer steps under Filter (Figure 12), which others adopt on the strength of the
        innovator&rsquo;s record and for the reward to their own, their records showing whether it holds. Filter is kept beside the finer steps
        and, if it falls out of use, remains with its records, showing what the change gained and lost, ready for
        return should the finer process regress.
      </p>
      <Figure caption="Filter set out as a finer process. The steps are added within the same job, and the step's product, the corpus, is unchanged.">
        <LlmAuthoringFigure />
      </Figure>
      <p className="paper-todo">
        Safety institutes and those who fine-tune the released model read the same trace as the developer, and a safeguard removed downstream is traced to the work that
        removed it. A released model can itself take a step in a later run, filtering data, grading or evaluating,
        compared on the same records with the people who do that work (Section 6.1).
      </p>
    </>
  );
}
