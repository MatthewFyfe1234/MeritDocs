"""Records into the fit, where the papers leave it open: a step's records standing in for its products where the data
   records steps, not products (stands_in); and a step still running at a cut, known only as at least as long as it
   had run (Running, 2026-11-29: a forward past holds only the steps ended before it, so the longest steps are missing
   most and the forecasts run short). The running steps' values are drawn by fill:

   draw   from the step's ended values at L or more, each alike, L itself where none is that long
   km     from the Kaplan-Meier estimate of the step's values, the ended ones as events and the running ones as censored
          at the time they had run, conditional on L or more; the mass beyond the last ended value, only running
          steps there, left out, L where no ended value is that long

   and cap, where given, counts a step only while it has run no longer than its cap quantile of the step's ended
   values (2026-12-08: one running longer is taken as a backlog left open, not work under way; HOT's tasks open for
   months flood a weekly fold). The cut, and the step times, are a caller's: the model's trace is whatever it is
   given."""

import dataclasses
from bisect import bisect_left


def stands_in(s, recorded, made):
    """Whether step s's own records stand in for its outputs: it has records of its own (recorded) and the trace
       records no product of it (made, the (step, product) pairs recorded)."""
    return s in recorded and not any(u == s for u, _ in made)


class Running:
    """The steps of a trace with one record of the elapsed metric, by start, so the steps running at a time can be
       added to a past at least as long as they had run. times gives each (project, step) its (start, end), elapsed
       names the metric and per its hours a unit."""

    def __init__(self, trace, times, elapsed, per):
        self.elapsed, self.per = elapsed, per
        self.one = {}                                    # the step's one record of the elapsed metric, where one
        for r in trace:
            if r.metric == self.elapsed and isinstance(r.value, (int, float)):
                self.one[(r.project, r.step)] = None if (r.project, r.step) in self.one else r
        self.spans = sorted((s, e, k) for k, (s, e) in times.items() if self.one.get(k))
        self.starts = [s for s, _, _ in self.spans]

    def added(self, past, a, tested, rng, fill="draw", cap=None):
        """The records of the steps begun before a and not ended by it, of projects not tested, each at least as
           long as it had run, L, its value drawn as fill gives, those past cap left out (see the module)."""
        ended = {}
        for r in past:
            if r.metric == self.elapsed and isinstance(r.value, (int, float)):
                ended.setdefault(r.step, []).append(r.value)
        for v in ended.values():
            v.sort()
        running = []
        for s, e, k in self.spans[:bisect_left(self.starts, a)]:
            if e.date() < a.date() or k[0] in tested:
                continue                                 # ended by then (in the past already), or tested here
            low = (a - s).total_seconds() / 3600 / self.per
            beyond = ended.get(k[1], [])
            if cap is not None and beyond and low > beyond[min(len(beyond) - 1, int(cap * len(beyond)))]:
                continue                                 # running longer than the step's cap quantile: a backlog
            running.append((k, low))
        censored = {}
        for k, low in running:
            censored.setdefault(k[1], []).append(low)
        masses = {step: km(ended.get(step, []), sorted(c)) for step, c in censored.items()} if fill == "km" else {}
        out = []
        for k, low in running:
            beyond = ended.get(k[1], [])
            if fill == "km":
                values, weights = masses[k[1]]
                i = bisect_left(values, low)
                value = rng.choices(values[i:], weights[i:])[0] if sum(weights[i:]) > 0 else low
            else:
                longer = beyond[bisect_left(beyond, low):]
                value = rng.choice(longer) if longer else low
            out.append(dataclasses.replace(self.one[k], value=value))
        return out


def km(events, censored):
    """The Kaplan-Meier estimate's mass at each distinct ended value: events and censored sorted, ties of the two
       taken as the event first (a step running at t is at risk of ending at t). ([values], [mass])."""
    values, mass = sorted(set(events)), []
    survival, e, c, n = 1.0, 0, 0, len(events) + len(censored)
    for v in values:
        while c < len(censored) and censored[c] < v:     # censored before v: no longer at risk
            c += 1
        at_risk = n - e - c
        d = 0
        while e < len(events) and events[e] == v:
            d += 1
            e += 1
        mass.append(survival * d / at_risk)
        survival *= 1 - d / at_risk
    return values, mass
