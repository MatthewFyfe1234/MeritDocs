"""MIMIC-IV: the whole-stay tests (simulation.mimic_iv.wholestay), run through simulation.prospecting
   (py -m simulation.prospecting mimic-...): mimic-agent, mimic-reference-nodes, mimic-transfer-mixed-sepsis and so on."""

from simulation.mimic_iv import wholestay as w

agent, hour, make, propofol, makeprop, agenthour = w.agent, w.hour, w.make, w.propofol, w.makeprop, w.agenthour
pooled, own, service, discharge, hourband = w.pooled, w.own, w.service, w.discharge, w.hourband

for which in ("nodes", "admission", "type"):
    globals()[f"reference_{which}"] = w.reference(which)
for kind in ("sepsis", "renal", "bypass"):
    globals()[f"transfer_{kind}"] = w.transferred(kind)
    globals()[f"transfer_mixed_{kind}"] = w.transferred(kind, True)
