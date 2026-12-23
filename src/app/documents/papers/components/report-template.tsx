import { Fragment, type ReactNode } from 'react';

/**
 * The numbered sections and subsections that data reports share, after the SPD data reports
 * (spd/supporting/data-report). A paper's central report and its source reports inherit them; what each paper adds
 * is its findings' subsections (its groups of claims) and the content of every part. A part left empty shows its
 * brief as to do.
 */

export type Part = { title: string; brief: string };
export type Section = { title: string; brief?: string; parts?: Record<string, Part> };

const data = (sources: string): Section => ({
  title: 'The data',
  parts: {
    source: {
      title: sources,
      brief: 'What the source is, its size, and why it was chosen, citing the source and its maintainers as its licence or terms ask.',
    },
    quality: {
      title: 'Record quality',
      brief: 'What the records show of their own reliability (rounding, order, overlaps) and its consequence, never how they were entered.',
    },
    unrecorded: {
      title: sources === 'Sources' ? 'What the sources do not record' : 'What the source does not record',
      brief: 'What the model would use that the source lacks, by the central report’s codes.',
    },
    preparation: {
      title: 'Preparation',
      brief: 'The cut, fixed before any test was run, and everything done to the data before modelling, with the counts of records and agents.',
    },
  },
});

const method: Section = {
  title: 'Method',
  parts: {
    authoring: {
      title: 'Authoring the master',
      brief: 'The master process and specification built over the source, the choices a reader in the field would question, and the master against the records.',
    },
    tests: {
      title: 'Tests and scoring',
      brief: 'How each claim is tested and scored, and the rule for when a finding counts; a source report gives only where it departs from the central report.',
    },
    comparisons: {
      title: 'Methods compared',
      brief: 'The methods tested with or against the model, and why each was chosen.',
    },
    checks: {
      title: 'Checks on the findings',
      brief: 'Known-answer tests, shuffles and other checks that a finding is not an artefact of the data or the test.',
    },
  },
};

const introduction: Section = {
  title: 'Introduction',
  brief: 'The claims the report gives evidence on, the sources, and the sections that follow.',
};

/** Findings: one subsection per group of the paper's claims, given by the paper. */
const findings: Section = {
  title: 'Findings',
  brief: 'What the checklist shows, by group of claims, each group its own subsection.',
};

export const SOURCE_REPORT = { introduction, data: data('Source'), method, findings } as const;

export const CENTRAL_REPORT = {
  introduction,
  data: data('Sources'),
  method,
  findings,
  limits: { title: 'Limits', brief: 'The limits of the data and of how it was tested, coded for the source reports to cite.' },
  furtherWork: { title: 'Further work', brief: 'What a source would have to record, or a study do, to test what the data could not.' },
} as const;

/** Content for a report: each section's own paragraphs, its parts by key, and the findings by group. */
export type ReportContent<S extends Record<string, Section>> = {
  [K in keyof S]?: { lead?: ReactNode; parts?: Partial<Record<keyof NonNullable<S[K]['parts']>, ReactNode>> };
} & {
  /** The findings' subsections, in order: each a group of the paper's claims. */
  findingGroups?: [title: string, content?: ReactNode][];
};

const todo = (text: string) => <p className="paper-todo">{text}</p>;

/** The report's numbered sections, in the template's order, with each empty part shown as to do. */
export function renderReport<S extends Record<string, Section>>(skeleton: S, content: ReportContent<S>): ReactNode {
  return (
    <>
      {Object.entries(skeleton).map(([key, section]) => {
        const c = (content as Record<string, { lead?: ReactNode; parts?: Record<string, ReactNode> } | undefined>)[key];
        const groups = key === 'findings' ? content.findingGroups : undefined;
        return (
          <Fragment key={key}>
            <h2>{section.title}</h2>
            {c?.lead ?? (!section.parts && !groups?.length && section.brief ? todo(section.brief) : null)}
            {section.parts && Object.entries(section.parts).map(([pk, part]) => (
              <Fragment key={pk}>
                <h3>{part.title}</h3>
                {c?.parts?.[pk] ?? todo(part.brief)}
              </Fragment>
            ))}
            {groups?.map(([title, body]) => (
              <Fragment key={title}>
                <h3>{title}</h3>
                {body ?? todo(`What the checklist shows for ${title}.`)}
              </Fragment>
            ))}
          </Fragment>
        );
      })}
    </>
  );
}
