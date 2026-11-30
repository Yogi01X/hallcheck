import importlib.util
from pathlib import Path


def _dashboard():
    path = Path(__file__).resolve().parents[1] / "examples" / "make_trial_dashboard.py"
    spec = importlib.util.spec_from_file_location("hallcheck_trial_dashboard", path)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


def test_trial_dashboard_pairs_records_by_record_id():
    rows = _dashboard().collect()
    assert rows
    assert all(record.get("record_id") == report.get("record_id")
               for _, report, record in rows)
    assert all(record.get("source")
               for rel, _, record in rows if rel.startswith("reports/"))


def test_dashboard_review_items_have_persistent_keys():
    dashboard = _dashboard()
    rel, report, record = dashboard.collect()[0]
    html = dashboard.card(rel, report, record)
    assert 'data-review-key="' in html
    assert report["record_id"] in html
