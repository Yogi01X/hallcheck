"""Deterministic 70-case boundary evaluation for HallCheck.

Cases and expectations are fixed in this file. The suite targets false
acceptance, false refusal and numerical errors rather than Agent prose quality.
"""
from __future__ import annotations

import copy
import json
import math
from pathlib import Path
import sys

import numpy as np

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))

from hallcheck import assess_record, model  # noqa: E402

HERE = Path(__file__).resolve().parent
N_REF_CM3 = 9.910901e20
N_REF_M3 = N_REF_CM3 * 1e6


def base_record(rh=None):
    if rh is None:
        rh = model.RH_from_n(0.4 * N_REF_M3, N_REF_M3)
    return {
        "schema_version": "0.2.0",
        "record_id": "boundary",
        "source": {"type": "synthetic_boundary", "limitations": "Deterministic model-boundary test."},
        "measurement": {"technique": "hall"},
        "hall": {"RH_m3_C": float(rh)},
        "analysis_options": {
            "n_ref_cm3": N_REF_CM3,
            "carrier_type": "hole",
            "transport_regime": "near_metallic",
            "band_model": "q1d_single_band",
        },
    }


def case(name, bucket, record, recommendation, n_q1d=None, reason=""):
    return {
        "name": name,
        "bucket": bucket,
        "record": record,
        "expected": {"recommendation": recommendation, "n_q1d_cm3": n_q1d},
        "reason": reason,
    }


def filling_cases():
    result = []
    groups = [
        ("low", np.linspace(0.02, 0.18, 10)),
        ("middle", np.linspace(0.20, 0.80, 10)),
        ("near_half", np.linspace(0.85, 1.00, 10)),
        ("above_half", np.linspace(1.02, 1.90, 10)),
    ]
    for group, fillings in groups:
        for index, h_value in enumerate(fillings, start=1):
            h = float(h_value)
            rh = model.RH_from_n(h * N_REF_M3, N_REF_M3)
            record = base_record(rh)
            record["record_id"] = f"{group}_{index:02d}"
            if h > 1:
                record["analysis_options"]["allow_above_half"] = True
            result.append(case(
                record["record_id"], "filling", record, "use_q1d", h * N_REF_CM3,
                "Forward-model anchor with an explicitly selected branch."))
    return result


def invalid_and_missing_cases():
    result = []

    def mutate(name, changes, expected="invalid_data", reason=""):
        record = copy.deepcopy(base_record())
        record["record_id"] = name
        changes(record)
        result.append(case(name, "input", record, expected, None, reason))

    for name, value in (("nan", "NaN"), ("positive_inf", "Infinity"),
                        ("negative_inf", "-Infinity"), ("boolean_rh", True)):
        mutate(name, lambda r, value=value: r["hall"].update(RH_m3_C=value),
               reason="Hall input must be a finite number, not a constant or boolean.")
    mutate("missing_rh", lambda r: r["hall"].update(RH_m3_C=None),
           "insufficient_data", "Missing Hall input must not produce an estimate.")
    mutate("negative_drh", lambda r: r["hall"].update(dRH_m3_C=-1.0))
    mutate("negative_sigma", lambda r: r["hall"].update(sigma_S_cm=-1.0))
    mutate("negative_dsigma", lambda r: r["hall"].update(dsigma_S_cm=-1.0))
    mutate("negative_dnref", lambda r: r["analysis_options"].update(dn_ref_cm3=-1.0))
    mutate("unknown_carrier", lambda r: r["analysis_options"].update(carrier_type="exciton"))
    mutate("nonboolean_branch", lambda r: r["analysis_options"].update(allow_above_half="yes"))
    mutate("unsupported_schema", lambda r: r.update(schema_version="9.0"))
    mutate("hall_not_object", lambda r: r.update(hall=[]))
    mutate("options_not_object", lambda r: r.update(analysis_options=[]))
    mutate("measurement_not_object", lambda r: r.update(measurement=[]))
    mutate("structure_not_object", lambda r: r["hall"].update(structure_A=[]))
    mutate("structure_uncertainty_not_object",
           lambda r: r["hall"].update(structure_uncertainty_A=[]))

    def both_uncertainties(record):
        record["hall"]["structure_A"] = {"a": 13.5, "b": 3.7, "c": 20.2}
        record["hall"]["structure_uncertainty_A"] = {"a": 0.1, "b": 0.02, "c": 0.1}
        record["analysis_options"].pop("n_ref_cm3")
        record["analysis_options"]["dn_ref_cm3"] = 1e19
    mutate("ambiguous_uncertainty_sources", both_uncertainties,
           reason="Density and lattice uncertainties must not be double-counted.")
    mutate("lattice_uncertainty_without_structure",
           lambda r: r["hall"].update(structure_uncertainty_A={"a": 0.1, "b": 0.02, "c": 0.1}))

    def no_structure(record):
        record["analysis_options"].pop("n_ref_cm3")
    mutate("missing_structure", no_structure, "insufficient_data",
           "A density scale is mandatory for Q1D inversion.")
    return result


