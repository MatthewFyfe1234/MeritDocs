"""A step's value given the products it draws on, P(s), run by run: how a step's samples follow the samples of the
   products it draws on, which the papers leave open. One method so far, so no dataset setting: the step's samples
   moved by the fit's weight on each input (conditioned)."""

from business.analysis.forecasting import DrawnOn


def conditioned(sample, names, values, at):
    """A step's samples given the products it draws on, run by run: sample(at) gives its samples with each input
       read at one value (at, matching names); where an input is a DrawnOn forecast as samples (values), each
       run's sample is moved by the fit's weight on it times that run's input less the value read, so the
       step's value follows its input sample by sample and values from a shared upstream step stay correlated.
       The weight is read from the fit itself, as the change in the samples for one more of the input, the
       residuals drawn alike: exactly its weight for a fit linear in its inputs (least squares' default), an
       approximation otherwise (the log fit, least squares' ratio option), and 0 where too few points fix a fit and
       their values are resampled as they are."""
    found = sample(at)
    if found is None or at is None or not names:
        return found
    point = list(at) if type(at) is tuple else [at]
    moved = list(found)
    for k, (d, v) in enumerate(zip(names, values)):
        if not isinstance(d, DrawnOn) or not isinstance(v, (list, tuple)) or len(v) != len(found):
            continue
        nudged = list(point)
        nudged[k] += 1
        up = sample(tuple(nudged))
        if up is None:
            continue
        b = up[0] - found[0]
        moved = [y + b * (x - point[k]) for y, x in zip(moved, v)]
    return moved
