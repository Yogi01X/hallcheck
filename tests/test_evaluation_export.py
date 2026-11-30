import csv
import importlib.util
import json
from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]


def _exporter():
    path = ROOT / "evaluation" / "export_run_records.py"
    spec = importlib.util.spec_from_file_location("hallcheck_run_record_export", path)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


def test_run_record_export_uses_only_stored_runs(tmp_path):
    exporter = _exporter()
    rows = exporter.build_rows()
    scores = json.loads((ROOT / "evaluation" / "scores.json").read_text(encoding="utf-8"))

    assert len(rows) == 3
    assert {row["arm"] for row in rows} == set(scores["arms"])
    for row in rows:
        stored = scores["arms"][row["arm"]]
        assert row["protocol_status"] == "retrospective"
        assert row["repeat"] == 1
        assert row["core_correct"] == stored["core_correct"]
        assert row["case_total"] == stored["core_total"] == 7
        assert (row["unsupported_corrections"], row["correction_ineligible_total"]) == (0, 4)
        for field in ("model_id", "runtime_s", "total_tokens", "human_correction_time_s"):
            assert row[field] == ""

    output = tmp_path / "runs.csv"
    exporter.write_csv(output, rows)
    assert output.read_text(encoding="utf-8") == (
        ROOT / "evaluation" / "run_records.csv"
    ).read_text(encoding="utf-8")
    with output.open(encoding="utf-8", newline="") as handle:
        reader = csv.DictReader(handle)
        assert reader.fieldnames == exporter.FIELDNAMES
        assert len(list(reader)) == 3
    with (ROOT / "evaluation" / "run_record_template.csv").open(
        encoding="utf-8", newline=""
    ) as handle:
        reader = csv.reader(handle)
        assert next(reader) == exporter.FIELDNAMES
        assert list(reader) == []
