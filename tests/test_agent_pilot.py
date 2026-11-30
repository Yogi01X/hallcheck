import importlib.util
from pathlib import Path


def test_repeated_agent_pilot_replay():
    path = Path(__file__).resolve().parents[1] / "evaluation" / "score_agent_pilot.py"
    spec = importlib.util.spec_from_file_location("hallcheck_agent_pilot", path)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    results = module.evaluate()
    assert results["protocol"]["tasks"] == 24
    assert results["protocol"]["repeats_per_arm"] == 3
    assert results["arms"]["hallcheck"]["core_correct"] == 72
    assert all(summary["false_acceptance"] == 0 for summary in results["arms"].values())
    assert all(item["contains_zero"] for item in results["paired_comparisons"])
