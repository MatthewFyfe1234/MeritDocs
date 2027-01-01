import { Bibliography } from '@/components/paper';
import type { PaperConfig } from '@/components/paper';
import references from './references.json';
import { Introduction } from './sections/introduction';
import { RelatedWork } from './sections/related-work';
import { TheModel } from './sections/the-model';
import { WorkedExamples } from './sections/worked-examples';
import { Evaluation } from './sections/evaluation';
import { Discussion } from './sections/discussion';
import { Conclusion } from './sections/conclusion';
import { Appendix } from './sections/appendix';
import { snnReports } from './supporting/data-report';

/** Draft: production as a learning system, expressed as a neural network. Closely related to the SPD paper, which
    handles project-level implementation. Content lives in ./sections/*; ideas in NOTES.md; evidence in evidence.txt.
    Grey italic paragraphs (paper-todo) are prompts; delete each as the section is written. */
export const paper: PaperConfig = {
  title: 'Stigmergic Neural Networks: Running and Continuously Improving Product Delivery',
  authors: ['Matthew Fyfe'],
  date: 'January 2027',
  numbered: true,
  citationStyle: 'numeric',
  exportFilename: 'Merit-Stigmergic-Neural-Networks.pdf',
  references,
  supporting: snnReports,
  abstract: (
    <>
      <p>
        Production must be run, improved and sustained, and the three are usually kept apart. It is
        run to plans that fall out of date as the work proceeds. It improves by optimising existing practice,
        innovating and diffusing what works, but is hard to sustain as practice hardens and alignment weakens, as organisations
        grow and age. Production is understood through its parts, but its outcomes largely depend on their interactions, which no
        shared record shows.
        We propose<span className="paper-todo"> and formalise</span> Stigmergic Neural Networks (SNN), neural networks whose architecture is the process of a domain,
        with its steps as the units. The input is a need, stated within a template of what the domain can deliver, and
        training comes from the records that work already leaves. Each project draws
        on the network for forecasts, process and agents, chosen under the priorities of whoever selects. Its records
        follow the work from step to step, so they show how the parts affect one another, where operations fall short
        and who performs well. Effort and innovation can then be directed to where they are needed, and contribution
        rewarded. As innovations are adopted the architecture extends, and what is learned remains as people and
        projects come and go.{' '}
        <span className="paper-todo">On the records of [n] sources across [domains], [what the evaluation shows, once
        written, following the central data report].</span>{' '}
        We position SNN against neural networks whose structure is declared, grows or
        learns in use, and against prior work on running, coordinating and improving production, to show how it
        compares.
      </p>
    </>
  ),
  content: (
    <>
      <Introduction />
      <RelatedWork />
      <TheModel />
      <WorkedExamples />
      <Evaluation />
      <Discussion />
      <Conclusion />
      <Appendix />
      <section className="paper-bibliography">
        <h2>Declaration of generative AI and AI-assisted technologies in the writing process</h2>
        <p className="paper-todo">
          During the preparation of this work the author used large language models (Claude, Anthropic) to draw the
          figures, to explore related work, to find and explore the data sources and to check the paper&rsquo;s consistency. The implementation of the model and the tests behind Section 5 were built with the same
          models, the implementation&rsquo;s model logic closely curated by the author. Section 5 is itself drafted
          with them, a temporary placeholder pointing to the data reports. The text was written by the author,
          who used Claude to draft wording from the author&rsquo;s concepts and then revised it. The author takes full
          responsibility for the content.
        </p>
      </section>
      <Bibliography />
    </>
  ),
};
