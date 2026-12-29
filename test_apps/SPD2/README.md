# SPD2

An implementation of the model in the SPD paper (Stigmergic Project Delivery), tested against real
datasets. The model's code uses the paper's terms and notation throughout.

## Folders

```
app.py                  starts the app: python app.py, then open http://localhost:8000
business/               the model
  structure/            the static, deterministic parts
    specification.py      master specification T, descriptors, selection
    process.py            master process G, products and their heuristics, metrics, jobs
    mapping.py            mapping mu from spec nodes to steps
    derivation.py         a project's steps and process, a job's inputs and outputs
    resources.py          agents, tools, materials
  analysis/             the parts built on the trace
    trace.py              execution records
    exposure.py           exposure, an agent's, eligibility
    forecasting.py        forecasts
    accumulation.py       how forecasts combine over jobs and paths
  project.py            contracts offered to eligible agents, and the project
  checks.py             the conditions a dataset must meet, checked once on loading
simulation/             the world: runs projects through the model (outside it)
  events.py             a run's events, each a change in the project's state
  messages.py           the dialog's message for each kind of event
  world.py              the hidden rule giving each step's outcome (a dataset's world.json)
  evaluation.py, ...    the tests that run on any dataset, prospecting.py the exploratory ones and their helpers
  fit_trials.py         the trials of conventional techniques in the fit, swapped in for the model's forecast
                        only while a trial runs (IMPLEMENTATION.md)
  <dataset>/            tests specific to one dataset, each a prospecting.py run by name (bpic2012,
                        dslib_construction, dslib_it, etp, hot, lade, levy, moodle, msha, pharma, scales, sf_buildings,
                        wahis); mimic_iv holds the readers mimic-iv-hospital's importer uses
importers/              one per dataset: reads its raw source and writes its JSON files
data/<dataset>/         one folder per dataset
  dataset.json            its name and importer
  source/                 the raw data, as obtained (MIMIC-IV's full tables in data/mimic-source/, credentialed,
                          never committed)
  *.json                  the files the model reads
  REPORT.md               what the dataset needs to run, and what it cannot support
  RESULTS.md              its test results
  NOTES.md                its own open items, where it has any
  prospectingclaude/      every test's output, unchecked
  prospectingverify/      results checked by hand
presentation/           the web page that draws the model (display only), plain ES modules, no build
  index.html              the panels and the dialog, markup only
  styles.css              its styles
  main.js                 start-up: the dataset tabs, showing a dataset and a project
  state.js                the page's shared state
  panels.js               Agents, Tools and materials, the master specification, the Projects drawer
  process.js              the master process panel
  run.js                  building a project; Play, Step, Reset and Autoplay
  animate.js              a run played back on the board
  dialog.js               the Dialog: Now, Story and Measures
  util.js                 small helpers
```

Only `business/` holds the model. The importers prepare data for it, and the presentation only draws it.

## Documents

```
EVALUATION.md           the evaluation across the datasets, as the paper reports it
EVIDENCE.md             each claim of the paper and the tests bearing on it
EVIDENCE-SNN.md         the same for the SNN paper's claims, the figures in each dataset's SNN.md
IMPLEMENTATION.md       how the code implements what the paper leaves open, the trials of conventional techniques,
                        and the decision to keep the model as the paper defines it
NOTES.md                open items only
```

## Writing tests

- A new test states its pass mark in its docstring before its first run, and prints whether it passed. The mark is not
  changed once it has run; a test with a new mark is a new test.
- Every result is reported, a null or a miss included, in the dataset's RESULTS.md, or SNN.md for the SNN tests.
- Where projects in a fold share one past, a p-value treats the fold as the unit (`scoring.fold_sign_test`).
- A new dataset's predictions are written in its SNN.md before its importer and masters (data/cincinnati-fleet/SNN.md).

## Rerunning tests

- An evaluation's sample (`simulation.progress.plan`) depends on its settings: the per-fold limit and the cap of 500
  pick different projects even where they give the same number a fold, so a rerun must use the original's settings
  (`window.RUNS` has them; each evaluation's output records its settings from 2026-11-29). Two samples of one build
  move the model 0 to 3 points and the baseline 0 to 10 (attribution-sample-swing.txt).
- A comparison on common projects reads saved runs, so it goes stale when one of them is rerun: rerun
  `python -m testing.checks.recompare` after any main evaluation is rerun.
- `simulation.reproduce` flags an output made before its dataset's last build, or before the last change to the
  shared forecasting code (since 2026-12-05; `py -m simulation.reproduce accept "<reason>"` records a code change
  that moves no figure). The rebuilds of 2026-11-29 (Moodle's story points moved onto the issue, arcs added for the
  outbreaks and DSLIB IT) came after that day's reruns: the main evaluations of Moodle, the outbreaks and DSLIB IT
  reproduced exactly on them, so the flagged outputs stand.

## Inside a model file

Each file in `business/` has two parts, divided by a full-width `# -----` line.

- **Above the line: definitions.** One class per term in the paper, holding only its fields, with
  the paper's symbol in a comment. `@dataclass` before a class lets Python write the routine code for
  a class that is just named fields.
- **Below the line: functions.** What the model does with the definitions, such as reading them from
  a dataset's JSON. The model's files take their data as given: the paper's conditions on it (a tree,
  an acyclic graph) are checked once, in `checks.py`.

`None` stands for the paper's star (outside the process) where it appears, named `OUTSIDE`.

## Importing a dataset

```
python -m importers.import_dslib
python -m importers.import_mimic_hospital
```

The first reads DSLIB's IT projects in `data/dslib-it/source/` (`python -m importers.import_dslib fetch`
downloads the release, its IT projects there and its construction projects to `data/dslib-construction/source/`) and rewrites the JSON files in `data/dslib-it/`. The second reads MIMIC-IV's tables in
`data/mimic-source/` (credentialed, from PhysioNet, never committed) and rewrites `data/mimic-iv-hospital/`. Each
other dataset's importer is `importers/import_<dataset>.py`, named in its dataset.json.
