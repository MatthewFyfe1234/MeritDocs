# SPD data report conventions

For the central report and every source report. Prose follows the papers' CONVENTIONS.md (one folder up), except that "data" is singular.

## Structure

- Every source report follows the template in dataset.tsx, section for section; a missing part shows as to do.
- Sections: 1 Introduction; 2 The data (Source, Record quality, What the source does not record, Preparation); 3 Method (Authoring the master, Forecasting and scoring); 4 Findings, by stage of dynamic scheduling (Plan, Forecasting & risk, Control); then the bibliography and any appendix.
- Authoring is in four parts, in order: the master process in figures (way taken, steps and jobs, arcs given and reasoned, what was left out); the specification and selections in figures; the choices specific to the domain; the master against the records (steps begun out of order, why the arcs stand).
- Counts of records and agents go in Preparation, not Authoring.
- The central report defines what the source reports cite; a source report says only what is specific to it.

## Codes

- M1-M4, how the master process was taken; S1-S3, how selections were inferred (central report, Sections 3.1-3.2).
- G1-G8, what the sources do not record (central report, Section 2.3), in the order of how much each limits the tests: Descriptors, Steps, Products, Exposure, Timing, Telemetry, Findings, Self-selection. Each source report lists its codes, then a table of example descriptors (G1).
- L1-L2, the limits of the data and of how it was tested (central report, Section 5): Confounding, Round values. Each source report lists those that apply after its scoring. Not in the sources table.

## Terms

- After Section 3, no source word stands in for an SPD term: the unit of work is the project, never the issue, house or order.
- The master's own names (jobs, steps, nodes, products) are part of the model and are used anywhere, exactly as in the master, capitalised: Testing, Integration review, Tester, Change. No shorthand ("integration").
- Section 2 may describe the raw data in the source's words, in lower case.
- A source is named as in the central report's table of sources, without the bracketed origin, and by no other name:
  DSLIB IT, DSLIB construction, MIMIC-IV, Moodle, SF buildings, Blueprint proofs; descriptive names take "the" (the
  loans, the courts, the machine shop, the tablets, the mines, the mapping, the outbreaks, the pickups). Never by its
  content ("the houses", "the permits") or its acronym (HOT, LaDe, WAHIS) in running text.
- The two comparison forecasts are the process baseline (the model with neither descriptors nor context) and the reference class forecast. Each step is also set against the plain median of its past records.

## Checklist

- Marks, drawn so all are one size: ● shown, ◐ in part, ○ not shown (tested, not borne out), ✕ not testable (with the reason). Every row of a written report carries one. A negative result is ○, never ✕.
- Forecasting & risk and the progress rows of Control are grouped under Tested at project level, Tested at step level and Tested at project level, during progress. A step-level note names its step first ("At Testing, ...").
- Contexts are scored at the step, once it is ready; a whole-project figure read with later steps' contexts carries hindsight and is not used.
- Figure columns: typical error and over at r = 0.8, the row's own forecast, on the primary metric named above them; a row on another metric opens its note with it. Comparisons go in the note with their label, the comparator differing by row ("without it, the steps' sum, 36% (0.13 over)"; "Reference class forecast 62%."), from the same run on the same projects. The figure shown is the representative one (all records, or the band holding most); a best band or step goes in the note, never a cell.
- Empty cells: n/a where the figure cannot apply (the test is not a typical error); – where it could be given and is not. Both in grey, with untestable rows, so grey means absent.
- Each source's further contexts (weekday, deadline, service) are rows of their own; only the central report keeps the open row "...".
- In the central report, red marks what comes from a source whose report is to follow, preliminary and unverified.

## Content

- Record quality states what the records show and its consequence, never how they were entered.
- Findings prose says what the checklist's results mean and does not repeat its figures; it gives a figure only where the table does not hold it.
- Example descriptors are known before the project starts, are bound to a node of the specification, and are listed with the steps they would inform; numerical and categorical mixed, about five, plain names.
- A figure not yet checked against a current output is highlighted (paper-unchecked) until it is.
- Cut what a reader would not miss: importer notes, history, trivia.
