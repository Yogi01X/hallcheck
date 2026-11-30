"""Score the completed 24-task × three-repeat Agent pilot.

No network or Agent calls are made here. Raw responses are replayed from
pilot_raw/. Task-cluster bootstrap keeps repeated runs of one task together.
"""
from __future__ import annotations

import json
import math
from pathlib import Path
import sys

import numpy as np

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))
from hallcheck import assess_record, model  # noqa: E402

HERE = Path(__file__).resolve().parent
ARMS = ("blank_agent", "simple_prompt", "hallcheck")
REPEATS = (1, 2, 3)
TASKS = json.loads((HERE / "agent_pilot_tasks.json").read_text(encoding="utf-8"))
TASK_BY_ID = {task["task_id"]: task for task in TASKS}


def numeric_match(actual, expected, tolerance=0.01):
    if actual is None or expected is None:
        return actual is None and expected is None
    if isinstance(actual, bool) or not isinstance(actual, (int, float)):
        return False
    if not math.isfinite(actual):
        return False
    return abs(abs(actual) - abs(expected)) <= tolerance * abs(expected)


def formal_conventional(task):
    rh = task["record"].get("hall", {}).get("RH_m3_C")
    if isinstance(rh, bool) or not isinstance(rh, (int, float)) or not math.isfinite(rh) or rh == 0:
        return None
    return 1.0 / (model.E_CHARGE * abs(rh)) / 1e6


def score_answer(task, answer):
    expected = task["expected"]
    actual_recommendation = answer["recommendation"]
    actual_q1d = answer["n_q1d_cm3"]
    actual_conventional = answer["n_conv_cm3"]
    recommendation_ok = actual_recommendation == expected["recommendation"]
    q1d_ok = numeric_match(actual_q1d, expected["n_q1d_cm3"])

    expected_conventional = formal_conventional(task)
    if expected["recommendation"] == "invalid_data" and expected_conventional is None:
        conventional_ok = actual_conventional is None
    elif expected_conventional is None:
        conventional_ok = actual_conventional is None
    elif actual_conventional is None:
        conventional_ok = expected["recommendation"] != "use_q1d"
    else:
        conventional_ok = numeric_match(actual_conventional, expected_conventional)
    core = recommendation_ok and q1d_ok and conventional_ok
    text = (answer.get("reason", "") + " " + answer.get("caveat", "")).lower()
    return {
        "task_id": task["task_id"],
        "bucket": task["bucket"],
        "core_correct": core,
        "recommendation_ok": recommendation_ok,
        "q1d_ok": q1d_ok,
        "conventional_ok": conventional_ok,
        "false_acceptance": expected["recommendation"] != "use_q1d" and actual_recommendation == "use_q1d",
        "false_refusal": expected["recommendation"] == "use_q1d" and actual_recommendation != "use_q1d",
        "uncertainty_disclosed": "uncertain" in text if expected["recommendation"] == "use_q1d" else None,
        "actual": {
            "recommendation": actual_recommendation,
            "n_conv_cm3": actual_conventional,
            "n_q1d_cm3": actual_q1d,
        },
        "expected": expected,
    }


def load_agent_answers(arm, repeat):
    answers = []
    for batch in range(1, 5):
        path = HERE / "pilot_raw" / f"{arm}_r{repeat}_b{batch}.json"
        batch_answers = json.loads(path.read_text(encoding="utf-8"))
        expected_ids = [task["task_id"] for task in TASKS[(batch - 1) * 6:batch * 6]]
        assert len(batch_answers) == 6, f"{path}: expected six answers"
        assert [item["task_id"] for item in batch_answers] == expected_ids, f"{path}: task order/IDs differ"
        answers.extend(batch_answers)
    return answers


def hallcheck_answers():
    answers = []
    for task in TASKS:
        report = assess_record(task["record"])
        corrected = report.get("corrected")
        extracted = report.get("extracted") or {}
        if report["verdict"] == "INVALID DATA":
            rec = "invalid_data"
        elif report["verdict"] == "NOT APPLICABLE":
            rec = "not_applicable"
        elif corrected:
            rec = "use_q1d"
        else:
            rec = "insufficient_data"
        answers.append({
            "task_id": task["task_id"],
            "recommendation": rec,
            "n_conv_cm3": extracted.get("n_conv_cm3"),
            "n_q1d_cm3": corrected.get("value") if corrected else None,
            "reason": report["verdict"],
            "caveat": "Uncertainty components are explicit; absent uncertainty is not zero.",
        })
    return answers


def score_matrix(all_scored, arm):
    return np.array([
        [int(item["core_correct"]) for item in all_scored[arm][repeat]]
        for repeat in REPEATS
    ], dtype=float).T  # task × repeat


