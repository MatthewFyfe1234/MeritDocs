"""Taipei buildings: what the tests read from the source rather than the specification."""

import re


def district(_=None):
    """{building permit: its district}, from the plots' addresses (地段號, 臺北市內湖區舊宗段...), a function of the
       project for simulation.outcomes within; None where no plot names one (2026-12-18)."""
    from importers.import_taipei import BUILDING, field, permit, records
    out = {}
    for r in records(BUILDING):
        m = re.search(r"[臺台]北市(\S{1,3}?區)", field(r, "地段號"))
        p = permit(field(r, "執照號碼"))
        if p and m:
            out[p] = m[1]
    return out.get
