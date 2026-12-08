import { Bibliography, type PaperConfig } from '@/components/paper';
import references from '../references.json';
import { makeReport } from './dataset';
import { sources } from './sources/all';
import { Introduction } from './sections/introduction';
import { Data } from './sections/data';
import { Method } from './sections/method';
import { Findings } from './sections/findings';
import { Limits } from './sections/limits';
import { FurtherWork } from './sections/further-work';

/**
 * Supporting reports for the SPD paper: one per data source, each in the same fixed format (./dataset.tsx),
 * checked against the same tests (./checklist.tsx), and a central report combining their checklists.
 * The central report's content lives in ./sections/*. Each source's report is in ./sources; its `doc` is its key
 * in App.tsx's documents record.
 */

const centralReport: PaperConfig = {
  title: 'SPD data reports: coverage',
  authors: ['Matthew Fyfe'],
  date: 'November 2026',
  numbered: true,
  citationStyle: 'numeric',
  exportFilename: 'Merit-SPD-Data-Coverage.pdf',
  references,
  content: (
    <>
      <Introduction />
      <Data />
      <Method />
      <Findings />
      <Limits />
      <FurtherWork />
      <Bibliography />
    </>
  ),
};

/** Every report, keyed as App.tsx's documents record keys them: the central report and one per source. */
export const spdDataReports: Record<string, PaperConfig> = {
  'spd-data-coverage': centralReport,
  ...Object.fromEntries(sources.map(s => [s.doc, makeReport(s)])),
};
