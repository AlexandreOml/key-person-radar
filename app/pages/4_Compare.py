"""Compare two persons side by side, Huang vs Pouyanné by default (dossier §12.2)."""

from __future__ import annotations

import plotly.graph_objects as go
import streamlit as st
from common import (
    cached_meta,
    company_label,
    fmt_gap,
    fmt_v,
    gap_reading,
    latest_year,
    load_all,
    logo_path,
    page_header,
    person_label,
    v_reading,
)
from ui import esc, html_block, pill

st.set_page_config(page_title="Compare · Key-Person Risk Radar", layout="wide")
page_header("Compare", "Two leaders and their companies' stocks, with the uncertainty.")
st.info(v_reading(cached_meta()))

data = load_all()
latest = latest_year(data["scores_named"]).sort_values("person_name")
latest = latest.drop_duplicates("person_id")  # one company per person in the pickers
names = {r.person_id: person_label(r.person_name, r.company_name, r.company_id)
         for r in latest.itertuples()}
ids = list(names)

if len(ids) < 2:
    st.info("At least two persons are needed.")
    st.stop()

defaults = [p for p in ("jensen_huang", "patrick_pouyanne") if p in names]
defaults += [p for p in ids if p not in defaults][: 2 - len(defaults)]
col_a, col_b = st.columns(2)
a = col_a.selectbox("Leader A", ids, index=ids.index(defaults[0]), format_func=names.get,
                    help="Type a name or a company to search.")
b = col_b.selectbox("Leader B", ids, index=ids.index(defaults[1]), format_func=names.get,
                    help="Type a name or a company to search.")
pair = latest.set_index("person_id").loc[[a, b]]
pair["axis"] = [f"{r.person_name}<br>{company_label(r.company_name, r.company_id)}"
                for r in pair.itertuples()]


def company_card(r) -> str:
    """Who the leader is and which company: ticker badge (or logo), sector, region, role."""
    logo = logo_path(r.company_id)
    badge = ("" if logo else
             f'<div class="kpr-avatar" style="margin:0;flex:none;width:64px;height:64px;'
             f'border-radius:14px;font-size:15px">{esc(r.company_id)}</div>')
    founder = " · founder" if bool(r.founder) else ""
    who = pill(f"{r.person_name}, {r.role}{founder}", "teal")
    return (f'<div class="kpr-card" style="display:flex;gap:18px;align-items:center">{badge}'
            f'<div><div class="value" style="margin:0">{esc(r.company_name)}</div>'
            f'<div class="kpr-muted">{esc(r.company_id)} · {esc(r.sector)} · {esc(r.region)}'
            f'</div><div style="margin-top:8px">{who}</div></div></div>')


for col, (_pid, r) in zip(st.columns(2), pair.iterrows(), strict=True):
    with col:
        logo = logo_path(r.company_id)
        if logo:
            st.image(str(logo), width=96)
        html_block(company_card(r))

has_s = bool(pair[["s_minus", "s_plus"]].notna().all().all())
if not has_s:
    st.info("S⁻ and S⁺ are not estimable yet for these two leaders.")
fig = go.Figure()
for label, col, lo, hi in (("S⁻", "s_minus", "s_minus_lo", "s_minus_hi"),
                           ("S⁺", "s_plus", "s_plus_lo", "s_plus_hi")):
    fig.add_bar(
        name=label, x=pair["axis"], y=pair[col],
        error_y={"type": "data", "symmetric": False,
                 "array": (pair[hi] - pair[col]).clip(lower=0),
                 "arrayminus": (pair[col] - pair[lo]).clip(lower=0)},
    )
fig.update_layout(barmode="group", yaxis={"range": [0, 10.5], "title": "Score (0–10)"},
                  height=380)
if has_s:
    st.plotly_chart(fig, width="stretch", theme=None)

for col, (_pid, r) in zip(st.columns(2), pair.iterrows(), strict=True):
    with col:
        st.markdown(f"**{r.person_name}**, {r.role} of "
                    f"{company_label(r.company_name, r.company_id)} ({r.year})")
        st.markdown(f"V of the stock: {fmt_v(r.v_pct, r.v_lo, r.v_hi)}")
        st.markdown(f"Volatility alone: {fmt_v(r.bench_pct, r.bench_lo, r.bench_hi)}")
        st.markdown(f"Gap: {fmt_gap(r.gap_pct, r.gap_lo, r.gap_hi)}, "
                    f"{gap_reading(r.gap_lo, r.gap_hi)}")
        st.markdown(f"Shocks with a measured tone: {int(r.n_events)}"
                    + (" · :orange[low confidence]" if r.low_confidence else ""))

overlap = not (pair.iloc[0].s_minus_hi < pair.iloc[1].s_minus_lo
               or pair.iloc[1].s_minus_hi < pair.iloc[0].s_minus_lo)
if has_s and overlap:
    st.caption("The S⁻ intervals overlap: the data does not separate these two persons on "
               "sensitivity to bad news.")

if any(logo_path(c) for c in pair["company_id"]):
    st.caption("Logos are trademarks of their owners, shown for identification only.")
