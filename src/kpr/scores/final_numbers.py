"""Every number quoted in docs/final/03_feature_interpretation.md (task M14).

Owner: ml session. Written to docs/final/numbers/ml.json by scripts/ml_final_numbers.py.

No number of file 03 is typed by hand: each one comes from this module, which reads the
real tables (train and validation splits only, never the test split before M12):

- the final model: the |CAR| Lasso that serves V (config/params/ml.yaml, ``value``), refitted
  on the training events, coefficients in points of |CAR| per standard deviation;
- the SHAP reading of the best tree model of the same target (HGB, tuned parameters of
  processed/models/tuning.json), on the validation events;
- the stability of each variable (processed/models/selection_car_abs.csv, task M9);
- the H3 comparisons of V with and without the volatility control (quant's
  processed/validation/benchmark_h3*.csv) and the placebo comparisons of the headline
  (processed/validation/scar_robustness.csv), shown on the app's Methodology page.

Values are numbers, or short display strings when a cell needs a unit or a verdict. The
one-line findings are built by rule from the numbers, so they follow a rerun.
"""

from __future__ import annotations

import argparse
import json
import re
from pathlib import Path

import numpy as np
import pandas as pd

from kpr.build.features import family_columns
from kpr.models.baselines import load_features
from kpr.models.cv import load_ml_params, modelling_frame
from kpr.models.tune import make_model
from kpr.utils.logging import get_logger

log = get_logger(__name__)

REPO = Path(__file__).resolve().parents[3]
DOC_03 = REPO / "docs" / "final" / "03_feature_interpretation.md"
OUT = REPO / "docs" / "final" / "numbers" / "ml.json"
TARGET = "car_abs"
PLACEBO_WINDOW = "[0,2]"
PLACEBOS = {"random_dates": "random dates", "wrong_company": "wrong company",
            "unrelated_people": "celebrities"}
KEEP_FOLD_SHARE = 0.5  # a selector "keeps" a variable chosen in at least half the CV folds
_ROW = re.compile(r"^\|\s*`([^`]+)`\s*\|", re.M)


# ---- small formatters (display strings, never hand-typed numbers) ---------------------------


def _pts(value: float) -> str:
    return f"{value:+.2f} pts".replace("-", "−")


def _share(value: float) -> str:
    return f"{100 * value:.0f} %"


def _p(value: float) -> str:
    if value < 0.001:
        return "< 0.001"
    return f"{value:.3f}" if value < 0.01 else f"{value:.2f}"


def _names(items) -> str:
    items = [f"`{i}`" for i in items]
    return ", ".join(items) if items else "none"


# ---- pieces ---------------------------------------------------------------------------------


def documented_features(text: str) -> set[str]:
    """Variables that have a row in a table of file 03 (first cell in backticks)."""
    return set(_ROW.findall(text))


def final_model(train: pd.DataFrame, feat_cols: list[str], params: dict):
    """The |CAR| Lasso of V (ml.yaml ``value``), fitted on the training events."""
    return make_model(params["value"]["model"], feat_cols).set_params(
        **params["value"]["params"]).fit(train[feat_cols], train[TARGET])


def lasso_table(model, train: pd.DataFrame, feat_cols: list[str]) -> pd.DataFrame:
    """Coefficient (|CAR| points per SD) and missing share of each final-model variable."""
    coef = pd.Series(100 * model.named_steps["model"].coef_, index=feat_cols)
    missing = train[feat_cols].isna().mean()
    return pd.DataFrame({"coef": coef, "missing": missing})


def shap_table(train: pd.DataFrame, valid: pd.DataFrame, feat_cols: list[str],
               tuned: dict | None) -> pd.DataFrame:
    """Mean |SHAP| share and direction (Spearman of value vs SHAP) on the validation events."""
    from kpr.models.explain import shap_values

    tree = make_model("hgb", feat_cols)
    if tuned:
        tree.set_params(**tuned)
    tree.fit(train[feat_cols], train[TARGET])
    values = shap_values(tree, valid[feat_cols])
    share = values.abs().mean()
    share = share / share.sum() if share.sum() > 0 else share
    direction = {}
    for c in values.columns:
        x, s = valid[c], values[c]
        ok = x.notna()
        direction[c] = (x[ok].rank().corr(s[ok].rank())
                        if ok.sum() > 2 and x[ok].nunique() > 1 and s[ok].std() > 0 else np.nan)
    out = pd.DataFrame({"shap_share": share, "shap_dir": pd.Series(direction)})
    return out.reindex(feat_cols)


