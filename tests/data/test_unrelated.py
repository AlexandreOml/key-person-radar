"""Owner: data session. Unrelated-celebrities placebo panel (task DR3, dossier §11.3)."""

import numpy as np
import pandas as pd

from kpr.collect.common import load_persons
from kpr.collect.unrelated import CELEBRITIES, build
from kpr.schemas import validate


def test_celebrities_are_not_study_persons():
    assert 20 <= len(CELEBRITIES) <= 30
    assert not set(CELEBRITIES) & {p["person_id"] for p in load_persons()}


def test_build_gives_panel_columns_on_sessions():
    days = pd.date_range("2020-01-01", "2020-06-30", freq="D")
    rng = np.random.default_rng(0)
    views = {"someone": pd.Series(rng.lognormal(7, 0.2, len(days)), index=days)}
    sessions = pd.bdate_range("2020-01-01", "2020-06-30")
    vix = pd.DataFrame({"date": sessions, "vix": 20.0})
    panel = build(views, vix, sessions, "2020-01-01", "2020-06-30")
    validate(panel, "panel")
    assert len(panel) == len(sessions)
    assert (panel["company_id"] == "NONE").all() and panel["ret"].isna().all()
    assert panel["z_wiki"].notna().any() and panel["z_news"].isna().all()
