import { Bibliography, Rev } from '@/components/paper';
import type { PaperConfig } from '@/components/paper';
import references from '../references.json';
import { Introduction } from './sections/introduction';
import { RelatedWork } from './sections/related-work';
import { TheModel } from './sections/the-model';
import { WorkedExamples } from './sections/worked-examples';
import { Evaluation } from './sections/evaluation';
import { Discussion } from './sections/discussion';
import { Conclusion } from './sections/conclusion';
import { Appendix } from './sections/appendix';

/** Draft. Started from model-paper-template. Content lives in ./sections/*; shared figures in ./figures. */
export const paper: PaperConfig = {
  title: 'Stigmergic Project Delivery: Dynamic Specification-Driven Planning and Trace-Based Forecasting',
  authors: ['Matthew Fyfe'],
  date: 'October 2026',
  numbered: true,
  citationStyle: 'numeric', // [n] = order of first citation
  revisions: true, // under revision after review: wrap every addition in <Rev>

  exportFilename: 'Merit-Stigmergic-Project-Delivery.pdf',
  references,
  abstract: (
    <>
      Project planning and delivery rely on processes designed manually, in isolation from product specification
      and estimation and decoupled from execution, with forecasts ungrounded in <Rev minor>execution data attributed to individual resources</Rev>. Each
      of these areas is well studied, but to our knowledge no single model derives process directly from a
      specification while also forecasting outcomes<Rev>, determining agent eligibility and supporting project
      control</Rev>. We <Rev>propose and formalise</Rev> Stigmergic Project
      Delivery (SPD). <Rev>Building on the concept of an operational domain (all the operations its projects might entail), the model derives a project&rsquo;s process from its specification, which
      remains dynamic during execution. A trace left within that process by earlier projects, attributed to the specific resources
      involved, drives risk-aware forecasting and control by one mechanism, and enables stigmergic coordination</Rev>.{' '}
      <Rev>The plan, its forecasts and the record of execution all refer to the same steps by construction,
      because the specification is mapped to the process.</Rev> <Rev>SPD can thereby take over some of the work that project management performs by hand.</Rev>{' '}
      <Rev>We position SPD against prior work on deriving process from a specification, project scheduling,
      forecasting, project control and stigmergic task management</Rev> to identify
      what each leaves unresolved.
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
      {/* Unnumbered, as References is: the declaration most publishers ask for, placed above the references */}
      <Rev block>
        <section className="paper-bibliography">
          <h2>Declaration of generative AI and AI-assisted technologies in the writing process</h2>
          <p>
            During the preparation of this work the author used large language models (Claude, Anthropic) to draw the
            figures, to explore related work, to find and explore the data sources and to check the paper&rsquo;s consistency, and in drafting at the
            templating stage. The implementation of the model and the tests behind Section 5 were built with the same
            models, the implementation&rsquo;s model logic closely curated by the author. Section 5 is itself drafted
            with them, a temporary placeholder pointing to the data reports. The rest of the text was written or
            thoroughly revised by the author, who takes full responsibility for the content.
          </p>
        </section>
      </Rev>
      <Bibliography />
    </>
  ),
};
