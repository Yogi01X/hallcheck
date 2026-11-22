"""Hall record adapter: applicability and sign conventions precede recommendation."""
from __future__ import annotations

import math

from . import model
from ._report import report_for, add_check, estimate, finish, invalid, number

VERSION = "0.2.1"

def _mapping(value, name):
    if value is None:
        return {}
    if not isinstance(value, dict):
        raise ValueError(name + " must be an object")
    return value

def assess_record(record):
    report = report_for(record, "hallcheck", VERSION, "Ma 2026 sciadv.aej6501 Q1D")
    if not isinstance(record, dict):
        return invalid(report, "record must be an object")
    if record.get("schema_version") not in (None, "0.1.0", "0.2.0"):
        return invalid(report, "unsupported input schema_version")
    try:
        return _assess(record, report)
    except (ValueError, TypeError, KeyError, ZeroDivisionError, OverflowError) as exc:
        return invalid(report, str(exc))

def _assess(record, report):
    h = _mapping(record.get("hall"), "hall")
    opt = _mapping(record.get("analysis_options"), "analysis_options")
    meas = _mapping(record.get("measurement"), "measurement")
    _mapping(record.get("reported"), "reported")
    technique = meas.get("technique")
    if technique not in (None, "hall"):
        report["applicability"] = "NOT_APPLICABLE"
        add_check(report, "hall.technique", "NOTE", "Only Hall records are supported.")
        return finish(report)
    if technique is None:
        add_check(report, "hall.technique", "NOTE", "Legacy record: supply measurement.technique=hall.")
    if h.get("RH_m3_C") is None:
        report["input_validity"] = "MISSING"
        add_check(report, "hall.input", "NOTE", "hall.RH_m3_C is required.", target="input")
        return finish(report)
    RH = number(h["RH_m3_C"], "RH_m3_C")
    dRH = number(h["dRH_m3_C"], "dRH_m3_C", nonnegative=True) if h.get("dRH_m3_C") is not None else None
    sigma = number(h["sigma_S_cm"], "sigma_S_cm", nonnegative=True) if h.get("sigma_S_cm") is not None else None
    dsigma = number(h["dsigma_S_cm"], "dsigma_S_cm", nonnegative=True) if h.get("dsigma_S_cm") is not None else None
    struct = _mapping(h.get("structure_A"), "hall.structure_A")
    if not struct and opt.get("n_ref_cm3") is None and not opt.get("material_preset"):
        report["input_validity"] = "MISSING"
        add_check(report, "hall.structure", "NOTE", "Supply measured a,b,c, n_ref_cm3, or an explicit material preset.")
        return finish(report)
    nref = model.resolve_n_ref(a=struct.get("a"), b=struct.get("b"), c=struct.get("c"),
                               n_ref_cm3=opt.get("n_ref_cm3"), preset=opt.get("material_preset"))
    carrier = opt.get("carrier_type")
    if carrier is not None and carrier not in ("hole", "electron"):
        raise ValueError("carrier_type must be hole/electron")
    transport = opt.get("transport_regime")
    band = opt.get("band_model")
    applicable = carrier is not None and transport in ("metallic", "near_metallic") and band == "q1d_single_band"
    incompatible = (transport in ("hopping", "strongly_activated") or
                    (band is not None and band != "q1d_single_band"))
    report["applicability"] = "NOT_APPLICABLE" if incompatible else "APPLICABLE" if applicable else "UNKNOWN"
    report["completeness"] = "PARTIAL"
    report["provenance"]["configuration"] = dict(opt)
    add_check(report, "hall.model_applicability", "OK" if applicable else "NOTE",
              "Caller must justify near-metallic single-band Q1D transport and carrier convention; "
              "a lattice parameter or negative Hall sign alone does not establish applicability.",
              {"carrier_type": carrier, "transport_regime": transport, "band_model": band},
              target="model_applicability", evidence="10.1126/sciadv.aej6501")
    if incompatible:
        return finish(report)
    signed = RH * (-1 if carrier == "electron" else 1)
    above = signed < 0
    allowed = opt.get("allow_above_half")
    if allowed is not None and not isinstance(allowed, bool):
        raise ValueError("allow_above_half must be true/false")
    if above and allowed is not True:
        report["applicability"] = "UNKNOWN"
    add_check(report, "hall.branch", "NOTE" if above and allowed is not True else "OK",
              "Above-half continuation needs explicit allow_above_half=true and independent justification."
              if above else "Below-half branch under the supplied carrier convention.",
              {"above_half": above, "carrier_type": carrier}, target="model_applicability")
    result = model.assess(signed, nref, dRH=dRH, sigma=sigma, label=report["record_id"])
    n = result["n_q1d"]
    nc = result["n_conv"] if RH != 0 else None
    report["extracted"].update(n_q1d_cm3=n / 1e6, n_conv_cm3=None if nc is None else nc / 1e6,
                               charges_per_site=n / nref, charges_per_monomer=n / nref,
                               site_density_cm3=nref / 1e6, filling_factor=result["f"],
                               overestimation_factor=None if nc is None or above else nc / n,
                               carrier_type=carrier)
    # Comparison targets the conventional extraction, not measurement quality.
    ratio = None if nc is None else max(nc / n, n / nc)
    flag = "FAIL" if ratio is None or ratio >= 2 else "WARN" if ratio >= 1.2 else "OK"
    add_check(report, "hall.conventional_comparison", flag,
              "Conditional comparison with 1/(q|RH|); not a verdict on Hall measurement quality.",
              ratio, target="conventional_extraction", evidence="10.1126/sciadv.aej6501")
    if RH == 0:
        add_check(report, "hall.zero_hall", "NOTE",
                  "Conventional density undefined; Q1D n=n_ref is finite. Check sign, offsets and structure.")
    if dRH is not None and abs(RH) <= dRH:
        add_check(report, "hall.sign_resolution", "WARN",
                  "The stated Hall uncertainty includes zero; sign/branch is not resolved.", dRH,
                  target="measurement")
    limit = opt.get("max_charge_per_site")
    if limit is not None:
        limit = number(limit, "max_charge_per_site", positive=True)
        add_check(report, "hall.material_charge_limit", "FAIL" if n / nref > limit else "OK",
                  "Caller-supplied material-specific charge bound; not a universal one-charge limit.",
                  {"filling": n / nref, "limit": limit}, target="model_estimate")
    # First-order independent uncertainty propagation, explicit about absent terms.
    dnref = number(opt["dn_ref_cm3"], "dn_ref_cm3", nonnegative=True) * 1e6 if opt.get("dn_ref_cm3") is not None else None
    structure_sd = _mapping(h.get("structure_uncertainty_A"), "structure_uncertainty_A")
    if structure_sd:
        if dnref is not None:
            raise ValueError("specify density uncertainty OR lattice uncertainties, not both")
        if not struct or opt.get("n_ref_cm3") is not None:
            raise ValueError("lattice uncertainties require explicit structure_A as the density source")
        rel2 = sum((number(structure_sd[k], "d" + k, nonnegative=True) /
                    number(struct[k], k, positive=True)) ** 2 for k in ("a", "b", "c"))
        dnref = nref * math.sqrt(rel2)
    C = model.C_const(nref)
    derivative_structure = 2 / math.pi * (result["x"] - C * signed / (signed*signed + C*C))
    rh_component = model.dn_dRH(signed, nref) * dRH if dRH is not None else None
    structural_component = abs(derivative_structure) * dnref if dnref is not None else None
    supplied = [v for v in (rh_component, structural_component) if v is not None]
    dn = math.sqrt(sum(v*v for v in supplied)) if supplied else None
    uncertainty = {"method": "first_order_independent",
                   "standard_uncertainty": None if dn is None else dn / 1e6,
                   "unit": "cm^-3", "RH_component": None if rh_component is None else rh_component / 1e6,
                   "structure_component": None if structural_component is None else structural_component / 1e6,
                   "missing_components": [name for name, v in (("RH", dRH), ("structure", dnref)) if v is None]}
    add_check(report, "hall.uncertainty", "NOTE" if uncertainty["missing_components"] else "OK",
              "Uncertainty components are reported separately; absent uncertainty is not zero.",
              uncertainty, target="model_estimate")
    if dn is not None:
        report["extracted"].update(dn_cm3=dn / 1e6, rel_dn=dn / n)
        if dn / n > .5:
            add_check(report, "hall.large_uncertainty", "WARN", "Relative propagated density uncertainty >50%.", dn / n)
    eligible = not (limit is not None and n / nref > limit)
    original = (record.get("reported") or {}).get("value_cm3")
    estimate(report, "hall.q1d_density", "carrier_density", n / 1e6, "cm^-3", "Q1D_inversion",
             eligible=eligible, uncertainty=uncertainty, as_reported=original,
             assumptions=["near-metallic single-band Q1D", "explicit carrier convention", "structure-derived site density"],
             caveat="Model-dependent estimate. Method disagreement does not invalidate the Hall measurement.")
    if sigma is not None:
        mu = model.mobility(sigma, n)
        report["extracted"].update(mu_q1d_cm2_Vs=mu, mu_conv_cm2_Vs=None if nc is None else model.mobility(sigma, nc))
        report["estimates"][-1]["mu_q1d_cm2_Vs"] = mu
        report["extracted"]["mu_uncertainty_cm2_Vs"] = (
            mu * math.sqrt((dn/n)**2 + (dsigma/sigma)**2)
            if dn is not None and dsigma is not None and sigma > 0 else None)
    report["completeness"] = "COMPLETE" if dRH is not None and dnref is not None else "PARTIAL"
    return finish(report)
