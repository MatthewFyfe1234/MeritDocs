# Open items (not part of the paper)

## Forecasting and the Discussion

- **Introduction: the informational argument, in one sentence.** A forecast built from steps can take in what becomes known as work proceeds (which steps are done, who took each contract, when each step became ready, what it received), where a forecast for the whole project, updated only from time or cost elapsed, has nowhere to put it. The advantage is information, not a better fit. At the start both know the same, so any gain there comes from structure, descriptors and the selection as reference class.
- **Abstract.** Consider stating the during-progress result there.
- **Effects on extension.** An agent's findings or decisions extend the selection and add downstream work (mine inspectors: nine times as many violations between offices; ICU admissions and motions less cleanly). Add a sentence to the Discussion's "Forecasting the process": the forecast of further selection can be conditioned on context, such as who did the step that found something. Link to "Aligned objectives", since an agent's findings drive work others are paid for.
- **Readiness in planning.** Its use in planning, when an agent can expect its inputs, belongs in the Discussion.
- **Dependent metrics in aggregation.** A response such as MAP fall is summed into contracts and the project's value in the build, which doesn't hold for a response. Say how a dependent metric combines over a job, or that it isn't combined.

## Formalisation

- **Lower is worse.** `Q_r` assumes more is worse; for a metric like yield the conservative reading is `Q_{1-r}`.
- **Recency.** Exposure only accumulates. Allow a recent window (precedent: 14 CFR 61.57 pilot recency; surgical privileges by annual volume, e.g. Leapfrog's standard).
- **Attributed values in the trace.** Flag a record as measured or shared out, so shared values (Mark Out and Lay Out's split) aren't fitted as data.
- **Performance floor wording.** Eligibility looks back, but the floor reads the agent's forecast. Say it reads the agent's records at the job's descriptors, through its forecast (raw past values mix instance sizes).
- **Notation summary.** One paragraph or table before the definitions.

## Framing and related work

- **Table 1 scoring.** Self-scored on chosen columns; consider a second scorer.
- **Sole author.** "We" and "our knowledge" with one author; check the venue.
- **Related work.** CAPP is in the manufacturing sentence (alting1989, checked at abstract level only); decide whether it gets a Table 1 row (✓ derived from specification). PPR models and hierarchical Bayesian forecasting are optional.
- **Subsections.** Consider subsections in Related work if bold leads aren't enough (specification and process; forecasting and control; resources and coordination).
- **ERP recording.** "Manufacturing execution and ERP systems built to ISA-95 record actual times…" (Project data) still has only the standard cited. Candidate: Saenz de Ugarte, Artiba and Pellerin (2009), "Manufacturing execution system: a literature review", Production Planning & Control 20(6) 525–539, 10.1080/09537280902938613; full text not yet checked against the claim.
- **Bibliography housekeeping.** Check tao2019 and boje2020 (digital twins), entered from memory. No DOI found for vanhoucke2015 (J. Modern Project Management 2(3)); check the journal's site. Lipke's own PDF has no extractable text, so pages remain unconfirmed. Editors are missing on the LNCS, LNBIP and CCIS proceedings other than the two E4MAS volumes (Crossref doesn't hold them). Open questions: PRINCE2 2009 vs the 2023 7th edition; Lipke's pages (March 2003 confirmed, pages not); Kahneman and Tversky's 1979 TIMS original (pages unconfirmed) vs the 1982 reprint; Goodhart alongside Campbell.
- **Introduction's gap.** "Assumed or generic distributions, or project-level history" overstates it, given the operation-level standard data and resource-aware predictive monitoring Section 2 cites.
- **Discussion length.** Reviewer suggests cutting it by about half (carbon, pay, shared instrument, AI agents); the paper is about 1,900 words over a 10,000 target.

## Terminology and figures

- **Optional: selection-instance figure.** A figure showing the selection as a forest of node instances raised above the flat master specification (B instanced twice, C unselected), with a passage on the process's corresponding structure and why the model doesn't reconstruct it from the trace. Drafted and commented out at the end of the Illustration in `the-model.tsx`, with the figure as `SelectionInstanceFigure` in `figures.tsx`. Restoring it as Figure 4 means renumbering Section 4's figures (4 to 8 become 5 to 9). Its process passage describes step instances, which the model no longer has, so it needs rewriting first.
- **Symbol clash.** `A` (arc set in `T = (N, A)`) vs node `A` in Figures 1 and 2.
- **Clinical example.** Re-offering the anaesthetist's job mid-operation reads as unrealistic, and choosing a dose from an observational fit will worry clinical reviewers. Consider a non-dosing metric or decision support. Also: choosing cisatracurium mid-operation implies no relaxant at induction; the material chosen "at execution rather than fixed by the mapping" puts the key decision outside derivation (a limitation, not a strength).
- **Job terms.** "Job", "skillset", "trade or role" and "contract" overlap. Define job once at master and once at project level, and use those terms throughout (pair with the "Specification" item).
- **"Specification" for a project's selection.** Several uses mean the project's instance, not the master (search the sections for "specification"). Change case by case. Keep general comparisons ("derived from a specification"). Where the master is meant, say "master specification".

## Discussion

- **The trace in use.** Policy-led eligibility checks the bias, as allocating a share of work does: widening eligibility for training or skill diversification, on some jobs or at quiet times, varies who does the work, as random assignment does. Name the trade-off it answers, between allocating by the forecast and learning from the trace (explore and exploit), with one citation.
- **Portfolio forecasting.** Forecasts across projects sum by job `J(s)` over time, giving demand on each skillset against the agents eligible for it, resource planning above the project layer. Percentiles don't add: combine the distributions, then take the percentile.
- **The contract as a harness.** In generative AI a harness is the tools, instructions, permissions and checks around a model. The contract does the same for an agent, human or AI: inputs and outputs fixed, forecasts to meet, eligibility, the trace recording the work. It differs in being derived from the master for each project rather than built around the agent, and in accumulating evidence (exposure, floors, forecasts). One sentence where the Discussion turns to AI agents, not a lead; the term may date.

