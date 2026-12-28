import { Cite, Figure } from '@/components/paper';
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
        In the production of large language models new models are built on earlier ones, and there is
        pressure to keep them aligned and to cut the energy they use. Alignment, that a model pursues what people
        intend <Cite id="ngo2024" />, bears on risks the public bears without choosing them, from misuse to the loss
        of control <Cite id="bengio2025" />. Data centres used about 1.5% of the world&rsquo;s
        electricity in 2024, set to more than double by 2030 <Cite id="iea2025" />. Reducing each of these depends on identifying its sources in how models are produced
        and comparing them.
      </p>
      <p className="paper-todo">
        This example shows how the priorities of two parties over one product, the developer and the public, are
        reconciled, and how an outcome measured late in the process is traced to the step that most determines it,
        including in the models fine-tuned after release. Figure 10 illustrates how a model is specified and the
        process of its delivery. The public records hold parts of it, which the data reports map.
      </p>
      <Figure caption="An illustration of how a large language model is specified (left) and the process of its delivery (right).">
        <LlmMasterFigure />
      </Figure>
      <p className="paper-todo">
        The developer and the public weigh the model differently. The developer weighs capability, cost and time; the
        public weighs alignment and the energy the model uses. Plans that score well for one score less well for the
        other. They are narrowed to those on which neither party&rsquo;s score can rise without the other&rsquo;s
        falling, and the two sets, combined, choose between them (Figure 11).
      </p>
      <Figure caption="Two sets of priorities over the same model and their combination (left), and the plans they choose between (right). Each point is a plan, a choice of context at each step, scored by its forecasts under each set. The line joins the plans on which neither party's score can rise without the other's falling. Numbers are illustrative.">
        <LlmPrioritiesFigure />
      </Figure>
      <p className="paper-todo">
        Alignment is measured at Benchmark Testing, and its forecast takes the metrics of the products it draws on,
        and so of the steps that made them. Several bear on it: the demonstrations and preferences of the annotators, the graders reinforcement
        is scored by, and the data the model learns from. The weights learnt for each show which steps a result
        depends on. At release, the tuning steps weigh most. A model fine-tuned downstream takes the released model
        as its material, so the trace follows alignment along the lineage, and there Filter weighs most: safeguards
        learnt in tuning can be removed by fine-tuning on as few as 10 examples <Cite id="qi2024" />, while
        knowledge filtered from the pretraining data stays absent through thousands of steps of
        it <Cite id="obrien2025" />. Energy, recorded at each step, is traced likewise, most of it to Pretrain.
      </p>
      <p className="paper-todo">
        Within Filter, the trace links the deliveries of particular agents to alignment that lasts along the lineage.
        Invited to set out their process, such an agent adds finer steps under Filter (Figure 12), which others can
        adopt, and the records of those who do show whether it holds in their work.
      </p>
      <Figure caption="Filter set out as a finer process. The steps are added within the same job, and the step's product, the corpus, is unchanged.">
        <LlmAuthoringFigure />
      </Figure>
      <p className="paper-todo">
        The public&rsquo;s score of each plan is read from the same trace as the developer&rsquo;s, so their
        priorities are combined on the record rather than on assurances. Safety institutes and those who fine-tune
        the released model read the same records, and a safeguard removed downstream is traced to the work that
        removed it. Where the models produced take part in the process, filtering data, grading or evaluating, the
        process improves its own agents, under the same records (Section 6.1).
      </p>
    </>
  );
}
