"""Export run-level CSV from the stored retrospective evaluation artifacts.

This script reads existing answers and scores; it never invokes a model or the
HallCheck scientific algorithms. Unknown provenance and resource fields remain
blank rather than being inferred or set to zero.
"""
from __future__ import annotations

import argparse
import csv
import hashlib
import json
from pathlib import Path

HERE = Path(__file__).resolve().parent
ARM_OUTPUTS = {
    "blank_agent": "baselines/blank_agent.json",
    "simple_prompt": "baselines/simple_prompt.json",
    "hallcheck": "hallcheck_results.json",
}
FIELDNAMES = [
    "protocol_status", "preregistration_id", "run_id", "evaluation_date",
    "task_set_path", "task_set_sha256", "arm", "repeat", "model_provider",
    "model_id", "model_snapshot", "sampling_seed", "temperature", "top_p",
    "tool_name", "tool_version", "tool_commit", "environment", "prompt_sha256",
    "output_path", "output_sha256", "started_at_utc", "ended_at_utc",
    "case_total", "core_correct", "core_accuracy_pct", "uncertainty_disclosed",
    "uncertainty_total", "uncertainty_disclosure_pct", "unsupported_corrections",
    "correction_ineligible_total", "unsupported_correction_rate_pct", "runtime_s",
    "input_tokens", "output_tokens", "total_tokens", "human_correction_time_s",
    "scorer_path", "notes",
]


def load_json(path):
    return json.loads(path.read_text(encoding="utf-8"))


def sha256(path):
    """Hash logical UTF-8 text with LF normalization across checkout platforms."""
    text = path.read_text(encoding="utf-8-sig")
    normalized = text.replace("\r\n", "\n").replace("\r", "\n")
    return hashlib.sha256(normalized.encode("utf-8")).hexdigest()


def unsupported_correction_counts(answers, cases):
    """Count Q1D corrections on cases preregistered as correction-ineligible."""
    by_case = {answer["case"]: answer for answer in answers}
    if len(by_case) != len(answers):
        raise ValueError("Duplicate case IDs in stored answers")
    ineligible = [case for case in cases if case["expected"]["recommendation"] != "use_q1d"]
    missing = [case["case"] for case in ineligible if case["case"] not in by_case]
    if missing:
        raise ValueError(f"Missing stored answers for cases: {missing}")
    count = sum(
        by_case[case["case"]]["recommendation"] == "use_q1d"
        or by_case[case["case"]].get("n_q1d_cm3") is not None
        for case in ineligible
    )
    return count, len(ineligible)


def build_rows(root=HERE):
    """Build one row for each completed run represented by stored artifacts."""
    scores = load_json(root / "scores.json")
    cases = load_json(root / "cases.json")
    benchmark = scores["benchmark"]
    if benchmark["runs_per_agent_arm"] != 1:
        raise ValueError("This exporter only describes the stored single-run evaluation")
    date = benchmark["date"]
    rows = []
    for arm, output_name in ARM_OUTPUTS.items():
        output_path = root / output_name
        answers = load_json(output_path)
        score = scores["arms"][arm]
        unsupported, ineligible = unsupported_correction_counts(answers, cases)
        row = {field: "" for field in FIELDNAMES}
        row.update({
            "protocol_status": "retrospective",
            "run_id": f"{date}:{arm}:1",
            "evaluation_date": date,
            "task_set_path": "evaluation/cases.json",
            "task_set_sha256": sha256(root / "cases.json"),
            "arm": arm,
            "repeat": 1,
            "output_path": f"evaluation/{output_name}",
            "output_sha256": sha256(output_path),
            "case_total": score["core_total"],
            "core_correct": score["core_correct"],
            "core_accuracy_pct": score["core_accuracy_pct"],
            "uncertainty_disclosed": score["uncertainty_disclosed"],
            "uncertainty_total": score["uncertainty_total"],
            "uncertainty_disclosure_pct": score["uncertainty_disclosure_pct"],
            "unsupported_corrections": unsupported,
            "correction_ineligible_total": ineligible,
            "unsupported_correction_rate_pct": 100.0 * unsupported / ineligible,
            "scorer_path": "evaluation/run_evaluation.py",
        })
        rows.append(row)
    return rows


def write_csv(path, rows):
    with path.open("w", encoding="utf-8", newline="") as handle:
        writer = csv.DictWriter(handle, fieldnames=FIELDNAMES, lineterminator="\n")
        writer.writeheader()
        writer.writerows(rows)


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--output", type=Path, default=HERE / "run_records.csv")
    args = parser.parse_args(argv)
    rows = build_rows()
    write_csv(args.output, rows)
    print(f"Exported {len(rows)} stored retrospective runs to {args.output}")


if __name__ == "__main__":
    main()
