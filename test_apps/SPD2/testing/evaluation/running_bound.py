"""simulation.running_bound as the suite starts it, its arguments passed as they are: the code stays in simulation/,
   where the other tests import it from.

   py -m testing.evaluation.running_bound <arguments of simulation.running_bound>"""

import runpy

runpy.run_module("simulation.running_bound", run_name="__main__", alter_sys=True)
