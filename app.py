"""Main dashboard: the message for the sponsor. Built together on the main branch.

Run from the project root:  streamlit run app.py
"""
from pathlib import Path

import streamlit as st

from src import charts
from src.app_utils import caption_for, get_population, population_banner, shared_filters, show_figure
from src.logic.dashboard import esn_vs_others, satisfaction_by_context, satisfaction_summary

st.set_page_config(page_title="Developers at work in France", page_icon="📊", layout="wide")

scope, employment = shared_filters()
pop = get_population(2026, scope, employment)

st.title("Developers at work: what an ESN can act on")
st.caption("For the HR director of an IT services company (ESN) of 3,000 people · Stack Overflow Developer Survey 2026")

# ---------------------------------------------------------------------------
# The message (group): one sentence, a claim, written once the axes are explored
# ---------------------------------------------------------------------------
st.subheader("Provisional message, to be confirmed by the five axes")
st.markdown("> **Developers who often discover important context too late are clearly less satisfied; "
            "ESN respondents are less satisfied than the others. Getting the right information to developers "
            "is an organisational lever that an ESN controls.**")

population_banner(pop)

summary = satisfaction_summary(pop)
esn = esn_vs_others(pop)
c1, c2, c3, c4 = st.columns(4)
c1.metric("Respondents", f"{summary['n']:,}")
c2.metric("Median satisfaction", f"{summary['median']:.0f} / 10")
c3.metric("Score of 5 or less", f"{summary['low_share']:.0%}")
if {"ESN", "Other industries"} <= set(esn.index):
    gap = esn.loc["ESN", "mean"] - esn.loc["Other industries", "mean"]
    c4.metric("ESN vs other industries", f"{esn.loc['ESN', 'mean']:.1f}", f"{gap:+.1f} points",
              help=f"Mean satisfaction, n = {esn.loc['ESN', 'n']} ESN respondents")

left, right = st.columns(2)
with left:
    table = satisfaction_by_context(pop)
    fig = charts.bars_by_group(
        table, "Satisfaction falls when context is discovered late",
        caption_for(table.attrs["n_answered"], note="question: how often do you discover important context after starting?"),
        highlight=["Often", "Very often"])
    show_figure(fig)
with right:
    fig = charts.bars_by_group(
        esn, "ESN respondents are less satisfied than the others",
        caption_for(esn.attrs["n_answered"], note="respondents who gave their industry"),
        highlight=["ESN"])
    show_figure(fig)

st.divider()
st.subheader("Go deeper: five axes")
AXES = [
    ("pages/1_Axis_1_Profiles.py", "1 · Who are the developers"),
    ("pages/2_Axis_2_Work_conditions.py", "2 · Work conditions"),
    ("pages/3_Axis_3_Satisfaction.py", "3 · Satisfaction"),
    ("pages/4_Axis_4_Ease_and_difficulty.py", "4 · What helps, what hinders"),
    ("pages/5_Axis_5_Information.py", "5 · Information and learning"),
]
for col, (page, label, icon) in zip(st.columns(5), AXES):
    if (Path(__file__).parent / page).exists():
        col.page_link(page, label=label, icon=icon)
    else:  # the axis has not been merged into main yet
        col.markdown(f"{icon} {label}  \n*coming soon*")

with st.expander("Method and limits"):
    st.markdown(
        "- **Source**: Stack Overflow Developer Survey 2026 (ODbL), official archive on GitHub.\n"
        "- **Population**: respondents of the chosen scope, employed or freelance, who answered the satisfaction "
        "question (0 to 10). The count is shown above every figure.\n"
        "- **Self-selection**: respondents chose to answer an online survey; shares describe them, "
        "not all developers.\n"
        "- **Associations, not causes**: these data are observational.\n"
        "- **2025 comparisons** rely on the harmonisation written in `docs/HARMONISATION.md`.")
