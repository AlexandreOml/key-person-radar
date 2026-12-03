"""Home page: what the project measures, key figures, V against its volatility benchmark.

V is presented as a stock-level estimate and persons are not ranked (user choice of 2026-12-02,
decisions/ml/2026-12-02-v-and-volatility-benchmark.md).

Run: streamlit run app/Home.py
"""

from __future__ import annotations

import plotly.graph_objects as go
import streamlit as st
from common import cached_meta, gap_reading, latest_year, load_all, page_header, v_reading

st.set_page_config(page_title="Key-Person Risk Radar", page_icon="📡", layout="wide")

data = load_all()
meta = cached_meta()
latest = latest_year(data["scores_named"]).sort_values(["company_name", "person_name"])

page_header(
    "When a leader makes the news, what does the stock do?",
    f"We looked at {latest['company_id'].nunique()} large companies and the public attention "
    "around their leaders.",
)
st.info(v_reading(meta))

c1, c2, c3 = st.columns(3)
c1.metric("Companies", f"{latest['company_id'].nunique()}")
c2.metric("Attention shocks analysed", f"{len(data['events'].query('not excluded')):,}")
departures = meta.get("v_calibration", {}).get("departures")
c3.metric("Departures behind the scale of V", "n/a" if departures is None else departures)

st.subheader("Stock-level estimate V against volatility alone")
points = latest.dropna(subset=["v_pct", "bench_pct"])
if points.empty:
    st.info("The volatility benchmark is not available for this data.")
else:
    fig = go.Figure(
        go.Scatter(
            x=points["bench_pct"], y=points["v_pct"], mode="markers",
            text=[f"{r.company_name} ({r.year})<br>{gap_reading(r.gap_lo, r.gap_hi)}"
                  for r in points.itertuples()],
            hovertemplate="%{text}<br>volatility alone %{x:.1f}%<br>V %{y:.1f}% (estimate)"
                          "<extra></extra>",
            error_y={"type": "data", "symmetric": False, "thickness": 0.6,
                     "array": (points["v_hi"] - points["v_pct"]).clip(lower=0),
                     "arrayminus": (points["v_pct"] - points["v_lo"]).clip(lower=0)},
        )
    )
    top = float(max(points["v_pct"].max(), points["bench_pct"].max()))
    fig.add_shape(type="line", x0=0, y0=0, x1=top, y1=top, line={"dash": "dash"})
    fig.update_layout(xaxis_title="Predicted from volatility alone (% of market value)",
                      yaxis_title="V (estimate, 5th–95th percentile interval)", height=460)
    st.plotly_chart(fig, width="stretch")
    above = int((points["gap_lo"] > 0).sum())
    below = int((points["gap_hi"] < 0).sum())
    st.caption(f"One point per company and tracked leader, latest year. On the dashed line, V "
               f"says nothing more than volatility. The interval of the gap lies above zero for "
               f"{above} of {len(points)} points and below zero for {below}; about 5% on each "
               "side is expected by chance.")
