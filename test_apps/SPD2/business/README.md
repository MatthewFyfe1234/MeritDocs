# business

The model itself, as the papers define it. The rest of the application calls into this folder and adds no model logic of its own.

The names follow the papers': `T` and `T-hat` for the master specification and a selection, `G` for the
master process, `mu` for the mapping, `tau` for the trace, `C(j)` for a contract, `Elig(j)` for the eligible agents, `X_m` for accumulation. Docstrings give the paper's symbol first, then what it means.

## Reading a file

Each file has two parts, split by a line of dashes:

- **Above the line:** the objects and functions the papers define. Read this half against the papers.
- **Below the line:** the routine parts of the business logic, which the papers leave to an implementation:  reading the JSON files, caching, orderings, weighting and fallbacks.

Within each half, objects come before functions.

`implementation/` holds what the papers leave open, each choice with its alternatives, picked by the dataset's settings: dataset.json's key for each folder or file names its setting, and each choice's default is the method the results so far were read with. Its files have no line, and they import only the model's objects, save `contexts.py`, which reads forecasts through `project.distribution` so a test's change to it applies, and who used what at a step through `exposure.executed`.

## Files

| File | What it holds |
|---|---|
| `structure/specification.py` | The master specification `T`, its nodes and descriptors, and a selection `T-hat` |
| `structure/process.py` | The master process `G`: steps, jobs, metrics and the products between steps |
| `structure/mapping.py` | The mapping `mu`, from each node to the steps it necessitates |
| `structure/derivation.py` | A project's process `G_T-hat`, derived from its selection, and each job's inputs and outputs |
| `structure/resources.py` | Agents, tools and materials |
| `analysis/trace.py` | The trace `tau`, one record per step executed and metric recorded |
| `analysis/forecasting.py` | Forecasts: a step's descriptors `D(s, i)`, the past points `R`, `y_m(s)` and `Q_r` |
| `analysis/accumulation.py` | Accumulation `X_m`: totals, and values along the paths of a process |
| `analysis/exposure.py` | Exposure `n_c(s)`, an agent's `n_a(s)`, and eligibility `Elig(j)` |
| `analysis/choosing.py` | Choosing by priorities: a query `q = (T-hat, r, pi)` and each option's value `V(o)` |
| `project.py` | A project, its contracts, the Offer (the forecast at time t) and the Delivery (what happened) |
| `implementation/fitting/` | Fit, the method of `fit(R)` (dataset.json's `fitting`): `least_squares.py` the default fit and its options (robust, ridge, widen, bag, ratio, recency, year), which needs NumPy, the only package this folder uses from outside Python; `log.py` the fit on the logarithms; `nearest.py` the nearest like cases' values, their inputs nearest the project's; `matching.py` like cases, what is drawn on where few or none match, and a categorical metric's base rate; `refining.py` a heuristic refined by the records |
| `implementation/contexts.py` | Context (dataset.json's `contexts`: `steps`, `least`): the time contexts a step is read in, the fallback to the wider context, and the weighing of a narrower context's records, an agent's, the eligible agents' or a further one, at h / (h + k) |
| `implementation/drawn_on.py` | A step's value given the products it draws on, `P(s)`, run by run |
| `implementation/ordering.py` | One ordering of a project's steps, from which each job's order is assumed, and an agent holding several jobs performing their steps in turn |
| `implementation/records.py` | Records into the fit: a step's records standing in for its products where data records steps, not products; steps still running at a cut, at least as long as they had run |
| `implementation/sampling.py` | The Monte Carlo (dataset.json's `sampling`): the samples drawn, each step's own draws, a project's steps drawn together; the memo keeping what is drawn and read |
| `implementation/risk.py` | Reading at risk (dataset.json's `risk`): samples kept within the metric's range |
| `checks.py` | The data soundness checks a dataset must pass before it is read |
| `__init__.py` | Loading a dataset and the calls the rest of SPD2 uses |

## The checks

`checks.py` holds every condition the model places on a dataset: `T` is a tree, `G` is acyclic, every
record names a known step and metric, and so on. These would normally sit inside the business logic.
They are kept in one file so the model's files can take their data as sound and read more simply.

## Authorship

The code was written by an LLM, instructed and curated manually.
