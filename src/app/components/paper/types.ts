import type { ReactNode } from 'react';

/** Subset of CSL-JSON, the format Zotero exports ("CSL JSON"). Unknown fields are allowed. */
export interface CslName {
  family?: string;
  given?: string;
  /** Organisations or single-field names */
  literal?: string;
}

export interface CslDate {
  'date-parts'?: (number | string)[][];
  literal?: string;
  raw?: string;
}

export interface CslItem {
  id: string;
  type: string;
  title?: string;
  'title-short'?: string;
  author?: CslName[];
  editor?: CslName[];
  issued?: CslDate;
  'container-title'?: string;
  /** A book or proceedings series, such as Lecture Notes in Computer Science; `volume` is its number. */
  'collection-title'?: string;
  volume?: string | number;
  issue?: string | number;
  page?: string;
  publisher?: string;
  edition?: string | number;
  DOI?: string;
  URL?: string;
  [key: string]: unknown;
}

export interface PaperConfig {
  title: string;
  subtitle?: string;
  authors?: string[];
  /** Number h2/h3 headings (1, 1.1). The References heading stays unnumbered. */
  numbered?: boolean;
  /**
   * 'author-year' (default): (Reijers et al., 2003), list sorted alphabetically, only cited items.
   * 'numeric': [3], where the number is the item's position in `references`. The list is printed in that
   * order, in full, so put `references` in the order you want the numbers.
   */
  citationStyle?: 'author-year' | 'numeric';
  /** Free text, e.g. "September 2026" */
  date?: string;
  /** Plain text, or JSX when part of it needs markup such as <Rev>. */
  abstract?: ReactNode;
  /**
   * Marks the paper as under revision. When set, content wrapped in <Rev> is highlighted, and the toolbar gains a
   * Revisions toggle that starts in this state (true: shown, false: hidden). Leave unset for papers not in revision.
   */
  revisions?: boolean;
  /** Default: derived from the title */
  exportFilename?: string;
  /** CSL-JSON items available to <Cite>, from the paper's own references.json. */
  references: CslItem[];
  content: ReactNode;
  /**
   * Supporting materials, kept in the document's supporting/ folder, keyed as the ?doc= parameter opens them. On the
   * home page they collapse beneath the document.
   */
  supporting?: Record<string, PaperConfig>;
}
