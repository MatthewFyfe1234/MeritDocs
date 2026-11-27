# Open items (not part of the paper)

## Section 5 rewrite

- **From the coverage report.** Once the data reports are done, rewrite Section 5 from the coverage report's checklist (`spd-data-report/checklist.tsx`): a lead per group, each with its sources and status. The checklist settles which claims are made.
- **Full MIMIC-IV.** Rebuild Feasibility's MIMIC paragraph on the full database in place of the open demo, with every figure (patients, admissions, nodes, steps, jobs, products, events, gaps) rerun.
- **Build gaps.** `in(j)` now follows paths through unselected steps. Rerun the 204 admissions (74%) with a contract receiving no product and the 829 records outside the derived process, and analyse them, not one sentence. Diagnose the causes (the path rule, what the demo doesn't record, nursing steps the master lacks), so a reviewer doesn't read them as the master failing to fit the data. Check the demo master against the new well-formedness condition (Derivation), which a path through another job's skipped step can break.
- **DSLIB.** Add the DSLIB IT build to Feasibility (the reviewer's requested data), and what it cannot test to Limits (`test_apps/SPD2/data/dslib-it/REPORT.md`).
- **Limits.** Findings are not nodes, so selection driven by findings is not exercised.
- **MIMIC demo has no notes.** The demo excludes free-text notes (radiology reports are in the credentialed MIMIC-IV-Note), yet the clinical example reads its trace from triage and assessment notes and the imaging report, and Feasibility calls the trace a by-product of documentation. The demo is also the first 100 qualifying subjects, not a random sample. Say both in Section 5, or use MIMIC-IV-Note with the full build.
- **MIMIC date-shifting.** Confirmed by the MIMIC-IV documentation: one random offset per patient, into 2100–2200, keeping intervals within a patient and removing day of week and season; only anchor_year_group (3-year windows) gives real time. So a caregiver's work can't be ordered across patients, and weekday context is unavailable (time of day survives a whole-day shift; check). So the exposure test can't run on MIMIC; the sources with real dates carry it. Say so before a reviewer does.
- **Error measure.** Moodle's RESULTS.md divides by the forecast, the court tests by the actual, so their figures can't be compared. Pick one (by the actual is usual, though it punishes short steps) and rerun before reporting.
- **Court deadlines.** Answers and responses forecast at 0–3% error once the deadline is known, but it is often set mid-step. That is context known after binding (Contract), updating the project's forecast, not the contract's. Five more case types are pulled but not imported.
- **Hypothesis.** The gain over a whole-project forecast grows with the step-level information the data record. Test by adding context and executors in turn on one dataset and measuring each increment; full MIMIC-IV is the natural case (named caregivers, exact times within a patient, materials per step; executor as context needs no cross-patient order, unlike exposure). Across datasets, increments tracking how much each records support it; if they don't, say so in Limits. State it once, in Section 5 or the Discussion.
- **Limits: uneven step-level data.** The datasets record step-level information unevenly, so they don't settle the size of the gain.
- **Coordination.** Allocation is stigmergic by default, a policy replacing it only at the interface (Contract). The clinical data is rostered, the policy case, so say in Limits the default isn't tested on real data, or test self-selection in the simulation.

## Forecasting during execution

The data reports show the step model's advantage is in forecasting during progress: SF buildings 84% against 100% after review and 57% against 68% after stage two, calibrated where the whole-permit baseline drifts; DSLIB housing level early, then 5% against 23% near the end; MIMIC's unfolding on 20,775 admissions pending. At the start, the whole-project baseline is level or slightly ahead where projects are alike and plentiful (MIMIC 39% against 42%). The paper currently undersells this.

- **Introduction: the informational argument, in one sentence.** A forecast built from steps can take in what becomes known as work proceeds (which steps are done, who took each contract, when each step became ready, what it received), where a forecast for the whole project, updated only from time or cost elapsed, has nowhere to put it. The advantage is information, not a better fit. At the start both know the same, so any gain there comes from structure, descriptors and the selection as reference class. Contribution 5 now frames the update as project control only; give the forecasting reason too. "Can" strength until Section 5 reports.
- **Section 5.** Report each source of gain in turn (structure, then context, then executor), with the forecast at the start, the only like-for-like comparison, kept apart from forecasting during progress. Check the mid-course baseline forecasts the remainder from what has elapsed on comparable projects, not its forecast from the start, or it is a straw man. Thin late checkpoints (SF 101 after three stages, 28 after four; housing 16 projects) need intervals.
- **Abstract.** Once MIMIC's unfolding is in, consider stating it there.
- **Feasibility's generality.** "Can be built over a real domain" becomes "over real domains in several industries": eleven datasets in nine domains, each built without changing the model (the claim most open to question).
- **Effects on extension.** An agent's findings or decisions extend the selection and add downstream work (mine inspectors: nine times as many violations between offices; ICU admissions and motions less cleanly). Add a sentence to the Discussion's "Forecasting the process": the forecast of further selection can be conditioned on context, such as who did the step that found something. Link to "Aligned objectives", since an agent's findings drive work others are paid for.
- **Independence.** Once results are final, add a line to the Discussion's "Independence of forecasts" saying whether calibration held where steps were combined.
- **Readiness in planning.** Its use in planning, when an agent can expect its inputs, belongs in the Discussion.
- **Dependent metrics in aggregation.** A response such as MAP fall is summed into contracts and the project's value in the build, which doesn't hold for a response. Say how a dependent metric combines over a job, or that it isn't combined.

## Formalisation

- **Shared step forecast with its count.** Project 3 forecasts two panels as one 2700mm, 7-stud panel, but the definition says "their number included" and Stack Panel and per-panel setup happen twice. Forecast with the count (ties to the open Stack Panel scaling decision).
- **Lower is worse.** `Q_r` assumes more is worse; for a metric like yield the conservative reading is `Q_{1-r}`.
- **Recency.** Exposure only accumulates. Allow a recent window (precedent: 14 CFR 61.57 pilot recency; surgical privileges by annual volume, e.g. Leapfrog's standard).
- **Attributed values in the trace.** Flag a record as measured or attributed, so attributed values (Mark Out and Lay Out's split) aren't fitted as data.
- **Performance floor wording.** Eligibility looks back, but the floor reads the agent's forecast. Say it reads the agent's records at the job's descriptors, through its forecast (raw past values mix instance sizes).
- **Notation summary.** One paragraph or table before the definitions.

## Framing and related work

- **Contribution.** The introduction now matches the line after Table 1 (forecasting and eligibility read from a trace held on a derived process); align the abstract's "aligned by construction" and decide whether the Table 1 line stays.
- **Experience tracking as a contribution.** Experience is tracked as a matter of course, embedded in the data work already records, not kept as a separate register of qualifications. Partly in the contributions on data scarcity (history as a by-product) and on exposure and eligibility (exposure attributed to individuals), but never stated as one. Decide whether to state it, by merging the two or sharpening the exposure one.
- **Table 1 scoring.** Self-scored on chosen columns; consider a second scorer.
- **Cross-tree constraints.** There are no requires/excludes constraints between nodes in different branches. Say so in Limitations rather than behind "the selection is coherent".
- **Sole author.** "We" and "our knowledge" with one author; check the venue.
- **Related work.** CAPP is now in the manufacturing sentence (alting1989, checked at abstract level only); decide whether it gets a Table 1 row (✓ derived from specification). PPR models and hierarchical Bayesian forecasting are optional.
- **Run-in bold leads.** Network formalisms still has a label (undecided: "Among network formalisms, SPD's process graph…"). Consider subsections if leads aren't enough (specification and process; forecasting and control; resources and coordination).
- **ERP recording.** "Manufacturing execution and ERP systems built to ISA-95 record actual times…" still has only the standard cited. Candidate: Saenz de Ugarte, Artiba and Pellerin (2009), "Manufacturing execution system: a literature review", Production Planning & Control 20(6) 525–539, 10.1080/09537280902938613, which covers MESA's functions (data collection, labour management and the like); full text not yet checked against the claim.
- **Bibliography housekeeping.** No DOI found for vanhoucke2015 (J. Modern Project Management 2(3)); check the journal's site. Lipke's own PDF has no extractable text, so pages remain unconfirmed. Editors are missing on the LNCS, LNBIP and CCIS proceedings other than the two E4MAS volumes (Crossref doesn't hold them). Open questions: PRINCE2 2009 vs the 2023 7th edition; Lipke's pages (March 2003 confirmed, pages not); Kahneman and Tversky's 1979 TIMS original (pages unconfirmed) vs the 1982 reprint; Goodhart alongside Campbell.
- **Introduction's gap.** "Assumed or generic distributions, or project-level history" overstates it, given the operation-level standard data and resource-aware predictive monitoring Section 2 cites.
- **Discussion length.** Reviewer suggests cutting it by about half (carbon, pay, shared instrument, AI agents).

## Terminology and figures

- **Optional: selection-instance figure.** A figure showing the selection as a forest of node instances raised above the flat master specification (B instanced twice, C unselected), with a passage on the process's corresponding structure and why the model doesn't reconstruct it from the trace. Drafted and commented out at the end of the Illustration in `the-model.tsx`, with the figure as `SelectionInstanceFigure` in `figures.tsx`. Restoring it as Figure 5 means renumbering Section 4's figures (5 to 9 become 6 to 10). Its process passage describes step instances, which the model no longer has, so it needs rewriting first.
- **Symbol clash.** `A` (arc set in `T = (N, A)`) vs component `A` in Figures 1-4.
- **Clinical example.** Re-offering the anaesthetist's job mid-operation reads as unrealistic, and choosing a dose from an observational fit will worry clinical reviewers. Consider a non-dosing metric or decision support. Also: choosing cisatracurium mid-operation implies no relaxant at induction; the material chosen "at execution rather than fixed by the mapping" puts the key decision outside derivation (a limitation, not a strength).
- **Job terms.** "Job", "skillset", "trade or role" and "contract" overlap. Define job once at master and once at project level, and use those terms throughout (pair with the "Specification" item).
- **"Specification" for a project's selection.** Several uses mean the project's instance, not the master (search the sections for "specification"). Change case by case, rewording where "selection" reads oddly ("This panel, 1200mm wide…"). Keep general comparisons ("derived from a specification") and the product "the panel's specification". Where the master is meant, say "master specification".

## Discussion

- **The trace in use.** Policy-led eligibility checks the bias, as allocating a share of work does: widening eligibility for training or skill diversification, on some jobs or at quiet times, varies who does the work, as random assignment does. Name the trade-off it answers, between allocating by the forecast and learning from the trace (explore and exploit), with one citation.
- **Portfolio forecasting.** Forecasts across projects sum by job `J(s)` over time, giving demand on each skillset against the agents eligible for it, resource planning above the project layer. Percentiles don't add: combine the distributions, then take the percentile.
- **Product lags for overlapping work.** A step may start once part of its input has arrived (test cases written from the design before the code exists). Neither keeping nor dropping the arc represents this; a start-to-start lag does. Specified in the model but not worked. DSLIB IT's records show it where testing and fixing meet (data report, Record quality). Work it, or name it in the Discussion as the answer to overlapping steps.
- **The contract as a harness.** In generative AI a harness is the tools, instructions, permissions and checks around a model. The contract does the same for an agent, human or AI: inputs and outputs fixed, forecasts to meet, eligibility, the trace recording the work. It differs in being derived from the master for each project rather than built around the agent, and in accumulating evidence (exposure, floors, forecasts). One sentence where the Discussion turns to AI agents, not a lead; the term may date.


## Deferred

- Conclusion, after the Section 5 rewrite.
- Implementation and clinical build as a contribution (feasibility only), after Section 5.
