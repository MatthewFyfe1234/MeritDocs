import { Bibliography } from '@/components/paper';
import type { PaperConfig } from '@/components/paper';
import references from './references.json';
import { Introduction } from './sections/introduction';
import { RelatedWork } from './sections/related-work';
import { TheModel } from './sections/the-model';
import { Learning } from './sections/learning';
import { WorkedExamples } from './sections/worked-examples';
import { Evaluation } from './sections/evaluation';
import { Discussion } from './sections/discussion';
import { Conclusion } from './sections/conclusion';
import { Appendix } from './sections/appendix';

/** Draft: production as a learning system, expressed as a neural network. Closely related to the SPD paper, which
    handles project-level implementation. Content lives in ./sections/*; ideas in NOTES.md; evidence in evidence.txt.
    Grey italic paragraphs (paper-todo) are prompts; delete each as the section is written. */
export const paper: PaperConfig = {
  title: 'Stigmergic Neural Networks: Continuously Improving Product Delivery',
  authors: ['Matthew Fyfe'],
  date: '[Month Year]',
  numbered: true,
  citationStyle: 'numeric',
  exportFilename: 'Merit-Stigmergic-Neural-Networks.pdf',
  references,
  abstract: (
    <>
      <p>
        Production improves by optimising existing work and by innovating in process, tooling, materials and skills,
        then diffusing what works. It worsens when what is learned is lost, when work fragments with complexity, and
        when organisations stiffen with scale and age. Gains in productivity have been absorbed by the growing cost of
        dealing between parties, rather than reaching those they serve. Production is measured by its parts, but its outcomes largely depend on
        their interactions, which no shared record shows.
      </p>
      <p style={{ marginTop: '0.6em' }}>
        We propose Stigmergic Neural Networks (SNN), in which the process of a domain is the architecture of a neural
        network. Its units are the steps, linked by the products passed between them. Its weights are initialised with
        heuristics and learned only in use, from the records work already leaves. A specification is the input and the orchestration of its delivery the output, chosen under
        the priorities of whoever selects. The network keeps what is learned beyond those who learned it, records the
        interactions between parts, and extends its architecture in use, as process innovations are proposed and adopted. We show how,
        through the delivery of a house's external walls in masonry or cross-laminated timber, claimed benefits become
        measured ones and priorities direct both the choice and where innovation is needed.{' '}
        <span className="paper-todo">[Comparison with other work at the end.]</span>
      </p>
    </>
  ),
  content: (
    <>
      <Introduction />
      <RelatedWork />
      <TheModel />
      <Learning />
      <WorkedExamples />
      <Evaluation />
      <Discussion />
      <Conclusion />
      <Appendix />
      <Bibliography />
    </>
  ),
};
