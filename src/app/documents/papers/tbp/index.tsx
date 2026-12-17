import { Bibliography } from '@/components/paper';
import type { PaperConfig } from '@/components/paper';
import references from './references.json';
import { Introduction } from './sections/introduction';
import { RelatedWork } from './sections/related-work';
import { Anomaly } from './sections/anomaly';
import { TheModel } from './sections/the-model';
import { Propositions } from './sections/propositions';
import { WorkedExamples } from './sections/worked-examples';
import { BoundaryConditions } from './sections/boundary-conditions';
import { Implications } from './sections/implications';
import { Conclusion } from './sections/conclusion';
import { tbpReports } from './supporting/boundary-costs';

/** Theory paper: Trace-Based Production, closing the measurement gap between client, worker and organisation
 *  through attributed records against a process commons. Companion to the Stigmergic Project Delivery paper, which
 *  gives the formal construction. Content lives in ./sections/*; references in ./references.json, ordered by first
 *  citation. */
export const paper: PaperConfig = {
  title: 'Trace-Based Production: Stigmergy within a Process Commons',
  authors: ['Matthew Fyfe'],
  date: 'November 2026',
  numbered: true,
  citationStyle: 'numeric', // [n] = order of first citation
  exportFilename: 'Merit-Trace-Based-Production.pdf',
  references,
  supporting: tbpReports,
  abstract:
    <>In complex production, the parties to a product, including the client, the worker, the organisation and the public, each lack a reliable means of identifying, delivering or demonstrating value. At each boundary between them, one party makes a claim about what is delivered rather than measuring it, which the other evaluates subjectively, and both the claims and the choices made on them carry considerable cost. We evidence the problem and the resulting gaming, misaligned reward, coordination loss and unattributed external costs. Treating each boundary as a measurement gap, and the silo as its organisational form, we propose Trace-Based Production (TBP), which attributes direct and indirect contribution, across everyone involved. Execution is recorded against a process commons, and each party receives an attributed record of what was delivered, on explicit criteria held in common, whereas algorithmic management evaluates on criteria held by the employer or platform. <span className="paper-unchecked">The trace supports stigmergic coordination, proportionate compensation and ground-sourced innovation, and eases a limit on the scale of cooperative organisation.</span> We argue that the network effect draws a process commons toward the scale of its operational domain, and that as it spans organisations, the interests of workers and employers converge on shared ownership of delivery records. We develop TBP as a formal model at the level of a single process step, illustrated through two worked examples, and set out the conditions under which contribution is identified, which eligibility thresholds and movement across the commons help supply. A companion paper provides a foundation for extending it to complex production.</>,
  content: (
    <>
      <Introduction />
      <Anomaly />
      <RelatedWork />
      <TheModel />
      <Propositions />
      <WorkedExamples />
      <BoundaryConditions />
      <Implications />
      <Conclusion />
      <Bibliography />
    </>
  ),
};
