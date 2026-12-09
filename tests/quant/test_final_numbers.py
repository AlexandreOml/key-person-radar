"""Owner: quant session. Tests of kpr.validation.final_numbers (task Q13, docs/final/02)."""

import json
import re

import numpy as np
import pandas as pd
import pytest

from kpr.validation import final_numbers as F
from kpr.validation import natural_experiments as NE

FIXTURES = F.REPO_ROOT / "tests" / "fixtures"
DOC = F.REPO_ROOT / "docs" / "final" / "02_events_and_splits.md"


@pytest.fixture(scope="module")
def fx():
    return {n: pd.read_parquet(FIXTURES / f"{n}.parquet") for n in ("events", "vix")}


def _events(reasons, splits=None, signs=None):
    n = len(reasons)
    return pd.DataFrame({
        "event_id": [f"e{i}" for i in range(n)],
        "company_id": ["A"] * n,
        "date_utc": pd.Timestamp("2018-03-01"), "j0": pd.Timestamp("2018-03-01"),
        "sign": signs or ["negative"] * n,
        "car_0_2": 0.01,
        "excluded": [bool(r) for r in reasons],
        "exclusion_reason": [r or None for r in reasons],
        "split": splits or ["train"] * n,
    })


def test_funnel_counts_each_event_at_its_first_filter():
    ev = _events(["", "earnings", "earnings;extreme_market", "extreme_market",
                  "short_history", "missing_returns", "split_gap", ""])
    out = F.funnel(ev)
    assert out["n_shocks_raw"] == 8
    assert (out["n_removed_earnings"], out["n_after_earnings"]) == (2, 6)
    assert out["n_removed_company"] == 0 and out["n_after_company"] == 6
    assert (out["n_removed_market"], out["n_flagged_market"]) == (1, 2)
    assert out["n_removed_history"] == 1 and out["n_after_history"] == 4
    assert out["n_removed_returns"] == 1 and out["n_removed_gap"] == 1
    assert out["n_events_usable"] == 2
    removed = sum(out[f"n_removed_{k}"] for k, _ in F.FUNNEL)
    assert removed + out["n_events_usable"] == out["n_shocks_raw"]
    assert out["largest_filter"] == "earnings"


def test_funnel_rejects_inconsistent_tables():
    with pytest.raises(ValueError, match="outside the funnel"):
        F.funnel(_events(["typo"]))
    bad = _events(["earnings"]).assign(excluded=False)
    with pytest.raises(ValueError, match="disagree"):
        F.funnel(bad)


def test_groups_signs_and_splits():
    ev = _events(["", "", "", "earnings", ""],
                 splits=["train", "validation", "test", "train", "reserved"],
                 signs=["negative", "positive", "neutral", "negative", "negative"])
    ev["company_id"] = ["A", "B", "A", "A", "A"]
    g = F.group_sign_counts(ev, {"A": "media", "B": "control"})
    assert (g["n_media_neg"], g["n_media_neu"], g["n_media"]) == (1, 1, 2)
    assert (g["n_control_pos"], g["n_control"]) == (1, 1)
    s = F.split_numbers(ev)
    assert (s["n_train"], s["n_train_detected"], s["n_reserved"]) == (1, 2, 1)
    mix = F.sign_mix(ev)
    assert mix["share_neg_raw"] == pytest.approx(0.6) and mix["share_neg_usable"] == 0.5


def test_event_study_leaves_test_out_by_default(fx):
    ev = fx["events"]
    out = F.event_study_numbers(ev, include_test=False)
    kept = ev[~ev.excluded & ev.split.isin(["train", "validation"])]
    assert out["n_neg"] == int((kept.sign == "negative").sum())
    assert out["car_mean_neg"] == pytest.approx(kept.loc[kept.sign == "negative", "car_0_2"].mean())
    with_test = F.event_study_numbers(ev, include_test=True)
    assert with_test["n_neg"] + with_test["n_pos"] + with_test["n_neu"] > (
        out["n_neg"] + out["n_pos"] + out["n_neu"])
    assert "test" in with_test["event_study_splits"]


def test_cv_folds():
    years = [2014, 2015, 2017, 2018, 2019, 2019, 2020, 2021]
    ev = _events([""] * len(years))
    ev["j0"] = pd.to_datetime([f"{y}-06-01" for y in years])
    out = F.cv_fold_numbers(ev, F.E.load_params())
    assert out["cv_fold1_train_years"] == "2015-2017" and out["cv_fold1_val_year"] == 2018
    assert (out["n_cv_fold1_train"], out["n_cv_fold1_val"]) == (3, 1)
    assert (out["n_cv_fold2_val"], out["n_cv_fold4_train"], out["n_cv_fold4_val"]) == (2, 7, 1)


