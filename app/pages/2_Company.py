"""Company profile: stock-level V, its volatility benchmark, yearly history (§12.2, §3.7)."""

from __future__ import annotations

import plotly.express as px
import streamlit as st
from common import (
    cached_meta,
    company_dependence,
    fmt_gap,
    fmt_score,
    fmt_v,
    gap_reading,
    load_all,
    page_header,
    v_reading,
)

st.set_page_config(page_title="Company · Key-Person Risk Radar", layout="wide")
data = load_all()
scores = data["scores_named"]

companies = (
    scores[["company_id", "company_name"]].drop_duplicates().sort_values("company_name")
)
names = dict(zip(companies["company_id"], companies["company_name"], strict=True))
company_id = st.sidebar.selectbox("Company", list(names), format_func=names.get)

page_header(names[company_id], "How the stock reacts to attention on its leaders.")
st.info(v_reading(cached_meta()))

rows = scores[scores["company_id"] == company_id].sort_values(["year", "person_name"])
dep = company_dependence(rows).sort_values("year")
last = dep.iloc[-1]

latest = rows[rows["year"] == rows["year"].max()]
ref = latest.loc[latest["v_pct"].idxmax()]  # one row for V, benchmark and gap
c1, c2, c3 = st.columns(3)
c1.metric(f"V, stock-level estimate ({last.year})", fmt_v(ref.v_pct, ref.v_lo, ref.v_hi),
          help="Largest value over the company's tracked leaders.")
c2.metric("Volatility alone", fmt_v(ref.bench_pct, ref.bench_lo, ref.bench_hi))
c3.metric("Gap", fmt_gap(ref.gap_pct, ref.gap_lo, ref.gap_hi),
          help=gap_reading(ref.gap_lo, ref.gap_hi))

st.subheader("By tracked leader, latest year")
for r in latest.itertuples():
    badge = " · :orange[low confidence]" if r.low_confidence else ""
    st.markdown(
        f"**{r.person_name}** ({r.role}{', founder' if r.founder else ''}): "
        f"S⁻ {fmt_score(r.s_minus)}, S⁺ {fmt_score(r.s_plus)}, "
        f"V (stock-level) {fmt_v(r.v_pct, r.v_lo, r.v_hi)}, gap to volatility alone "
        f"{fmt_gap(r.gap_pct, r.gap_lo, r.gap_hi)}{badge}"
    )

st.subheader("Yearly scores")
metric = st.radio("Indicator", ["s_minus", "s_plus", "v_pct"], horizontal=True,
                  format_func={"s_minus": "S⁻", "s_plus": "S⁺", "v_pct": "V %"}.get)
fig = px.line(rows, x="year", y=metric, color="person_name", markers=True,
              labels={"year": "Year", metric: metric.replace("_", " "),
                      "person_name": "Person"})
for r in rows[rows["succession_flag"]].itertuples():
    fig.add_vline(x=r.year, line_dash="dash", line_color="grey")
    fig.add_annotation(x=r.year, y=1, yref="paper", text=f"succession: {r.person_name}",
                       showarrow=False, yanchor="bottom")
fig.update_xaxes(dtick=1)
st.plotly_chart(fig, width="stretch", theme=None)
st.caption("Dashed lines mark a succession: the new person's score restarts from the "
           "average of their peer group, with no inheritance and no yearly cap (dossier §3.4).")
