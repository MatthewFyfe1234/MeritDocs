# Blueprint proofs (Lean): report

Source: GitHub, three collaborative formalisation projects in Lean run from a blueprint, each outstanding task posted
as an issue that a contributor claims by commenting "claim" (a bot assigning them), proves in a pull request, and
closes once it is merged: the Equational Theories Project (teorth/equational_theories), Fermat's Last Theorem
(ImperialCollegeLondon/FLT) and PrimeNumberTheorem+ (AlexKontorovich/PrimeNumberTheoremAnd), all Apache-2.0. 467
claimed tasks kept, 449 delivered.

## Record quality

- Every event timed by GitHub (issues, claims, disclaims, pull requests, reviews, commits, merges), none typed in.
- The timings are elapsed between events, except effort, read from the commits' times (below).
- Commit times are the author's own clock and survive a rebase; a squashed pull request shows its commits as pushed.
- A fine-grained token's timelines leave out cross-references; the tasks' timelines without one were fetched again
  without a token, or with a classic token, to link the pull requests.

## Preparation

### The cut

Fixed before any forecast was compared, then recut on review of the records, not of any forecast:

- The three projects found where contributors claim outstanding tasks on a public board, all timed by GitHub.
- A task is a claimed issue, not raised by a bot or for upkeep (155 left out: dependency bumps, Lean updates); never
  claimed, or claimed and neither delivered nor handed back, left out (313).
- Each project's first month is history only (preparation "history"): no past of the project exists then.
- The forecast reads the project and size (dataset.json "uses"). The task's kind keeps appearing new (the title
  prefixes), so read it leaves two thirds of the tasks without a forecast; the modules the issue names add nothing to
  the work.

### The transformation

The importer (importers/import_etp.py) fetches each project's issues, pull requests, every issue's timeline, and the
delivering pull requests' details, reviews, checks, files and commits into data/etp/source/, and the blueprints'
LaTeX (a sparse clone, read only); it writes:

1. master_specification.json: the proof a task asks for, with its project, kind (the title's prefix, or FLT's
   labels; categorical) and size (the implications its title states; numerical); under it a node for each Lean
   module the issue names (a file or directory under the project's package), its name a descriptor. A blueprint node
   only where the delivery is read back ("delivered"): nothing known when a task is posted selects it, the word
   being in most issues' template.
2. master_process.json: four steps, the claimant's draft, awaiting review (reviewers), revision under review (the
   claimant) and the merge (the merger), in two jobs, the claimant's and the reviewers'. Where several reviewed a
   proof, awaiting review is attributed to the first to review, the revision after it to the claimant, and the merge
   to whoever merged it.
3. resources.json: 92 contributors, numbered, no account names kept; tools, the AI prover's label (aristotle) and
   the blueprint lemmas the tasks draw on.
4. selections.json: one per task.
5. trace.json: each step's records, the draft dated at the claim that delivered, metrics:
   - turnaround: hours from the step ready to done (the draft from the claim to the pull request opened).
   - wait: the draft's hours on the board before that claim, every spell open summed (the self-selection's latency).
   - work: the draft's hours from the claim to the pull request.
   - active: effort, hours in sittings read from the commits' times (commits under 2 hours apart one sitting, each
     its span plus half an hour before its first commit).
   - released: hours a claimant held the task before handing it back, one record each.
   - lines, files, commits: the delivering pull request's size.
   - rounds, comments: the revision's reviews requesting changes and review comments.
   - ci failures: the merge's failed checks on the last commit.
   - reopened, referenced later, misformalised: what followed delivery.
6. dataset.json: turnaround accumulates along paths.

Options of the importer for comparison: "two" (the draft and the review whole, as first built), "delivered" (the
modules and the blueprint node read back from the delivering pull request, an upper bound).

### Folds

Forward in time by month of the first record (the claim), each month tested on the records whose step ended before
it; leave-one-out (simulation.window) beside it.

## Limitations

1. The timings are elapsed between events, not time worked; effort only from commit times, crude.
2. A task's modules are known at posting only as far as its issue names them (238 of 467 do).
3. The word "blueprint" is in most issues' template, so the issue tells nothing of whether the blueprint is written.
4. The kinds keep appearing new, so most tasks' kind has no past when posted.
5. The review's steps are mostly zero hours: 129 merged unreviewed, 392 with one review or none.
6. Only the Equational Theories Project's and FLT's blueprints carry \uses; PrimeNumberTheorem+'s carries none, so its
   tasks draw on no lemma tools, and its misformalisations cannot be traced through what they fed.
7. Most contributors claim few tasks (28 with one), so their own records are thin.
8. The order between lemmas, that a lemma used is proved before the proof using it starts, is not expressed (below);
   in these data nearly always met (102 of 110 linked tasks posted with what they use done).
9. Only delivered tasks are tested: 331 of 780 issues never claimed or not done, their wait on the board open-ended,
   left out.
10. Effort from commits: a pull request of one commit, squashed by its author before pushing included, counts one
    half-hour sitting (151 of 449), whatever its work.

## Mapping assumptions

- Claim and disclaim: a comment of the one word, as the projects' bot reads them; a hold from a claim to its disclaim.
- The delivering pull request: proposed in a comment ("propose #n"), naming the issue in its title or body, merged as
  the commit that closed it, or cross-referenced from it; merged, and opened after the claim that delivered.
- The draft begins at the claim that delivered: the contract starts when it is taken, the wait on the board before
  it the self-selection's latency, apart.
- The revision is the claimant's: mostly the claimant answering the review.
- A lemma another task proved is generic to this task, not made to deliver its selection and not consumed by its use,
  so a tool of its draft (lemma:<project>:<label>), not a product. Relative to the granularity: with the blueprint as
  the project, the same lemma would be a product made to deliver its theorem. Dependencies between lemmas are so
  expressed, as tools; their order is not, as instances of one node share its steps.
- The blueprint graph as a master of its own was set aside: a master from one blueprint is a project's plan, not a
  domain's operations, against the master preceding and outlasting any project.
- A lemma's node in the blueprint: an environment holding a \label, its Lean names from \lean, what it uses from
  \uses; a task linked to the nodes whose label or Lean name its issue names.
- AI-assisted: the delivering pull request or the task naming an AI prover or assistant, or the prover's label.
