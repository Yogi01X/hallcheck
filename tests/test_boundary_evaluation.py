import importlib.util
from pathlib import Path


def test_70_case_boundary_evaluation_has_no_false_acceptance():
    path = Path(__file__).resolve().parents[1] / "evaluation" / "run_boundary_evaluation.py"
    spec = importlib.util.spec_from_file_location("hallcheck_boundary_evaluation", path)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    results = module.evaluate()
    summary = results["summary"]
    assert summary["total"] == 70
    assert summary["core_correct"] == 70
    assert summary["false_acceptance"] == 0
    assert summary["false_refusal"] == 0
