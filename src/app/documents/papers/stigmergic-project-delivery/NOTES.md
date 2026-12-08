# Open items (not part of the paper)

## Forecasting and the Discussion

- **Introduction: the informational argument, in one sentence.** A forecast built from steps can take in what becomes known as work proceeds (which steps are done, who took each contract, when each step became ready, what it received), where a forecast for the whole project, updated only from time or cost elapsed, has nowhere to put it. The advantage is information, not a better fit. At the start both know the same, so any gain there comes from structure, descriptors and the selection as reference class.
- **Introduction, first paragraph: control tagged on.** It names three functions, then adds control in a separate sentence. Option: process, control and coordination as the three, with forecasting a separate discipline serving them (estimators, risk analysts), which is why plan, forecast and record need reconciling. Revisit after Mario's view on his three stages.
- **Abstract.** Consider stating the during-progress result there.
- **Effects on extension.** An agent's findings or decisions extend the selection and add downstream work (mine inspectors: nine times as many violations between offices; ICU admissions and motions less cleanly). Add a sentence to the Discussion's "Forecasting the process": the forecast of further selection can be conditioned on context, such as who did the step that found something. Link to "Aligned objectives", since an agent's findings drive work others are paid for. Evidence from SPD2 (next_nodes): which nodes a project adds later is forecast better than the base rate in some sources, mostly from the descriptors rather than the selection, and not at all in DSLIB or the machine shop.
- **Readiness in planning.** Its use in planning, when an agent can expect its inputs, belongs in the Discussion.
- **Dependent metrics in aggregation.** A response such as MAP fall is summed into contracts and the project's value in the build, which doesn't hold for a response. Say how a dependent metric combines over a job, or that it isn't combined.

## Formalisation

- **Recency.** Exposure only accumulates. Allow a recent window (precedent: 14 CFR 61.57 pilot recency; surgical privileges by annual volume, e.g. Leapfrog's standard).
- **Attributed values in the trace.** Flag a record as measured or shared out, so shared values (Mark Out and Lay Out's split) aren't fitted as data.
- **Performance floor wording.** Eligibility looks back, but the floor reads the agent's forecast. Say it reads the agent's records at the job's descriptors, through its forecast (raw past values mix instance sizes).
- **Well-formedness formula.** It only says every step is reached from somewhere; the prose claims each step "receives each input it needs". Quantify over each product a step requires (mind skipped steps), or weaken the prose.
- **Products in the trace.** Records are step-keyed, so product values (now distributions) are never recorded, fitted or deviation-checked. Let a record's `s` be a step or a product, or state product values are givens. Evidence from SPD2: plaster drying before painting in DSLIB construction, a product time (median 54 days, 18% of a house's span), forecast from the other houses to within about 25 days against 54 for none (most other long gaps there are the contractor's phasing, not product times); and who did an earlier step explains part of the next step's variation (HOT validation 17%, Moodle peer review 7%, beyond shuffles), a quality the product could carry, though it barely sharpens the forecast.

## Framing and related work

- **Table 1 scoring.** Self-scored on chosen columns; consider a second scorer.
- **Sole author.** "We" and "our knowledge" with one author; check the venue.
- **Related work.** CAPP is in the manufacturing sentence (alting1989, checked at abstract level only); decide whether it gets a Table 1 row (✓ derived from specification). PPR models and hierarchical Bayesian forecasting are optional.
- **Subsections.** Consider subsections in Related work if bold leads aren't enough (specification and process; forecasting and control; resources and coordination).
- **ERP recording.** "Manufacturing execution and ERP systems built to ISA-95 record actual times…" (Project data) still has only the standard cited. Candidate: Saenz de Ugarte, Artiba and Pellerin (2009), "Manufacturing execution system: a literature review", Production Planning & Control 20(6) 525–539, 10.1080/09537280902938613; full text not yet checked against the claim.
- **Bibliography housekeeping.** No DOI found for vanhoucke2015 (J. Modern Project Management 2(3)); check the journal's site. Lipke's own PDF has no extractable text, so pages remain unconfirmed. Editors are missing on the LNCS, LNBIP and CCIS proceedings other than the two E4MAS volumes (Crossref doesn't hold them). Open questions: PRINCE2 2009 vs the 2023 7th edition; Lipke's pages (March 2003 confirmed, pages not); Kahneman and Tversky's 1979 TIMS original (pages unconfirmed) vs the 1982 reprint; Goodhart alongside Campbell.

## Terminology and figures

- **Optional: selection-instance figure.** A figure showing the selection as a forest of node instances raised above the flat master specification (B instanced twice, C unselected), with a passage on the process's corresponding structure and why the model doesn't reconstruct it from the trace. Drafted and commented out at the end of the Illustration in `the-model.tsx`, with the figure as `SelectionInstanceFigure` in `figures.tsx`. Restoring it as Figure 4 means renumbering Section 4's figures (4 to 8 become 5 to 9). Its process passage describes step instances, which the model no longer has, so it needs rewriting first.
- **Not worked in the examples.** Products' values on arcs, categorical metrics, a job's forecast at `r` and a re-issued contract's recomputed forecasts are specified but not worked through in Sections 3.3 or 4. Work them or leave them.
- **Symbol clash.** `A` (arc set in `T = (N, A)`) vs node `A` in Figures 1 and 2.
- **Clinical example.** Re-offering the anaesthetist's job mid-operation reads as unrealistic, and choosing a dose from an observational fit will worry clinical reviewers. Consider a non-dosing metric or decision support. Also: choosing cisatracurium mid-operation implies no relaxant at induction. Materials are now what a node may require, so check whether the example still chooses the drug "at execution rather than fixed by the mapping".
- **Job terms.** "Job", "skillset", "trade or role" and "contract" overlap, now alongside "tool functions" and qualifications for both agents and tools. Define job once at master and once at project level, and use those terms throughout (pair with the "Specification" item).
- **"Specification" for a project's selection.** Several uses mean the project's instance, not the master (search the sections for "specification"). Change case by case. Keep general comparisons ("derived from a specification"). Where the master is meant, say "master specification".

## Discussion

- **Team size (after sending this revision to Mario).** A contract binds one agent, a person or a crew, so the model has no team size to forecast at; choosing it is left to an implementation (Limitations, the granularity of the contract). SPD2's teams test reads how a step's metric scales with the number of agents on it: evidence for forecasting at each size, the modes of multi-mode scheduling, if brought into the model.

- **The trace in use.** Policy-led eligibility checks the bias, as allocating a share of work does: widening eligibility for training or skill diversification, on some jobs or at quiet times, varies who does the work, as random assignment does. Name the trade-off it answers, between allocating by the forecast and learning from the trace (explore and exploit), with one citation.
- **Portfolio forecasting.** Forecasts across projects sum by job `J(s)` over time, giving demand on each skillset against the agents eligible for it, resource planning above the project layer. Percentiles don't add: combine the distributions, then take the percentile.
- **The contract as a harness.** In generative AI a harness is the tools, instructions, permissions and checks around a model. The contract does the same for an agent, human or AI: inputs and outputs fixed, forecasts to meet, eligibility, the trace recording the work. It differs in being derived from the master for each project rather than built around the agent, and in accumulating evidence (exposure, floors, forecasts). One sentence where the Discussion turns to AI agents, not a lead; the term may date.

