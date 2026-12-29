"""simulation.evaluation as the suite starts it, its arguments passed as they are: the code stays in simulation/, where
   the other tests import it from.

   py -m testing.evaluation.evaluation <arguments of simulation.evaluation>"""

import runpy

runpy.run_module("simulation.evaluation", run_name="__main__", alter_sys=True)
