# business

The model itself, as the paper defines it. The rest of the application calls into this folder and adds no model logic of its own.

The names follow the paper's: `T` and `T-hat` for the master specification and a selection, `G` for the
master process, `mu` for the mapping, `tau` for the trace, `C(j)` for a contract, `Elig(j)` for the eligible agents, `X_m` for accumulation. Docstrings give the paper's symbol first, then what it means.

## Reading a file

Each file has two parts, split by a line of dashes:

- **Above the line:** the objects and functions the paper defines. Read this half against the paper.
- **Below the line:** the routine parts of the business logic, which the paper leaves to an implementation:  reading the JSON files, caching, orderings, weighting and fallbacks.

Within each half, objects come before functions. A file with nothing the paper defines, such as
`fitting.py`, has no line.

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
| `analysis/fitting.py` | The fit behind a numerical forecast (least squares), an implementation's choice; needs NumPy, the only package this folder uses from outside Python |
| `analysis/accumulation.py` | Accumulation `X_m`: totals, and values along the paths of a process |
| `analysis/experience.py` | Exposure, an agent's experience `n_a(s)`, and eligibility `Elig(j)` |
| `project.py` | A project, its contracts, the Offer (the forecast at time t) and the Delivery (what happened) |
| `checks.py` | The data soundness checks a dataset must pass before it is read |
| `__init__.py` | Loading a dataset and the calls the rest of SPD2 uses |

## The checks

`checks.py` holds every condition the model places on a dataset: `T` is a tree, `G` is acyclic, every
record names a known step and metric, and so on. These would normally sit inside the business logic.
They are kept in one file so the model's files can take their data as sound and read more simply.

## Authorship

The code was written by an LLM, instructed and curated manually.
