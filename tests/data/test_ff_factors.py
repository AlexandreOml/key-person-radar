"""Owner: data session. Fama-French factors table (task D14)."""

import numpy as np
import pandas as pd

from kpr.collect.ff_factors import MISSING, to_table
from kpr.schemas import validate


def test_to_table_keeps_the_period_and_drops_missing_days():
    idx = pd.to_datetime(["2013-12-31", "2014-01-02", "2014-01-03", "2014-01-06"])
    f = pd.DataFrame({"mkt_rf": [0.01, 0.002, MISSING, -0.003], "smb": 0.001, "hml": 0.0,
                      "rf": 0.0001}, index=idx)
    t = to_table(f, "EU", "2014-01-01", "2025-12-31")
    validate(t, "ff_factors")
    assert t["date"].dt.strftime("%Y-%m-%d").tolist() == ["2014-01-02", "2014-01-06"]
    assert (t["region"] == "EU").all() and np.isclose(t["mkt_rf"].iloc[0], 0.002)
