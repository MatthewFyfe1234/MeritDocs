"""simulation.at_filing as the suite starts it, its arguments passed as they are: the code stays in simulation/, where
   the other tests import it from.

   py -m testing.evaluation.at_filing <arguments of simulation.at_filing>"""

import runpy

runpy.run_module("simulation.at_filing", run_name="__main__", alter_sys=True)
