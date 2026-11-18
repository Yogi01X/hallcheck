# -*- coding: utf-8 -*-
"""Database-record-level API: assess one literature Hall record.

Conforms to the OECheck shared schema (SHARED_SCHEMA.md, Sec. 4.1/5):
a Hall record (dict) goes in, a structured reliability report (dict,
JSON-serialisable) comes out.

Hall record schema (all keys optional except record_id and one of
hall.RH_m3_C / reported; missing keys degrade checks to NOTE):

    {
      "record_id": "jacobs2022_M1perp",
      "source": {"doi": "...", "journal": "...", "year": 2022},
      "material": {"name": "PBTTT", "dopant": "F4TCNQ"},
      "measurement": {"technique": "hall", "orientation": "parallel",
                      "temperature_K": 295},
      "reported": {"quantity": "carrier_density",
                   "value_cm3": 2.0e21,
                   "method": "conventional_RH"},
      "hall": {"RH_m3_C": 5.32e-9, "dRH_m3_C": 1.5e-10,
               "sigma_S_cm": 300.0,
               "structure_A": {"a": 13.5, "b": 3.7, "c": 20.2}},
      "analysis_options": {"material_preset": "PBTTT"}
    }

`hall.structure_A` may be omitted when `analysis_options.material_preset`
names an entry of model.PRESETS (or the record carries
`analysis_options.n_ref_cm3`).
"""

from __future__ import annotations

from . import model

__version__ = "0.1.0"

_ORDER = {"FAIL": 3, "WARN": 2, "OK": 1, "NOTE": 0}


def _get(record, *path, default=None):
    node = record
    for key in path:
        if not isinstance(node, dict) or key not in node:
            return default
        node = node[key]
    return node


def assess_record(record: dict) -> dict:
    """Assess one Hall record; return a JSON-ready report dict."""
    report = {"record_id": record.get("record_id", "UNKNOWN"),
              "source": record.get("source"),
              "package": {"name": "hallcheck", "version": __version__,
                          "framework": "Ma et al. 2026 Sci. Adv. "
                                       "eaej6501 (Q1D tight-binding Hall)"},
              "extracted": {}, "checks": []}

    RH = _get(record, "hall", "RH_m3_C")
    if RH is None:
        report["checks"].append(dict(
            id="H0", flag="NOTE", value=None,
            detail="hall.RH_m3_C missing; nothing to assess"))
        report.update(verdict="INSUFFICIENT DATA", n_fail=0, n_warn=0,
                      corrected=None)
        return report

    # resolve the site density
    n_ref = None
    n_ref_cm3 = _get(record, "analysis_options", "n_ref_cm3")
    preset = _get(record, "analysis_options", "material_preset")
    struct = _get(record, "hall", "structure_A")
    try:
        n_ref = model.resolve_n_ref(
            a=struct.get("a") if struct else None,
            b=struct.get("b") if struct else None,
            c=struct.get("c") if struct else None,
            n_ref_cm3=n_ref_cm3, preset=preset)
    except (ValueError, KeyError):
        pass
    if n_ref is None:
        report["checks"].append(dict(
            id="H0", flag="NOTE", value=None,
            detail="site density unresolved: provide hall.structure_A, "
                   "analysis_options.n_ref_cm3 or material_preset"))
        report.update(verdict="INSUFFICIENT DATA", n_fail=0, n_warn=0,
                      corrected=None)
        return report

    r = model.assess(RH, n_ref,
                     dRH=_get(record, "hall", "dRH_m3_C"),
                     sigma=_get(record, "hall", "sigma_S_cm"),
                     label=report["record_id"])

    report["extracted"] = {
        "n_q1d_cm3": r["n_q1d"] / 1e6,
        "n_conv_cm3": r["n_conv"] / 1e6,
        "charges_per_monomer": r["filling"],
        "filling_factor": r["f"],
        "overestimation_factor": (r["overestimation"]
                                  if r["overestimation"] == r["overestimation"]
                                  else None),
        "site_density_cm3": n_ref / 1e6,
    }
    if "dn" in r:
        report["extracted"]["dn_cm3"] = r["dn"] / 1e6
        report["extracted"]["rel_dn"] = r["rel_dn"]
    if "mu_q1d" in r:
        report["extracted"]["mu_q1d_cm2_Vs"] = r["mu_q1d"]
        report["extracted"]["mu_conv_cm2_Vs"] = r["mu_conv"]

    for i, (sev, msg) in enumerate(r["flags"], start=1):
        report["checks"].append(dict(id="H%d" % i, flag=sev,
                                     value=None, detail=msg))
    worst = max(_ORDER[c["flag"]] for c in report["checks"])
    verdict = {3: "UNRELIABLE", 2: "CAUTION", 1: "PASS", 0: "INSUFFICIENT DATA"}[worst]
    report["verdict"] = verdict
    report["n_fail"] = sum(c["flag"] == "FAIL" for c in report["checks"])
    report["n_warn"] = sum(c["flag"] == "WARN" for c in report["checks"])

    corrected = {"quantity": "carrier_density",
                 "value": r["n_q1d"] / 1e6,
                 "unit": "cm3",
                 "method": "Q1D_inversion",
                 "as_reported": _get(record, "reported", "value_cm3"),
                 "caveat": "Q1D tight-binding inversion; conventional "
                           "R_H=1/(nq) overestimates by tan(x)/x in the "
                           "band-filling regime"}
    if "mu_q1d" in r:
        corrected["mu_q1d_cm2_Vs"] = r["mu_q1d"]
    report["corrected"] = corrected
    return report