def test_comparability_uses_last_vix_before_j0():
    ev = _events(["", "", ""], splits=["train", "train", "test"],
                 signs=["negative", "positive", "negative"])
    ev["company_id"] = ["A", "B", "A"]
    ev["j0"] = pd.to_datetime(["2018-01-02", "2018-01-04", "2024-07-04"])
    vix = pd.DataFrame({"date": pd.to_datetime(["2018-01-02", "2018-01-03", "2024-07-03"]),
                        "vix": [10.0, 20.0, 30.0]})
    out = F.comparability(ev, {"A": "US", "B": "EU"}, vix)
    assert out["share_neg_train"] == 0.5 and out["share_us_train"] == 0.5
    assert out["vix_train"] == pytest.approx(15.0) and out["vix_test"] == 30.0
    assert out["share_neg_val"] is None and out["vix_val"] is None


def test_m12_run_date(tmp_path):
    assert F.m12_run_date(tmp_path) is None
    (tmp_path / "2026-12-01-scores.md").write_text("M12 not run yet", encoding="utf-8")
    assert F.m12_run_date(tmp_path) is None  # a mention is not the run
    (tmp_path / "2026-12-20-final-test.md").write_text("Task M12: test run", encoding="utf-8")
    (tmp_path / "2026-12-25-explain.md").write_text("after M12, SHAP on test", encoding="utf-8")
    assert F.m12_run_date(tmp_path) == "2026-12-20"


def _scar_summary():
    rows = []
    for placebo in F.PLACEBO_KEYS:
        for window in F.WINDOW_KEYS:
            rows.append({"placebo": placebo, "window": window, "real_mean": 0.85,
                         "placebo_mean": 0.73, "gap": 0.12, "gap_lo": 0.04, "gap_hi": 0.2,
                         "p_wilcoxon": 0.005, "n_companies": 43, "n_real": 1281})
    return pd.DataFrame(rows)


def _q9():
    variants = ("reference",) + F.Q9_VARIANTS
    return pd.DataFrame({"variant": variants, "persons": 61,
                         "spearman": np.linspace(1.0, 0.5, len(variants))})


def _h5():
    return pd.DataFrame(
        {"year": [2023, 2023], "jensen_huang": [8.5, np.nan],
         "jensen_huang_lo": [6.2, np.nan], "jensen_huang_hi": [12.3, np.nan],
         "patrick_pouyanne": [5.9, np.nan], "patrick_pouyanne_lo": [4.4, np.nan],
         "patrick_pouyanne_hi": [7.3, np.nan],
         "verdict": ["intervals overlap: no conclusion", "not estimable"]},
        index=["v_pct", "s_minus"])


def _case():
    cars = {"NVDA": {"index_id": "^SPXEW", "car_0_2": -0.094, "car_0_5": -0.135,
                     "raw_0_2": -0.107}}
    runs = [{"date": d, "j0": d, "cars": cars, "benchmarks": {"^GSPC": {"car_0_2": -0.056}}}
            for d in F.CASE_RUNS]
    windows = {"absence": {"^SPXEW": {"start": "2026-11-09", "end": "2026-11-20",
                                      "car": -0.367, "raw": -0.397}},
               "control": {"^SPXEW": {"ar": [0.007, -0.029], "car": -0.022}},
               "control_day": "2026-11-17"}
    return {"company": "NVDA", "cars": cars, "runs": runs, "windows": windows,
            "verdict": "not computed before the go for the final test run (M12)"}


def _validation():
    return {"scar": _scar_summary(), "q9_car": _q9(), "q9_scar": _q9(),
            "h2": pd.DataFrame({"n": [0]}, index=["s_minus_vs_s_plus"]), "h5": _h5(),
            "case": _case()}


def test_scar_numbers():
    out = F.scar_numbers(_scar_summary())
    assert out["scar_up_02_p"] == 0.005 and out["scar_rd_05_gap_hi"] == 0.2
    assert out["scar_n_real"] == 1281 and len(out) == 9 * 7 + 1


