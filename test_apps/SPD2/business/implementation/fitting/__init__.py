"""Fit: the method of fit(R), the forecast's fit over the points R. dataset.json's "fitting" names the choices:

   fit             the fit over the matching points, by name in FITS, least squares where none
   <the fit's name>  its options (see least_squares.OPTIONS)
   matching        which past projects are alike (see matching)
   refining        a heuristic refined by the records (see refining): "heuristic weight", k"""

from typing import NamedTuple

from business import implementation
from business.implementation.fitting import least_squares, log, nearest, pooled, shrunk

FITS = {"least squares": least_squares,          # each a module with fitted_samples, group_samples and coefficients
        "log": log, "nearest": nearest, "pooled": pooled, "shrunk": shrunk}
FIT = "least squares"                            # the default


class Asked(NamedTuple):
    """The forecast asked for, as a fit's options read it: the projects' times (recency, year) and a project's steps
       drawn together (see sampling.positions); and (2026-12-29, pooled) the metric, the names of the inputs' numerical
       descriptors in order, and every past point at the step, the wider group."""
    i: str                                       # the project forecast
    seed: object
    trace: list
    selections: dict
    T: object
    m: object = None                             # the metric forecast
    inputs: tuple = ()                           # the numerical inputs' names, (node id, name) or ("", DrawnOn)
    everyone: object = None                      # () -> [(inputs' names, inputs, value)], every past point at the step;
                                                 # (whole=True) its description (forecasting's key) for the names
    key: tuple = ()                              # the project's own description, (categorical values, numerical
                                                 # names, nodes counted) (2026-12-29, shrunk: SNN.md 62)


def settings(T, part=None):
    """The dataset's fitting settings, or those of one part of them (matching, refining), {} where none."""
    found = implementation.settings(T, "fitting")
    return found if part is None else found.get(part, {})


def chosen(T):
    """The fit the dataset names, least squares where none, and its options, those set under its name."""
    name = settings(T).get("fit", FIT)
    return FITS[name], settings(T).get(name, {})
