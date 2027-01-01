# Levy: testing ideas

From the source's profile (source/ARCHITECTURE.md, its figures checked 2026-12-29 by script, with the presentation). No SNN testing. The importer reads the 4,543 reports of 225 orders, the activities grouped into steps, all columns but Span, Qty Completed, Qty for MRB and Rework.

## SPD

RESULTS.md tests the order against the baseline, forward by month, the steps, contexts at the order and the step, executors, machines as agents (machine 4 against machine 5), transfer between parts, setup against production, rejects, steps running long together, re-issue after extension, forecasting during progress, the order's own record, deviations, floors, allocation, contracts over the eligible, learning with exposure and working time. The one source with machines as tools.

### Products on the arcs

- **Products in lots.** Of 987 consecutive step pairs in an order, the next step began before the previous one ended on 465 (machining to its check 114 of 170, final inspection to packing 109 of 172); Qty Completed on each report says how many parts each lot carried (unread, 0 on 1,575 reports). The master's elapsed time lets a step start once its last input arrives; here it starts on the first lot. Products granularity-relative: a lot as the product on the arc, and elapsed time accumulated by lot against by order.

### Tools

- **One step on several tools.** Round grinding on machines 3 (273 reports), 2 (267), 27 (84, the activity named manual) and 12 (82), and a few on 19 and 23. A tool providing the step's function: its effect on like orders, as machine 4 against 5 for turning, and manual against machine grinding.
- **The tool's state.** 53 breakdowns on 37 orders, 15 on machine 8 and 7 each on machines 5, 6, 9 and 15, reported by 11 workers; the presentation shows the reasons (as images) and a breakdown's delay to the steps after. The tool's exposure as its wear, and a breakdown's effect on the step and those after.

### Eligibility and agents

- **Workers on machines.** The eight busiest machines are worked by 8 to 15 workers each; on the 15 resources with 50 or more reports the most frequent worker does a median 47%; a worker works a median 3 machines. Eligibility by machine read from the records, against contracts over the eligible (tested).

### Repeated work and quality

- **Rework as operations of its own.** Grinding rework on machines 27 (69 reports), 12 (11), 2 (6) and unnamed (11), turning and milling rework 5; the Rework flag on 32 other reports (the checks, turning, packing). Folded into their step now; the master section's rework as a metric of its own, rework hours forecast apart.
- **Parts held for review.** Qty for MRB above 0 on 10 reports: parts sent to the material review board, a quality outcome beside rejects (tested). Thin.

### Methods compared

- **The planned routing.** In the presentation, as an image: the shop's own route against the master's reasoned order and what the orders did, and a plan to compare.

### What it cannot test

Self-selection (no record of who chose), qualifications beyond who works which machine, materials, carbon, learning beyond three months, contracts against forecasts. Worth most to SPD for tools (machines, breakdowns) and for products in lots.

### Order

1. Products in lots.
2. One step on several tools, and the tool's state.
3. Rework as a metric of its own.
4. Workers on machines as eligibility.

Largest gain upstream: the breakdown reasons table and the subcontractor transfers the presentation names (not published), and more months of the same shop for forward tests.

### From EVIDENCE.md, claim by claim (2026-12-30)

Only what the sections above do not hold, in the order to test.

- **The inputs delivered.** Each report's Qty Completed counts the parts in a lot: a product passing between steps, which no other source records. The delivered-inputs test rerun with the lots as the products delivered, a converging step's wait read from what has arrived.
- **Agent and tool apart.** Workers use several machines each, so the two are crossed: two_agents with the machine as the tool, at round grinding and machining.
