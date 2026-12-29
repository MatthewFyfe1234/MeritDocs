"""The tests, each run as its own process beside others (testing/suite.py): numerical libraries held to one thread a
   process, set here as every test passes through this package before it imports NumPy (2026-12-29)."""

import os

for name in ("OPENBLAS_NUM_THREADS", "OMP_NUM_THREADS", "MKL_NUM_THREADS"):
    os.environ.setdefault(name, "1")
