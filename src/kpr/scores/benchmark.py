"""Volatility-only benchmark of V (user choice of 2026-12-02: "V + repère volatilité").

Owner: ml session. Decision: decisions/ml/2026-12-02-v-and-volatility-benchmark.md.

The benchmark answers: what V would we publish if the |CAR| model knew nothing but the stock's
normal volatility? E|CAR| = exp(a + b log sigma), fitted on the training split only, replaces the
|CAR| model on the same profiles. A second version adds the log market cap. Both use V's own
lambda, draw by draw: lambda rests on two departures, so a separate one would make the gap
reflect those two events instead of the predictions. The gap V - benchmark is computed on the
same bootstrap resamples on both sides, so its interval is a paired one.
"""

from __future__ import annotations

import numpy as np
import pandas as pd
from sklearn.base import BaseEstimator, RegressorMixin
from sklearn.linear_model import PoissonRegressor

from kpr.scores.sensitivity import bootstrap_predict

KEY = ["person_id", "company_id", "year"]
INPUTS = ["sigma_est", "vol_20d", "log_mcap"]
VARIANTS = {"bench": ("log_sigma",), "bench_size": ("log_sigma", "log_mcap")}
COLUMNS = [*KEY, "v_pct", "v_lo", "v_hi", "vol_ann",
           *[f"{n}_{s}" for n in ("bench", "gap", "bench_size", "gap_size")
             for s in ("pct", "lo", "hi")]]


class VolatilityModel(RegressorMixin, BaseEstimator):
    """E|CAR| = exp(a + b log sigma [+ c log_mcap]), quasi-Poisson fit (always positive).

    sigma is the market-model residual sd before the event (`sigma_est`), `vol_20d` if missing.
    """

    def __init__(self, columns: tuple[str, ...] = ("log_sigma",)):
        self.columns = columns

    def _matrix(self, X: pd.DataFrame) -> np.ndarray:
        sigma = X["vol_20d"].where(~(X["sigma_est"] > 0), X["sigma_est"])
        z = pd.DataFrame({"log_sigma": np.log(sigma.where(sigma > 0)),
                          "log_mcap": X["log_mcap"]}, index=X.index)
        return z[list(self.columns)]

    def fit(self, X: pd.DataFrame, y):
        z = self._matrix(X)
        self.fill_, self.scale_ = z.median(), z.std()
        self.glm_ = PoissonRegressor(alpha=0.0, max_iter=1000, tol=1e-8)
        # x100: the solver's tolerance is absolute and |CAR| is about 0.02
        self.glm_.fit(((z.fillna(self.fill_) - self.fill_) / self.scale_).to_numpy(),
                      100 * np.asarray(y, float))
        return self

    def predict(self, X: pd.DataFrame) -> np.ndarray:
        z = (self._matrix(X).fillna(self.fill_) - self.fill_) / self.scale_
        return self.glm_.predict(z.to_numpy()) / 100


def annual_volatility(prices: pd.DataFrame) -> pd.DataFrame:
    """Annualised sd of daily returns per (company, year)."""
    vol = prices.assign(year=prices["date"].dt.year).groupby(["company_id", "year"])["ret"].std()
    return (vol * np.sqrt(252)).rename("vol_ann").reset_index()


def compare(v: pd.DataFrame, profiles: pd.DataFrame, train: pd.DataFrame, v_draws: list,
            n_model_boot: int, seed: int, prices: pd.DataFrame) -> pd.DataFrame:
    """V, each benchmark and the paired gap, with 5th-95th percentile intervals.

    `v` has one row per profile (same order) with v_pct and lambda; `v_draws` is
    [V draws, lambda draws] of `departure_value`, empty when no bootstrap was asked.
    """
    out = v[[*KEY, "v_pct"]].copy()
    for c in ("v_lo", "v_hi"):
        out[c] = v[c] if c in v else np.nan
    X, y = train[INPUTS], train["car_abs"]
    for name, columns in VARIANTS.items():
        gap = name.replace("bench", "gap")
        model = VolatilityModel(columns).fit(X, y)
        out[f"{name}_pct"] = 100 * v["lambda"].to_numpy() * model.predict(profiles[INPUTS])
        out[f"{gap}_pct"] = out["v_pct"] - out[f"{name}_pct"]
        draws = None
        if v_draws:  # same seed and rows as V: the same resamples
            boot = bootstrap_predict(model, X, y, {"p": profiles[INPUTS]}, n_model_boot, seed)["p"]
            lam = v_draws[1]
            draws = 100 * lam[:, None] * boot[np.arange(len(lam)) % n_model_boot]
        paired = None if draws is None else v_draws[0] - draws
        for col, d in ((name, draws), (gap, paired)):
            for s, q in (("lo", 0.05), ("hi", 0.95)):
                out[f"{col}_{s}"] = np.nan if d is None else np.quantile(d, q, axis=0)
    out = out.merge(annual_volatility(prices), on=["company_id", "year"], how="left")
    return out[COLUMNS]


def summary(bench: pd.DataFrame) -> dict:
    """The figures quoted by the app (written into meta.json)."""
    b = bench.dropna(subset=["bench_pct"])
    if b.empty:
        return {}

    def rho(col: str) -> float:
        return round(float(b[col].corr(b["vol_ann"], method="spearman")), 3)

    return {"person_years": len(b), "spearman_v_volatility": rho("v_pct"),
            "spearman_bench_volatility": rho("bench_pct"),
            "spearman_gap_volatility": rho("gap_pct"),
            "spearman_v_bench": round(float(b["v_pct"].corr(b["bench_pct"],
                                                            method="spearman")), 3),
            "median_gap_pct": round(float(b["gap_pct"].median()), 2),
            "gap_interval_excludes_zero": int(((b["gap_lo"] > 0) | (b["gap_hi"] < 0)).sum()),
            "gap_size_interval_excludes_zero": int(((b["gap_size_lo"] > 0)
                                                    | (b["gap_size_hi"] < 0)).sum())}
