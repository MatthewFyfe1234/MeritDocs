"""simulation.prospecting as the suite starts it, its arguments passed as they are: the code stays in simulation/, where
   the other tests import it from.

   py -m testing.evaluation.prospecting <arguments of simulation.prospecting>"""

import runpy

runpy.run_module("simulation.prospecting", run_name="__main__", alter_sys=True)
