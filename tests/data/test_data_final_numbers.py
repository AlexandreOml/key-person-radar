"""Tests of scripts/data_final_numbers.py (task D13): pure helpers and placeholder coverage."""

import importlib.util
import json
import re
from pathlib import Path

import pandas as pd

ROOT = Path(__file__).resolve().parents[2]
spec = importlib.util.spec_from_file_location("data_final_numbers",
                                              ROOT / "scripts" / "data_final_numbers.py")
F = importlib.util.module_from_spec(spec)
spec.loader.exec_module(F)

DOC = ROOT / "docs" / "final" / "01_data_collection_and_sorting.md"
NUMBERS = ROOT / "docs" / "final" / "numbers" / "data.json"


def placeholders() -> set[str]:
    return set(re.findall(r"\{\{(\w+)\}\}", DOC.read_text(encoding="utf-8")))


def test_every_placeholder_of_file_01_has_a_committed_value():
    numbers = json.loads(NUMBERS.read_text(encoding="utf-8"))
    missing = sorted(placeholders() - numbers.keys())
    assert not missing, missing
    assert all(numbers[k] is not None for k in placeholders())


def test_no_number_typed_by_hand_in_the_numbered_columns_of_the_funnel():
    funnel = [ln for ln in DOC.read_text(encoding="utf-8").splitlines()
              if re.match(r"\| \d\. ", ln)]
    assert len(funnel) == 5
    for line in funnel:
        cells = [c.strip() for c in line.strip("|").split("|")]
        assert all(c == "" or c.startswith("{{") for c in cells[2:]), line


def test_report_count_reads_the_quality_report_headings():
    text = f"## Robot spikes set to missing: 14\n- x\n## {F.EXTREME_HEADING}: 22\n"
    assert F.report_count(text, "Robot spikes set to missing") == 14
    assert F.report_count(text, F.EXTREME_HEADING) == 22
    assert F.report_count(text, "Impossible returns set to missing") is None


def test_funnel_counts_removed_people_by_region_and_exemption():
    persons = [{"person_id": "a", "company_id": "US1"}, {"person_id": "b", "company_id": "EU1"},
               {"person_id": "c", "company_id": "EU1"}, {"person_id": "a", "company_id": "US2"}]
    selection = pd.DataFrame({"person_id": ["a", "b", "c"], "selected": [True, False, True],
                              "median_views": [500.0, None, 50.0],
                              "reason": [None, "views", "exempt (views filter)"]})
    params = {"selection": {"min_trends_ratio": 0.1, "use_trends_filter": False,
                            "min_median_daily_views": 200, "min_usable_shocks": 8}}
    events = pd.DataFrame({"person_id": ["a"] * 9 + ["c"], "excluded": [False] * 10})
    out = F.funnel_numbers(persons, selection, {"US1": "US", "US2": "US", "EU1": "EU"},
                           params, events)
    assert out["n_candidate_persons"] == 3 and out["n_candidate_mandates"] == 4
    assert out["n_removed_views"] == 1 and out["n_removed_views_eu"] == 1
    assert out["n_removed_views_no_data"] == 1 and out["n_views_exempt"] == 1
    assert out["n_persons_final"] == 2 and out["param_use_trends_filter"] == "off"
    assert out["n_final_with_min_shocks"] == 1 and out["n_final_below_min_shocks"] == 1


def test_panel_numbers_share_complete_needs_tone_and_test_counts_rows_only():
    panel = pd.DataFrame({
        "person_id": ["a", "a", "b"], "company_id": ["X", "X", "Y"],
        "date": pd.to_datetime(["2023-12-29", "2024-01-02", "2024-01-02"]),
        "views": [1.0, 2.0, None], "z_wiki": [0.1, 0.2, None], "ret": [0.0, 0.01, 0.02],
        "tone_rel": [None, 0.5, None], "earnings_window": [False, True, False]})
    out = F.panel_numbers(panel)
    assert out["share_panel_complete_pct"] == 33.3
    assert out["share_panel_attention_return_pct"] == 66.7
    assert out["n_panel_rows_test"] == 2 and out["n_panel_persons_test"] == 2
    assert not any(k.startswith(("car", "score")) for k in out)
