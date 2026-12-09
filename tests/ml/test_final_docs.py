"""Final documentation (task M14): numbers of file 03 and the Methodology page."""

from __future__ import annotations

import json
import re
import sys
from pathlib import Path

import pytest

from kpr.scores import final_numbers as FN

REPO = Path(__file__).resolve().parents[2]
APP_DIR = REPO / "app"
sys.path.insert(0, str(APP_DIR))

import final_docs as D  # noqa: E402

DOC_03 = REPO / "docs" / "final" / "03_feature_interpretation.md"
ML_JSON = REPO / "docs" / "final" / "numbers" / "ml.json"


def test_fill_marks_what_is_missing():
    text, missing = D.fill("{{a}} of {{b}} ({{ c }}), {{gone}}", {"a": 1284, "b": 0.0054,
                                                                  "c": "ok", "gone": None})
    assert text == f"1,284 of 0.0054 (ok), {D.TODO}" and missing == 1
    assert D.fmt_value(2.95) == "2.95" and D.fmt_value(64.0) == "64"
    assert D.fmt_value(["x", "y"]) == "x, y" and D.fmt_value(12345.6) == "12,346"


def test_missing_or_broken_files_never_crash(tmp_path):
    assert D.load_doc("03_feature_interpretation.md", "ml", tmp_path) == (None, 0)
    (tmp_path / "numbers").mkdir()
    (tmp_path / "numbers" / "ml.json").write_text("{not json")
    (tmp_path / "x.md").write_text("> Owner: ml\n# T\n{{n}} rows\n## Numbers to produce\n{{n}}")
    text, missing = D.load_doc("x.md", "ml", tmp_path)
    assert D.load_numbers("ml", tmp_path) == {}
    assert text == f"### T\n{D.TODO} rows\n" and missing == 1  # owner note, recipe dropped


def test_placebo_reading_follows_the_verdicts():
    numbers = {}
    for key, gap, lo in (("random_dates", 0.12, 0.04), ("unrelated_people", 0.07, -0.04)):
        numbers.update({f"placebo_{key}_real": 0.85, f"placebo_{key}_mean": 0.85 - gap,
                        f"placebo_{key}_gap": gap, f"placebo_{key}_lo": lo,
                        f"placebo_{key}_hi": 0.2, f"placebo_{key}_p": 0.01,
                        f"placebo_{key}_verdict": "clear: real shocks move the stock more"
                        if lo > 0 else "not distinguishable"})
    rows = D.placebo_rows(numbers)
    assert [r["Compared with"] for r in rows] == ["Random dates", "Celebrities"]
    reading = D.placebo_reading(rows)
    assert "more than random dates" in reading
    assert "not distinguishable from celebrities" in reading


def test_published_numbers_fill_every_placeholder_of_file_03():
    numbers = json.loads(ML_JSON.read_text(encoding="utf-8"))
    used = set(re.findall(r"\{\{\s*(\w+)\s*\}\}", DOC_03.read_text(encoding="utf-8")))
    assert used <= set(numbers), sorted(used - set(numbers))
    assert numbers["undocumented_features"] == []  # every final-model variable has a line
    assert numbers["n_tone_events"] == 0  # S-/S+ not estimable: said, not hidden
    assert not any("test" in k for k in numbers)  # nothing from the test split before M12
    text, missing = D.load_doc(DOC_03.name, "ml")
    assert missing == 0 and "{{" not in text


def test_published_placebos_say_celebrities_are_not_distinguishable():
    numbers = json.loads(ML_JSON.read_text(encoding="utf-8"))
    rows = {r["Compared with"]: r for r in D.placebo_rows(numbers)}
    assert set(rows) == {"Random dates", "Wrong company", "Celebrities"}
    for label, row in rows.items():
        lo = float(row["95% interval"].split(" to ")[0])
        assert row["Reading"].startswith("clear") == (lo > 0), label


def test_numbers_on_fixtures(monkeypatch):
    monkeypatch.setenv("KPR_USE_FIXTURES", "1")
    from kpr.models.baselines import load_features
    from kpr.models.cv import load_ml_params
    from kpr.utils.io import read_table

    events = read_table("events")
    numbers = FN.build_numbers(events, load_features(events), read_table("mandates"),
                               read_table("scores"), load_ml_params(),
                               DOC_03.read_text(encoding="utf-8"))
    assert numbers["n_train_events"] > 0 and numbers["undocumented_features"] == []
    assert numbers["coef_vol_20d"] and numbers["sector_table"].startswith("| Sector dummy")
    assert "placebo_random_dates_gap" not in numbers  # no quant table on fixtures
    json.dumps(numbers, allow_nan=False)


def test_fixture_run_needs_an_explicit_output(monkeypatch):
    monkeypatch.setenv("KPR_USE_FIXTURES", "1")
    monkeypatch.delenv("KPR_DATA_DIR", raising=False)
    assert FN.main([]) == 2


def test_methodology_page_renders_docs_and_placebos():
    from streamlit.testing.v1 import AppTest

    at = AppTest.from_file(str(APP_DIR / "pages" / "7_Methodology.py"),
                           default_timeout=60).run()
    assert not at.exception, [e.value for e in at.exception]
    assert len(at.tabs) == 3
    texts = " ".join(m.value for m in at.markdown)
    assert "What each variable tells us" in texts
    assert "not estimable" in texts.lower()
    assert len(at.dataframe) == 1  # the placebo table
    assert any("not distinguishable from celebrities" in c.value for c in at.caption)


@pytest.mark.parametrize("word", ["at risk", "ranking of the most"])
def test_no_person_risk_wording(word):
    text = DOC_03.read_text(encoding="utf-8").lower()
    assert word not in text
