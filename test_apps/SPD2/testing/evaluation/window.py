"""simulation.window as the suite starts it, its arguments passed as they are: the code stays in simulation/, where
   the other tests import it from.

   py -m testing.evaluation.window <arguments of simulation.window>"""

import runpy

runpy.run_module("simulation.window", run_name="__main__", alter_sys=True)
