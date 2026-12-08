"""Leader grid (Figma mockup "Leader grid (light)"): every tracked leader as a tile, yes / no
questions that dim the tiles ruled out, and a mystery-leader game. Light page; the rest of the
app stays dark.

Questions never use V (user request of 2026-12-08); tiles are in surname order, not a ranking.
Logic in app/grid.py.
"""

from __future__ import annotations

import streamlit as st
from common import DISCLAIMER, cached_meta, load_all
from grid import (
    LIGHT_CSS,
    QUESTIONS,
    ask,
    guess,
    leader_table,
    new_game,
    questions_asked,
    remain_text,
    remaining,
    stat_html,
    tile_html,
    tile_state,
)
from ui import apply_theme, esc, html_block, pill

st.set_page_config(page_title="Leader grid · Key-Person Risk Radar", layout="wide")
data = load_all()
leaders = leader_table(data["scores_named"], data["events"])
n_total = len(leaders)
names = dict(zip(leaders["person_id"], leaders["person_name"], strict=True))
companies = dict(zip(leaders["person_id"], leaders["company_name"], strict=True))
YES_NO = {"Yes": True, "No": False}

game = st.session_state.get("grid_game")
if game is not None and game["mystery"] not in names:  # stale game after a data refresh
    game = st.session_state["grid_game"] = None


# ---- callbacks (run before the rerun, so the page always draws the new state) -------------------


def start_game() -> None:
    st.session_state["grid_game"] = new_game(leaders)
    st.session_state.pop("grid_last_guess", None)


def leave_game() -> None:
    st.session_state["grid_game"] = None
    st.session_state.pop("grid_last_guess", None)


def reset_answers() -> None:
    for q in QUESTIONS:
        st.session_state[f"q_{q.key}"] = None


def ask_question(key: str) -> None:
    ask(st.session_state["grid_game"], leaders, key)


def make_guess() -> None:
    pick = st.session_state.get("grid_guess_pick")
    if pick:
        guess(st.session_state["grid_game"], pick)
        st.session_state["grid_last_guess"] = pick


# ---- state --------------------------------------------------------------------------------------

if game is None:
    answers = {q.key: YES_NO.get(st.session_state.get(f"q_{q.key}")) for q in QUESTIONS}
    ruled_out: list[str] = []
else:
    answers = {q.key: game["asked"].get(q.key) for q in QUESTIONS}
    ruled_out = game["wrong"]
left = remaining(leaders, answers, ruled_out)
n_left = int(left.sum())
narrowed = n_left < n_total or any(v is not None for v in answers.values())

# ---- header and game panel ----------------------------------------------------------------------

apply_theme()
html_block(LIGHT_CSS)  # after the dark theme, so the light variables win on this page only
head, side = st.columns([3, 2], vertical_alignment="bottom", gap="large")
with head:
    html_block(pill(DISCLAIMER, "amber"))
    st.title("Leader grid")
    st.caption(f"All {n_total} tracked leaders. Answer yes / no questions to narrow the grid "
               "down, or play: the app picks a mystery leader and you find it with as few "
               "questions as possible.")
    if cached_meta().get("demo"):
        st.info("Demo mode: synthetic persons and companies.", icon="🧪")

with side, st.container(key="grid_game"):
    html_block('<div class="kpr-eyebrow">MYSTERY LEADER MODE</div>')
    if game is None:
        st.caption("The app draws one leader at random. Ask the questions below, "
                   "then make a guess.")
        st.button("New game", key="new_game", type="primary", on_click=start_game)
    else:
        with st.container(horizontal=True, vertical_alignment="center", gap="medium"):
            html_block(stat_html(questions_asked(game), "questions asked"))
            html_block(stat_html(n_left, "still possible", teal=True))
            with st.popover("Make a guess", type="primary", disabled=game["won"]):
                options = [p for p in leaders.loc[left, "person_id"]]
                st.selectbox("Who is the mystery leader?", options, key="grid_guess_pick",
                             format_func=lambda p: f"{names[p]} · {companies[p]}")
                st.button("Guess", key="grid_guess", type="primary", on_click=make_guess)
            st.button("New game", key="new_game", on_click=start_game)
            st.button("Leave", key="leave_game", type="tertiary", on_click=leave_game)
        last = st.session_state.get("grid_last_guess")
        if game["won"]:
            m = game["mystery"]
            st.success(f"Found it: {names[m]} ({companies[m]}), after "
                       f"{questions_asked(game)} questions.")
        elif last in game["wrong"]:
            st.info(f"No, it is not {names[last]}. A wrong guess counts as a question.")

# ---- questions ----------------------------------------------------------------------------------

with st.container(key="grid_questions"):
    with st.container(horizontal=True, vertical_alignment="center"):
        html_block('<div class="kpr-qtitle">Questions</div>')
        st.space("stretch")
        html_block(f'<div class="kpr-remain">{esc(remain_text(n_left, n_total))}</div>')
        if game is None:
            st.button("Reset", key="grid_reset", on_click=reset_answers, disabled=not narrowed)
    with st.container(horizontal=True, gap="small"):
        for q in QUESTIONS:
            value = answers[q.key]
            state = "on" if value is not None else "off"
            with st.container(horizontal=True, vertical_alignment="center", gap="small",
                              width="content", key=f"qchip_{q.key}_{state}"):
                st.markdown(q.text)
                if game is None:
                    st.segmented_control(q.text, list(YES_NO), key=f"q_{q.key}",
                                         label_visibility="collapsed")
                elif value is None:
                    st.button("Ask", key=f"ask_{q.key}", on_click=ask_question,
                              args=(q.key,), disabled=game["won"])
                else:
                    html_block(f'<span class="kpr-answer{"" if value else " no"}">'
                               f'{"Yes" if value else "No"}</span>')

# ---- grid ---------------------------------------------------------------------------------------

found = game["mystery"] if game is not None and game["won"] else None
with st.container(key="leader_grid"):
    for r, is_left in zip(leaders.itertuples(), left, strict=True):
        with st.container(key=f"tile_{r.person_id}"):
            html_block(tile_html(r, tile_state(bool(is_left), narrowed, r.person_id == found)))
            if st.button(f"Open {r.person_name}", key=f"open_{r.person_id}"):
                st.session_state["person_id"] = r.person_id
                st.switch_page("pages/3_Person.py")

st.caption("Order is alphabetical by surname, not a ranking. Dimmed tiles are ruled out by the "
           "answers above. Questions use role, sector, region, attention shocks and stock "
           "volatility only, never V. Click a tile to open the person page.")
