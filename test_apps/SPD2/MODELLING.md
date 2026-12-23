# Modelling guidelines

How to form a dataset's master, from the faults found in building them. Read before writing or changing an importer; check the master against each line before rebuilding.

## Specification

- The root is the product the project delivers (the model, the visit, the house), not the activity.
- A node is a part of the product or an option, a real alternative. The test: it necessitates steps of its own. A node that serves no step and is no part is a descriptor.
- How the product is made (its data, the hardware, the software, the settings) is no part of it: descriptors of the root, or of the option they belong to.
- A node is also needed where one project has several of a thing (a merge's bases): a descriptor holds one value an instance.
- What the need specifies are nodes and their descriptors. Something the need chooses (which base to build on) is specified so, even where it is also a resource.
- Each descriptor numerical (an amount) or categorical (a kind), named as the source names it; no name meaning two things.
- A flag read from names or tags is a floor: say so.

## Options and sources

- Each alternative method necessitates its own step; no catch-all step served by every option.
- An option two sources share must necessitate steps both record. Where it would not, give each source its own node: one source's steps must not appear, unrecorded, in another's projects.
- Combined sources each record the steps they see; say where they meet (shared descriptors, shared nodes, none).

## Steps

- A step is work that transforms the product. Time with no one working on it (waiting to be submitted) is the product's own time between steps, a lag: no step. A resource's queue (a shop's backlog for labour) may be one.
- A span between two dates says what it measures. Where it mixes waiting and work that cannot be separated (the take-up of a base), keep it as the step and say so.
- Before keeping a span, check it for the source's artefacts: a source's own start setting the span, bulk dates, mostly zero values.

## Process

- The master is one connected process: alternatives may start apart, but they converge on the steps they share. A chain that joins nothing else is a fault.
- Every arc names its product.

## Jobs (lanes)

- A lane is a skillset, a kind of work, not who does it today. Keep a distinct kind apart even where one person does it now (release and documentation), so the trace can show it splitting off; a role likely to grow is worth its own lane.
- The same skills share a lane across sources; another party's work (a leaderboard's evaluation) is its own lane.
- Check the lanes against the data: the data shows a split only where different agents do different steps, and its absence does not merge two kinds of work. Lanes finer than the data shows are reasoned from the work: say so. Say where agents are assigned by the importer rather than recorded.
- Order the lanes by the flow of work. Arcs crossing lanes are expected, and lanes cross the specification's components on purpose; do not tidy them to match.

## Resources

- An input not made for the selection: a tool if not consumed, a material if consumed or embodied in the product (a base model's weights, the data).
- Another project's product used here is named by that project's id, so the lineage links.
- Agents only as the records name them; none where unrecorded, not a guess.
- People are numbered, and so is anything whose name carries a person's (a model named under its owner).

## Metrics

- One metric for each measure; keep the components, not their average (six benchmarks, not the mean).
- State what a metric is the cost or measure of (the evaluation's CO2, not the model's production).
- Scope each metric to the steps that record it.

## Sources and import

- Read the source's notations before using a field as an id ("<model> (Merge)" names the model itself).
- In a fetch, look at the first failures before the rest run.
- Record quality states what the records show and its consequence, never how they were entered. Name things as the source does.

## After building

- View the master in the UI: every source's derived process, the lanes, the entry and exit arcs.
- Count what each step records and what is left out, and put both in RATIONALE.md.
