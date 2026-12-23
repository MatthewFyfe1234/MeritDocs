import { Cite, Figure } from '@/components/paper';
import { CltMasterFigure } from '../figures';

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
        is pressure to cut waste, carbon and the harm done to those who do the work: construction produces 38 per
        cent of the EU&rsquo;s waste <Cite id="eurostat2026" />, buildings account for 37 per cent of global
        CO<sub>2</sub> emissions <Cite id="unep2022" />, and construction accounts for about 30 per cent of fatal
        injuries at work <Cite id="ilo2015" />. Each of these depends on knowing how work performs across many
        projects, while records are kept, if at all, by each firm for itself, and the industry&rsquo;s structure hampers learning
        across projects <Cite id="dubois2002" />.
      </p>
      <p>
        To demonstrate the model, we take an example from construction in which an innovation exists but its
        diffusion is the bottleneck, held back by several constraints, among them insurers&rsquo; lack of a
        performance record and the scarcity of trained builders. The example compares cross-laminated timber, as a
        structural system, with concrete blockwork.
      </p>
      <p className="paper-todo">
        Option space: House as root (location), with Foundation (area, load), External Wall (length, height,
        U-value) and Roof (span, pitch). External Wall has two children, Masonry and CLT, a third generation; the selection
        includes one. Further systems (floors, internal walls and the like) faded and cut off
        at the edge, to show the larger product. Illustrative numbers.
      </p>
      <p className="paper-todo">
        Process space, four skillsets: Groundworker (Excavate, Pour Foundation), preceding the walls; Bricklayer (Set
        Out, Lay Blockwork, Fix Wall Plate), the conventional approach, its walls passing on after the mortar cures;
        CLT Installer (Fix Sole Plate, Erect Panels), the new approach; Roofer (Erect Trusses, Tile), receiving the
        walls either delivers. Masonry and
        CLT each map to their own lane, the process variant for that node; the query&rsquo;s priorities choose which
        step is selected. Material
        usage is known through delivery, a derivation from the need being only a naive start. Metrics: time,
        cost, embodied carbon.
      </p>
      <Figure caption="A fragment of a house's option space, left, mapped to its process space by skillset, right. External Wall has two alternatives, Masonry and CLT, each necessitating its own steps. The foundation passes to the first step of either, and either variant's walls pass to the roofer, masonry's after the mortar cures. Faded parts belong to the larger product, cut off at the edge.">
        <CltMasterFigure />
      </Figure>
      <p className="paper-todo">
        Queries: prioritising carbon, time and cost in turn, each forecasting both alternatives. Overall speed is read
        along the longest path, not at the wall step: masonry cures, so the roofer starts later.
      </p>
      <p className="paper-todo">
        Innovation: CLT is the new approach. Its claimed benefits (lower carbon, faster overall construction, lighter
        structure and smaller foundations, less waste) are tested in the trace, net of crew, site and weather, and
        credited by its gain (TBP). Carbon is the big picture, beyond construction.
      </p>
      <p className="paper-todo">
        Diffusion: masonry is eminently insurable, CLT hard to insure (fire, moisture during construction). Records of
        performance let insurers price the risk; crews earn CLT records alongside experienced ones, so each project
        trains the next workforce. Demand that prioritises carbon sustains CLT while it is small and costlier.
      </p>
      <p className="paper-todo">
        Few installers are eligible to erect panels, so as demand for CLT grows the step could command more. A
        bricklayer sees what it pays and what it takes to qualify, trains alongside an experienced crew, and leaves
        with a record of their own. [Pay and the market in steps: TBP.]
      </p>
      <p className="paper-todo">
        Lagged outcomes: moisture damage found later is recorded against the original delivery and attributed like
        any other. Across many houses, damage that follows the location is climate, damage that follows a crew is
        their work. The condition is connectedness.
      </p>
      <h3>Large language models</h3>
      <p className="paper-todo">
        In the production of large language models two concerns stand out. The first is alignment, that a model
        pursues what people intend <Cite id="ngo2024" />: on it rest risks the public bears without choosing them,
        from misuse to the loss of control <Cite id="bengio2025" />, and safeguards trained into a model can be
        removed by fine-tuning it on as few as ten examples <Cite id="qi2024" />. The second is energy: data
        centres used about 1.5 per cent of the world&rsquo;s electricity in 2024, set to more than double by 2030{' '}
        <Cite id="iea2025" />. Each of these depends on knowing how a model was produced and how each choice in its
        production performs, while developers disclose least about the data and compute used in training{' '}
        <Cite id="wan2025" />, and benchmark scores overstate a model where its test data has leaked into its training{' '}
        <Cite id="xu2024" />.
      </p>
      <p className="paper-todo">[To draft: building a large language model, for safety (NOTES.md).]</p>
    </>
  );
}