def kept_by_selectors(selection: pd.DataFrame | None, threshold: float,
                      no_data: set[str] = frozenset()) -> dict[str, list]:
    """Variables each selector keeps; variables with no data (tone) are left out: a selector
    can rank an empty, imputed column, which says nothing."""
    if selection is None:
        return {k: [] for k in ("filter", "wrapper", "lasso", "stability")}
    s = selection.set_index("feature") if "feature" in selection.columns else selection
    s = s[~s.index.isin(no_data)]

    def kept(col):
        return s.index[s[col] >= KEEP_FOLD_SHARE].tolist() if col in s else []

    filt = sorted(set(kept("filter_mi_fold_freq")) | set(kept("filter_mrmr_fold_freq")))
    return {"filter": filt, "wrapper": kept("wrapper_rfe_fold_freq"),
            "lasso": kept("embedded_lasso_fold_freq"),
            "stability": s.index[s["stability_freq"] >= threshold].tolist()}


def cells(feature: str, lasso: pd.DataFrame, shap: pd.DataFrame,
          stability: pd.Series | None) -> dict[str, str]:
    """The three display cells of a dictionary row: Lasso, SHAP, stability."""
    if lasso.loc[feature, "missing"] >= 1.0:
        return {"coef": "no data (tone absent)" if feature.startswith("tone")
                else "no data", "shap": "no data", "stab": "no data"}
    c = lasso.loc[feature, "coef"]
    coef = "dropped (0)" if c == 0 else _pts(c)
    share, d = shap.loc[feature, "shap_share"], shap.loc[feature, "shap_dir"]
    if pd.isna(share) or share < 0.005:
        sh = "about 0"
    else:
        way = ("higher, larger move" if d > 0.2 else "higher, smaller move" if d < -0.2
               else "no clear direction")
        sh = f"{_share(share)} · {way}"
    stab = "n/a" if stability is None or feature not in stability else _share(
        float(stability[feature]))
    return {"coef": coef, "shap": sh, "stab": stab}


def sector_table(sectors: list[str], cell: dict[str, dict]) -> str:
    rows = ["| Sector dummy | Lasso | SHAP | Stability |", "| --- | --- | --- | --- |"]
    rows += [f"| `{s}` | {cell[s]['coef']} | {cell[s]['shap']} | {cell[s]['stab']} |"
             for s in sectors]
    return "\n".join(rows)


def placebo_numbers(scar: pd.DataFrame | None) -> dict:
    out: dict = {}
    if scar is None:
        return out
    rows = scar[scar["window"] == PLACEBO_WINDOW].set_index("placebo")
    for key in PLACEBOS:
        if key not in rows.index:
            continue
        r = rows.loc[key]
        p = f"placebo_{key}"
        out.update({f"{p}_real": float(r["real_mean"]), f"{p}_mean": float(r["placebo_mean"]),
                    f"{p}_gap": float(r["gap"]), f"{p}_lo": float(r["gap_lo"]),
                    f"{p}_hi": float(r["gap_hi"]), f"{p}_p": float(r["p_wilcoxon"]),
                    f"{p}_companies": int(r["n_companies"]),
                    f"{p}_verdict": ("clear: real shocks move the stock more"
                                     if r["gap_lo"] > 0 else "not distinguishable")})
    out["placebo_window"] = "J0 to J+2"
    return out


def h3_numbers(h3: pd.DataFrame | None, h3c: pd.DataFrame | None) -> dict:
    out: dict = {}
    if h3 is None or h3c is None:
        return out
    raw = h3[h3["score"] == "v_pct"].set_index("comparison")
    ctl = h3c[h3c["score"] == "v_pct"].set_index("control")
    for key, comp, col in (("founder", "founders_vs_others", "founder"),
                           ("media", "media_vs_control", "media")):
        r = raw.loc[comp]
        out.update({f"h3_{key}_n1": int(r["n_1"]), f"h3_{key}_n2": int(r["n_2"]),
                    f"h3_{key}_v1": round(float(r["mean_1"]), 1),
                    f"h3_{key}_v2": round(float(r["mean_2"]), 1),
                    f"h3_{key}_p_raw": _p(float(r["p_mannwhitney"])),
                    f"h3_{key}_p_controlled": _p(float(ctl.loc["volatility", f"p_{col}"]))})
    vanish = all(float(ctl.loc["volatility", f"p_{c}"]) > 0.05 for c in ("founder", "media"))
    out["h3_finding"] = ("vanish once the stock's volatility is controlled" if vanish
                         else "survive the volatility control")
    return out


# ---- assembly -------------------------------------------------------------------------------


