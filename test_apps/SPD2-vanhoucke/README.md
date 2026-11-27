# SPD2: DSLIB and the machine shop

An implementation of the model in the paper Stigmergic Project Delivery (SPD), cut down to three datasets: DSLIB's
IT projects and construction projects (Batselier and Vanhoucke, 2015), and a machine shop's production reports
(Levy, 2014). The full implementation is tested on thirteen datasets; this copy holds only these three and the
paper's own illustration (the generic dataset). The code uses the paper's terms and notation throughout.

Python 3.12 or later, standard library only.

## Running it

```
python app.py            then open http://localhost:8000
```

The app draws a dataset's model in four panels (agents, tools and materials, the master specification, the master
process). Choose a project in the Projects drawer and play it to see its contracts offered, taken and executed, with
the forecasts at each step.

## Folders

```
app.py                  the app's server
business/               the model
  structure/            the static parts: master specification T, master process G, mapping, derivation, resources
  analysis/             the parts built on the trace: records, experience, forecasting, accumulation
  project.py            contracts offered to eligible agents, and the project
  checks.py             the conditions a dataset must meet, checked on loading
preparation/            which projects are tested, and the past each is forecast from
simulation/             runs projects through the model: the app's simulator and the tests
  dslib_it/, dslib_construction/, levy/   tests specific to one dataset
importers/              one per dataset: reads its source and writes its JSON files
data/<dataset>/         the files the model reads, already built
presentation/           the web page (display only), plain ES modules, no build step
```

Only `business/` holds the model; the importers prepare data for it and the presentation only draws it.

## Tests

Each test writes its output to `data/<dataset>/prospectingclaude/` (or `data/prospectingclaude/` for one across
datasets), and reports its progress as it runs. Examples:

```
python -m simulation.evaluation dslib-it duration          the forecasting test: steps against the whole project
python -m simulation.dslib_it.planned                      DSLIB IT with each step's planned work as descriptors
python -m simulation.unfolding levy hours paired           forecasting during progress
python -m simulation.cold_start dslib-construction         a plan as the given forecast, the trace as it comes
python -m simulation.reissue dslib-construction            contracts re-issued as the selection grows
python -m simulation.prospecting dslib-periods             against earned value at the tracking periods
python -m simulation.prospecting housing-evm               the same for the houses
```

The tests across datasets take a dataset's name (`dslib-it`, `dslib-construction`, `levy`). Their lists of datasets
still name the ten not included here, so give a dataset's name rather than `all`.

## Rebuilding the data

The built files are included; the sources are not. To import again:

```
python -m importers.import_dslib fetch              downloads the DSLIB release into data/dslib-it/source/ and
                                                    data/dslib-construction/source/
python -m importers.import_dslib                    rebuilds data/dslib-it/
python -m importers.import_dslib_construction       rebuilds data/dslib-construction/
python -m importers.import_levy                     rebuilds data/levy/ from data/levy/source/data/Production_Data.csv
```

The machine shop's data: Levy, D. (2014), Production Analysis with Process Mining Technology, 4TU.ResearchData,
doi:10.4121/uuid:68726926-5ac5-4fab-b873-ee76ea412399; its CSV goes in `data/levy/source/data/`.
