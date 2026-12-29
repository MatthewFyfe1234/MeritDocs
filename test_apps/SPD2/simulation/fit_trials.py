"""The trials of conventional techniques in the step forecast (2026-11-29; IMPLEMENTATION.md): each switch the setting
of a named alternative in business/implementation/, set in place of the dataset's own for the length of a trial
(2026-12-28; before, a copy of the forecast kept here). Every switch off, the forecast is the dataset's own.

   LOG_FIT         the fit on the logarithms                       fitting  fit "log"
   NEAREST         K: the K nearest like cases' values resampled   fitting  fit "nearest", its k
   WIDEN           a fit's residuals widened for its inputs        fitting  least squares  widen
   SHRINK_K        K: the matching points mixed with the step's    fitting  matching  shrink
   STEP_FALLBACK   the step's values where none match              fitting  matching  none matching "step"
   RATIO_FALLBACK  the step scaled by one input's ratio            fitting  least squares  ratio
   ROBUST          the fit reweighted against outliers (Huber)     fitting  least squares  robust
   RECENCY         {"times", "half"}: past projects by their age   fitting  least squares  recency
   RIDGE           lambda: each coefficient shrunk                 fitting  least squares  ridge
   BAG             B: the fit refitted on B resamples              fitting  least squares  bag
   YEAR            {"times"}: the year, one more input             fitting  least squares  year
   CORRELATE       ("factor", rho) or "project"                    sampling  correlate
   CLAMP           samples below zero raised to zero               risk  clamp
   CEILING         with CLAMP, a ceiling                           risk  ceiling

   The options of LOG_FIT's fall-back to least squares are those set beside it.

   with trial(RATIO_FALLBACK=True): ...      the dataset's settings replaced for the length of the block"""

import contextlib

from simulation import hooks

OPTIONS = {"WIDEN": "widen", "RATIO_FALLBACK": "ratio", "ROBUST": "robust", "RECENCY": "recency", "RIDGE": "ridge",
           "BAG": "bag", "YEAR": "year"}
SWITCHES = ("LOG_FIT", "NEAREST", "SHRINK_K", "STEP_FALLBACK", "CORRELATE", "CLAMP", "CEILING", *OPTIONS)


def settings(**switches):
    """The implementation settings the switches set, {part: settings}; a switch off sets nothing."""
    unknown = set(switches) - set(SWITCHES)
    if unknown:
        raise ValueError(f"fit_trials: no switch {sorted(unknown)}")
    on = {k: v for k, v in switches.items() if v is not None and v is not False}
    fit = "log" if on.get("LOG_FIT") else "least squares"
    options = {OPTIONS[k]: v for k, v in on.items() if k in OPTIONS}
    fitting = {**({"fit": "log"} if "LOG_FIT" in on else {}), **({fit: options} if options else {})}
    if "NEAREST" in on:                                  # the like cases' own values, no least squares options
        fitting = {"fit": "nearest", "nearest": {"k": on["NEAREST"]}}
    matching = {**({"shrink": on["SHRINK_K"]} if "SHRINK_K" in on else {}),
                **({"none matching": "step"} if "STEP_FALLBACK" in on else {})}
    if matching:
        fitting["matching"] = matching
    out = {"fitting": fitting}
    if "CORRELATE" in on:
        out["sampling"] = {"correlate": on["CORRELATE"]}
    if "CLAMP" in on:
        out["risk"] = {"clamp": True, **({"ceiling": on["CEILING"]} if "CEILING" in on else {})}
    return out


@contextlib.contextmanager
def trial(**switches):
    """The dataset's implementation settings replaced by the switches' for the length of the block."""
    with hooks.implementation(settings(**switches)):
        yield