def build_numbers(events: pd.DataFrame, features: pd.DataFrame, mandates: pd.DataFrame,
                  scores: pd.DataFrame, params: dict, doc_text: str, *,
                  selection: pd.DataFrame | None = None, tuned: dict | None = None,
                  scar: pd.DataFrame | None = None, h3: pd.DataFrame | None = None,
                  h3c: pd.DataFrame | None = None, value_meta: dict | None = None) -> dict:
    excluded = params["value"]["exclude_features"]
    feat_cols = [c for c in features.columns if c != "event_id" and c not in excluded]
    train = modelling_frame(events, features, ("train",)).dropna(subset=[TARGET])
    valid = modelling_frame(events, features, ("validation",)).dropna(subset=[TARGET])
    sel = params["selection"]
    model = final_model(train, feat_cols, params)
    lasso = lasso_table(model, train, feat_cols)
    shap = shap_table(train, valid, feat_cols, tuned)
    stability = (None if selection is None
                 else selection.set_index("feature")["stability_freq"])
    cell = {f: cells(f, lasso, shap, stability) for f in feat_cols}
    sectors = family_columns(feat_cols, "E_market")
    sectors = [c for c in sectors if c.startswith("sector_")]
    undocumented = sorted(set(feat_cols) - set(sectors) - documented_features(doc_text))

    out: dict = {
        "param_stability_bootstrap": int(sel["stability_bootstrap"]),
        "param_stability_threshold": _share(float(sel["stability_threshold"])),
        "param_lasso_alpha": float(params["value"]["params"]["model__alpha"]),
        "param_min_signed_events": int(params["scores"]["min_signed_events"]),
        "param_keep_fold_share": _share(KEEP_FOLD_SHARE),
        "n_train_events": int(len(train)), "n_validation_events": int(len(valid)),
        "n_final_features": len(feat_cols), "n_sector_dummies": len(sectors),
        "excluded_features": _names(excluded),
        "undocumented_features": undocumented,
    }
    for f in feat_cols:
        if f in sectors:
            continue
        out[f"coef_{f}"], out[f"shap_{f}"], out[f"stab_{f}"] = (
            cell[f]["coef"], cell[f]["shap"], cell[f]["stab"])
    out["sector_table"] = sector_table(sectors, cell)

    nonzero = lasso.loc[lasso["coef"] != 0, "coef"].sort_values(key=np.abs, ascending=False)
    out["n_lasso_nonzero"] = int(len(nonzero))
    out["lasso_top"] = ", ".join(f"`{k}` ({_pts(v)})" for k, v in nonzero.head(5).items())
    fam = {}
    for f in feat_cols:
        name = next((n for n in ("A_intensity", "B_tone", "C_person", "D_specificity",
                                 "E_market", "interactions")
                     if f in family_columns([f], n)), "other")
        fam[name] = fam.get(name, 0.0) + float(np.nan_to_num(shap.loc[f, "shap_share"]))
    for name, v in fam.items():
        out[f"shap_family_{name}"] = _share(v)

    # Validation error of the final model against the company-mean baseline (B0).
    pred = model.predict(valid[feat_cols])
    b0 = valid["company_id"].map(train.groupby("company_id")[TARGET].mean()).fillna(
        train[TARGET].mean())
    out["mae_final"] = round(100 * float(np.mean(np.abs(pred - valid[TARGET]))), 2)
    out["mae_b0"] = round(100 * float(np.mean(np.abs(b0 - valid[TARGET]))), 2)

    # Tone and signs in the modelling events.
    tv = pd.concat([train, valid])
    out["n_tone_events"] = int(tv["tone_rel"].notna().sum()) if "tone_rel" in tv else 0
    out["n_signed_events"] = int(tv["sign"].isin(["negative", "positive"]).sum())

    # Age diagnostics, persons of the study only.
    people = set(scores["person_id"])
    birth = mandates[mandates["person_id"].isin(people)].groupby("person_id")["birth_date"]
    out["n_persons"] = len(people)
    out["n_missing_birth_date"] = int((~birth.apply(lambda s: s.notna().any())).sum())
    pair = train[["ceo_age", "tenure_years"]].dropna()
    out["corr_age_tenure"] = round(float(pair.corr().iloc[0, 1]), 2) if len(pair) > 2 else None
    out["missing_ceo_age"] = _share(float(train["ceo_age"].isna().mean()))

    # V summary (the published scores).
    out["n_person_years"] = int(len(scores))
    out["v_median"] = round(float(scores["v_pct"].median()), 1)
    if value_meta:
        out.update(value_meta)

    no_data = set(lasso.index[lasso["missing"] >= 1.0])
    out["no_data_features"] = _names(sorted(no_data))
    out["n_no_data_features"] = len(no_data)
    kept = kept_by_selectors(selection, float(sel["stability_threshold"]), no_data)
    for k, v in kept.items():
        out[f"kept_{k}"] = _names(v)
    out.update(h3_numbers(h3, h3c))
    out.update(placebo_numbers(scar))

    thr = float(sel["stability_threshold"])

    def reliable(f):
        return stability is not None and f in stability and stability[f] >= thr

    stable_ctx = [f for f in ("vol_20d", "log_mcap") if reliable(f)]
    out["headline_finding"] = (
        "the size of the stock's reaction is predicted mostly by the stock's own context ("
        + (_names(stable_ctx) if stable_ctx else "market variables")
        + "), not by who the person is; tone is absent, so bad and good news cannot be told "
          "apart")
    age_ok, ten_ok = reliable("ceo_age"), reliable("tenure_years")
    out["age_tenure_finding"] = (
        "show no reliable link with the size of the reaction" if not (age_ok or ten_ok)
        else "show a stable link with the size of the reaction ("
        + _names([f for f, ok in (("ceo_age", age_ok), ("tenure_years", ten_ok)) if ok]) + ")")
    out["age_finding"] = ("a stable effect of age: the three readings agree" if age_ok else
                          "no reliable effect of age: the three readings do not agree")
    out["tenure_finding"] = ("a stable effect of tenure" if ten_ok
                             else "no reliable effect of tenure")
    person = [f for f in feat_cols if f in family_columns([f], "C_person")]
    att = [f for f in ("attention_share", "views_ratio") if f in feat_cols]
    out["attention_finding"] = (
        "both are dropped or unstable in the final model, so there is no reliable link with "
        "the size of the reaction" if att and not any(reliable(f) for f in att)
        else "a stable link appears for " + _names([f for f in att if reliable(f)]))
    always = ([f for f in feat_cols if all(f in kept[k] for k in kept)]
              if selection is not None else [])
    out["selection_finding"] = (
        (f"{_names(always)} survive every method" if always else "no variable survives every "
         "method")
        + ("; no person variable reaches the stability threshold"
           if not any(reliable(f) for f in person) else
           "; person variables reaching the stability threshold: "
           + _names([f for f in person if reliable(f)])))
    if undocumented:
        log.warning("final-model variables without a line in file 03: %s", undocumented)
    return json.loads(json.dumps(out, default=float))


