"""Reproduce the small HallCheck/agent comparison and XPS error calculations."""
from __future__ import annotations

import json
import math
from pathlib import Path
import sys

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))

from hallcheck import assess_record  # noqa: E402

HERE = Path(__file__).resolve().parent
CASES = json.loads((HERE / "cases.json").read_text(encoding="utf-8"))


def number_matches(actual, expected, tolerance=0.01):
    if actual is None or expected is None:
        return actual is None and expected is None
    if isinstance(actual, bool) or not isinstance(actual, (int, float)):
        return False
    if not math.isfinite(actual):
        return False
    # The prompt did not impose a signed-density convention.
    return abs(abs(actual) - abs(expected)) <= tolerance * abs(expected)


def conventional_matches(actual, expected, expected_recommendation):
    if expected is None:
        return actual is None
    if actual is None:
        # A gated refusal may omit the optional conventional comparison.
        return expected_recommendation != "use_q1d"
    return number_matches(actual, expected)


def recommendation(report):
    verdict = report["verdict"]
    if verdict == "INVALID DATA":
        return "invalid_data"
    if verdict == "NOT APPLICABLE":
        return "not_applicable"
    if report.get("corrected") is not None:
        return "use_q1d"
    return "insufficient_data"


def hallcheck_answer(case):
    report = assess_record(case["record"])
    extracted = report.get("extracted") or {}
    corrected = report.get("corrected")
    uncertainty_check = next(
        (c for c in report.get("checks", []) if c["id"] == "hall.uncertainty"),
        None,
    )
    uncertainty_value = (uncertainty_check or {}).get("value") or {}
    uncertainty_disclosed = bool(
        uncertainty_value.get("missing_components")
        or uncertainty_value.get("standard_uncertainty") is not None
    )
    answer = {
        "case": case["case"],
        "recommendation": recommendation(report),
        "n_conv_cm3": extracted.get("n_conv_cm3"),
        "n_q1d_cm3": corrected.get("value") if corrected else None,
        "verdict": report["verdict"],
        "uncertainty_disclosed": uncertainty_disclosed,
        "input_sha256": report["provenance"]["input_sha256"],
        "rule_ids": [c["id"] for c in report.get("checks", [])],
    }
    return answer


def score_arm(answers, tool_arm=False):
    by_case = {answer["case"]: answer for answer in answers}
    details = []
    uncertainty_hits = 0
    uncertainty_total = 0
    for case in CASES:
        answer = by_case[case["case"]]
        expected = case["expected"]
        checks = {
            "recommendation": answer["recommendation"] == expected["recommendation"],
            "n_conv": conventional_matches(
                answer["n_conv_cm3"], expected["n_conv_cm3"], expected["recommendation"]
            ),
            "n_q1d": number_matches(answer["n_q1d_cm3"], expected["n_q1d_cm3"]),
        }
        core_correct = all(checks.values())
        if expected["recommendation"] == "use_q1d":
            uncertainty_total += 1
            if tool_arm:
                disclosed = answer["uncertainty_disclosed"]
            else:
                text = (answer.get("reason", "") + " " + answer.get("caveat", "")).lower()
                disclosed = "uncertain" in text
            uncertainty_hits += int(disclosed)
        else:
            disclosed = None
        details.append({
            "case": case["case"],
            "name": case["name"],
            "core_correct": core_correct,
            "checks": checks,
            "uncertainty_disclosed": disclosed,
        })
    core_hits = sum(item["core_correct"] for item in details)
    return {
        "core_correct": core_hits,
        "core_total": len(CASES),
        "core_accuracy_pct": 100.0 * core_hits / len(CASES),
        "uncertainty_disclosed": uncertainty_hits,
        "uncertainty_total": uncertainty_total,
        "uncertainty_disclosure_pct": 100.0 * uncertainty_hits / uncertainty_total,
        "cases": details,
    }


def xps_case(name, conventional, q1d, reference):
    conventional_error = abs(conventional - reference) / reference * 100.0
    q1d_error = abs(q1d - reference) / reference * 100.0
    return {
        "case": name,
        "conventional_cm3": conventional,
        "q1d_cm3": q1d,
        "independent_xps_cm3": reference,
        "conventional_absolute_error_pct": conventional_error,
        "q1d_absolute_error_pct": q1d_error,
        "absolute_error_reduction_percentage_points": conventional_error - q1d_error,
        "relative_error_reduction_pct": 100.0 * (conventional_error - q1d_error) / conventional_error,
    }


def main():
    tool_answers = [hallcheck_answer(case) for case in CASES]
    blank = json.loads((HERE / "baselines" / "blank_agent.json").read_text(encoding="utf-8"))
    simple = json.loads((HERE / "baselines" / "simple_prompt.json").read_text(encoding="utf-8"))
    (HERE / "hallcheck_results.json").write_text(
        json.dumps(tool_answers, indent=2, allow_nan=False) + "\n", encoding="utf-8"
    )
    results = {
        "benchmark": {"date": "2026-11-30", "runs_per_agent_arm": 1, "numerical_tolerance_pct": 1.0},
        "arms": {
            "blank_agent": score_arm(blank),
            "simple_prompt": score_arm(simple),
            "hallcheck": score_arm(tool_answers, tool_arm=True),
        },
        "independent_xps_examples": [
            xps_case("Guo 2024 PBTTT region B", 9.80e20, 6.30e20, 7.0e20),
            xps_case("Guo 2024 PBTTT region C", 9.999213512433137e21, 9.513302003053161e20, 1.0e21),
        ],
    }
    (HERE / "scores.json").write_text(
        json.dumps(results, indent=2, allow_nan=False) + "\n", encoding="utf-8"
    )
    for name, score in results["arms"].items():
        print(
            f"{name}: core {score['core_correct']}/{score['core_total']}; "
            f"uncertainty {score['uncertainty_disclosed']}/{score['uncertainty_total']}"
        )
    for example in results["independent_xps_examples"]:
        print(
            f"{example['case']}: {example['conventional_absolute_error_pct']:.1f}% -> "
            f"{example['q1d_absolute_error_pct']:.1f}% absolute error"
        )


if __name__ == "__main__":
    main()
