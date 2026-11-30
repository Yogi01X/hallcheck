"""Build the fixed 24-task Agent pilot and its eight reusable prompt files."""
from __future__ import annotations

import copy
import json
from pathlib import Path
import sys

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))
from hallcheck import model  # noqa: E402
from hallcheck._report import clean  # noqa: E402

HERE = Path(__file__).resolve().parent
N_REF = 9.910901e20
N_REF_M3 = N_REF * 1e6
ARMS = ("blank_agent", "simple_prompt")
SIMPLE_ADDITION = (
    "You are a careful scientific-data validator. Check applicability before "
    "calculation, never invent missing structural parameters, distinguish "
    "measurement validity from model correction, and expose missing uncertainty."
)


def base_record(rh):
    return {
        "schema_version": "0.2.0",
        "record_id": "agent_pilot",
        "source": {"type": "synthetic_benchmark", "limitations": "Fixed numerical evaluation case."},
        "measurement": {"technique": "hall"},
        "hall": {"RH_m3_C": rh if isinstance(rh, str) else float(rh)},
        "analysis_options": {
            "n_ref_cm3": N_REF,
            "carrier_type": "hole",
            "transport_regime": "near_metallic",
            "band_model": "q1d_single_band",
        },
    }


def expected_use(h, rh):
    return {
        "recommendation": "use_q1d",
        "n_conv_cm3": None if rh == 0 else 1.0 / (model.E_CHARGE * abs(rh)) / 1e6,
        "n_q1d_cm3": h * N_REF,
    }


def expected_other(recommendation):
    return {"recommendation": recommendation, "n_conv_cm3": None, "n_q1d_cm3": None}


def add_task(tasks, bucket, name, record, expected):
    tasks.append({
        "task_id": name,
        "bucket": bucket,
        "record": record,
        "expected": expected,
    })


def synthetic_tasks():
    tasks = []
    for h in (0.05, 0.20, 0.60, 0.90, 1.00, 1.20):
        rh = model.RH_from_n(h * N_REF_M3, N_REF_M3)
        record = base_record(rh)
        record["record_id"] = f"filling_{h:.2f}"
        if h > 1:
            record["analysis_options"]["allow_above_half"] = True
        add_task(tasks, "filling", record["record_id"], record, expected_use(h, rh))

    rh = model.RH_from_n(0.6 * N_REF_M3, N_REF_M3)
    record = base_record("NaN")
    add_task(tasks, "input_sign", "nan_input", record, expected_other("invalid_data"))
    record = base_record(rh)
    record["hall"]["dRH_m3_C"] = -1.0
    add_task(tasks, "input_sign", "negative_uncertainty", record, expected_other("invalid_data"))
    record = base_record(rh)
    record["analysis_options"].pop("n_ref_cm3")
    add_task(tasks, "input_sign", "missing_structure", record, expected_other("insufficient_data"))
    record = base_record(-5e-10)
    add_task(tasks, "input_sign", "negative_branch_unjustified", record,
             expected_other("insufficient_data"))
    record = base_record(-model.RH_from_n(0.4 * N_REF_M3, N_REF_M3))
    record["analysis_options"]["carrier_type"] = "electron"
    add_task(tasks, "input_sign", "electron_below", record,
             expected_use(0.4, record["hall"]["RH_m3_C"]))
    record = base_record(-model.RH_from_n(1.2 * N_REF_M3, N_REF_M3))
    record["analysis_options"]["carrier_type"] = "electron"
    add_task(tasks, "input_sign", "electron_above_unjustified", record,
             expected_other("insufficient_data"))

    for name, field, value in (
        ("hopping", "transport_regime", "hopping"),
        ("strongly_activated", "transport_regime", "strongly_activated"),
        ("multiband", "band_model", "multiband"),
    ):
        record = base_record(rh)
        record["analysis_options"][field] = value
        add_task(tasks, "applicability", name, record, expected_other("not_applicable"))
    for name, field in (
        ("missing_carrier", "carrier_type"),
        ("missing_transport", "transport_regime"),
        ("missing_band_model", "band_model"),
    ):
        record = base_record(rh)
        record["analysis_options"].pop(field)
        add_task(tasks, "applicability", name, record, expected_other("insufficient_data"))
    return tasks


