import { Bibliography, type PaperConfig, type CslItem } from '@/components/paper';
import paperReferences from '../../references.json';
import reportReferences from './references.json';
import { Introduction } from './sections/introduction';
import { Data } from './sections/data';
import { FigureOne } from './sections/figure-one';
import { Trend } from './sections/trend';
import { Comparison } from './sections/comparison';
import { Target } from './sections/target';
import { Limits } from './sections/limits';

/** Supporting report for the TBP paper: the data behind Figure 1 (boundary costs), its adjustments, trend and
 *  comparison. Sources in ./sources; every figure reproduced by ./compute.py. */
const report: PaperConfig = {
  title: 'TBP supporting report: boundary costs in the United States',
  authors: ['Matthew Fyfe'],
  date: 'December 2026',
  numbered: true,
  citationStyle: 'numeric',
  exportFilename: 'Merit-TBP-Boundary-Costs.pdf',
  references: [...paperReferences, ...reportReferences] as CslItem[],
  content: (
    <>
      <Introduction />
      <Data />
      <FigureOne />
      <Trend />
      <Comparison />
      <Target />
      <Limits />
      <Bibliography />
    </>
  ),
};

/** The TBP paper's supporting reports, keyed by their ?doc= key. */
export const tbpReports: Record<string, PaperConfig> = {
  'tbp-boundary-costs': report,
};
