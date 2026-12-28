# Paper conventions

Applies to every paper under `src/app/documents/papers/`. A paper's own `NOTES.md` holds its open items.

## Prose

- Write plain, compact academic prose. State the claim and its support, nothing more. No rhetorical turns, no addressing the reader, no signposting, no flourishes.
- Say what something is. Don't pad with what it isn't.
- Draft close to the author's own words. When in doubt, cut.
- Don't answer objections nobody in the paper has raised. Keep such replies for reviewers.
- No em dashes. Use commas, brackets or a new sentence.
- Colons and semicolons are fine where they fit, but use them sparingly.
- British spelling. No Oxford comma. "Data" is singular. "Outside the process", not "outside of".
- Refer to "Section 3" and "Figure 4", capitalised, by number.
- Numbers: words for one to nine, digits for 10 and above. Always digits with units, percentages and measurements (3 days, 5%), and in comparisons mixing small and large numbers ("4 of 15"). Never start a sentence with a digit: reword.

## Lists and asides

- Put an inline list or gloss in brackets where commas would blur the sentence: "four fixed steps (Mark Out, Lay Out, Nail Frame and Stack Panel)", not "four fixed steps, Mark Out, Lay Out, Nail Frame and Stack Panel".
- Treat a secondary aside with a citation the same way: "(in the spirit of cardinality-based extensions [4])".
- Mark a list that isn't exhaustive: "and so on" or "and the like".

## Terms

- Use the model's own word for a concept, and the same word throughout. Don't introduce a synonym for variety.
- Don't coin a term or present one as established without a source.
- Avoid words the paper uses in another sense, such as "variance" in a paper about distributions.
- A step is executed and a product delivered: "an execution of a step", "the delivery of a product".

### Italics

- Italicise a term the paper formally defines once where the introduction's narrative introduces it, and once at its first use in the model section's narrative, before the definitions.
- Don't italicise terms the paper doesn't define, even central ones, or anything in the abstract.
- General emphasis is not a use of italics.

### Quotation marks

- Put a term borrowed from another author in single quotes, with its citation: ‘the inside view’, ‘guard labour’. Where two such terms are paired, quote both.
- Field terms in general use (credence goods, network effect) take no quotes.

## Abstract

- No formatting and no author names beyond what is needed.
- Say what the paper does and what the model is. Keep comparison with other work to the end.
- Name areas of prior work rather than a partial list of methods.
- Claim only what the paper shows. Benefits not yet tested are stated as what the model provides, not as improvements.
- Anything claimed in the abstract should also appear in the introduction.

## Definitions and formalism

- Open the model section with an overview before the definitions: what the model is, how it works, then its properties and scope.
- One concept to a definition, with a bold run-in name.
- Definitions state what a thing is. Implications and limitations go elsewhere. Brief examples are fine, with "such as" inside the sentence, where they make a general term concrete.
- Don't state a result as a proposition unless it proves something the definitions don't already say.
- Keep notation only where it is used. Don't formalise an aside.
- Grey notation (`paper-todo`) is notation never used in the paper; notation used elsewhere in the paper is not grey. Grey only the symbols and displayed equations, never the words of the sentence around them.
- Limitations of the model go in Limitations, not in the contributions.
- Give parallel objects parallel definitions, in the same order: what it breaks down, how its parts relate, its notation with the symbol for a single member ("a single one written $x$"), and what each member has.
- Place an attribute's definition straight after the object it belongs to, as Descriptor after the specification.
- Mark an instance with a hat: $\hat{x}$ is an instance of $x$, and $\hat{T}$ of $T$. Keep hats off metrics, forecasts and other quantities, where readers take a hat to mean an estimate ($\hat{y}$).
- Mark another object of the same kind with a prime, instance or not: $i'$ is another project, $\hat{T}'$ another selection.
- Before introducing a symbol, check it isn't already in use, including in figures and examples.
- Place each displayed equation straight after the paragraph that introduces it, splitting a long definition into paragraphs as SPD's Forecast does, not gathering its equations at the end.
- Declare every symbol in the prose once, at or before its first use in an equation ("written $X$"). Later, a symbol may follow its term as a reminder ("the arc $e$"), but don't re-declare it.
- Keep a verb to one sense: "bound" for a value given on an instance, "carry" for a product on an arc, "typed" for products. Inside the definitions, avoid "define" for what the model does (use "specify").
- Write the model's master objects at the level of the domain, not of a project.

### The running example

- After the definitions, carry one everyday example through the model's subsections (the cake in SNN, the kettle in TBP).
- Give each subsection of the model a single purpose.
- Name a subsection by what is done, including the defined term it rests on, so it doesn't repeat a definition's name: "Assessing eligibility", "Creating contracts", "Controlling projects", "Learning from records".
- Open it in general terms, in a sentence or two, then bring in the example where it helps, in the text or in a figure whose caption explains it.

### Applying the model

- This subsection of the model handles non-obvious details of implementing the model: how to achieve, technically, things that come up regularly at the point of implementation.

## Claims and citations

- Never misrepresent a cited author. Check the source before attributing a claim, a negative claim above all.
- If a claim can't be checked, list it in `NOTES.md` under the source checks.
- Cite the primary source for a finding, with a secondary source only as background.
- Comparing a cited author's work with ours is our framing. It must still be accurate, but it needn't be theirs.
- Don't state an empirical result the evaluation hasn't shown. "Enables" and "can" are the default strength.
- Be honest about limits, including those of the evaluation.

### Local copies of sources

- Save every source you download to the shared `papers/sources/` folder, named by its reference id. Check for a copy there before downloading it again.
- Name the file by its citation key: `reijers2003.pdf`.
- If the copy isn't the cited version, add what it is to the name: `flyvbjerg2021-summary.pdf`, `iec62264-preview.pdf`. Give a source with no citation key a descriptive name.
- Check the first page against the reference before filing the copy.