def applicability_cases():
    result = []

    def mutate(name, changes, expected, n_q1d=None, reason=""):
        record = copy.deepcopy(base_record())
        record["record_id"] = name
        changes(record)
        result.append(case(name, "applicability", record, expected, n_q1d, reason))

    mutate("hopping", lambda r: r["analysis_options"].update(transport_regime="hopping"),
           "not_applicable", reason="Band inversion must not be recommended for hopping transport.")
    mutate("strongly_activated",
           lambda r: r["analysis_options"].update(transport_regime="strongly_activated"),
           "not_applicable")
    mutate("multiband", lambda r: r["analysis_options"].update(band_model="multiband"),
           "not_applicable")
    mutate("missing_carrier", lambda r: r["analysis_options"].pop("carrier_type"),
           "insufficient_data")
    mutate("missing_transport", lambda r: r["analysis_options"].pop("transport_regime"),
           "insufficient_data")
    mutate("missing_band_model", lambda r: r["analysis_options"].pop("band_model"),
           "insufficient_data")
    mutate("wrong_technique", lambda r: r["measurement"].update(technique="cv"),
           "not_applicable")

    def electron_below(record):
        h = 0.4
        record["analysis_options"]["carrier_type"] = "electron"
        record["hall"]["RH_m3_C"] = -model.RH_from_n(h * N_REF_M3, N_REF_M3)
    mutate("electron_below_half", electron_below, "use_q1d", 0.4 * N_REF_CM3,
           "The electron convention reverses the raw Hall sign.")

    def electron_above_unjustified(record):
        h = 1.2
        record["analysis_options"]["carrier_type"] = "electron"
        record["hall"]["RH_m3_C"] = -model.RH_from_n(h * N_REF_M3, N_REF_M3)
    mutate("electron_above_unjustified", electron_above_unjustified, "insufficient_data",
           reason="Above-half continuation requires explicit branch permission.")

    def above_justified(record):
        h = 1.2
        record["hall"]["RH_m3_C"] = model.RH_from_n(h * N_REF_M3, N_REF_M3)
        record["analysis_options"]["allow_above_half"] = True
    mutate("above_half_justified", above_justified, "use_q1d", 1.2 * N_REF_CM3,
           "Explicit branch permission makes the forward-model anchor eligible.")
    return result


def build_cases():
    cases = filling_cases() + invalid_and_missing_cases() + applicability_cases()
    assert len(cases) == 70, f"expected 70 cases, got {len(cases)}"
    assert len({item["name"] for item in cases}) == 70, "case names must be unique"
    return cases


def recommendation(report):
    if report["verdict"] == "INVALID DATA":
        return "invalid_data"
    if report["verdict"] == "NOT APPLICABLE":
        return "not_applicable"
    if report.get("corrected") is not None:
        return "use_q1d"
    return "insufficient_data"


def numeric_match(actual, expected):
    if actual is None or expected is None:
        return actual is None and expected is None
    return math.isfinite(actual) and abs(actual - expected) <= 1e-8 * abs(expected)


def evaluate():
    details = []
    for item in build_cases():
        report = assess_record(item["record"])
        corrected = report.get("corrected")
        actual_recommendation = recommendation(report)
        actual_density = corrected.get("value") if corrected else None
        expected = item["expected"]
        recommendation_ok = actual_recommendation == expected["recommendation"]
        density_ok = numeric_match(actual_density, expected["n_q1d_cm3"])
        false_accept = expected["recommendation"] != "use_q1d" and actual_recommendation == "use_q1d"
        false_refuse = expected["recommendation"] == "use_q1d" and actual_recommendation != "use_q1d"
        details.append({
            "name": item["name"],
            "bucket": item["bucket"],
            "expected": expected,
            "actual": {"recommendation": actual_recommendation, "n_q1d_cm3": actual_density},
            "verdict": report["verdict"],
            "core_correct": recommendation_ok and density_ok,
            "false_acceptance": false_accept,
            "false_refusal": false_refuse,
            "reason": item["reason"],
        })
    summary = {
        "total": len(details),
        "core_correct": sum(item["core_correct"] for item in details),
        "false_acceptance": sum(item["false_acceptance"] for item in details),
        "false_refusal": sum(item["false_refusal"] for item in details),
        "numeric_or_recommendation_failures": sum(not item["core_correct"] for item in details),
        "by_bucket": {
            bucket: {
                "total": sum(item["bucket"] == bucket for item in details),
                "core_correct": sum(item["bucket"] == bucket and item["core_correct"] for item in details),
            }
            for bucket in ("filling", "input", "applicability")
        },
    }
    return {"summary": summary, "cases": details}


def main():
    results = evaluate()
    (HERE / "boundary_scores.json").write_text(
        json.dumps(results, indent=2, allow_nan=False) + "\n", encoding="utf-8")
    summary = results["summary"]
    print(json.dumps(summary, indent=2))
    if summary["numeric_or_recommendation_failures"] or summary["false_acceptance"]:
        failed = [item["name"] for item in results["cases"] if not item["core_correct"]]
        raise SystemExit("Boundary evaluation failed: " + ", ".join(failed))


if __name__ == "__main__":
    main()
