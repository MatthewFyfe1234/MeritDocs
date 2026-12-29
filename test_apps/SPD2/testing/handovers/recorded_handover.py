"""What learning step by step loses when a product's properties are not recorded at its handover (2026-12-20), for SNN's "no
error need be passed back", which rests on their being recorded. Made, so that the answer is known: at the first step KNOWN
things are known of the work (the agent, the mix), which fix a property of its product to the extent FIXED; the second
step's time takes the property at MATTERS of its variance, the rest its own descriptors and noise. The whole, the two
steps' times added, is forecast for new projects before either starts, from PROJECTS past ones:

   recorded       each step from its own records, the property on a share of them (SHARES), the first step's records
                  forecasting the property and the second's reading it
   only when bad  the same, the property written down only where it is the worst sixth, and taken as usual elsewhere
   the context    nothing recorded, but the second step's fit reads what is known of the first step, as the trace holds it
   end to end     nothing recorded, one fit from all that is known at either step to the whole time, the error so passed
                  back through both

For each, how much of what the property explains is recovered: the fall in the mean squared error from a forecast that knows
nothing of it, over that of one knowing the true relation; the mean over WORLDS worlds and its 95% interval.

   py -m testing.handovers.recorded_handover     writes data/prospectingclaude/recorded-handover.txt"""

import math
import statistics as st

import numpy as np

from simulation import results
from simulation.progress import Progress

KNOWN, OWN, TEST, WORLDS = 8, 4, 1000, 200
PROJECTS, FIXED, MATTERS, SHARES = (100, 500, 2000), (0.3, 0.8), (0.1, 0.4), (0.02, 0.1, 0.25, 0.5, 1.0)


def fitted(X, y):
    """Least squares with an intercept, lightly held in: a function forecasting from rows like X."""
    mean, at = X.mean(0), y.mean()
    Z = X - mean
    b = np.linalg.solve(Z.T @ Z + np.eye(X.shape[1]), Z.T @ (y - at))
    return lambda x: at + (x - mean) @ b


def world(seed, n, fixed, matters):
    """{way: the share recovered} in one world."""
    rng = np.random.default_rng(seed)
    unit = lambda k: (lambda v: v / np.linalg.norm(v))(rng.normal(size=k))
    w, u1, u2 = unit(KNOWN), unit(KNOWN), unit(OWN)
    N = n + TEST
    x1, x2 = rng.normal(size=(N, KNOWN)), rng.normal(size=(N, OWN))
    known = x1 @ w                                       # what the first step's work says of the property
    prop = math.sqrt(fixed) * known + math.sqrt(1 - fixed) * rng.normal(size=N)
    y1 = math.sqrt(0.3) * (x1 @ u1) + math.sqrt(0.7) * rng.normal(size=N)
    rest = 1 - matters
    y2 = math.sqrt(matters) * prop + math.sqrt(0.3 * rest) * (x2 @ u2) + math.sqrt(0.7 * rest) * rng.normal(size=N)
    a, b = slice(0, n), slice(n, N)
    first, second = fitted(x1[a], y1[a])(x1[b]), fitted(x2[a], y2[a])(x2[b])
    error = lambda f: float(((y1[b] + y2[b] - f) ** 2).mean())
    none = error(first + second)
    best = error(first + second + math.sqrt(matters * fixed) * known[b])
    out = {}

    def stepwise(rows, value):
        """The second step learnt where the property is recorded, its own descriptors from every record."""
        if rows.sum() < 5:
            return second
        ahead = fitted(x1[a][rows], value[a][rows])(x1[b])
        own = fitted(x2[a], y2[a])
        left = y2[a] - own(x2[a])
        read = fitted(value[a][rows][:, None], left[rows])
        return own(x2[b]) + read(ahead[:, None])
    for share in SHARES:
        out[f"recorded on {share:.0%}"] = stepwise(rng.random(n) < share, prop)
    bad = np.where(prop > 1.0, prop, 0.0)
    out["only when bad"] = stepwise(np.ones(n, bool), bad)
    out["the context"] = fitted(np.hstack([x1, x2])[a], y2[a])(np.hstack([x1, x2])[b])
    got = {k: error(first + f) for k, f in out.items()}
    got["end to end"] = error(fitted(np.hstack([x1, x2])[a], (y1 + y2)[a])(np.hstack([x1, x2])[b]))
    return {k: none - e for k, e in got.items()}, none - best


def main():
    lines = [f"What is recovered of what a handed-on property explains, {WORLDS} worlds of each kind"]
    print(lines[0], flush=True)
    bar = Progress("worlds", len(PROJECTS) * len(FIXED) * len(MATTERS) * WORLDS)
    for matters in MATTERS:
        for fixed in FIXED:
            for n in PROJECTS:
                got, could = {}, []
                for k in range(WORLDS):
                    bar.step()
                    one, best = world(k, n, fixed, matters)
                    could.append(best)
                    for way, x in one.items():
                        got.setdefault(way, []).append(x)
                whole = st.fmean(could)                  # over the worlds' mean, as one world's can be near nothing
                cell = lambda v: (f"{st.fmean(v) / whole:.0%} (±"
                                  f"{196 * st.stdev([x - c * st.fmean(v) / whole for x, c in zip(v, could)]) / math.sqrt(WORLDS) / whole:.0f})")
                line = (f"  the property {matters:.0%} of the next step's variance, {fixed:.0%} fixed by the step before, "
                        f"{n} projects: " + "; ".join(f"{way} {cell(v)}" for way, v in got.items()))
                print(line, flush=True)
                lines.append(line)
    (results(None) / "recorded-handover.txt").write_text("\n".join(lines) + "\n", encoding="utf-8")


if __name__ == "__main__":
    main()
