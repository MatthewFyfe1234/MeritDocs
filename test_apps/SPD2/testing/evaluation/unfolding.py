"""simulation.unfolding as the suite starts it, its arguments passed as they are: the code stays in simulation/, where
   the other tests import it from.

   py -m testing.evaluation.unfolding <arguments of simulation.unfolding>"""

import runpy

runpy.run_module("simulation.unfolding", run_name="__main__", alter_sys=True)