def test_q9_and_hypotheses_numbers():
    q9 = F.q9_numbers(_q9(), None)
    assert q9["q9_car_z_wiki_2_5"] < 1 and q9["q9_car_min"] == 0.5
    assert q9["q9_car_n_persons"] == 61 and not any(k.startswith("q9_scar") for k in q9)
    h = F.hypotheses_numbers(pd.DataFrame({"n": [0]}), _h5())
    assert h["h2_n"] == 0 and h["h5_huang_v_hi"] == 12.3
    assert h["h5_verdict"].startswith("intervals overlap") and h["h5_s_verdict"] == "not estimable"


def test_case_numbers_in_percent():
    out = F.case_numbers(_case())
    assert out["case_resign_car_0_2_pct"] == -9.4 and out["case_memo_gspc_car_0_2_pct"] == -5.6
    assert out["case_absence_car_pct"] == -36.7 and out["case_control_ar1_pct"] == -2.9
    assert F.case_numbers(None) == {} and F.case_numbers({"company": "NVDA"}) == {}


def test_test_period_stays_closed(fx, tmp_path):
    cands = NE.load_candidates()
    late = cands[pd.to_datetime(cands["date"]) >= "2024-01-01"].event_id.iloc[0]
    early = cands[pd.to_datetime(cands["date"]) < "2024-01-01"].event_id.iloc[0]
    cars = pd.DataFrame({"event_id": [late, early], "car_0_2": [0.1, -0.05],
                         "car_0_5": [0.2, -0.07]})
    out = F.compute(fx["events"], groups={}, regions={}, candidates=cands,
                    candidate_car=cars, decisions_dir=tmp_path)
    assert out["test_opened_on"] == F.PENDING and out["test_period"] == "2024-2025"
    rows = {r["event_id"]: r for r in out["natural_experiments"]}
    assert rows[late]["car_0_2"] is None and rows[late]["car_withheld"]
    assert rows[early]["car_0_2"] == -0.05 and not rows[early]["car_withheld"]
    assert out["n_natural_car_withheld"] == int((pd.to_datetime(cands["date"])
                                                 >= "2024-01-01").sum())
    assert out["event_study_splits"] == ["train", "validation"]
    after = F.compute(fx["events"], groups={}, regions={}, candidates=cands,
                      candidate_car=cars, decisions_dir=tmp_path, include_test=True)
    assert {r["event_id"]: r for r in after["natural_experiments"]}[late]["car_0_2"] == 0.1


def test_read_validation_and_display(tmp_path, monkeypatch):
    monkeypatch.delenv("KPR_USE_FIXTURES", raising=False)
    assert F.read_validation(tmp_path) == {"scar": None, "q9_car": None, "q9_scar": None,
                                           "h2": None, "h5": None, "case": None}
    _scar_summary().to_csv(tmp_path / "scar_robustness.csv", index=False)
    (tmp_path / "case_nvidia.json").write_text(json.dumps(_case()), encoding="utf-8")
    got = F.read_validation(tmp_path)
    assert len(got["scar"]) == 9 and got["case"]["company"] == "NVDA"
    assert F.display({"a": 0.123456, "b": 3, "c": "x"}) == {"a": 0.1235, "b": 3, "c": "x"}


def test_compute_covers_every_placeholder_of_file_02(fx, tmp_path):
    cands = NE.load_candidates()
    cars = pd.DataFrame({"event_id": [cands.event_id.iloc[0]], "car_0_2": [-0.05],
                         "car_0_5": [-0.07]})
    out = F.compute(fx["events"], groups={}, regions={"FAKE1": "US"}, vix=fx["vix"],
                    candidates=cands, candidate_car=cars, decisions_dir=tmp_path,
                    validation=_validation())
    json.dumps(out)
    placeholders = set(re.findall(r"\{\{(\w+)\}\}", DOC.read_text(encoding="utf-8")))
    missing = {p for p in placeholders if p not in out and not p.startswith("param_")}
    assert not missing
    assert {p for p in placeholders if p.startswith("param_")} <= set(out)
    assert out["n_natural_candidates"] == len(cands) and out["n_natural_with_car"] == 1
    assert out["natural_experiments"][0]["car_0_2"] == -0.05
    assert not any(isinstance(v, float) and np.isnan(v) for v in out.values())


def test_main(monkeypatch, tmp_path, capsys):
    monkeypatch.setenv("KPR_USE_FIXTURES", "1")
    assert F.main([]) == 0
    assert json.loads(capsys.readouterr().out)["_meta"]["fixtures"] is True
    target = tmp_path / "quant.json"
    assert F.main(["--out", str(target)]) == 0
    assert json.loads(target.read_text(encoding="utf-8"))["n_shocks_raw"] == 40
