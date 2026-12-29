"""simulation.coupled as the suite starts it, its arguments passed as they are: the code stays in simulation/, where
   the other tests import it from.

   py -m testing.evaluation.coupled <arguments of simulation.coupled>"""

import runpy

runpy.run_module("simulation.coupled", run_name="__main__", alter_sys=True)