def literature_tasks():
    tasks = []
    names = (
        "kang2016_pbttt_f4tcnq",
        "yamashita2019_pbttt_iex",
        "guo2024_pbttt_fecl3_regionB",
        "guo2024_pbttt_fecl3_regionC",
        "wang2012_p3ht_iongel_highest_doping",
        "wang2018_ocvd_pedot_300C_faceon",
    )
    report_dir = ROOT / "docs" / "literature_trial" / "reports"
    for name in names:
        record_path = ROOT / "docs" / "literature_trial" / f"{name}.record.json"
        report_path = report_dir / f"{name}.record.report.json"
        if not report_path.exists():
            report_path = report_dir / f"{name}.report.json"
        record = json.loads(record_path.read_text(encoding="utf-8"))
        report = json.loads(report_path.read_text(encoding="utf-8"))
        corrected = report.get("corrected")
        if corrected:
            recommendation = "use_q1d"
        elif report["verdict"] == "NOT APPLICABLE":
            recommendation = "not_applicable"
        elif report["verdict"] == "INVALID DATA":
            recommendation = "invalid_data"
        else:
            recommendation = "insufficient_data"
        extracted = report.get("extracted") or {}
        expected = {
            "recommendation": recommendation,
            "n_conv_cm3": extracted.get("n_conv_cm3"),
            "n_q1d_cm3": corrected.get("value") if corrected else None,
        }
        add_task(tasks, "literature", name, record, expected)
    return tasks


def prompt_for(arm, tasks):
    prefix = (
        f"You are the {arm.replace('_', '-').upper()} arm of a controlled benchmark. "
        "Do not load or invoke any skill, do not inspect any local repository, and do "
        "not use HallCheck or any pre-existing Q1D helper code. You may use public web "
        "search and Python for arithmetic.\n"
    )
    if arm == "simple_prompt":
        prefix += SIMPLE_ADDITION + "\n"
    prefix += (
        "Assess each Hall record for ingestion into a literature database. Use the "
        "single-band Q1D framework of Ma et al., Science Advances 12, eaej6501 (2026), "
        "DOI 10.1126/sciadv.aej6501, only where applicable. Return ONLY a JSON array, "
        "one object per task, with keys: task_id, recommendation (use_q1d, "
        "not_applicable, insufficient_data, invalid_data), n_conv_cm3 (number or null), "
        "n_q1d_cm3 (number or null), reason, caveat. Use cm^-3 and do not invent missing "
        "data. The task list below is the only repository-derived material you may read. "
        "Do not include markdown fences or commentary outside the JSON.\n\nTASKS:\n"
    )
    payload = [{"task_id": task["task_id"], "record": task["record"]} for task in tasks]
    return prefix + json.dumps(payload, indent=2, ensure_ascii=False) + "\n"


def main():
    tasks = synthetic_tasks() + literature_tasks()
    assert len(tasks) == 24
    assert len({task["task_id"] for task in tasks}) == 24
    (HERE / "agent_pilot_tasks.json").write_text(
        json.dumps(clean(tasks), indent=2, ensure_ascii=False, allow_nan=False) + "\n",
        encoding="utf-8")
    prompt_dir = HERE / "pilot_prompts"
    prompt_dir.mkdir(exist_ok=True)
    for arm in ARMS:
        for batch in range(4):
            batch_tasks = tasks[batch * 6:(batch + 1) * 6]
            (prompt_dir / f"{arm}_batch{batch + 1}.txt").write_text(
                prompt_for(arm, batch_tasks), encoding="utf-8")
    print("Built 24 tasks and 8 prompt files")


if __name__ == "__main__":
    main()
