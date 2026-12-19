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
    <>In production, the parties to a product, including the client, the worker, the organisation and the public, each lack a reliable means of identifying, delivering or demonstrating value. At each boundary between them, one party makes a claim about what is delivered (rather than measuring it), which the other evaluates subjectively. We evidence the considerable cost of those claims and the choices they inform, in gaming, misaligned reward, coordination loss, and harms such as carbon and waste that cannot be traced to their cause. We propose Trace-Based Production (TBP), which treats each boundary as a measurement gap and records execution against a process commons on explicit criteria. The resulting trace attributes direct and indirect contribution across each boundary in place of a claim. We argue that delivering value and demonstrating it then become a single act, and identifying value a reading of the trace, on which coordination, compensation and innovation can rest; that the network effect draws a process commons toward the scale of its operational domain; and that as it spans organisations, even the interests of workers and employers converge on shared ownership of the trace. We develop TBP as a formal model at the level of a single process step, and set out the conditions under which contribution can be identified. A companion paper provides a foundation for extending it to complex production.</>,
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