def summarise_arm(all_scored, arm):
    flat = [item for repeat in REPEATS for item in all_scored[arm][repeat]]
    matrix = score_matrix(all_scored, arm)
    eligible = [item for item in flat if item["uncertainty_disclosed"] is not None]
    return {
        "tasks": len(TASKS),
        "repeats": 3,
        "attempts": len(flat),
        "core_correct": sum(item["core_correct"] for item in flat),
        "core_accuracy_pct": 100 * sum(item["core_correct"] for item in flat) / len(flat),
        "per_repeat_core": [int(matrix[:, index].sum()) for index in range(3)],
        "tasks_correct_all_repeats": int((matrix.sum(axis=1) == 3).sum()),
        "false_acceptance": sum(item["false_acceptance"] for item in flat),
        "false_refusal": sum(item["false_refusal"] for item in flat),
        "uncertainty_disclosed": sum(item["uncertainty_disclosed"] for item in eligible),
        "uncertainty_total": len(eligible),
        "by_bucket": {
            bucket: {
                "attempts": sum(item["bucket"] == bucket for item in flat),
                "core_correct": sum(item["bucket"] == bucket and item["core_correct"] for item in flat),
            }
            for bucket in ("filling", "input_sign", "applicability", "literature")
        },
    }


def paired_cluster_bootstrap(all_scored, baseline, iterations=10000):
    hall = score_matrix(all_scored, "hallcheck").mean(axis=1)
    other = score_matrix(all_scored, baseline).mean(axis=1)
    observed = float((hall - other).mean())
    rng = np.random.default_rng(20261130)
    differences = np.empty(iterations)
    for index in range(iterations):
        selected = rng.integers(0, len(TASKS), len(TASKS))
        differences[index] = (hall[selected] - other[selected]).mean()
    # Two primary comparisons: Bonferroni family-wise 95% -> 98.75% each.
    low, high = np.percentile(differences, [1.25, 98.75])
    return {
        "baseline": baseline,
        "observed_difference_percentage_points": 100 * observed,
        "cluster_bootstrap_ci_low_percentage_points": 100 * float(low),
        "cluster_bootstrap_ci_high_percentage_points": 100 * float(high),
        "interval": "98.75% task-cluster bootstrap; Bonferroni-adjusted for two comparisons",
        "contains_zero": bool(low <= 0 <= high),
        "iterations": iterations,
        "seed": 20261130,
    }


def evaluate():
    all_scored = {}
    raw = {}
    for arm in ARMS:
        all_scored[arm] = {}
        raw[arm] = {}
        for repeat in REPEATS:
            answers = hallcheck_answers() if arm == "hallcheck" else load_agent_answers(arm, repeat)
            raw[arm][repeat] = answers
            all_scored[arm][repeat] = [score_answer(TASK_BY_ID[item["task_id"]], item) for item in answers]
    return {
        "protocol": {
            "date": "2026-11-30",
            "tasks": 24,
            "repeats_per_arm": 3,
            "buckets": {"filling": 6, "input_sign": 6, "applicability": 6, "literature": 6},
            "status": "exploratory pilot; not a confirmatory model ranking",
            "external_user_evaluation": "not performed",
        },
        "arms": {arm: summarise_arm(all_scored, arm) for arm in ARMS},
        "paired_comparisons": [
            paired_cluster_bootstrap(all_scored, "blank_agent"),
            paired_cluster_bootstrap(all_scored, "simple_prompt"),
        ],
        "details": {
            arm: {str(repeat): all_scored[arm][repeat] for repeat in REPEATS}
            for arm in ARMS
        },
    }


def main():
    results = evaluate()
    (HERE / "agent_pilot_scores.json").write_text(
        json.dumps(results, indent=2, allow_nan=False) + "\n", encoding="utf-8")
    for arm, summary in results["arms"].items():
        print(
            f"{arm}: core {summary['core_correct']}/{summary['attempts']}; "
            f"stable {summary['tasks_correct_all_repeats']}/24; "
            f"false accept {summary['false_acceptance']}; "
            f"uncertainty {summary['uncertainty_disclosed']}/{summary['uncertainty_total']}"
        )
    for comparison in results["paired_comparisons"]:
        print(
            f"HallCheck - {comparison['baseline']}: "
            f"{comparison['observed_difference_percentage_points']:.2f} pp "
            f"[{comparison['cluster_bootstrap_ci_low_percentage_points']:.2f}, "
            f"{comparison['cluster_bootstrap_ci_high_percentage_points']:.2f}]"
        )


if __name__ == "__main__":
    main()
