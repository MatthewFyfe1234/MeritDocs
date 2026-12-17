import { Figure } from '@/components/paper';
import { CltMasterFigure } from '../figures';

export function WorkedExamples() {
  return (
    <>
      <h2>Worked example</h2>
      <p>
        To demonstrate the model, we take an example from construction in which an innovation exists but its
        diffusion is the bottleneck, held back by several constraints, among them insurers&rsquo; lack of a
        performance record and the scarcity of trained builders. The example compares cross-laminated timber, as a
        structural system, with concrete blockwork.
      </p>
      <h3>Cross-laminated timber</h3>
      <p className="paper-todo">
        Specification: House as root (location), with Foundation, External Wall (length, height, thermal
        performance) and Roof. External Wall has two children, Masonry and CLT, a third generation; the selection
        includes one. Further systems (floors, internal walls and the like) faded and cut off
        at the edge, to show the larger product. Illustrative numbers.
      </p>
      <p className="paper-todo">
        Master process, four skillsets: Groundworks (Foundation), preceding the walls; Masonry (Set Out, Lay Blockwork,
        Install Lintels, Cure, Wall Plate), the conventional approach; CLT (Set Out, Fix Sole Plate, Crane In Panels,
        Fix Panels, Wall Plate), the new approach; Roofing, bearing on the wall plate either delivers. Masonry and
        CLT each map to their own lane, the process variant for that node; the query&rsquo;s weighting chooses which
        node is selected. Material
        usage is known through delivery, a derivation from the specification being only a naive start. Metrics: time,
        cost, embodied carbon.
      </p>
      <Figure caption="A fragment of a house's master specification, left, mapped to its master process by skillset, right. External Wall has two alternatives, Masonry and CLT, each necessitating its own steps. The foundation passes to the first step of either, and either variant's walls pass to the roofer, masonry's after the mortar cures. Faded parts belong to the larger product, cut off at the edge.">
        <CltMasterFigure />
      </Figure>
      <p className="paper-todo">
        Queries: weighted to carbon, to time and to cost, each forecasting both alternatives. Overall speed is read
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
        trains the next workforce. Carbon-weighted demand sustains CLT while it is small and costlier.
      </p>
      <p className="paper-todo">
        Lagged outcomes: moisture damage found later is recorded against the original delivery and attributed like
        any other. Across many houses, damage that follows the location is climate, damage that follows a crew is
        their work. The condition is connectedness.
      </p>
    </>
  );
}
