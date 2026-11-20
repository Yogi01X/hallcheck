# -*- coding: utf-8 -*-
"""Tests for hallcheck (pytest-compatible, also runnable directly:
python test_hall.py)."""

from __future__ import annotations

import sys
from pathlib import Path

import os
if not os.environ.get("OECHECK_TEST_INSTALLED"):
    sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))
from hallcheck import (assess, site_density, n_q1d, RH_from_n,  # noqa: E402
                       model, assess_record)
from hallcheck.selfcheck import run_checks  # noqa: E402


def test_selfcheck_all_pass():
    results = run_checks()
    failed = [r["name"] for r in results if not r["passed"]]
    assert not failed, f"selfcheck failed: {failed}"


def test_low_filling_ok():
    n_ref = site_density(13.5, 3.7, 20.2)
    # h = 0.1 -> f ~ 0.99, over ~ 1.01: low-filling OK branch
    r = assess(RH_from_n(0.1 * n_ref, n_ref), n_ref)
    assert r["flags"][0][0] == "OK"


def test_sign_change_requires_branch_justification():
    n_ref = site_density(13.5, 3.7, 20.2)
    r = assess(-5e-10, n_ref)
    assert any(sev == "WARN" for sev, _ in r["flags"])
    assert r["overestimation"] != r["overestimation"]  # NaN


def test_above_physical_limit_fails():
    n_ref = site_density(13.5, 3.7, 20.2)
    # R_H so small that 1/(qRH) exceeds the site density -> FAIL
    r = assess(1e-11, n_ref)
    assert any(sev == "FAIL" for sev, _ in r["flags"])


def test_round_trip():
    n_ref = site_density(13.5, 3.7, 20.2)
    n = 0.6 * n_ref
    assert abs(n_q1d(RH_from_n(n, n_ref), n_ref) - n) / n < 1e-12


def test_record_api_corrected_envelope():
    record = {
        "record_id": "paper_M1perp",
        "source": {"doi": "10.1126/sciadv.aej6501", "year": 2026},
        "material": {"name": "PBTTT"},
        "measurement": {"technique": "hall", "temperature_K": 295},
        "reported": {"quantity": "carrier_density", "value_cm3": 1.88e21,
                     "method": "conventional_RH"},
        "hall": {"RH_m3_C": 5.32e-9, "dRH_m3_C": 1.5e-10,
                 "sigma_S_cm": 300.0},
        "analysis_options": {"material_preset": "PBTTT", "carrier_type": "hole",
                             "transport_regime": "near_metallic", "band_model": "q1d_single_band"},
    }
    report = assess_record(record)
    assert report["package"]["name"] == "hallcheck"
    # Method disagreement is conditional; it does not invalidate the measurement.
    assert report["verdict"] == "CAUTION"
    assert report["corrected"]["unit"] == "cm^-3"
    assert report["corrected"]["method"] == "Q1D_inversion"
    assert 6.4e20 < report["corrected"]["value"] < 7.2e20
    assert all(c["flag"] in ("OK", "NOTE", "WARN", "FAIL")
               for c in report["checks"])


def test_record_api_missing_inputs_note():
    report = assess_record({"record_id": "empty"})
    assert report["verdict"] == "INSUFFICIENT DATA"
    assert report["corrected"] is None


if __name__ == "__main__":
    fns = [v for k, v in sorted(globals().items()) if k.startswith("test_")]
    failed = 0
    for fn in fns:
        try:
            fn()
            print(f"[PASS] {fn.__name__}")
        except AssertionError as exc:
            failed += 1
            print(f"[FAIL] {fn.__name__}: {exc}")
    sys.exit(1 if failed else 0)