def main(argv: list[str] | None = None) -> int:
    from kpr.utils.io import data_dir, read_table, use_fixtures

    parser = argparse.ArgumentParser(description="Numbers of docs/final/03 (task M14)")
    parser.add_argument("--out", type=Path, default=None, help=f"default: {OUT}")
    args = parser.parse_args(argv)
    if use_fixtures() and args.out is None:
        log.error("fixture run: pass --out so docs/final/numbers/ml.json is not overwritten")
        return 2
    params = load_ml_params()
    events = read_table("events")
    features = load_features(events)
    extra: dict = {}
    if not use_fixtures():
        store = data_dir() / "processed"

        def csv(path):
            return pd.read_csv(path) if path.exists() else None

        tuning = store / "models" / "tuning.json"
        extra = {
            "selection": csv(store / "models" / f"selection_{TARGET}.csv"),
            "tuned": (json.loads(tuning.read_text(encoding="utf-8"))[TARGET]["hgb"]
                      ["best_params"] if tuning.exists() else None),
            "scar": csv(store / "validation" / "scar_robustness.csv"),
            "h3": csv(store / "validation" / "benchmark_h3.csv"),
            "h3c": csv(store / "validation" / "benchmark_h3_controlled.csv"),
        }
        value = store / "scores" / "value.parquet"
        bench = store / "scores" / "value_benchmark.parquet"
        if value.exists():
            v = pd.read_parquet(value, columns=["lambda", "lambda_n"])
            extra["value_meta"] = {"v_lambda": round(float(v["lambda"].iloc[0]), 2),
                                   "v_departures": int(v["lambda_n"].iloc[0])}
            if bench.exists():
                from kpr.scores.benchmark import summary

                s = summary(pd.read_parquet(bench))
                extra["value_meta"]["spearman_v_volatility"] = round(
                    s["spearman_v_volatility"], 2)
    numbers = build_numbers(events, features, read_table("mandates"), read_table("scores"),
                            params, DOC_03.read_text(encoding="utf-8"), **extra)
    out = args.out or OUT
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_text(json.dumps(numbers, indent=2, ensure_ascii=False) + "\n", encoding="utf-8",
                   newline="\n")
    log.info("%d numbers written to %s", len(numbers), out)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
