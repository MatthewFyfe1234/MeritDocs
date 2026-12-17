# sandpit

A light copy of SPD2 for the SNN paper: a master specification of a single node, with its descriptor, and the
master process of a single job, the steps the node necessitates.

    py app.py [port]       then open http://localhost:8100

| Folder | What it holds |
|---|---|
| `business/` | The model: the node and the process |
| `data/<id>/` | A dataset, in SPD2's formats: `master_specification.json`, `master_process.json`, `resources.json`, and the simulation's `world.json`, `selections.json` and `trace.json` |
| `simulation/` | `simulate.py` plays projects in the hidden world, `world.json`, and writes `selections.json` and `trace.json` |
| `presentation/` | SPD2's Master specification and Master process panels; hover the node or a step for the mapping |

## Authorship

The code was written by an LLM, instructed and curated manually.