## Figures

- Figures and text must agree. A change to one means checking the other.
- Redesign one figure and confirm it before changing its siblings.
- Numbers, labels and terms in a figure match the text and tables.
- The caption explains the figure; the surrounding prose integrates it into the narrative, tying it to what comes before and to the process, without restating what the caption says.
- In specification and process figures, draw a mapping as leaving its node horizontally, running along a trunk and then an in-lane channel, and entering a step at its top-left. Products enter at the top-centre or side. Products crossing the process boundary flow downward across the edge of the lanes. Shared routing lives in the paper's `figure-routing.ts`.
- Draw unselected elements faded: `#f6f6f6` fill, `#cfcfcf` dashed stroke, `#bbb` text, `#dedede` mappings.
- Keep worked numbers illustrative but not suspiciously exact: recorded values shouldn't match forecasts perfectly.

## Related work

- Bold-leader paragraphs. Use subsections only where the work splits into separate literatures with separate readers, each with its own table; the title's words are a natural split.
- Open each subsection with a paragraph without a leader that names, with its authors, the framework the paper grounds itself in or follows the definitions of, and says in a sentence or two why it matters. If the paper's terms differ from the framework's, translate them once, in the model section.
- Name each leader in the paper's terms, by the problem it addresses ("Extending a specification during execution"), using a field's own name where reframing it in the paper's terms would ask readers to move too far. Let the leader run into its sentence as the subject.
- Cite theory and approaches the model relates to. Evidence of the problem goes in the Motivation.
- No roadmap sentences within a subsection ("X, Y and Z are taken in turn"): the leaders show the structure. The opening of Related work may point to its subsections and tables.
- Keep a paragraph to one point. Don't discuss the same source or point twice; point to where it is. The same difference from different sources may close more than one paragraph.
- State what each prior approach does and exactly where it stops. Give a contrast shared by the cluster only where it holds for every source; otherwise give each its own. Credit what the model builds on where it appears.
- Put a citation straight after the term or approach it supports, not at the end of the clause describing it, unless it backs a specific claim, which it then follows.
- An opening sentence that names fields must match the sources that follow, in order; otherwise say "several fields".
- Place the model by naming the structures readers know, with their sources (a feature tree, an activity-on-node network), and say how it modifies them.
- End each paragraph on a sentence comparing the model with the cluster ("In SPD, …"), answering the same kind of thing the cluster does: runtime change with extension, not innovation. The model's general difference, the process as the network's architecture, goes there, after the sources' own differences.
- Order paragraphs by the model's own concepts. The table orders its rows by column group instead.
- Introduce the table with a sentence on the pattern to look for, and follow it with a short paragraph reading the gap from it: what no prior approach combines, and where each group falls short.
- Discuss and cite every row of the table in the text.

## Comparison tables

- Group the columns under two to four headings. Order rows as a staircase by column group, left to right, keeping families together. The paper's own row goes last.
- Caption: what is compared, then "{has} has the feature, {part} a partial form of it, or a family where only some members have it, blank absent. Marks record what each approach provides by design, not what has been shown to work."
- Name a column so it needs no definition where possible. Define the rest in a paragraph below the table, and say so in the caption ("Columns not self-explanatory are defined below").
- Columns are features of the approach, not of a domain. A single domain-specific column suggests the table covers that domain in full.
- Give the same idea the same column name in every paper's table.
- A row earns its place by a profile no other row gives, or by being the baseline readers will look for.

## Revision marks (papers under review)

Set `revisions: true` in the paper's config. Deletions aren't marked. Text inside an existing mark needs no other.

| Change | Mark |
|---|---|
| New content or a changed claim | `<Rev>` |
| Wording only: rephrasing, renamed labels, reference fixes | `<Rev minor>` |
| A whole paragraph, equation or figure | `<Rev block>` |
| Text in the submitted version that a reviewer missed | `<Rev existing>` |
| SVG label, substance | `className="paper-rev-svg"` |
| SVG label, wording only | `className="paper-rev-svg-minor"` |

## JSX pitfalls

- JSX drops whitespace across a line break next to a tag. Where a line ends in text or a closing tag and the next begins with a tag, keep them on one line or add `{' '}`.
- In SVG `<text>`, build a label as one template string, because separate text nodes can overlap when rendered.
- To search `sections/` with a glob, use the directory as the path. A glob with a `sections/` prefix can fail silently.
- In a LaTeX string, keep the space after `\\ ` (a spaced backslash) when editing. Losing it turns `\\ \\bigl` into `\\\\bigl`, which KaTeX renders as a line break followed by the literal text "bigl".
- Split a long equation over lines with `aligned` rather than let it overflow the column.

## NOTES.md

- Open items only. Delete an item when it is finished.
- No "done" sections, changelog or history. State what is open, not what changed to make it so.

## Working together

- Mark everything the author hasn't yet reviewed as draft (`className="paper-todo"`), and write it as the paper's own prose: the sentences proposed for that place. Never put notes on intent or instructions in the paper; those go in `NOTES.md` or in chat. "Done" from the author means promote it: remove the draft marking.
- When proposing something in place of what was asked, say plainly that it replaces the request.
- When asked "do you agree?" or "should we?", discuss first and edit on the go-ahead.
- "Ok" approves the point agreed, not extras. Ask about those separately.
- When condensing or rewriting, keep every settled decision and its wording.
- Say so when you disagree. Honest disagreement is wanted, and agreement for its own sake is not.
- Triage external reviews against what is already decided. Don't reopen a settled point because a reviewer raises it. A paper's `REVIEWER-IGNORES.md` lists its settled points; check it first, and add to it when a point is settled.
